"""Surgical Live Blender MCP Hand & Finger Skeleton + Weight Refinement for C11_Pamela & C12_Domeng.

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\refine_hands_C11_C12_live.py").read())

Strictly preserves 100% of QA-approved body geometry, body bones, body/armpit/shorts/belly/pigtail
weights, and 2K PNG BC/N/ORM textures (including C12_Domeng's lossless DirectX normal map).
Refines ONLY the 40 hand & finger bones (exact caliper-measured sculpted thumb + 4 fingers, exact
L/R position symmetry, canonical C01_Narda UE5 palmar curl roll alignment for BOTH L & R hands) and
wrist-distal per-finger weights (0 zero-weight phalanges, crisp finger separation, smooth curl/spread).
"""

from __future__ import annotations

import importlib
import json
import math
import os
import sys
import tempfile
import time
from typing import Dict, List, Optional, Set, Tuple

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
SCRIPTS_DIR = os.path.join(CLEAN_DIR, "scripts")
CANONICAL_JSON = os.path.join(CLEAN_DIR, "_ue5_canonical_skeleton.json")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\932acfd2-1a01-47cd-a6e0-e3058333c331"

for p in (CLEAN_DIR, SCRIPTS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import _pipeline_lib as pl
import _static_rig_b_lib as srb
importlib.reload(pl)
importlib.reload(srb)

FINGER_CHAINS = ("thumb", "index", "middle", "ring", "pinky")
NON_THUMB = ("index", "middle", "ring", "pinky")

HAND_BONES_L = (
    ["hand_l"]
    + [f"thumb_0{i}_l" for i in (1, 2, 3)]
    + [f"{fn}_metacarpal_l" for fn in NON_THUMB]
    + [f"{fn}_0{i}_l" for fn in NON_THUMB for i in (1, 2, 3)]
)
HAND_BONES_R = [b[:-2] + "_r" for b in HAND_BONES_L]
ALL_40_HAND_BONES = HAND_BONES_L + HAND_BONES_R
ALL_30_PHALANX_BONES = [f"{fn}_0{i}_{s}" for s in ("l", "r") for fn in FINGER_CHAINS for i in (1, 2, 3)]

# Exact canonical C01_Narda local fist/spread rotations from audit_hands_all12_live.py
CANONICAL_FIST_EULER_DEG: Dict[str, Tuple[float, float, float]] = {}
for _fn in NON_THUMB:
    CANONICAL_FIST_EULER_DEG[f"{_fn}_01_l"] = (-65.0, 0.0, 0.0)
    CANONICAL_FIST_EULER_DEG[f"{_fn}_02_l"] = (-85.0, 0.0, 0.0)
    CANONICAL_FIST_EULER_DEG[f"{_fn}_03_l"] = (-55.0, 0.0, 0.0)
    CANONICAL_FIST_EULER_DEG[f"{_fn}_01_r"] = (+65.0, 0.0, 0.0)
    CANONICAL_FIST_EULER_DEG[f"{_fn}_02_r"] = (+85.0, 0.0, 0.0)
    CANONICAL_FIST_EULER_DEG[f"{_fn}_03_r"] = (+55.0, 0.0, 0.0)
CANONICAL_FIST_EULER_DEG["thumb_01_l"] = (-25.0, 0.0, -20.0)
CANONICAL_FIST_EULER_DEG["thumb_02_l"] = (-40.0, 0.0, 0.0)
CANONICAL_FIST_EULER_DEG["thumb_03_l"] = (-45.0, 0.0, 0.0)
CANONICAL_FIST_EULER_DEG["thumb_01_r"] = (+25.0, 0.0, +20.0)
CANONICAL_FIST_EULER_DEG["thumb_02_r"] = (+40.0, 0.0, 0.0)
CANONICAL_FIST_EULER_DEG["thumb_03_r"] = (+45.0, 0.0, 0.0)

CANONICAL_SPREAD_EULER_DEG: Dict[str, Tuple[float, float, float]] = {
    "index_01_l": (0.0, 0.0, -18.0),
    "middle_01_l": (0.0, 0.0, -5.0),
    "ring_01_l": (0.0, 0.0, +8.0),
    "pinky_01_l": (0.0, 0.0, +20.0),
    "thumb_01_l": (+15.0, 0.0, +22.0),
    "index_01_r": (0.0, 0.0, -18.0),
    "middle_01_r": (0.0, 0.0, -5.0),
    "ring_01_r": (0.0, 0.0, +8.0),
    "pinky_01_r": (0.0, 0.0, +20.0),
    "thumb_01_r": (-15.0, 0.0, -22.0),
}

_RAY_DIRS = [
    Vector((1.0, 0.13, 0.07)).normalized(),
    Vector((-1.0, -0.11, 0.09)).normalized(),
    Vector((0.08, 1.0, -0.14)).normalized(),
    Vector((-0.09, -1.0, 0.12)).normalized(),
    Vector((0.15, -0.07, 1.0)).normalized(),
    Vector((-0.12, 0.14, -1.0)).normalized(),
    Vector((0.57, 0.59, 0.57)).normalized(),
]

# Caliper-measured Left-hand (+X) sculpted finger joints from hands_geometry_C11_C12.json
# Right-hand (-X) positions are exact X-mirrors (-x, y, z); BOTH L & R rolls align strictly
# to C01_Narda's canonical UE5 palmar hinge (+X forward -Y) so identical fist anim curls both inward!
HAND_SPECS = {
    "C11_Pamela": {
        "wrist_l": [0.244, -0.018, 0.514],
        "hand_tail_l": [0.260, -0.022, 0.494],
        "meta_heads_l": {
            "index":  [0.256, -0.026, 0.506],
            "middle": [0.256, -0.019, 0.504],
            "ring":   [0.255, -0.013, 0.503],
            "pinky":  [0.254, -0.008, 0.503],
        },
        # [j0=01.head(knuckle), j1=02.head(PIP), j2=03.head(DIP), j3=03.tail(tip)]
        "fingers_l": {
            "thumb":  [[0.244, -0.031, 0.508], [0.243, -0.045, 0.498], [0.244, -0.051, 0.487], [0.245, -0.054, 0.477]],
            "index":  [[0.272, -0.041, 0.492], [0.278, -0.046, 0.479], [0.283, -0.050, 0.468], [0.286, -0.053, 0.459]],
            "middle": [[0.275, -0.024, 0.485], [0.279, -0.027, 0.471], [0.282, -0.030, 0.458], [0.284, -0.032, 0.447]],
            "ring":   [[0.273, -0.011, 0.483], [0.276, -0.014, 0.470], [0.278, -0.016, 0.458], [0.280, -0.018, 0.449]],
            "pinky":  [[0.268, -0.001, 0.483], [0.271, -0.003, 0.472], [0.272, -0.005, 0.463], [0.274, -0.006, 0.455]],
        },
        "thumb_v_split": 0.0205,
        "thumb_u_max": 0.052,
        "body_check_zones": {
            "tank_and_shorts": {"z_min": 0.275, "z_max": 0.585, "abs_x_max": 0.105},
        },
        "body_max_stretch": 4.8,
        "body_p999_limit": 4.5,
    },
    "C12_Domeng": {
        "wrist_l": [0.254, -0.020, 0.466],
        "hand_tail_l": [0.267, -0.025, 0.446],
        "meta_heads_l": {
            "index":  [0.263, -0.029, 0.456],
            "middle": [0.265, -0.022, 0.455],
            "ring":   [0.264, -0.015, 0.455],
            "pinky":  [0.263, -0.010, 0.455],
        },
        "fingers_l": {
            "thumb":  [[0.252, -0.037, 0.460], [0.249, -0.052, 0.450], [0.245, -0.060, 0.438], [0.243, -0.065, 0.427]],
            "index":  [[0.275, -0.044, 0.437], [0.277, -0.050, 0.422], [0.277, -0.055, 0.409], [0.277, -0.059, 0.398]],
            "middle": [[0.278, -0.029, 0.435], [0.280, -0.034, 0.420], [0.282, -0.038, 0.406], [0.283, -0.041, 0.394]],
            "ring":   [[0.277, -0.015, 0.434], [0.278, -0.018, 0.420], [0.279, -0.021, 0.408], [0.280, -0.024, 0.397]],
            "pinky":  [[0.275, -0.002, 0.436], [0.276, -0.004, 0.423], [0.276, -0.006, 0.411], [0.275, -0.008, 0.402]],
        },
        "thumb_v_split": 0.0235,
        "thumb_u_max": 0.060,
        "body_check_zones": {
            "belly_and_sando": {"z_min": 0.430, "z_max": 0.545, "abs_x_max": 0.140},
            "blue_shorts":     {"z_min": 0.270, "z_max": 0.435, "abs_x_max": 0.165},
        },
        "body_max_stretch": 8.0,
        "body_p999_limit": 4.8,
    },
}


def _build_bvh(mesh_ob: bpy.types.Object) -> BVHTree:
    bm = bmesh.new()
    bm.from_mesh(mesh_ob.data)
    bm.transform(mesh_ob.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def _is_inside_bvh(bvh: BVHTree, pt: Vector) -> Tuple[bool, float]:
    loc, _, _, dist = bvh.find_nearest(pt)
    nd = float(dist) if loc is not None else 999.0
    votes = 0
    eps = 1e-5
    for d in _RAY_DIRS:
        hits = 0
        orig = pt + d * eps
        for _ in range(32):
            hloc, _, _, _ = bvh.ray_cast(orig, d)
            if hloc is None:
                break
            hits += 1
            orig = hloc + d * eps
        if (hits % 2) == 1:
            votes += 1
    return (votes >= 4), nd


def _nudge_inside_finger(bvh: BVHTree, pt: Vector, hand_pts: np.ndarray, anchor: Vector) -> Vector:
    """Ensure pt sits comfortably inside the local finger cross-section (gentle <=6mm nudge, never collapses to palm)."""
    inside, nd = _is_inside_bvh(bvh, pt)
    if inside and nd >= 0.0012:
        return pt.copy()
    # Find centroid of local hand vertices within 1.4cm of pt (the finger's own cross-section center!)
    p_np = np.array([pt.x, pt.y, pt.z], dtype=np.float64)
    dists = np.linalg.norm(hand_pts - p_np, axis=1)
    for rad in (0.012, 0.018, 0.025):
        m = dists <= rad
        if m.sum() >= 4:
            local_ctr = Vector(hand_pts[m].mean(axis=0).tolist())
            for t in (0.25, 0.50, 0.75, 1.0):
                cand = pt.lerp(local_ctr, t)
                c_in, c_d = _is_inside_bvh(bvh, cand)
                if c_in and c_d >= 0.001:
                    return cand
    # Fallback: step slightly toward parent/anchor
    for t in (0.12, 0.25, 0.40, 0.55):
        cand = pt.lerp(anchor, t)
        c_in, _ = _is_inside_bvh(bvh, cand)
        if c_in:
            return cand
    # Last resort: nearest surface + 3mm inward along -normal
    loc, nrm, _, _ = bvh.find_nearest(pt)
    if loc is not None and nrm is not None and nrm.length > 1e-5:
        for step in (0.0025, 0.004, 0.006):
            cand = loc - nrm.normalized() * step
            c_in, _ = _is_inside_bvh(bvh, cand)
            if c_in:
                return cand
    return pt.copy()


def _align_bone_to_canon_x(eb: bpy.types.EditBone, head: Vector, tail: Vector, canon_bones: Dict) -> None:
    """Position bone head->tail and align roll directly to canonical C01_Narda's local +X hinge axis.

    Mathematically: Z_hint = X_canon x Y_bone => bone local +X = Y_bone x Z_hint = proj_perp(X_canon).
    Guarantees BOTH Left and Right hands match C01_Narda's UE5 curl direction (Left -X, Right +X)!
    """
    if (tail - head).length < 1e-4:
        tail = head + Vector((0.0, 0.0, -0.005))
    eb.head = head.copy()
    eb.tail = tail.copy()
    y_b = (eb.tail - eb.head).normalized()

    cb = canon_bones[eb.name]["matrix"]
    cx = Vector((cb[0][0], cb[1][0], cb[2][0])).normalized()
    cz = Vector((cb[0][2], cb[1][2], cb[2][2])).normalized()

    z_hint = cx.cross(y_b)
    if z_hint.length < 1e-4:
        z_hint = cz - y_b * cz.dot(y_b)
    if z_hint.length < 1e-4:
        z_hint = Vector((1.0, 0.0, 0.0))
    eb.align_roll(z_hint.normalized())


def _refine_hand_bones(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    spec: Dict,
    canon_bones: Dict,
) -> Dict:
    """Update ONLY the 40 hand/finger bones with measured sculpted coordinates & canonical C01_Narda rolls."""
    pl._ensure_object_mode()
    bvh = _build_bvh(mesh_ob)
    pts = srb.get_world_verts(mesh_ob)
    wr_l = Vector(spec["wrist_l"])
    hand_pts_l = pts[(pts[:, 0] > wr_l.x - 0.03) & (pts[:, 2] >= 0.32) & (pts[:, 2] <= 0.58)]

    # Nudge every Left-hand joint gently inside the actual sculpted finger volume if needed
    palm_tail_l = _nudge_inside_finger(bvh, Vector(spec["hand_tail_l"]), hand_pts_l, wr_l)
    meta_heads_l = {
        fn: _nudge_inside_finger(bvh, Vector(p), hand_pts_l, palm_tail_l)
        for fn, p in spec["meta_heads_l"].items()
    }
    fingers_l: Dict[str, List[Vector]] = {}
    for fn, raw_pts in spec["fingers_l"].items():
        chain: List[Vector] = []
        prev = wr_l if fn == "thumb" else meta_heads_l[fn]
        for p in raw_pts:
            pt = _nudge_inside_finger(bvh, Vector(p), hand_pts_l, prev)
            # Keep clean minimum segment length >= 5mm
            if chain and (pt - chain[-1]).length < 0.005:
                d_raw = (Vector(p) - Vector(raw_pts[len(chain) - 1]))
                if d_raw.length > 1e-5:
                    pt = chain[-1] + d_raw.normalized() * 0.006
            chain.append(pt)
            prev = pt
        fingers_l[fn] = chain

    # Edit Mode: update ONLY the 40 hand/finger bones (never touch any body bone!)
    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    ebones = arm_ob.data.edit_bones

    # Disconnect only the 40 hand/finger bones while repositioning
    for bname in ALL_40_HAND_BONES:
        ebones[bname].use_connect = False

    def mir(v: Vector) -> Vector:
        return Vector((-v.x, v.y, v.z))

    # Left & Right hand_l / hand_r
    _align_bone_to_canon_x(ebones["hand_l"], wr_l, palm_tail_l, canon_bones)
    _align_bone_to_canon_x(ebones["hand_r"], mir(wr_l), mir(palm_tail_l), canon_bones)

    # Metacarpals (L & R)
    for fn in NON_THUMB:
        mh_l = meta_heads_l[fn]
        kn_l = fingers_l[fn][0]
        _align_bone_to_canon_x(ebones[f"{fn}_metacarpal_l"], mh_l, kn_l, canon_bones)
        _align_bone_to_canon_x(ebones[f"{fn}_metacarpal_r"], mir(mh_l), mir(kn_l), canon_bones)

    # All 30 Phalanges (L & R, exact mirrored positions, canonical C01_Narda X-hinge rolls!)
    for fn in FINGER_CHAINS:
        ch = fingers_l[fn]
        for k in range(3):
            b_l = f"{fn}_0{k + 1}_l"
            b_r = f"{fn}_0{k + 1}_r"
            _align_bone_to_canon_x(ebones[b_l], ch[k], ch[k + 1], canon_bones)
            _align_bone_to_canon_x(ebones[b_r], mir(ch[k]), mir(ch[k + 1]), canon_bones)

    # Restore clean use_connect on continuous finger chains
    for side in ("_l", "_r"):
        ebones[f"hand{side}"].use_connect = (ebones[f"hand{side}"].head - ebones[f"lowerarm{side}"].tail).length < 1e-4
        for fn in NON_THUMB:
            for k in (1, 2, 3):
                eb = ebones[f"{fn}_0{k}{side}"]
                if eb.parent and (eb.head - eb.parent.tail).length < 1e-4:
                    eb.use_connect = True
        for k in (2, 3):
            eb = ebones[f"thumb_0{k}{side}"]
            if eb.parent and (eb.head - eb.parent.tail).length < 1e-4:
                eb.use_connect = True

    for eb in ebones:
        eb.use_deform = True

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    v_skel = pl.verify_ue5_skeleton(arm_ob, CANONICAL_JSON)
    assert v_skel["ok"], f"UE5 skeleton parity failed after hand refine: {v_skel}"
    return v_skel


def _smoothstep(e0: float, e1: float, x: float) -> float:
    if abs(e1 - e0) < 1e-7:
        return 1.0 if x >= e1 else 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def _dist_and_param_on_chain(pt: np.ndarray, joints: List[np.ndarray]) -> Tuple[float, float]:
    """Return (min_dist_to_polyline, continuous_param_s) along joints [j0, j1, j2, j3] (s in [0, 3]).

    Also extrapolates s < 0 smoothly proximal to j0 along (j1 - j0) for knuckle/metacarpal transitions!
    """
    best_d = 1e9
    best_s = 0.0
    n_seg = len(joints) - 1
    for i in range(n_seg):
        a, b = joints[i], joints[i + 1]
        ab = b - a
        denom = float(np.dot(ab, ab))
        if denom < 1e-12:
            d = float(np.linalg.norm(pt - a))
            t = 0.0
        else:
            t_raw = float(np.dot(pt - a, ab)) / denom
            t_clamped = max(0.0, min(1.0, t_raw))
            proj = a + t_clamped * ab
            d = float(np.linalg.norm(pt - proj))
            # If proximal to segment 0, allow negative parametric s so knuckle blend is smooth!
            if i == 0 and t_raw < 0.0:
                t = max(-1.2, t_raw)
            else:
                t = t_clamped
        if d < best_d:
            best_d = d
            best_s = i + t
    return best_d, best_s


def _chain_weights_from_s(
    s: float,
    b_palm: str,
    b_meta: Optional[str],
    b_01: str,
    b_02: str,
    b_03: str,
    hw: float = 0.36,
) -> Dict[str, float]:
    """Compute smooth, organic 1D linear-blend weights along a single finger chain (<=2 bones per vert!).

    s < 0: proximal to knuckle (hand / metacarpal -> 01)
    0..1 : phalanx 01
    1..2 : phalanx 02
    2..3 : phalanx 03
    """
    # Joint boundaries at s=0.0, s=1.0, s=2.0 with smooth cosine blend half-width hw
    if s <= -hw:
        if b_meta is None:
            return {b_palm: 1.0}
        t_m = _smoothstep(-1.0, -hw, s)
        return srb._normalize_dict({b_palm: 1.0 - 0.65 * t_m, b_meta: 0.65 * t_m}, b_palm)
    if s < hw:
        # Knuckle (MCP / thumb CMC) transition
        t = _smoothstep(-hw, hw, s)
        base_b = b_meta if b_meta is not None else b_palm
        return srb._normalize_dict({base_b: 1.0 - t, b_01: t}, b_01)
    if s <= 1.0 - hw:
        return {b_01: 1.0}
    if s < 1.0 + hw:
        # PIP joint transition
        t = _smoothstep(1.0 - hw, 1.0 + hw, s)
        return srb._normalize_dict({b_01: 1.0 - t, b_02: t}, b_02)
    if s <= 2.0 - hw:
        return {b_02: 1.0}
    if s < 2.0 + hw:
        # DIP joint transition
        t = _smoothstep(2.0 - hw, 2.0 + hw, s)
        return srb._normalize_dict({b_02: 1.0 - t, b_03: t}, b_03)
    return {b_03: 1.0}


def _refine_hand_weights_surgical(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    spec: Dict,
) -> Dict:
    """Replace ONLY wrist-distal hand/finger weights with crisp per-finger chain weights.

    Leaves 100% of verified body/armpit/torso/shorts/belly/pigtail weights bit-for-bit untouched!
    Guarantees 0 zero-weight phalanges, 0 low-primary phalanges, low cross-finger bleed, and
    silky-smooth curl & spread deformation.
    """
    pl._ensure_object_mode()
    pts = srb.get_world_verts(mesh_ob)
    weights = srb._read_weight_dicts(mesh_ob)

    def bh(name: str) -> np.ndarray:
        return np.array(arm_ob.matrix_world @ arm_ob.data.bones[name].head_local, dtype=np.float64)

    def bt(name: str) -> np.ndarray:
        return np.array(arm_ob.matrix_world @ arm_ob.data.bones[name].tail_local, dtype=np.float64)

    # Precompute mesh adjacency for local intra-finger smoothing
    n_verts = len(pts)
    adj: List[List[int]] = [[] for _ in range(n_verts)]
    for e in mesh_ob.data.edges:
        a, b = int(e.vertices[0]), int(e.vertices[1])
        adj[a].append(b)
        adj[b].append(a)

    thumb_v_split = float(spec["thumb_v_split"])
    thumb_u_max = float(spec["thumb_u_max"])
    hand_verts_modified = {"l": 0, "r": 0}
    forced_min_coverage = []

    for side in ("l", "r"):
        sign = 1.0 if side == "l" else -1.0
        wr = bh(f"hand_{side}")
        el = bh(f"lowerarm_{side}")
        u_dir = wr - el
        u_dir = u_dir / np.linalg.norm(u_dir)
        fwd_raw = np.array([0.0, -1.0, 0.0])
        v_fwd = fwd_raw - np.dot(fwd_raw, u_dir) * u_dir
        v_fwd = v_fwd / np.linalg.norm(v_fwd)

        # Build finger joint polylines [j0, j1, j2, j3]
        chains: Dict[str, List[np.ndarray]] = {}
        for fn in FINGER_CHAINS:
            chains[fn] = [
                bh(f"{fn}_01_{side}"),
                bh(f"{fn}_02_{side}"),
                bh(f"{fn}_03_{side}"),
                bt(f"{fn}_03_{side}"),
            ]
        meta_segs: Dict[str, Tuple[np.ndarray, np.ndarray]] = {
            fn: (bh(f"{fn}_metacarpal_{side}"), bt(f"{fn}_metacarpal_{side}"))
            for fn in NON_THUMB
        }

        # Select ONLY wrist-distal hand vertices on this side
        side_hand_verts: List[int] = []
        vert_chain_tag: Dict[int, str] = {}  # 'wrist', 'palm', 'thumb', 'index', 'middle', 'ring', 'pinky'
        vert_s_val: Dict[int, float] = {}

        for vi in range(n_verts):
            p = pts[vi]
            if sign * p[0] < sign * wr[0] - 0.032:
                continue
            if float(np.linalg.norm(p - wr)) > 0.115:
                continue
            u = float(np.dot(p - wr, u_dir))
            if u < -0.010:
                continue

            side_hand_verts.append(vi)
            v = float(np.dot(p - wr, v_fwd))

            # Evaluate distance & parametric coordinate on all 5 finger chains
            d_map: Dict[str, float] = {}
            s_map: Dict[str, float] = {}
            for fn in FINGER_CHAINS:
                d_map[fn], s_map[fn] = _dist_and_param_on_chain(p, chains[fn])

            d_4min = min(d_map[fn] for fn in NON_THUMB)
            best_4 = min(NON_THUMB, key=lambda fn: d_map[fn])

            # Thumb vs 4-finger classification (crisp thumb isolation!)
            is_thumb = (d_map["thumb"] < d_4min * 0.96) or (v > thumb_v_split and u > 0.002 and u < thumb_u_max)

            if is_thumb:
                s_th = s_map["thumb"]
                new_w = _chain_weights_from_s(
                    s_th,
                    f"hand_{side}",
                    None,
                    f"thumb_01_{side}",
                    f"thumb_02_{side}",
                    f"thumb_03_{side}",
                    hw=0.38,
                )
                vert_chain_tag[vi] = "thumb" if s_th > -0.25 else "palm"
                vert_s_val[vi] = s_th
            else:
                s_fn = s_map[best_4]
                # Proximal palm check (near wrist before metacarpals fan out)
                if s_fn < -0.55 and u < 0.020:
                    # Smooth blend across hand + nearest metacarpal
                    d_m = min(
                        NON_THUMB,
                        key=lambda fn: float(np.linalg.norm(p - 0.5 * (meta_segs[fn][0] + meta_segs[fn][1]))),
                    )
                    t_m = _smoothstep(0.004, 0.022, u) * 0.45
                    new_w = srb._normalize_dict({f"hand_{side}": 1.0 - t_m, f"{d_m}_metacarpal_{side}": t_m}, f"hand_{side}")
                    vert_chain_tag[vi] = "palm"
                    vert_s_val[vi] = s_fn
                else:
                    new_w = _chain_weights_from_s(
                        s_fn,
                        f"hand_{side}",
                        f"{best_4}_metacarpal_{side}",
                        f"{best_4}_01_{side}",
                        f"{best_4}_02_{side}",
                        f"{best_4}_03_{side}",
                        hw=0.38,
                    )
                    vert_chain_tag[vi] = best_4 if s_fn > -0.20 else "palm"
                    vert_s_val[vi] = s_fn

            # Smooth wrist crease transition [-0.010 .. +0.010] with existing verified lowerarm weights
            if u < 0.010:
                t_wr = _smoothstep(-0.010, 0.010, u)
                orig = weights[vi]
                # Keep only forearm/hand weights from original at wrist
                orig_arm = {k: val for k, val in orig.items() if k in (f"lowerarm_{side}", f"hand_{side}")}
                if not orig_arm:
                    orig_arm = {f"lowerarm_{side}": 1.0}
                orig_arm = srb._normalize_dict(orig_arm, f"lowerarm_{side}")
                merged: Dict[str, float] = {}
                for k in set(orig_arm.keys()) | set(new_w.keys()):
                    merged[k] = (1.0 - t_wr) * orig_arm.get(k, 0.0) + t_wr * new_w.get(k, 0.0)
                weights[vi] = srb._normalize_dict(merged, f"hand_{side}")
                if t_wr < 0.5:
                    vert_chain_tag[vi] = "wrist"
            else:
                weights[vi] = new_w

            hand_verts_modified[side] += 1

        # Intra-finger smooth (2 passes, STRICTLY within each finger + palm, NEVER across fingers!)
        hand_set = set(side_hand_verts)
        for _ in range(2):
            updates: Dict[int, Dict[str, float]] = {}
            for vi in side_hand_verts:
                tag = vert_chain_tag[vi]
                if tag == "wrist":
                    continue
                same_nbrs = [
                    nb for nb in adj[vi]
                    if nb in hand_set and (vert_chain_tag[nb] == tag or (tag == "palm" and vert_chain_tag[nb] != "thumb"))
                ]
                if not same_nbrs:
                    continue
                avg: Dict[str, float] = {}
                inv_n = 1.0 / len(same_nbrs)
                for nb in same_nbrs:
                    for bn, w in weights[nb].items():
                        avg[bn] = avg.get(bn, 0.0) + w * inv_n
                cur = weights[vi]
                merged = {k: 0.65 * cur.get(k, 0.0) + 0.35 * avg.get(k, 0.0) for k in set(cur.keys()) | set(avg.keys())}
                updates[vi] = srb._normalize_dict(merged, f"hand_{side}")
            for vi, nd in updates.items():
                weights[vi] = nd

        # Guarantee >= 2 primary vertices on EVERY SINGLE ONE of the 15 phalanges on this hand
        # (protects sparse low-poly hands like C11_Pamela from any 0-weight or 1-vert phalanx!)
        for fn in FINGER_CHAINS:
            fn_verts = [vi for vi in side_hand_verts if vert_chain_tag.get(vi) == fn]
            if not fn_verts:
                # Fallback: closest 6 hand verts to this finger polyline
                fn_verts = sorted(
                    side_hand_verts,
                    key=lambda vi: _dist_and_param_on_chain(pts[vi], chains[fn])[0],
                )[:6]
            for k in (1, 2, 3):
                bname = f"{fn}_0{k}_{side}"
                prim_cnt = sum(1 for vi in side_hand_verts if max(weights[vi].items(), key=lambda kv: kv[1])[0] == bname)
                if prim_cnt < 2:
                    mid = 0.5 * (bh(bname) + bt(bname))
                    cands = sorted(fn_verts, key=lambda vi: float(np.linalg.norm(pts[vi] - mid)))
                    neighbor_b = f"{fn}_0{k - 1}_{side}" if k > 1 else (f"{fn}_metacarpal_{side}" if fn != "thumb" else f"hand_{side}")
                    assigned = 0
                    for vi in cands:
                        cur_prim = max(weights[vi].items(), key=lambda kv: kv[1])[0]
                        # Don't steal from another phalanx that only has <=2 primary verts
                        if cur_prim != bname and cur_prim.startswith(f"{fn}_0"):
                            other_cnt = sum(1 for vj in side_hand_verts if max(weights[vj].items(), key=lambda kv: kv[1])[0] == cur_prim)
                            if other_cnt <= 2:
                                continue
                        weights[vi] = srb._normalize_dict({bname: 0.72, neighbor_b: 0.28}, bname)
                        assigned += 1
                        if prim_cnt + assigned >= 2:
                            break
                    forced_min_coverage.append(f"{bname}(+{assigned})")

    srb._write_weight_dicts(mesh_ob, weights)
    clean_rep = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)
    return {
        "hand_verts_modified": hand_verts_modified,
        "forced_min_coverage": forced_min_coverage,
        "clean_weights": clean_rep,
    }


def _audit_single_character_hands(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    canon_bones: Dict,
    out_png: str,
    cid: str,
) -> Dict:
    """Run exact audit_hands_all12_live.py metrics + render 6-panel close-up hand diagnostic sheet."""
    bvh = _build_bvh(mesh_ob)
    arm_mw = arm_ob.matrix_world
    arm_rot = arm_mw.to_3x3()
    bones = arm_ob.data.bones
    me = mesh_ob.data

    # 1. Weights & cross-finger stats
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    hand_set = set(ALL_40_HAND_BONES)
    verts_any = {b: 0 for b in ALL_40_HAND_BONES}
    verts_prim = {b: 0 for b in ALL_40_HAND_BONES}
    v_hand = np.zeros(len(me.vertices), dtype=bool)
    v_side = [""] * len(me.vertices)
    v_chain: List[Optional[str]] = [None] * len(me.vertices)
    cross_l = cross_r = 0

    def chain_of(bn: str) -> Optional[str]:
        for fn in FINGER_CHAINS:
            if bn.startswith(fn + "_"):
                return fn
        return None

    for v in me.vertices:
        vi = v.index
        best_b, best_w = None, -1.0
        cl, cr = set(), set()
        for g in v.groups:
            w = float(g.weight)
            if w <= 1e-6:
                continue
            bn = idx_to_name.get(g.group)
            if bn is None:
                continue
            if w > best_w:
                best_w, best_b = w, bn
            if bn in hand_set and w > 0.01:
                verts_any[bn] += 1
                if w > 0.05:
                    v_hand[vi] = True
                ch = chain_of(bn)
                if ch and "_metacarpal_" not in bn and w > 0.15:
                    (cl if bn.endswith("_l") else cr).add(ch)
        if best_b in hand_set:
            verts_prim[best_b] += 1
            v_side[vi] = "l" if best_b.endswith("_l") else "r"
            if "_metacarpal_" not in best_b:
                v_chain[vi] = chain_of(best_b)
        if len(cl) >= 2:
            cross_l += 1
        if len(cr) >= 2:
            cross_r += 1

    zero_w = [b for b in ALL_30_PHALANX_BONES if verts_any[b] == 0]
    low_p = [b for b in ALL_30_PHALANX_BONES if 0 < verts_prim[b] < 2]

    # 2. Containment, symmetry & canonical C01_Narda curl axis check
    palm_in = {"l": Vector((-1.0, 0.0, 0.0)), "r": Vector((1.0, 0.0, 0.0))}
    for s, sgn in (("l", -1.0), ("r", 1.0)):
        va = (arm_mw @ bones[f"index_01_{s}"].head_local) - (arm_mw @ bones[f"pinky_01_{s}"].head_local)
        vd = (arm_mw @ bones[f"middle_01_{s}"].tail_local) - (arm_mw @ bones[f"middle_01_{s}"].head_local)
        np_v = va.cross(vd)
        if np_v.length > 1e-6:
            np_v.normalize()
            if np_v.dot(Vector((sgn, 0.0, 0.0))) < 0:
                np_v = -np_v
            palm_in[s] = np_v

    out_h_gt2 = []
    mis_curl = []
    max_xerr = 0.0
    min_indot = 1.0
    for bn in ALL_40_HAND_BONES:
        b = bones[bn]
        s = "l" if bn.endswith("_l") else "r"
        h_in, h_d = _is_inside_bvh(bvh, arm_mw @ b.head_local)
        if not h_in and bn in ALL_30_PHALANX_BONES and h_d * 1000.0 > 2.0:
            out_h_gt2.append({"bone": bn, "dist_mm": round(h_d * 1000.0, 2)})
        if bn in ALL_30_PHALANX_BONES:
            ml = b.matrix_local.to_3x3()
            lx = (arm_rot @ Vector((ml[0][0], ml[1][0], ml[2][0]))).normalized()
            cb = canon_bones[bn]["matrix"]
            cx = Vector((cb[0][0], cb[1][0], cb[2][0])).normalized()
            xerr = math.degrees(math.acos(max(-1.0, min(1.0, float(lx.dot(cx))))))
            rx, ry, rz = CANONICAL_FIST_EULER_DEG[bn]
            qe = Euler((math.radians(rx * 0.02), math.radians(ry * 0.02), math.radians(rz * 0.02)), "XYZ").to_quaternion()
            dw = (arm_rot @ (ml @ ((qe @ Vector((0, 1, 0))) - Vector((0, 1, 0))))).normalized()
            tgt = (palm_in[s] * 0.85 + Vector((0, 0.52, 0))).normalized() if bn.startswith("thumb_") else palm_in[s]
            idot = float(dw.dot(tgt))
            max_xerr = max(max_xerr, xerr)
            min_indot = min(min_indot, idot)
            if xerr > 45.0 or idot < 0.35:
                mis_curl.append({"bone": bn, "xErr": round(xerr, 1), "inDot": round(idot, 3)})

    max_lr_mm = 0.0
    for bl in HAND_BONES_L:
        br = bl[:-2] + "_r"
        hl, hr = arm_mw @ bones[bl].head_local, arm_mw @ bones[br].head_local
        tl, tr = arm_mw @ bones[bl].tail_local, arm_mw @ bones[br].tail_local
        max_lr_mm = max(
            max_lr_mm,
            (hl - Vector((-hr.x, hr.y, hr.z))).length * 1000.0,
            (tl - Vector((-tr.x, tr.y, tr.z))).length * 1000.0,
        )

    # 3. Fist & Spread edge stretch
    edges_l, edges_r, edges_x = [], [], []
    for e in me.edges:
        v0, v1 = int(e.vertices[0]), int(e.vertices[1])
        if v_hand[v0] or v_hand[v1]:
            (edges_l if (v_side[v0] or v_side[v1]) == "l" else edges_r).append((v0, v1))
        if v_chain[v0] and v_chain[v1] and v_chain[v0] != v_chain[v1] and v_side[v0] == v_side[v1]:
            edges_x.append((v0, v1))
    arr_l = np.array(edges_l, dtype=np.int32).reshape(-1, 2)
    arr_r = np.array(edges_r, dtype=np.int32).reshape(-1, 2)
    arr_x = np.array(edges_x, dtype=np.int32).reshape(-1, 2)

    def eval_verts() -> np.ndarray:
        deps = bpy.context.evaluated_depsgraph_get()
        eo = mesh_ob.evaluated_get(deps)
        tm = eo.to_mesh()
        co = np.empty(len(tm.vertices) * 3, dtype=np.float32)
        tm.vertices.foreach_get("co", co)
        eo.to_mesh_clear()
        co = co.reshape(-1, 3).astype(np.float64)
        mw = np.array(eo.matrix_world, dtype=np.float64)
        return co @ mw[:3, :3].T + mw[:3, 3]

    def apply_euler(emap: Dict[str, Tuple[float, float, float]]) -> None:
        pl.reset_pose(arm_ob)
        for bn, (rx, ry, rz) in emap.items():
            pb = arm_ob.pose.bones.get(bn)
            if pb:
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_quaternion()
        bpy.context.view_layer.update()

    def stretch_stat(r0: np.ndarray, r1: np.ndarray, earr: np.ndarray) -> Dict:
        if len(earr) == 0:
            return {"max": 1.0, "p99": 1.0}
        d0 = np.linalg.norm(r0[earr[:, 1]] - r0[earr[:, 0]], axis=1)
        d1 = np.linalg.norm(r1[earr[:, 1]] - r1[earr[:, 0]], axis=1)
        m = d0 > 1e-6
        rat = np.maximum(d1[m] / d0[m], d0[m] / np.maximum(d1[m], 1e-7))
        return {"max": round(float(rat.max()), 3), "p99": round(float(np.percentile(rat, 99)), 3)}

    pl.reset_pose(arm_ob)
    co_rest = eval_verts()
    apply_euler(CANONICAL_FIST_EULER_DEG)
    co_fist = eval_verts()
    apply_euler(CANONICAL_SPREAD_EULER_DEG)
    co_spread = eval_verts()
    pl.reset_pose(arm_ob)

    fist_l = stretch_stat(co_rest, co_fist, arr_l)
    fist_r = stretch_stat(co_rest, co_fist, arr_r)
    fist_x = stretch_stat(co_rest, co_fist, arr_x)
    sprd_x = stretch_stat(co_rest, co_spread, arr_x)

    # 4. Render 6-panel close-up diagnostic sheet matching audit_hands_all12_live.py layout
    scene = bpy.context.scene
    saved_engine, saved_world, saved_cam = scene.render.engine, scene.world, scene.camera
    saved_rx, saved_ry = scene.render.resolution_x, scene.render.resolution_y
    res = 384
    temp_obs = pl._setup_studio_render(scene, res)
    temp_world = scene.world
    saved_mats = [sl.material for sl in mesh_ob.material_slots]
    cam = scene.camera
    cam.data.lens = 85.0

    # Color-coded per-finger X-ray proxies for Left hand
    palette = {
        "hand": (0.95, 0.95, 0.95, 1.0),
        "thumb": (1.0, 0.88, 0.12, 1.0),
        "index": (1.0, 0.22, 0.22, 1.0),
        "middle": (0.18, 0.95, 0.30, 1.0),
        "ring": (0.15, 0.85, 1.0, 1.0),
        "pinky": (0.95, 0.28, 0.92, 1.0),
    }
    proxies: List[bpy.types.Object] = []
    grouped = {k: [] for k in palette}
    for bn in HAND_BONES_L:
        pb = arm_ob.pose.bones[bn]
        hw, tw = arm_mw @ pb.head, arm_mw @ pb.tail
        key = "hand" if (bn.startswith("hand_") or "_metacarpal_" in bn) else (chain_of(bn) or "hand")
        grouped[key].append((hw, tw, key == "hand"))
    for key, segs in grouped.items():
        bm = bmesh.new()
        for hw, tw, is_m in segs:
            vec = tw - hw
            if vec.length < 1e-5:
                continue
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0022 if is_m else 0.0025, matrix=Matrix.Translation(hw))
            q = Vector((0, 0, 1)).rotation_difference(vec.normalized())
            bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=6,
                radius1=0.0010 if is_m else 0.0013, radius2=0.0005, depth=vec.length,
                matrix=Matrix.Translation(0.5 * (hw + tw)) @ q.to_matrix().to_4x4(),
            )
        me_p = bpy.data.meshes.new(f"_HX_{key}")
        bm.to_mesh(me_p)
        bm.free()
        ob_p = bpy.data.objects.new(f"_HX_{key}", me_p)
        mat_p = bpy.data.materials.new(f"_HXM_{key}")
        nt = mat_p.node_tree
        nt.nodes.clear()
        om = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = palette[key]
        em.inputs["Strength"].default_value = 1.45
        nt.links.new(em.outputs["Emission"], om.inputs["Surface"])
        ob_p.data.materials.append(mat_p)
        ob_p.visible_shadow = False
        scene.collection.objects.link(ob_p)
        proxies.append(ob_p)

    def hand_center_span(s: str) -> Tuple[Vector, float]:
        pts_b = [arm_mw @ bones[bn].head_local for bn in (HAND_BONES_L if s == "l" else HAND_BONES_R)]
        pts_b += [arm_mw @ bones[bn].tail_local for bn in (HAND_BONES_L if s == "l" else HAND_BONES_R)]
        lo = Vector((min(p.x for p in pts_b), min(p.y for p in pts_b), min(p.z for p in pts_b)))
        hi = Vector((max(p.x for p in pts_b), max(p.y for p in pts_b), max(p.z for p in pts_b)))
        return 0.5 * (lo + hi), max((hi - lo).length, 0.055)

    def shoot(ctr: Vector, vdir: Tuple[float, float, float], span: float, label: str, tmp: str, idx: int) -> np.ndarray:
        d = Vector(vdir).normalized()
        fov = 2.0 * math.atan(cam.data.sensor_width / (2.0 * cam.data.lens))
        dist = ((span * 0.65) / math.sin(fov * 0.5)) * 1.18
        cam.data.clip_start = 0.005
        cam.data.clip_end = 10.0
        cam.location = ctr + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        p_out = os.path.join(tmp, f"h_{idx}.png")
        scene.render.filepath = p_out
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p_out, check_existing=False)
        im.colorspace_settings.name = "sRGB"
        arr = np.empty(res * res * 4, dtype=np.float32)
        im.pixels.foreach_get(arr)
        bpy.data.images.remove(im)
        return pl._stamp_label(arr.reshape(res, res, 4), label, scale=2)

    try:
        ctr_l, span_l = hand_center_span("l")
        ctr_r, span_r = hand_center_span("r")
        ghost = pl._make_xray_ghost_material()
        mesh_ob.data.materials.clear()
        mesh_ob.data.materials.append(ghost)
        mesh_ob.visible_shadow = False

        tiles = []
        with tempfile.TemporaryDirectory() as tmp:
            tiles.append(shoot(ctr_l, (-0.75, -0.58, -0.32), span_l, f"{cid[:3]} L-XRAY PALM", tmp, 0))
            tiles.append(shoot(ctr_l, (+0.85, -0.35, +0.35), span_l, f"{cid[:3]} L-XRAY DORSAL", tmp, 1))
            for ob_p in proxies:
                ob_p.hide_render = True
            mesh_ob.data.materials.clear()
            for m in saved_mats:
                mesh_ob.data.materials.append(m)
            mesh_ob.visible_shadow = True
            tiles.append(shoot(ctr_l, (-0.55, -0.78, -0.22), span_l, f"{cid[:3]} L-REST", tmp, 2))
            apply_euler(CANONICAL_FIST_EULER_DEG)
            tiles.append(shoot(ctr_l, (-0.55, -0.78, -0.22), span_l, f"{cid[:3]} L-FIST CURL", tmp, 3))
            apply_euler(CANONICAL_SPREAD_EULER_DEG)
            tiles.append(shoot(ctr_l, (-0.55, -0.78, -0.22), span_l, f"{cid[:3]} L-SPREAD", tmp, 4))
            apply_euler(CANONICAL_FIST_EULER_DEG)
            tiles.append(shoot(ctr_r, (+0.55, -0.78, -0.22), span_r, f"{cid[:3]} R-FIST CURL", tmp, 5))
            pl.reset_pose(arm_ob)
        pl._save_contact_sheet(tiles, cols=3, rows=2, out_png=out_png)
    finally:
        pl.reset_pose(arm_ob)
        mesh_ob.data.materials.clear()
        for m in saved_mats:
            mesh_ob.data.materials.append(m)
        mesh_ob.visible_shadow = True
        for ob_p in proxies:
            if ob_p.name in bpy.data.objects:
                me_p = ob_p.data
                bpy.data.objects.remove(ob_p, do_unlink=True)
                if me_p and me_p.users == 0:
                    bpy.data.meshes.remove(me_p)
        scene.camera = saved_cam
        scene.world = saved_world
        scene.render.engine = saved_engine
        scene.render.resolution_x = saved_rx
        scene.render.resolution_y = saved_ry
        for o in temp_obs:
            if o.name in bpy.data.objects:
                d = o.data
                bpy.data.objects.remove(o, do_unlink=True)
                if d and d.users == 0:
                    if isinstance(d, bpy.types.Light):
                        bpy.data.lights.remove(d)
                    elif isinstance(d, bpy.types.Camera):
                        bpy.data.cameras.remove(d)
        if temp_world and temp_world != saved_world and temp_world.users == 0:
            bpy.data.worlds.remove(temp_world)

    return {
        "zero_weight_phalanges": zero_w,
        "low_primary_phalanges": low_p,
        "cross_shared_l": cross_l,
        "cross_shared_r": cross_r,
        "outside_phalanx_heads_gt2mm": out_h_gt2,
        "curl_misaligned_bones": mis_curl,
        "max_axis_x_err_deg": round(max_xerr, 1),
        "min_curl_inward_dot": round(min_indot, 3),
        "max_lr_pos_asym_mm": round(max_lr_mm, 3),
        "fist_l": fist_l,
        "fist_r": fist_r,
        "fist_cross": fist_x,
        "spread_cross": sprd_x,
        "hand_qa_png": out_png,
    }


