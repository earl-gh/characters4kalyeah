"""Live Blender 5.3 MCP Hand & Finger Skeleton + Skinning + Fist-Curl Audit across ALL 12 characters.

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\audit_hands_all12_live.py").read())

100% live-Blender-MCP-safe & READ-ONLY on character `.blend` files:
  - NEVER calls `read_factory_settings`, `open_mainfile`, or `save_as_mainfile`.
  - Loops ONE CHARACTER AT A TIME (`C01_Narda` .. `C12_Domeng`), clearing scene + orphans cleanly between characters.
  - Audits ALL 40 hand & finger bones per character:
      hand_l/r, thumb_01..03_l/r, {index,middle,ring,pinky}_metacarpal_l/r, {index,middle,ring,pinky}_01..03_l/r
  - Checks:
      1. Weighted vertex counts (any >0.01 and primary) per bone; flags 0-weight phalanges & mitten fusion.
      2. BVH multi-ray inside-mesh containment for every bone head/tail + L/R position/roll symmetry.
      3. Canonical C01_Narda local curl axis alignment + anatomical inward-curl direction test under
         IDENTICAL canonical UE5 local fist rotations (catches mirrored-roll / backwards / sideways curl!).
      4. Fist-Curl + Finger-Spread deformation edge-stretch & cross-finger tearing metrics.
      5. Renders crisp 6-panel close-up diagnostic sheet `clean_per_char\\hand_audit\\<CID>_hand_qa.png`:
           Top row:    L-HAND XRAY PALM | L-HAND XRAY DORSAL | L-HAND REST
           Bottom row: L-HAND FIST PALM | L-HAND SPREAD      | R-HAND FIST PALM
  - Writes full machine-readable JSON report to:
      `c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\hand_audit\\hand_audit_report.json`
"""

from __future__ import annotations

import importlib
import json
import math
import os
import sys
import tempfile
import time
from typing import Dict, List, Optional, Tuple

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
AUDIT_DIR = os.path.join(CLEAN_DIR, "hand_audit")
REPORT_JSON = os.path.join(AUDIT_DIR, "hand_audit_report.json")
CANONICAL_JSON = os.path.join(CLEAN_DIR, "_ue5_canonical_skeleton.json")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)

CHARACTERS: List[Tuple[str, str]] = [
    ("C01_Narda", "@ue5-cleaner-a"),
    ("C02_Jumong", "@ue5-cleaner-a"),
    ("C03_Inggo", "@ue5-cleaner-a"),
    ("C04_Jopay", "@static-rigger-a"),
    ("C05_Oriang", "@ue5-cleaner-a"),
    ("C06_Paeng", "@ue5-cleaner-b"),
    ("C07_Kikay", "@ue5-cleaner-b"),
    ("C08_Karding", "@static-rigger-a"),
    ("C09_Manoy", "@ue5-cleaner-b"),
    ("C10_Tere", "@ue5-cleaner-b"),
    ("C11_Pamela", "@static-rigger-b"),
    ("C12_Domeng", "@static-rigger-b"),
]

FINGER_CHAINS = ("thumb", "index", "middle", "ring", "pinky")
NON_THUMB_FINGERS = ("index", "middle", "ring", "pinky")

# Exact 40 UE5 hand & finger bone names
HAND_BONES_L: List[str] = (
    ["hand_l"]
    + [f"thumb_0{i}_l" for i in (1, 2, 3)]
    + [f"{fn}_metacarpal_l" for fn in NON_THUMB_FINGERS]
    + [f"{fn}_0{i}_l" for fn in NON_THUMB_FINGERS for i in (1, 2, 3)]
)
HAND_BONES_R: List[str] = [b[:-2] + "_r" for b in HAND_BONES_L]
ALL_40_HAND_BONES: List[str] = HAND_BONES_L + HAND_BONES_R

PHALANX_BONES_L: List[str] = [f"{fn}_0{i}_l" for fn in FINGER_CHAINS for i in (1, 2, 3)]
PHALANX_BONES_R: List[str] = [b[:-2] + "_r" for b in PHALANX_BONES_L]
ALL_30_PHALANX_BONES: List[str] = PHALANX_BONES_L + PHALANX_BONES_R

# Canonical C01_Narda UE5 local-space Fist-Curl rotations (degrees, XYZ Euler in bone-local frame).
# Derived directly from C01_Narda's canonical bone matrices in _ue5_canonical_skeleton.json:
#   - Both left & right fingers have local +X pointing forward (-Y) along the knuckle hinge axis,
#     local +Y along the finger toward fingertip (-Z), and local +Z pointing +X world
#     (dorsal on Left hand, palmar on Right hand).
#   - Therefore curling INWARD into the palm is negative local X on Left (-X) and positive local X on Right (+X)!
CANONICAL_FIST_EULER_DEG: Dict[str, Tuple[float, float, float]] = {}
for _fn in NON_THUMB_FINGERS:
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

# Canonical UE5 local-space Finger-Spread rotations (degrees, XYZ Euler around local Z palm normal)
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

# 7 well-distributed ray directions for robust BVH inside-mesh parity voting (resilient to open sleeves)
_RAY_DIRS: List[Vector] = [
    Vector((1.0, 0.13, 0.07)).normalized(),
    Vector((-1.0, -0.11, 0.09)).normalized(),
    Vector((0.08, 1.0, -0.14)).normalized(),
    Vector((-0.09, -1.0, 0.12)).normalized(),
    Vector((0.15, -0.07, 1.0)).normalized(),
    Vector((-0.12, 0.14, -1.0)).normalized(),
    Vector((0.57, 0.59, 0.57)).normalized(),
]