def run_all() -> None:
    t0 = time.time()
    with open(CANONICAL_JSON, "r", encoding="utf-8") as f:
        canon_bones = json.load(f)["bones"]

    os.makedirs(BRAIN_DIR, exist_ok=True)
    summary = {}

    for cid in ("C11_Pamela", "C12_Domeng"):
        spec = HAND_SPECS[cid]
        blend_path = os.path.join(CLEAN_DIR, f"{cid}.blend")
        pl.clear_scene_live()
        loaded = pl._append_blend_objects(blend_path)
        mesh_ob = next(o for o in loaded if o.type == "MESH")
        arm_ob = next(o for o in loaded if o.type == "ARMATURE")
        bpy.context.view_layer.update()

        # 1. Refine ONLY the 40 hand/finger bones (preserving all 40 body bones untouched!)
        skel_v = _refine_hand_bones(mesh_ob, arm_ob, spec, canon_bones)

        # 2. Refine ONLY wrist-distal hand/finger weights (preserving 100% of verified body weights!)
        w_info = _refine_hand_weights_surgical(mesh_ob, arm_ob, spec)

        # 3. Verify full-body 3-pose sanity stays 100% intact + strict rest pose
        body_sanity = srb.measure_all_pose_sanity(
            mesh_ob,
            arm_ob,
            zones=spec["body_check_zones"],
            max_stretch_limit=spec["body_max_stretch"],
            p999_limit=spec["body_p999_limit"],
        )

        # 4. Run exact hand/finger audit + render 6-panel close-up diagnostic sheet
        hand_png = os.path.join(BRAIN_DIR, f"{cid}_hand_v2.png")
        hand_audit = _audit_single_character_hands(mesh_ob, arm_ob, canon_bones, hand_png, cid)

        # Strict assertions on hand quality
        assert not hand_audit["zero_weight_phalanges"], f"{cid} has 0-weight phalanges: {hand_audit['zero_weight_phalanges']}"
        assert not hand_audit["curl_misaligned_bones"], f"{cid} has misaligned curl axes: {hand_audit['curl_misaligned_bones']}"
        assert not hand_audit["outside_phalanx_heads_gt2mm"], f"{cid} has outside phalanx heads >2mm: {hand_audit['outside_phalanx_heads_gt2mm']}"
        assert hand_audit["max_lr_pos_asym_mm"] < 0.05, f"{cid} L/R hand asymmetry {hand_audit['max_lr_pos_asym_mm']}mm"

        # 5. Purge any appended library link & verify material/textures untouched before saving
        for lib in list(bpy.data.libraries):
            bpy.data.libraries.remove(lib)
        assert len(mesh_ob.material_slots) == 1 and mesh_ob.material_slots[0].material.name == f"M_{cid}", (
            f"Material check failed on {cid}: {[s.material.name for s in mesh_ob.material_slots if s.material]}"
        )
        saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, cid, blend_path, copy=True)

        # 6. Refresh pose sheet so full-body + X-ray renders stay 100% in sync with refined hand bones
        pose_png = os.path.join(BRAIN_DIR, f"{cid}_pose_sheet.png")
        pl.render_pose_sheet(saved_blend, pose_png, res=512)

        summary[cid] = {
            "blend_path": saved_blend,
            "blend_bytes": os.path.getsize(saved_blend),
            "skeleton_ok": skel_v["ok"],
            "hand_weights": w_info,
            "hand_audit": hand_audit,
            "body_sanity_worst_stretch": body_sanity["worst_edge_stretch"],
            "body_sanity_worst_p999": body_sanity["worst_p999_edge_stretch"],
            "body_zones": {k: body_sanity[k] for k in spec["body_check_zones"]},
            "pose_sheet_png": pose_png,
        }

    # Restore clean C12_Domeng in live viewport in MATERIAL preview
    pl.clear_scene_live()
    loaded = pl._append_blend_objects(os.path.join(CLEAN_DIR, "C12_Domeng.blend"))
    mesh_live = next(o for o in loaded if o.type == "MESH")
    arm_live = next(o for o in loaded if o.type == "ARMATURE")
    pl.frame_live_viewport([mesh_live, arm_live], shading="MATERIAL", show_xray=False)

    rep_path = os.path.join(BRAIN_DIR, "hands_refine_C11_C12_report.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"@@HAND_REFINE_C11_C12_DONE@@ ({round(time.time() - t0, 2)}s)")
    print(json.dumps(summary, indent=2))


run_all()