# ---------------------------------------------------------------------------
# Geometry, BVH, Axis Alignment, and Deformation Metrics
# ---------------------------------------------------------------------------

def _finger_chain_of(bone_name: str) -> Optional[str]:
    for fn in FINGER_CHAINS:
        if bone_name.startswith(fn + "_"):
            return fn
    return None


def _is_point_inside_bvh(bvh: BVHTree, pt: Vector) -> Tuple[bool, float]:
    """Return (is_inside, nearest_surface_dist_m) using 7-ray parity voting."""
    loc, _, _, dist = bvh.find_nearest(pt)
    nearest_d = float(dist) if loc is not None else 999.0
    inside_votes = 0
    eps = 1e-5
    for d in _RAY_DIRS:
        hits = 0
        origin = pt + d * eps
        for _ in range(32):
            hit_loc, _, _, _ = bvh.ray_cast(origin, d)
            if hit_loc is None:
                break
            hits += 1
            origin = hit_loc + d * eps
        if (hits % 2) == 1:
            inside_votes += 1
    return (inside_votes >= 4), nearest_d


def _apply_local_euler_pose(arm_ob: bpy.types.Object, euler_deg_map: Dict[str, Tuple[float, float, float]]) -> None:
    """Apply exact canonical UE5 local-space bone rotations (same pose across all 12 skeletons)."""
    pl.reset_pose(arm_ob)
    for bname, (rx, ry, rz) in euler_deg_map.items():
        pb = arm_ob.pose.bones.get(bname)
        if pb is None:
            continue
        pb.rotation_mode = "QUATERNION"
        q = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_quaternion()
        pb.rotation_quaternion = q
    bpy.context.view_layer.update()


def _eval_world_verts(mesh_ob: bpy.types.Object) -> np.ndarray:
    """Return evaluated (deformed) world-space vertex positions [N, 3] float64."""
    deps = bpy.context.evaluated_depsgraph_get()
    eval_ob = mesh_ob.evaluated_get(deps)
    tmp_me = eval_ob.to_mesh()
    n = len(tmp_me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    tmp_me.vertices.foreach_get("co", co)
    eval_ob.to_mesh_clear()
    co = co.reshape(-1, 3).astype(np.float64)
    mw = np.array(eval_ob.matrix_world, dtype=np.float64)
    return co @ mw[:3, :3].T + mw[:3, 3]


def _measure_hand_weights_and_edges(
    mesh_ob: bpy.types.Object,
) -> Tuple[Dict, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Analyze per-bone weights for all 40 hand bones + detect mitten fusion + return hand edge arrays."""
    me = mesh_ob.data
    hand_set = set(ALL_40_HAND_BONES)
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}

    verts_any: Dict[str, int] = {b: 0 for b in ALL_40_HAND_BONES}
    verts_primary: Dict[str, int] = {b: 0 for b in ALL_40_HAND_BONES}
    max_w: Dict[str, float] = {b: 0.0 for b in ALL_40_HAND_BONES}

    n_verts = len(me.vertices)
    vert_hand_flag = np.zeros(n_verts, dtype=bool)
    vert_side = [""] * n_verts
    vert_primary_chain: List[Optional[str]] = [None] * n_verts
    vert_primary_bone: List[Optional[str]] = [None] * n_verts

    cross_finger_shared_l = 0
    cross_finger_shared_r = 0
    cross_finger_pairs: Dict[str, int] = {}

    for v in me.vertices:
        vi = v.index
        best_name = None
        best_w = -1.0
        chains_l = set()
        chains_r = set()
        for g in v.groups:
            w = float(g.weight)
            if w <= 1e-6:
                continue
            bname = idx_to_name.get(g.group)
            if bname is None:
                continue
            if w > best_w:
                best_w = w
                best_name = bname
            if bname in hand_set and w > 0.01:
                verts_any[bname] += 1
                if w > max_w[bname]:
                    max_w[bname] = w
                if w > 0.05:
                    vert_hand_flag[vi] = True
                ch = _finger_chain_of(bname)
                if ch is not None and "_metacarpal_" not in bname and w > 0.15:
                    if bname.endswith("_l"):
                        chains_l.add(ch)
                    elif bname.endswith("_r"):
                        chains_r.add(ch)

        if best_name in hand_set:
            verts_primary[best_name] += 1
            vert_primary_bone[vi] = best_name
            vert_side[vi] = "l" if best_name.endswith("_l") else "r"
            if "_metacarpal_" not in best_name:
                vert_primary_chain[vi] = _finger_chain_of(best_name)

        if len(chains_l) >= 2:
            cross_finger_shared_l += 1
            key = "L:" + "+".join(sorted(chains_l))
            cross_finger_pairs[key] = cross_finger_pairs.get(key, 0) + 1
        if len(chains_r) >= 2:
            cross_finger_shared_r += 1
            key = "R:" + "+".join(sorted(chains_r))
            cross_finger_pairs[key] = cross_finger_pairs.get(key, 0) + 1

    # Hand-dominant ratio (mitten indicator if >80% of hand region verts belong only to hand_l/r)
    total_prim_l = sum(verts_primary[b] for b in HAND_BONES_L)
    total_prim_r = sum(verts_primary[b] for b in HAND_BONES_R)
    finger_prim_l = sum(verts_primary[b] for b in PHALANX_BONES_L)
    finger_prim_r = sum(verts_primary[b] for b in PHALANX_BONES_R)
    hand_dom_l = round(verts_primary["hand_l"] / max(total_prim_l, 1), 4)
    hand_dom_r = round(verts_primary["hand_r"] / max(total_prim_r, 1), 4)

    # Collect hand edges and cross-finger bridging edges
    hand_edges_l = []
    hand_edges_r = []
    cross_edges = []
    for e in me.edges:
        v0, v1 = e.vertices[0], e.vertices[1]
        if vert_hand_flag[v0] or vert_hand_flag[v1]:
            s = vert_side[v0] or vert_side[v1]
            if s == "l":
                hand_edges_l.append((v0, v1))
            elif s == "r":
                hand_edges_r.append((v0, v1))
            else:
                hand_edges_l.append((v0, v1))
        c0, c1 = vert_primary_chain[v0], vert_primary_chain[v1]
        if c0 is not None and c1 is not None and c0 != c1 and vert_side[v0] == vert_side[v1]:
            # Only flag edges between phalanges of two distinct fingers (exclude thumb-index web?)
            # Keep all distinct finger phalanx bridges, record count
            cross_edges.append((v0, v1))

    arr_l = np.array(hand_edges_l, dtype=np.int32).reshape(-1, 2)
    arr_r = np.array(hand_edges_r, dtype=np.int32).reshape(-1, 2)
    arr_all = np.vstack([arr_l, arr_r]) if (len(arr_l) or len(arr_r)) else np.zeros((0, 2), dtype=np.int32)
    arr_cross = np.array(cross_edges, dtype=np.int32).reshape(-1, 2)

    per_bone = {
        b: {
            "verts_any": verts_any[b],
            "verts_primary": verts_primary[b],
            "max_w": round(max_w[b], 4),
        }
        for b in ALL_40_HAND_BONES
    }
    zero_weight_phalanges = [b for b in ALL_30_PHALANX_BONES if verts_any[b] == 0]
    low_weight_phalanges = [b for b in ALL_30_PHALANX_BONES if 0 < verts_primary[b] < 2]

    weight_summary = {
        "per_bone": per_bone,
        "zero_weight_phalanges": zero_weight_phalanges,
        "low_weight_phalanges": low_weight_phalanges,
        "total_primary_verts_l": total_prim_l,
        "total_primary_verts_r": total_prim_r,
        "finger_primary_verts_l": finger_prim_l,
        "finger_primary_verts_r": finger_prim_r,
        "hand_dominant_ratio_l": hand_dom_l,
        "hand_dominant_ratio_r": hand_dom_r,
        "cross_finger_shared_verts_l": cross_finger_shared_l,
        "cross_finger_shared_verts_r": cross_finger_shared_r,
        "cross_finger_pairs": cross_finger_pairs,
        "cross_finger_bridging_edges": int(len(arr_cross)),
    }
    return weight_summary, arr_all, arr_l, arr_r, arr_cross


def _edge_stretch_stats(rest_co: np.ndarray, pose_co: np.ndarray, edges: np.ndarray) -> Dict:
    if len(edges) == 0:
        return {"count": 0, "max": 1.0, "p999": 1.0, "p99": 1.0}
    d0 = np.linalg.norm(rest_co[edges[:, 1]] - rest_co[edges[:, 0]], axis=1)
    d1 = np.linalg.norm(pose_co[edges[:, 1]] - pose_co[edges[:, 0]], axis=1)
    valid = d0 > 1e-6
    if not np.any(valid):
        return {"count": 0, "max": 1.0, "p999": 1.0, "p99": 1.0}
    ratios = np.maximum(d1[valid] / d0[valid], d0[valid] / np.maximum(d1[valid], 1e-7))
    return {
        "count": int(valid.sum()),
        "max": round(float(ratios.max()), 3),
        "p999": round(float(np.percentile(ratios, 99.9)), 3),
        "p99": round(float(np.percentile(ratios, 99.0)), 3),
    }


def _audit_hand_geometry_and_axes(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    canon_bones: Dict,
) -> Dict:
    """Check BVH containment, L/R symmetry, and canonical C01_Narda curl axis alignment for all 40 hand bones."""
    bm = bmesh.new()
    bm.from_mesh(mesh_ob.data)
    bm.transform(mesh_ob.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bvh = BVHTree.FromBMesh(bm)
    bm.free()

    arm_mw = arm_ob.matrix_world
    arm_rot = arm_mw.to_3x3()
    bones = arm_ob.data.bones

    missing_bones = [b for b in ALL_40_HAND_BONES if b not in bones]
    outside_heads: List[Dict] = []
    outside_tails: List[Dict] = []
    curl_misaligned: List[Dict] = []
    per_bone_axes: Dict[str, Dict] = {}

    # Compute anatomical palm-inward reference direction per hand from the character's own hand bones
    # (Using rest pose: palm faces inward toward character centerline: -X on Left, +X on Right)
    palm_inward = {
        "l": Vector((-1.0, 0.0, 0.0)),
        "r": Vector((+1.0, 0.0, 0.0)),
    }
    # Refine palm normal using index_01 vs pinky_01 & finger direction when available
    for side, sign in (("l", -1.0), ("r", +1.0)):
        b_idx = bones.get(f"index_01_{side}")
        b_pnk = bones.get(f"pinky_01_{side}")
        b_mid = bones.get(f"middle_01_{side}")
        if b_idx and b_pnk and b_mid:
            v_across = (arm_mw @ b_idx.head_local) - (arm_mw @ b_pnk.head_local)  # pinky -> index (~ -Y)
            v_down = (arm_mw @ b_mid.tail_local) - (arm_mw @ b_mid.head_local)    # knuckle -> tip (~ -Z)
            n_palm = v_across.cross(v_down)
            if n_palm.length > 1e-6:
                n_palm.normalize()
                # Orient so dot with anatomical inward (+/-X) is positive
                if n_palm.dot(Vector((sign, 0.0, 0.0))) < 0.0:
                    n_palm = -n_palm
                palm_inward[side] = n_palm

    for bname in ALL_40_HAND_BONES:
        b = bones.get(bname)
        if b is None:
            continue
        side = "l" if bname.endswith("_l") else "r"
        h_w = arm_mw @ b.head_local
        t_w = arm_mw @ b.tail_local
        h_in, h_dist = _is_point_inside_bvh(bvh, h_w)
        t_in, t_dist = _is_point_inside_bvh(bvh, t_w)

        is_phalanx = bname in ALL_30_PHALANX_BONES
        if not h_in:
            entry = {"bone": bname, "dist_mm": round(h_dist * 1000.0, 2), "is_phalanx": is_phalanx}
            outside_heads.append(entry)
        if not t_in:
            entry = {"bone": bname, "dist_mm": round(t_dist * 1000.0, 2), "is_phalanx": is_phalanx}
            outside_tails.append(entry)

        # Local axes in world space
        m_loc = b.matrix_local.to_3x3()
        lx = (arm_rot @ Vector((m_loc[0][0], m_loc[1][0], m_loc[2][0]))).normalized()
        ly = (arm_rot @ Vector((m_loc[0][1], m_loc[1][1], m_loc[2][1]))).normalized()
        lz = (arm_rot @ Vector((m_loc[0][2], m_loc[1][2], m_loc[2][2]))).normalized()

        # Compare against canonical C01_Narda axes from JSON
        cb = canon_bones[bname]["matrix"]
        cx = Vector((cb[0][0], cb[1][0], cb[2][0])).normalized()
        cz = Vector((cb[0][2], cb[1][2], cb[2][2])).normalized()
        dot_x = max(-1.0, min(1.0, float(lx.dot(cx))))
        dot_z = max(-1.0, min(1.0, float(lz.dot(cz))))
        axis_x_deg = round(math.degrees(math.acos(dot_x)), 1)
        axis_z_deg = round(math.degrees(math.acos(dot_z)), 1)

        # Exact curl direction test under C01_Narda's canonical local rotation:
        # Left uses negative local X (-65 deg -> moves +Y toward -Z); Right uses positive local X (+65 deg -> moves +Y toward +Z).
        curl_inward_dot = None
        if is_phalanx:
            rx_deg, ry_deg, rz_deg = CANONICAL_FIST_EULER_DEG[bname]
            # Use instantaneous initial curl tangent (scaled by 0.02) so chord shortening doesn't dilute dot product:
            # +1.0 = exact inward curl, 0.0 = sideways, -1.0 = backwards/hyperextending!
            q_eps = Euler(
                (math.radians(rx_deg * 0.02), math.radians(ry_deg * 0.02), math.radians(rz_deg * 0.02)),
                "XYZ",
            ).to_quaternion()
            delta_loc = (q_eps @ Vector((0.0, 1.0, 0.0))) - Vector((0.0, 1.0, 0.0))
            delta_w = (arm_rot @ (m_loc @ delta_loc)).normalized()
            # Expected inward direction: palm_inward for fingers; palm_inward + palm-across (+Y) for thumb
            if bname.startswith("thumb_"):
                target_in = (palm_inward[side] * 0.85 + Vector((0.0, 0.52, 0.0))).normalized()
            else:
                target_in = palm_inward[side]
            curl_inward_dot = round(float(delta_w.dot(target_in)), 3)

            if axis_x_deg > 45.0 or curl_inward_dot < 0.35:
                curl_misaligned.append({
                    "bone": bname,
                    "axis_x_err_deg": axis_x_deg,
                    "axis_z_err_deg": axis_z_deg,
                    "curl_inward_dot": curl_inward_dot,
                })

        per_bone_axes[bname] = {
            "head_inside": h_in,
            "head_dist_mm": round(h_dist * 1000.0, 2),
            "tail_inside": t_in,
            "tail_dist_mm": round(t_dist * 1000.0, 2),
            "axis_x_err_deg": axis_x_deg,
            "axis_z_err_deg": axis_z_deg,
            "curl_inward_dot": curl_inward_dot,
        }

    # L/R position symmetry across all 20 hand/finger bone pairs
    max_lr_pos_mm = 0.0
    worst_lr_pair = ""
    for bl in HAND_BONES_L:
        br = bl[:-2] + "_r"
        if bl not in bones or br not in bones:
            continue
        hl = arm_mw @ bones[bl].head_local
        hr = arm_mw @ bones[br].head_local
        tl = arm_mw @ bones[bl].tail_local
        tr = arm_mw @ bones[br].tail_local
        dh = (hl - Vector((-hr.x, hr.y, hr.z))).length * 1000.0
        dt = (tl - Vector((-tr.x, tr.y, tr.z))).length * 1000.0
        dm = max(dh, dt)
        if dm > max_lr_pos_mm:
            max_lr_pos_mm = dm
            worst_lr_pair = bl

    # Flag significant outside heads (>2.0mm outside mesh surface on phalanges)
    outside_phalanx_heads_gt2mm = [
        e for e in outside_heads if e["is_phalanx"] and e["dist_mm"] > 2.0
    ]
    outside_phalanx_tails_gt3mm = [
        e for e in outside_tails if e["is_phalanx"] and e["dist_mm"] > 3.0
    ]

    return {
        "missing_hand_bones": missing_bones,
        "palm_inward_l": [round(float(x), 3) for x in palm_inward["l"]],
        "palm_inward_r": [round(float(x), 3) for x in palm_inward["r"]],
        "max_lr_pos_asym_mm": round(max_lr_pos_mm, 2),
        "worst_lr_pair": worst_lr_pair,
        "outside_heads_count": len(outside_heads),
        "outside_tails_count": len(outside_tails),
        "outside_phalanx_heads_gt2mm": outside_phalanx_heads_gt2mm,
        "outside_phalanx_tails_gt3mm": outside_phalanx_tails_gt3mm,
        "curl_misaligned_bones": curl_misaligned,
        "per_bone": per_bone_axes,
    }


# ---------------------------------------------------------------------------
# Crisp Close-Up Hand & Finger Diagnostic Sheet Renderer (Live-Safe EEVEE)
# ---------------------------------------------------------------------------

def _build_per_finger_xray_proxies(arm_ob: bpy.types.Object, side: str) -> List[bpy.types.Object]:
    """Build ultra-fine color-coded 3D bone sticks + joint spheres for one hand (`l` or `r`).

    Colors:
      - White:   hand / metacarpals
      - Yellow:  thumb
      - Red:     index
      - Green:   middle
      - Cyan:    ring
      - Magenta: pinky
    """
    bpy.context.view_layer.update()
    scene = bpy.context.scene

    palette = {
        "hand": (0.95, 0.95, 0.95, 1.0),
        "thumb": (1.00, 0.88, 0.12, 1.0),
        "index": (1.00, 0.22, 0.22, 1.0),
        "middle": (0.18, 0.95, 0.30, 1.0),
        "ring": (0.15, 0.85, 1.00, 1.0),
        "pinky": (0.95, 0.28, 0.92, 1.0),
    }

    def make_mat(name: str, rgba: Tuple[float, float, float, float]) -> bpy.types.Material:
        mat = bpy.data.materials.new(name)
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = rgba
        em.inputs["Strength"].default_value = 1.45
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    target_bones = HAND_BONES_L if side == "l" else HAND_BONES_R
    grouped: Dict[str, List[Tuple[Vector, Vector, bool]]] = {k: [] for k in palette}

    for bname in target_bones:
        pb = arm_ob.pose.bones.get(bname)
        if pb is None:
            continue
        hw = arm_ob.matrix_world @ pb.head
        tw = arm_ob.matrix_world @ pb.tail
        if bname.startswith("hand_") or "_metacarpal_" in bname:
            key = "hand"
            is_meta = True
        else:
            key = _finger_chain_of(bname) or "hand"
            is_meta = False
        grouped[key].append((hw, tw, is_meta))

    created: List[bpy.types.Object] = []
    for key, segs in grouped.items():
        if not segs:
            continue
        bm = bmesh.new()
        for hw, tw, is_meta in segs:
            vec = tw - hw
            length = vec.length
            if length < 1e-5:
                continue
            r_joint = 0.0022 if is_meta else 0.0025
            r_stick = 0.0010 if is_meta else 0.0013
            bmesh.ops.create_icosphere(
                bm, subdivisions=1, radius=r_joint, matrix=Matrix.Translation(hw)
            )
            # Small end sphere on fingertip (_03) / tail for crisp tip visualization
            bmesh.ops.create_icosphere(
                bm, subdivisions=1, radius=r_joint * 0.55, matrix=Matrix.Translation(tw)
            )
            q = Vector((0.0, 0.0, 1.0)).rotation_difference(vec.normalized())
            mid = 0.5 * (hw + tw)
            xform = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
            bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                cap_tris=False,
                segments=6,
                radius1=r_stick,
                radius2=r_stick * 0.45,
                depth=length,
                matrix=xform,
            )
        me = bpy.data.meshes.new(f"_HX_{side}_{key}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(f"_HX_{side}_{key}", me)
        ob.data.materials.append(make_mat(f"_HXM_{side}_{key}", palette[key]))
        ob.visible_shadow = False
        scene.collection.objects.link(ob)
        created.append(ob)
    return created


def _hand_frame_center_radius(arm_ob: bpy.types.Object, side: str) -> Tuple[Vector, float]:
    """Compute tight world-space bounding center & radius of one hand's 20 bones in current pose."""
    bpy.context.view_layer.update()
    target_bones = HAND_BONES_L if side == "l" else HAND_BONES_R
    pts: List[Vector] = []
    for bname in target_bones:
        pb = arm_ob.pose.bones.get(bname)
        if pb is None:
            continue
        pts.append(arm_ob.matrix_world @ pb.head)
        pts.append(arm_ob.matrix_world @ pb.tail)
    if not pts:
        return Vector((0.25 if side == "l" else -0.25, -0.02, 0.48)), 0.06
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = 0.5 * (lo + hi)
    radius = max((hi - lo).length * 0.52, 0.042)
    return center, radius


def _render_hand_tile(
    scene: bpy.types.Scene,
    hand_light: bpy.types.Object,
    center: Vector,
    radius: float,
    view_dir: Tuple[float, float, float],
    label: str,
    res: int,
    tmp_path: str,
    margin: float = 1.28,
) -> np.ndarray:
    cam = scene.camera
    cam_d = cam.data
    fov = 2.0 * math.atan(cam_d.sensor_width / (2.0 * cam_d.lens))
    dist = max((radius / math.sin(fov * 0.5)) * margin, 0.14)
    d = Vector(view_dir).normalized()
    cam.location = center + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam_d.clip_start = 0.005
    cam_d.clip_end = 10.0

    # Place soft local hand fill light near the camera offset so palm & fingers are brightly lit
    side_offset = d.cross(Vector((0.0, 0.0, 1.0)))
    if side_offset.length < 1e-4:
        side_offset = Vector((1.0, 0.0, 0.0))
    else:
        side_offset.normalize()
    hand_light.location = center + d * (dist * 1.15) + side_offset * 0.12 + Vector((0.0, 0.0, 0.10))
    hand_light.rotation_euler = (center - hand_light.location).to_track_quat("-Z", "Y").to_euler()

    scene.render.filepath = tmp_path
    bpy.ops.render.render(write_still=True)

    im = bpy.data.images.load(tmp_path, check_existing=False)
    im.colorspace_settings.name = "sRGB"
    arr = np.empty(res * res * 4, dtype=np.float32)
    im.pixels.foreach_get(arr)
    bpy.data.images.remove(im)
    return pl._stamp_label(arr.reshape(res, res, 4), label)


def _render_hand_diagnostic_sheet(
    cid: str,
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    out_png: str,
    res: int = 512,
) -> str:
    """Render 2x3 close-up hand diagnostic sheet:
       Top:    L-HAND XRAY PALM | L-HAND XRAY DORSAL | L-HAND REST
       Bottom: L-HAND FIST PALM | L-HAND SPREAD      | R-HAND FIST PALM
    """
    scene = bpy.context.scene
    pl._setup_studio_render(scene, res)

    # Dedicated close-up soft light aimed at the hand
    hld = bpy.data.lights.new("_Hand_Key", type="AREA")
    hld.energy = 2.8
    hld.size = 0.25
    hld.color = (1.0, 0.99, 0.97)
    hand_light = bpy.data.objects.new("_Hand_Key", hld)
    scene.collection.objects.link(hand_light)

    saved_mats = [sl.material for sl in mesh_ob.material_slots]
    tiles: List[np.ndarray] = []

    with tempfile.TemporaryDirectory() as tmp_dir:
        # ---- Panels 1 & 2: Left Hand X-Ray (Palm & Dorsal) ----
        pl.reset_pose(arm_ob)
        c_l, r_l = _hand_frame_center_radius(arm_ob, "l")
        ghost_mat = pl._make_xray_ghost_material()
        mesh_ob.data.materials.clear()
        mesh_ob.data.materials.append(ghost_mat)
        mesh_ob.visible_shadow = False
        proxies_l = _build_per_finger_xray_proxies(arm_ob, "l")

        tiles.append(_render_hand_tile(
            scene, hand_light, c_l, r_l,
            view_dir=(-0.48, -0.86, -0.15),
            label=f"{cid[:3]} L-XRAY PALM",
            res=res,
            tmp_path=os.path.join(tmp_dir, "t0.png"),
            margin=1.25,
        ))
        tiles.append(_render_hand_tile(
            scene, hand_light, c_l, r_l,
            view_dir=(+0.82, -0.52, +0.22),
            label=f"{cid[:3]} L-XRAY DORSAL",
            res=res,
            tmp_path=os.path.join(tmp_dir, "t1.png"),
            margin=1.25,
        ))

        # Remove X-ray proxies & restore real material
        for p_ob in proxies_l:
            me = p_ob.data
            bpy.data.objects.remove(p_ob, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        mesh_ob.data.materials.clear()
        for m in saved_mats:
            mesh_ob.data.materials.append(m)
        mesh_ob.visible_shadow = True

        # ---- Panel 3: Left Hand Rest Close-Up ----
        tiles.append(_render_hand_tile(
            scene, hand_light, c_l, r_l,
            view_dir=(-0.48, -0.86, -0.15),
            label=f"{cid[:3]} L-REST",
            res=res,
            tmp_path=os.path.join(tmp_dir, "t2.png"),
            margin=1.25,
        ))

        # ---- Panel 4: Left Hand Canonical UE5 Fist Curl ----
        _apply_local_euler_pose(arm_ob, CANONICAL_FIST_EULER_DEG)
        c_l_f, r_l_f = _hand_frame_center_radius(arm_ob, "l")
        tiles.append(_render_hand_tile(
            scene, hand_light, c_l_f, max(r_l_f, r_l * 0.92),
            view_dir=(-0.52, -0.83, -0.18),
            label=f"{cid[:3]} L-FIST CURL",
            res=res,
            tmp_path=os.path.join(tmp_dir, "t3.png"),
            margin=1.30,
        ))

        # ---- Panel 5: Left Hand Finger Spread ----
        _apply_local_euler_pose(arm_ob, CANONICAL_SPREAD_EULER_DEG)
        c_l_s, r_l_s = _hand_frame_center_radius(arm_ob, "l")
        tiles.append(_render_hand_tile(
            scene, hand_light, c_l_s, max(r_l_s, r_l),
            view_dir=(-0.48, -0.86, -0.15),
            label=f"{cid[:3]} L-SPREAD",
            res=res,
            tmp_path=os.path.join(tmp_dir, "t4.png"),
            margin=1.32,
        ))

        # ---- Panel 6: Right Hand Canonical UE5 Fist Curl ----
        _apply_local_euler_pose(arm_ob, CANONICAL_FIST_EULER_DEG)
        c_r_f, r_r_f = _hand_frame_center_radius(arm_ob, "r")
        tiles.append(_render_hand_tile(
            scene, hand_light, c_r_f, max(r_r_f, r_l * 0.92),
            view_dir=(+0.52, -0.83, -0.18),
            label=f"{cid[:3]} R-FIST CURL",
            res=res,
            tmp_path=os.path.join(tmp_dir, "t5.png"),
            margin=1.30,
        ))

        pl.reset_pose(arm_ob)

    return pl._save_contact_sheet(tiles, cols=3, rows=2, out_png=out_png)


# ---------------------------------------------------------------------------
# Main 12-Character Audit Loop
# ---------------------------------------------------------------------------

def run_all12_hand_audit() -> Dict:
    t_all = time.time()
    os.makedirs(AUDIT_DIR, exist_ok=True)

    with open(CANONICAL_JSON, "r", encoding="utf-8") as f:
        canon_data = json.load(f)
    canon_bones = canon_data["bones"]

    # Snapshot live scene render settings so we restore cleanly at the end
    scene = bpy.context.scene
    saved_engine = scene.render.engine
    saved_rx = scene.render.resolution_x
    saved_ry = scene.render.resolution_y
    saved_vt = scene.view_settings.view_transform
    saved_look = scene.view_settings.look
    saved_world_name = scene.world.name if scene.world else None

    results: Dict[str, Dict] = {}
    pass_list: List[str] = []
    fix_list: List[str] = []

    try:
        for cid, owner in CHARACTERS:
            t0 = time.time()
            blend_path = os.path.join(CLEAN_DIR, f"{cid}.blend")
            out_png = os.path.join(AUDIT_DIR, f"{cid}_hand_qa.png")

            pl.clear_scene_live()
            pl._append_blend_objects(blend_path)

            meshes = [o for o in bpy.data.objects if o.type == "MESH"]
            arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
            if not meshes or not arms:
                raise RuntimeError(f"{cid}.blend missing MESH or ARMATURE!")
            mesh_ob = max(meshes, key=lambda o: len(o.data.vertices))
            arm_ob = arms[0]
            pl.reset_pose(arm_ob)

            # 1. Weights & mitten indicators
            w_stats, edges_all, edges_l, edges_r, edges_cross = _measure_hand_weights_and_edges(mesh_ob)

            # 2. BVH containment, L/R symmetry & canonical C01_Narda curl axis alignment
            g_stats = _audit_hand_geometry_and_axes(mesh_ob, arm_ob, canon_bones)

            # 3. Fist-curl + Finger-spread deformation edge stretch measurements
            rest_co = _eval_world_verts(mesh_ob)

            _apply_local_euler_pose(arm_ob, CANONICAL_FIST_EULER_DEG)
            fist_co = _eval_world_verts(mesh_ob)
            fist_stretch_all = _edge_stretch_stats(rest_co, fist_co, edges_all)
            fist_stretch_l = _edge_stretch_stats(rest_co, fist_co, edges_l)
            fist_stretch_r = _edge_stretch_stats(rest_co, fist_co, edges_r)
            fist_cross_stretch = _edge_stretch_stats(rest_co, fist_co, edges_cross)

            _apply_local_euler_pose(arm_ob, CANONICAL_SPREAD_EULER_DEG)
            spread_co = _eval_world_verts(mesh_ob)
            spread_stretch_all = _edge_stretch_stats(rest_co, spread_co, edges_all)
            spread_cross_stretch = _edge_stretch_stats(rest_co, spread_co, edges_cross)

            pl.reset_pose(arm_ob)

            # 4. Render 6-panel close-up diagnostic sheet
            saved_png = _render_hand_diagnostic_sheet(cid, mesh_ob, arm_ob, out_png, res=512)

            # 5. Evaluate PASS vs NEEDS_FIX
            issues: List[str] = []
            warnings: List[str] = []

            if g_stats["missing_hand_bones"]:
                issues.append(f"missing_hand_bones={g_stats['missing_hand_bones']}")
            if w_stats["zero_weight_phalanges"]:
                issues.append(
                    f"zero_weight_phalanges({len(w_stats['zero_weight_phalanges'])}): "
                    f"{w_stats['zero_weight_phalanges']}"
                )
            if w_stats["hand_dominant_ratio_l"] > 0.80 or w_stats["hand_dominant_ratio_r"] > 0.80:
                issues.append(
                    f"mitten_hand_dominant(L={w_stats['hand_dominant_ratio_l']}, R={w_stats['hand_dominant_ratio_r']})"
                )
            if g_stats["curl_misaligned_bones"]:
                sample = [
                    f"{e['bone']}(xErr={e['axis_x_err_deg']}d,inDot={e['curl_inward_dot']})"
                    for e in g_stats["curl_misaligned_bones"][:8]
                ]
                issues.append(
                    f"curl_axis_misaligned({len(g_stats['curl_misaligned_bones'])}/30): {sample}"
                )
            if g_stats["outside_phalanx_heads_gt2mm"]:
                issues.append(
                    f"outside_phalanx_heads_gt2mm({len(g_stats['outside_phalanx_heads_gt2mm'])}): "
                    f"{g_stats['outside_phalanx_heads_gt2mm'][:6]}"
                )
            if fist_stretch_all["p99"] > 2.6 or fist_stretch_all["max"] > 7.0:
                issues.append(
                    f"fist_stretch_high(max={fist_stretch_all['max']}, p99={fist_stretch_all['p99']}, "
                    f"L_max={fist_stretch_l['max']}, R_max={fist_stretch_r['max']})"
                )
            if spread_cross_stretch["max"] > 4.5 or fist_cross_stretch["max"] > 5.5:
                issues.append(
                    f"cross_finger_tearing(fist_xMax={fist_cross_stretch['max']}, "
                    f"spread_xMax={spread_cross_stretch['max']}, cross_edges={w_stats['cross_finger_bridging_edges']})"
                )

            # Soft warnings (informational, don't auto-fail if visuals look crisp)
            if w_stats["low_weight_phalanges"]:
                warnings.append(f"low_primary_verts_phalanges({len(w_stats['low_weight_phalanges'])}): {w_stats['low_weight_phalanges'][:6]}")
            if g_stats["max_lr_pos_asym_mm"] > 6.0:
                warnings.append(f"lr_pos_asym={g_stats['max_lr_pos_asym_mm']}mm ({g_stats['worst_lr_pair']})")
            if g_stats["outside_phalanx_tails_gt3mm"]:
                warnings.append(f"outside_phalanx_tails_gt3mm={len(g_stats['outside_phalanx_tails_gt3mm'])}")
            if (w_stats["cross_finger_shared_verts_l"] + w_stats["cross_finger_shared_verts_r"]) > 40:
                warnings.append(
                    f"cross_finger_shared_verts(L={w_stats['cross_finger_shared_verts_l']}, R={w_stats['cross_finger_shared_verts_r']})"
                )

            status = "PASS" if not issues else "NEEDS_FIX"
            if status == "PASS":
                pass_list.append(cid)
            else:
                fix_list.append(cid)

            dt = round(time.time() - t0, 2)
            results[cid] = {
                "cid": cid,
                "owner": owner,
                "status": status,
                "issues": issues,
                "warnings": warnings,
                "diagnostic_png": saved_png,
                "seconds": dt,
                "weights": {
                    "zero_weight_phalanges": w_stats["zero_weight_phalanges"],
                    "low_weight_phalanges": w_stats["low_weight_phalanges"],
                    "total_primary_verts_l": w_stats["total_primary_verts_l"],
                    "total_primary_verts_r": w_stats["total_primary_verts_r"],
                    "finger_primary_verts_l": w_stats["finger_primary_verts_l"],
                    "finger_primary_verts_r": w_stats["finger_primary_verts_r"],
                    "hand_dominant_ratio_l": w_stats["hand_dominant_ratio_l"],
                    "hand_dominant_ratio_r": w_stats["hand_dominant_ratio_r"],
                    "cross_finger_shared_verts_l": w_stats["cross_finger_shared_verts_l"],
                    "cross_finger_shared_verts_r": w_stats["cross_finger_shared_verts_r"],
                    "cross_finger_pairs": w_stats["cross_finger_pairs"],
                    "cross_finger_bridging_edges": w_stats["cross_finger_bridging_edges"],
                    "per_bone": w_stats["per_bone"],
                },
                "geometry_and_axes": g_stats,
                "deformation": {
                    "fist_all": fist_stretch_all,
                    "fist_l": fist_stretch_l,
                    "fist_r": fist_stretch_r,
                    "fist_cross_finger": fist_cross_stretch,
                    "spread_all": spread_stretch_all,
                    "spread_cross_finger": spread_cross_stretch,
                },
            }

            print(
                f"[{status:9s}] {cid:11s} ({owner:16s}) | 0w={len(w_stats['zero_weight_phalanges']):2d} "
                f"| fPrim L/R={w_stats['finger_primary_verts_l']:3d}/{w_stats['finger_primary_verts_r']:3d} "
                f"| hDom={w_stats['hand_dominant_ratio_l']:.2f}/{w_stats['hand_dominant_ratio_r']:.2f} "
                f"| misCurl={len(g_stats['curl_misaligned_bones']):2d} "
                f"| outH>2mm={len(g_stats['outside_phalanx_heads_gt2mm']):2d} "
                f"| fistMax L/R={fist_stretch_l['max']:.2f}/{fist_stretch_r['max']:.2f} "
                f"| xSprd={spread_cross_stretch['max']:.2f} | {dt:.1f}s"
            )
            if issues:
                print(f"    ISSUES: {issues}")
            if warnings:
                print(f"    WARNS:  {warnings}")

        # Leave live scene lightweight & clean after audit
        pl.clear_scene_live()
    finally:
        scene.render.engine = saved_engine
        scene.render.resolution_x = saved_rx
        scene.render.resolution_y = saved_ry
        if saved_world_name and saved_world_name in bpy.data.worlds:
            scene.world = bpy.data.worlds[saved_world_name]
        try:
            scene.view_settings.view_transform = saved_vt
            scene.view_settings.look = saved_look
        except Exception:
            pass

    summary = {
        "total_characters": len(CHARACTERS),
        "pass_count": len(pass_list),
        "needs_fix_count": len(fix_list),
        "pass_list": pass_list,
        "needs_fix_list": fix_list,
        "canonical_fist_euler_deg": CANONICAL_FIST_EULER_DEG,
        "canonical_spread_euler_deg": CANONICAL_SPREAD_EULER_DEG,
        "total_seconds": round(time.time() - t_all, 2),
        "characters": results,
    }
    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    compact_summary = {
        "report_json": REPORT_JSON,
        "pass_count": len(pass_list),
        "needs_fix_count": len(fix_list),
        "pass_list": pass_list,
        "needs_fix_list": fix_list,
        "total_seconds": summary["total_seconds"],
        "per_char": {
            cid: {
                "owner": r["owner"],
                "status": r["status"],
                "issues": r["issues"],
                "warnings": r["warnings"],
                "diagnostic_png": r["diagnostic_png"],
            }
            for cid, r in results.items()
        },
    }
    print("@@HAND_AUDIT_ALL12_DONE@@", json.dumps(compact_summary, indent=2))
    return compact_summary


run_all12_hand_audit()
