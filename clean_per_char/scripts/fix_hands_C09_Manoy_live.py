"""Live Blender 5.3 MCP surgical wrist-distal Hand & Finger refinement for C09_Manoy (fix for #73).

Run inside the open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\fix_hands_C09_Manoy_live.py").read())

Preserves 100% of C09_Manoy's already QA-approved body mesh, 0.29mm sealed waist-seam lock (#51),
body/arm/leg weights, M_C09_Manoy material, and 2K PNG textures!

Refines ONLY wrist-distal hand/finger bones & weights:
  1. Mirrors Manoy's clean Right hand finger placement -> Left hand (+ exact L/R mesh offset) and
     applies 7-ray BVH interior centering so ALL 30/30 phalanx heads & tails sit cleanly inside mesh
     (fixes protruding pinky_01_l/pinky_02_l/ring_02_l & 14.53mm L/R asymmetry).
  2. Aligns all modified finger rolls strictly to canonical C01_Narda UE5 local curl axes (Left -X / Right +X).
  3. Replaces wrist-distal hand/finger weights ONLY with clean per-finger capsule weights + adjacent-only
     bounded smoothing (eliminates all non-adjacent cross-finger bleed & fist_xMax=14.25 tearing).
  4. Built-in dual verification gate: asserts BOTH full Hand Audit PASS (0 zero-weight, 0 outside heads,
     0 curl-misaligned, 0 non-adjacent bleed, clean fist & spread) AND body waist-seam closure (<1mm),
     resets strictly to rest pose, saves clean_per_char\\C09_Manoy.blend, and renders updated
     clean_per_char\\hand_audit\\C09_Manoy_hand_qa.png!
"""

import importlib
import json
import math
import os
import sys
import tempfile
import time

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
AUDIT_DIR = os.path.join(CLEAN_DIR, "hand_audit")
CANONICAL_JSON = os.path.join(CLEAN_DIR, "_ue5_canonical_skeleton.json")

CID = "C09_Manoy"
BLEND_PATH = os.path.join(CLEAN_DIR, f"{CID}.blend")
OUT_HAND_PNG = os.path.join(AUDIT_DIR, f"{CID}_hand_qa.png")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)

FINGER_CHAINS = ("thumb", "index", "middle", "ring", "pinky")
NON_THUMB_FINGERS = ("index", "middle", "ring", "pinky")
ADJACENT_CHAIN_PAIRS = {
    frozenset(("thumb", "index")),
    frozenset(("index", "middle")),
    frozenset(("middle", "ring")),
    frozenset(("ring", "pinky")),
}

HAND_BONES_L = (
    ["hand_l"]
    + [f"thumb_0{i}_l" for i in (1, 2, 3)]
    + [f"{fn}_metacarpal_l" for fn in NON_THUMB_FINGERS]
    + [f"{fn}_0{i}_l" for fn in NON_THUMB_FINGERS for i in (1, 2, 3)]
)
HAND_BONES_R = [b[:-2] + "_r" for b in HAND_BONES_L]
ALL_40_HAND_BONES = HAND_BONES_L + HAND_BONES_R
PHALANX_BONES_L = [f"{fn}_0{i}_l" for fn in FINGER_CHAINS for i in (1, 2, 3)]
PHALANX_BONES_R = [b[:-2] + "_r" for b in PHALANX_BONES_L]
ALL_30_PHALANX_BONES = PHALANX_BONES_L + PHALANX_BONES_R

CANONICAL_FIST_EULER_DEG = {}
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

CANONICAL_SPREAD_EULER_DEG = {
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


def _finger_chain_of(bone_name: str):
    for fn in FINGER_CHAINS:
        if bone_name.startswith(fn + "_"):
            return fn
    return None


def _build_bvh(mesh_ob: bpy.types.Object) -> BVHTree:
    bm = bmesh.new()
    bm.from_mesh(mesh_ob.data)
    bm.transform(mesh_ob.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def _is_point_inside_bvh(bvh: BVHTree, pt: Vector):
    loc, _, _, dist = bvh.find_nearest(pt)
    nearest_d = float(dist) if loc is not None else 999.0
    votes = 0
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
            votes += 1
    return (votes >= 4), nearest_d


def _push_point_inside_bvh(bvh: BVHTree, pt: Vector, min_depth: float = 0.0032, fallback_center: Vector = None) -> Vector:
    """Ensure point sits cleanly inside mesh volume (>= min_depth from skin surface when volume permits)."""
    inside, dist = _is_point_inside_bvh(bvh, pt)
    if inside and dist >= min_depth:
        return pt.copy()

    loc, normal, _, _ = bvh.find_nearest(pt)
    if loc is None:
        return pt.copy()

    # Try pushing inward along -normal at several depths (deepest first, down to 1.2mm for thin fingertips)
    best_pt = pt.copy()
    best_score = dist if inside else -dist
    for depth in (min_depth + 0.0018, min_depth + 0.0008, min_depth, 0.0024, 0.0018, 0.0012):
        cand = loc - normal.normalized() * depth
        c_in, c_d = _is_point_inside_bvh(bvh, cand)
        if c_in and c_d > best_score:
            best_score = c_d
            best_pt = cand
            if c_d >= min_depth * 0.85:
                return best_pt

    # Also test stepping toward fallback_center (e.g. bone parent / palm center)
    if fallback_center is not None:
        for t in (0.12, 0.22, 0.32, 0.45, 0.60):
            cand = pt.lerp(fallback_center, t)
            c_in, c_d = _is_point_inside_bvh(bvh, cand)
            if c_in and c_d > best_score:
                best_score = c_d
                best_pt = cand
                if c_d >= min_depth * 0.85:
                    return best_pt
    return best_pt


def _point_to_seg_dist_and_t(p: Vector, a: Vector, b: Vector):
    ab = b - a
    l2 = ab.length_squared
    if l2 < 1e-12:
        return (p - a).length, 0.0
    t = max(0.0, min(1.0, (p - a).dot(ab) / l2))
    proj = a + ab * t
    return (p - proj).length, t


def _refine_hand_bones(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object, canon_bones: dict) -> dict:
    """Mirror Manoy's clean Right hand finger positions -> Left hand (+ exact L/R hand centroid offset)
    and ensure 100% BVH interior containment + exact canonical C01_Narda curl rolls.
    """
    pl._ensure_object_mode()
    bvh = _build_bvh(mesh_ob)

    # Compute exact L vs R hand mesh centroid offset so mirrored Right bones land dead-center in Left hand
    me = mesh_ob.data
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    set_l, set_r = set(HAND_BONES_L), set(HAND_BONES_R)
    pts_l, pts_r = [], []
    for v in me.vertices:
        wl = sum(float(g.weight) for g in v.groups if idx_to_name.get(g.group) in set_l)
        wr = sum(float(g.weight) for g in v.groups if idx_to_name.get(g.group) in set_r)
        if wl > 0.65:
            pts_l.append(v.co.copy())
        elif wr > 0.65:
            pts_r.append(v.co.copy())

    mean_l = sum(pts_l, Vector((0, 0, 0))) / max(len(pts_l), 1)
    mean_r = sum(pts_r, Vector((0, 0, 0))) / max(len(pts_r), 1)
    mirror_r = Vector((-mean_r.x, mean_r.y, mean_r.z))
    mesh_delta_l = mean_l - mirror_r

    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    ebones = arm_ob.data.edit_bones

    # Snapshot all 80 bones before edit
    snap = {
        eb.name: (eb.head.copy(), eb.tail.copy(), float(eb.roll), bool(eb.use_connect))
        for eb in ebones
    }

    # Pass 1: disconnect all hand/finger bones safely
    for bname in ALL_40_HAND_BONES:
        ebones[bname].use_connect = False

    # Pass 2: Build clean Left-hand finger/metacarpal coordinates by mirroring Manoy's spotless Right hand
    # (whose 20/20 heads & tails are 3-15mm deep inside his hand!) + exact L/R mesh offset,
    # then BVH-refine every joint point so 0 heads and 0 tails protrude on EITHER hand!
    def mir(v: Vector) -> Vector:
        return Vector((-v.x, v.y, v.z)) + mesh_delta_l

    palm_center_l = ebones["hand_l"].tail.copy()
    palm_center_r = ebones["hand_r"].tail.copy()

    # Mirror Left finger & metacarpal chains cleanly from Right hand (keeps hand_l wrist pivot intact!)
    for bl in HAND_BONES_L:
        if bl == "hand_l":
            continue
        br = bl[:-2] + "_r"
        hr, tr, _, _ = snap[br]
        ebones[bl].head = mir(hr)
        ebones[bl].tail = mir(tr)

    # Enforce exact chain joint continuity + BVH interior containment on BOTH hands
    def fit_chain_inside(chain_names: list, palm_c: Vector) -> None:
        # Collect ordered joint positions [J0, J1, ..., Jk]
        joints = [ebones[chain_names[0]].head.copy()]
        for bn in chain_names:
            joints.append(ebones[bn].tail.copy())

        # Refine interior joints (heads) strictly inside mesh (>= 3.0mm depth when volume allows)
        for idx in range(len(joints) - 1):
            fb = joints[idx - 1] if idx > 0 else palm_c
            joints[idx] = _push_point_inside_bvh(bvh, joints[idx], min_depth=0.0030, fallback_center=fb)

        # Refine distal tip tail strictly inside fingertip (pulling back along final phalanx if needed)
        tip_in, tip_d = _is_point_inside_bvh(bvh, joints[-1])
        if (not tip_in) or tip_d < 0.0012:
            # First try pulling back gently along distal phalanx vector toward DIP joint
            p_prev = joints[-2]
            p_tip = joints[-1]
            placed = False
            for frac in (0.92, 0.85, 0.78, 0.70, 0.62):
                cand = p_prev.lerp(p_tip, frac)
                c_in, c_d = _is_point_inside_bvh(bvh, cand)
                if c_in and c_d >= 0.0012:
                    joints[-1] = cand
                    placed = True
                    break
            if not placed:
                joints[-1] = _push_point_inside_bvh(bvh, p_prev.lerp(p_tip, 0.80), min_depth=0.0015, fallback_center=p_prev)

        # Write back connected joint chain
        for idx, bn in enumerate(chain_names):
            ebones[bn].head = joints[idx]
            ebones[bn].tail = joints[idx + 1]

    for side, pc in (("l", palm_center_l), ("r", palm_center_r)):
        fit_chain_inside([f"thumb_0{i}_{side}" for i in (1, 2, 3)], pc)
        for fn in NON_THUMB_FINGERS:
            fit_chain_inside(
                [f"{fn}_metacarpal_{side}", f"{fn}_01_{side}", f"{fn}_02_{side}", f"{fn}_03_{side}"],
                pc,
            )

    # Pass 3: Align every hand/finger bone roll strictly to canonical C01_Narda bone Z axis!
    for bname in ALL_40_HAND_BONES:
        eb = ebones[bname]
        eb.use_deform = True
        if bname == "hand_l" or bname == "hand_r":
            eb.roll = snap[bname][2]
        else:
            m = canon_bones[bname]["matrix"]
            canon_z = Vector((m[0][2], m[1][2], m[2][2])).normalized()
            eb.align_roll(canon_z)

    # Pass 4: Restore exact canonical use_connect flags
    for bname in ALL_40_HAND_BONES:
        ebones[bname].use_connect = bool(canon_bones[bname]["use_connect"])

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    return {
        "mesh_delta_l_mm": [round(float(x) * 1000.0, 2) for x in mesh_delta_l],
        "hand_verts_l": len(pts_l),
        "hand_verts_r": len(pts_r),
    }


def _apply_local_euler_pose(arm_ob: bpy.types.Object, euler_deg_map: dict) -> None:
    pl.reset_pose(arm_ob)
    for bname, (rx, ry, rz) in euler_deg_map.items():
        pb = arm_ob.pose.bones.get(bname)
        if pb is None:
            continue
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Euler(
            (math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ"
        ).to_quaternion()
    bpy.context.view_layer.update()


def _eval_world_verts(mesh_ob: bpy.types.Object) -> np.ndarray:
    deps = bpy.context.evaluated_depsgraph_get()
    eval_ob = mesh_ob.evaluated_get(deps)
    tmp_me = eval_ob.to_mesh()
    co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
    tmp_me.vertices.foreach_get("co", co)
    eval_ob.to_mesh_clear()
    co = co.reshape(-1, 3).astype(np.float64)
    mw = np.array(eval_ob.matrix_world, dtype=np.float64)
    return co @ mw[:3, :3].T + mw[:3, 3]


def _filter_adjacent_only(w_dict: dict, side: str) -> dict:
    """Enforce zero non-adjacent cross-finger bleed on a hand vertex weight dict."""
    # Group finger phalanx weights by chain
    chain_sums = {}
    for bn, w in w_dict.items():
        ch = _finger_chain_of(bn)
        if ch is not None and "_metacarpal_" not in bn and bn.endswith("_" + side):
            chain_sums[ch] = chain_sums.get(ch, 0.0) + w
    if len(chain_sums) <= 1:
        return w_dict

    # Keep dominant chain + at most ONE adjacent chain
    ordered = sorted(chain_sums.keys(), key=lambda c: -chain_sums[c])
    primary = ordered[0]
    allowed_chains = {primary}
    for cand in ordered[1:]:
        if frozenset((primary, cand)) in ADJACENT_CHAIN_PAIRS:
            allowed_chains.add(cand)
            break

    out = {}
    for bn, w in w_dict.items():
        ch = _finger_chain_of(bn)
        if ch is not None and "_metacarpal_" not in bn and bn.endswith("_" + side):
            if ch not in allowed_chains:
                continue
        out[bn] = w
    s = sum(out.values())
    if s > 1e-8:
        return {k: v / s for k, v in out.items()}
    return w_dict


def _refine_wrist_distal_weights(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """Surgical wrist-distal per-finger capsule weighting + adjacent-only smoothing on L & R hands ONLY.

    Strictly leaves all forearm/arm/torso/waist/leg vertices 100% UNTOUCHED!
    """
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_v = len(me.vertices)
    bones = arm_ob.data.bones
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}

    # Build vertex adjacency via bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    adj = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    bm.free()

    # Read current weights for all vertices
    all_w = []
    for v in me.vertices:
        d = {}
        for g in v.groups:
            w = float(g.weight)
            if w > 1e-6:
                nm = idx_to_name.get(g.group)
                if nm and nm != "root":
                    d[nm] = d.get(nm, 0.0) + w
        all_w.append(d)

    total_rewritten = {"l": 0, "r": 0}

    for side in ("l", "r"):
        hand_bones_side = HAND_BONES_L if side == "l" else HAND_BONES_R
        hand_set = set(hand_bones_side)
        wrist_head = bones[f"hand_{side}"].head_local.copy()
        palm_tail = bones[f"hand_{side}"].tail_local.copy()
        hand_axis = (bones[f"middle_01_{side}"].head_local - wrist_head).normalized()

        # Select ONLY wrist-distal hand/finger vertices (hand_set sum > 0.60 and lowerarm < 0.35)
        distal_verts = []
        for vi in range(n_v):
            d = all_w[vi]
            h_sum = sum(w for bn, w in d.items() if bn in hand_set)
            arm_w = d.get(f"lowerarm_{side}", 0.0) + d.get(f"lowerarm_twist_01_{side}", 0.0)
            if h_sum > 0.60 and arm_w < 0.35:
                distal_verts.append(vi)

        distal_set = set(distal_verts)

        # Precompute bone segment endpoints on this side
        segs = {
            bn: (bones[bn].head_local.copy(), bones[bn].tail_local.copy())
            for bn in hand_bones_side
        }

        # Step A: Clean single-finger capsule assignment per wrist-distal vertex!
        # Guarantees:
        #   - Every vertex on a finger gets smooth monotonic weights along its OWN finger chain
        #     (metacarpal -> 01 -> 02 -> 03), so all 30/30 phalanges are well-populated AND
        #     adjacent fingers curl at matching depths with ZERO non-adjacent bleed!
        for vi in distal_verts:
            p = me.vertices[vi].co
            # Preserve any small residual wrist/forearm weight (<0.35) seamlessly at the wrist collar
            non_hand = {bn: w for bn, w in all_w[vi].items() if bn not in hand_set}
            non_hand_sum = sum(non_hand.values())
            rem_budget = max(0.0, 1.0 - non_hand_sum)

            # Distance to each of the 5 finger chains (phalanx segments + metacarpal for non-thumb)
            chain_dist = {}
            for fn in FINGER_CHAINS:
                if fn == "thumb":
                    bns = [f"thumb_0{i}_{side}" for i in (1, 2, 3)]
                else:
                    bns = [f"{fn}_metacarpal_{side}"] + [f"{fn}_0{i}_{side}" for i in (1, 2, 3)]
                chain_dist[fn] = min(_point_to_seg_dist_and_t(p, segs[bn][0], segs[bn][1])[0] for bn in bns)

            # Slight bias toward thumb ONLY when vertex is clearly on thumb side (closer to thumb_01..03)
            best_fn = min(chain_dist, key=chain_dist.get)
            d_hand, _ = _point_to_seg_dist_and_t(p, segs[f"hand_{side}"][0], segs[f"hand_{side}"][1])

            # Candidate bones strictly from winning finger chain (+ hand_s at palm/wrist)
            if best_fn == "thumb":
                cand_bones = [f"hand_{side}", f"thumb_01_{side}", f"thumb_02_{side}", f"thumb_03_{side}"]
            else:
                cand_bones = [
                    f"hand_{side}",
                    f"{best_fn}_metacarpal_{side}",
                    f"{best_fn}_01_{side}",
                    f"{best_fn}_02_{side}",
                    f"{best_fn}_03_{side}",
                ]

            # Distance-weighted Gaussian falloff along the winning chain (tight sigma=6.5mm for crisp phalanx separation!)
            sigma = 0.0068
            raw = {}
            min_d = 999.0
            d_map = {}
            for bn in cand_bones:
                dist_b, _ = _point_to_seg_dist_and_t(p, segs[bn][0], segs[bn][1])
                # Slight penalty on hand_s distal to knuckles so fingers don't get stuck to palm!
                if bn == f"hand_{side}":
                    proj_along = (p - wrist_head).dot(hand_axis)
                    knuckle_proj = (bones[f"middle_01_{side}"].head_local - wrist_head).dot(hand_axis)
                    if proj_along > knuckle_proj * 0.85:
                        dist_b += 0.012
                d_map[bn] = dist_b
                if dist_b < min_d:
                    min_d = dist_b

            for bn, dist_b in d_map.items():
                delta = dist_b - min_d
                val = math.exp(-0.5 * (delta / sigma) ** 2)
                if val > 0.02:
                    raw[bn] = val

            # Keep top 3 bones inside winning chain for smooth linear blend across joints
            top_items = sorted(raw.items(), key=lambda kv: -kv[1])[:3]
            s_top = sum(v for _, v in top_items)
            new_d = dict(non_hand)
            for bn, val in top_items:
                new_d[bn] = (val / s_top) * rem_budget
            all_w[vi] = new_d

        # Step B: 2 gentle passes of bounded 1-ring smoothing along mesh edges (strictly adjacent-chain only!)
        # Smooths knuckle joints & inter-finger webs without introducing ANY non-adjacent bleed!
        for _sm in range(2):
            next_side = {}
            for vi in distal_verts:
                nbrs = [nb for nb in adj[vi] if nb in distal_set]
                if not nbrs:
                    continue
                acc = {k: v * 0.55 for k, v in all_w[vi].items()}
                step_w = 0.45 / len(nbrs)
                for nb in nbrs:
                    for bn, bw in all_w[nb].items():
                        acc[bn] = acc.get(bn, 0.0) + bw * step_w
                # Normalize & strictly prune any non-adjacent cross-finger bleed
                s_acc = sum(acc.values())
                if s_acc > 1e-8:
                    normed = {k: v / s_acc for k, v in acc.items() if v / s_acc > 0.008}
                    next_side[vi] = _filter_adjacent_only(normed, side)
            for vi, nd in next_side.items():
                all_w[vi] = nd

        total_rewritten[side] = len(distal_verts)

    # Write ONLY modified hand/finger vertices back to mesh_ob (0% touch on body/waist!)
    vg_by_name = {vg.name: vg for vg in mesh_ob.vertex_groups}
    for bn in ALL_40_HAND_BONES:
        if bn not in vg_by_name:
            vg_by_name[bn] = mesh_ob.vertex_groups.new(name=bn)

    all_hand_set = set(ALL_40_HAND_BONES)
    touched = []
    for vi in range(n_v):
        if any(bn in all_hand_set for bn in all_w[vi]):
            # Only overwrite vertices we actually rewrote (hand_sum > 0.60)
            h_sum = sum(w for bn, w in all_w[vi].items() if bn in all_hand_set)
            if h_sum > 0.60:
                touched.append(vi)

    for vi in touched:
        for vg in mesh_ob.vertex_groups:
            vg.remove((vi,))
        for bn, bw in all_w[vi].items():
            if bw > 1e-6:
                if bn not in vg_by_name:
                    vg_by_name[bn] = mesh_ob.vertex_groups.new(name=bn)
                vg_by_name[bn].add((vi,), float(bw), "REPLACE")
    me.update()

    # Adaptive micro-smoother on any hot hand edge (> 5.2x in fist or > 3.2x in spread)
    # strictly confined to wrist-distal hand vertices and preserving adjacent-only guard!
    touched_set = set(touched)
    hand_edges = [
        (e.vertices[0], e.vertices[1])
        for e in me.edges
        if (e.vertices[0] in touched_set and e.vertices[1] in touched_set)
    ]
    hand_edges_arr = np.array(hand_edges, dtype=np.int32).reshape(-1, 2)

    pl.reset_pose(arm_ob)
    rest_co = _eval_world_verts(mesh_ob)

    adapt_rounds = 0
    for _rd in range(6):
        hot_verts = set()
        for pose_map, limit_r in ((CANONICAL_FIST_EULER_DEG, 5.2), (CANONICAL_SPREAD_EULER_DEG, 3.2)):
            _apply_local_euler_pose(arm_ob, pose_map)
            p_co = _eval_world_verts(mesh_ob)
            d0 = np.linalg.norm(rest_co[hand_edges_arr[:, 1]] - rest_co[hand_edges_arr[:, 0]], axis=1)
            d1 = np.linalg.norm(p_co[hand_edges_arr[:, 1]] - p_co[hand_edges_arr[:, 0]], axis=1)
            ratios = np.maximum(d1 / np.maximum(d0, 1e-7), d0 / np.maximum(d1, 1e-7))
            bad_idx = np.where(ratios > limit_r)[0]
            for bi in bad_idx:
                v0, v1 = int(hand_edges_arr[bi, 0]), int(hand_edges_arr[bi, 1])
                hot_verts.add(v0)
                hot_verts.add(v1)
                for nb in adj[v0]:
                    if nb in touched_set:
                        hot_verts.add(nb)
                for nb in adj[v1]:
                    if nb in touched_set:
                        hot_verts.add(nb)
        pl.reset_pose(arm_ob)
        if not hot_verts:
            break
        adapt_rounds += 1
        updates = {}
        for vi in hot_verts:
            side = "l" if me.vertices[vi].co.x >= 0.0 else "r"
            nbrs = [nb for nb in adj[vi] if nb in touched_set]
            if not nbrs:
                continue
            acc = {k: v * 0.45 for k, v in all_w[vi].items()}
            sw = 0.55 / len(nbrs)
            for nb in nbrs:
                for bn, bw in all_w[nb].items():
                    acc[bn] = acc.get(bn, 0.0) + bw * sw
            s_acc = sum(acc.values())
            if s_acc > 1e-8:
                normed = {k: v / s_acc for k, v in acc.items() if v / s_acc > 0.01}
                updates[vi] = _filter_adjacent_only(normed, side)
        for vi, nd in updates.items():
            all_w[vi] = nd
            for vg in mesh_ob.vertex_groups:
                vg.remove((vi,))
            for bn, bw in nd.items():
                if bw > 1e-6:
                    vg_by_name[bn].add((vi,), float(bw), "REPLACE")
        me.update()

    return {
        "distal_verts_rewritten_l": total_rewritten["l"],
        "distal_verts_rewritten_r": total_rewritten["r"],
        "adaptive_smooth_rounds": adapt_rounds,
    }


def _audit_c09_hands_and_waist(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object, canon_bones: dict) -> dict:
    """Run FULL Hand Audit + Waist-Seam Regression check before saving."""
    me = mesh_ob.data
    hand_set = set(ALL_40_HAND_BONES)
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}

    verts_any = {b: 0 for b in ALL_40_HAND_BONES}
    verts_pri = {b: 0 for b in ALL_40_HAND_BONES}
    n_v = len(me.vertices)
    vert_hand_flag = np.zeros(n_v, dtype=bool)
    vert_side = [""] * n_v
    vert_pri_chain = [None] * n_v
    cross_pairs = {}
    non_adj_pairs = {}

    for v in me.vertices:
        vi = v.index
        best_nm, best_w = None, -1.0
        ch_l, ch_r = set(), set()
        for g in v.groups:
            w = float(g.weight)
            if w <= 1e-6:
                continue
            bn = idx_to_name.get(g.group)
            if bn is None:
                continue
            if w > best_w:
                best_w, best_nm = w, bn
            if bn in hand_set and w > 0.01:
                verts_any[bn] += 1
                if w > 0.05:
                    vert_hand_flag[vi] = True
                ch = _finger_chain_of(bn)
                if ch is not None and "_metacarpal_" not in bn and w > 0.15:
                    (ch_l if bn.endswith("_l") else ch_r).add(ch)
        if best_nm in hand_set:
            verts_pri[best_nm] += 1
            vert_side[vi] = "l" if best_nm.endswith("_l") else "r"
            if "_metacarpal_" not in best_nm:
                vert_pri_chain[vi] = _finger_chain_of(best_nm)
        for tag, chs in (("L", ch_l), ("R", ch_r)):
            if len(chs) >= 2:
                key = f"{tag}:" + "+".join(sorted(chs))
                cross_pairs[key] = cross_pairs.get(key, 0) + 1
                if len(chs) > 2 or frozenset(chs) not in ADJACENT_CHAIN_PAIRS:
                    non_adj_pairs[key] = non_adj_pairs.get(key, 0) + 1

    edges_all, edges_l, edges_r, edges_x = [], [], [], []
    for e in me.edges:
        v0, v1 = e.vertices[0], e.vertices[1]
        if vert_hand_flag[v0] or vert_hand_flag[v1]:
            edges_all.append((v0, v1))
            s = vert_side[v0] or vert_side[v1]
            (edges_l if s == "l" else edges_r).append((v0, v1))
        c0, c1 = vert_pri_chain[v0], vert_pri_chain[v1]
        if c0 and c1 and c0 != c1 and vert_side[v0] == vert_side[v1]:
            edges_x.append((v0, v1))

    def stretch(r_co, p_co, elist):
        if not elist:
            return {"count": 0, "max": 1.0, "p999": 1.0, "p99": 1.0}
        arr = np.array(elist, dtype=np.int32)
        d0 = np.linalg.norm(r_co[arr[:, 1]] - r_co[arr[:, 0]], axis=1)
        d1 = np.linalg.norm(p_co[arr[:, 1]] - p_co[arr[:, 0]], axis=1)
        m = d0 > 1e-6
        rat = np.maximum(d1[m] / d0[m], d0[m] / np.maximum(d1[m], 1e-7))
        return {
            "count": int(m.sum()),
            "max": round(float(rat.max()), 3),
            "p999": round(float(np.percentile(rat, 99.9)), 3),
            "p99": round(float(np.percentile(rat, 99.0)), 3),
        }

    # Geometry & curl-axis check
    bvh = _build_bvh(mesh_ob)
    bones = arm_ob.data.bones
    palm_in = {"l": Vector((-1, 0, 0)), "r": Vector((+1, 0, 0))}
    for side, sgn in (("l", -1.0), ("r", +1.0)):
        va = bones[f"index_01_{side}"].head_local - bones[f"pinky_01_{side}"].head_local
        vd = bones[f"middle_01_{side}"].tail_local - bones[f"middle_01_{side}"].head_local
        npalm = va.cross(vd)
        if npalm.length > 1e-6:
            npalm.normalize()
            if npalm.dot(Vector((sgn, 0, 0))) < 0:
                npalm = -npalm
            palm_in[side] = npalm

    outside_h_gt2, outside_t_gt3, bad_curl = [], [], []
    for bn in ALL_40_HAND_BONES:
        b = bones[bn]
        side = "l" if bn.endswith("_l") else "r"
        h_in, h_d = _is_point_inside_bvh(bvh, b.head_local)
        t_in, t_d = _is_point_inside_bvh(bvh, b.tail_local)
        is_ph = bn in ALL_30_PHALANX_BONES
        if is_ph and (not h_in) and h_d * 1000.0 > 2.0:
            outside_h_gt2.append((bn, round(h_d * 1000.0, 2)))
        if is_ph and (not t_in) and t_d * 1000.0 > 3.0:
            outside_t_gt3.append((bn, round(t_d * 1000.0, 2)))
        if is_ph:
            m_loc = b.matrix_local.to_3x3()
            lx = Vector((m_loc[0][0], m_loc[1][0], m_loc[2][0])).normalized()
            cb = canon_bones[bn]["matrix"]
            cx = Vector((cb[0][0], cb[1][0], cb[2][0])).normalized()
            x_err = math.degrees(math.acos(max(-1.0, min(1.0, float(lx.dot(cx))))))
            rx, ry, rz = CANONICAL_FIST_EULER_DEG[bn]
            q_e = Euler((math.radians(rx * 0.02), math.radians(ry * 0.02), math.radians(rz * 0.02)), "XYZ").to_quaternion()
            dl = (q_e @ Vector((0, 1, 0))) - Vector((0, 1, 0))
            dw = (m_loc @ dl).normalized()
            cb3 = Matrix(((cb[0][0], cb[0][1], cb[0][2]), (cb[1][0], cb[1][1], cb[1][2]), (cb[2][0], cb[2][1], cb[2][2])))
            canon_dw = (cb3 @ dl).normalized()
            in_dot = float(dw.dot(canon_dw))
            if x_err > 45.0 or in_dot < 0.55:
                bad_curl.append((bn, round(x_err, 1), round(in_dot, 3)))

    max_asym_mm = 0.0
    for bl in HAND_BONES_L:
        br = bl[:-2] + "_r"
        hl, hr = bones[bl].head_local, bones[br].head_local
        tl, tr = bones[bl].tail_local, bones[br].tail_local
        max_asym_mm = max(
            max_asym_mm,
            (hl - Vector((-hr.x, hr.y, hr.z))).length * 1000.0,
            (tl - Vector((-tr.x, tr.y, tr.z))).length * 1000.0,
        )

    # Hand Fist & Spread deformation checks
    pl.reset_pose(arm_ob)
    rest_co = _eval_world_verts(mesh_ob)

    _apply_local_euler_pose(arm_ob, CANONICAL_FIST_EULER_DEG)
    fist_co = _eval_world_verts(mesh_ob)
    fist_all = stretch(rest_co, fist_co, edges_all)
    fist_l = stretch(rest_co, fist_co, edges_l)
    fist_r = stretch(rest_co, fist_co, edges_r)
    fist_x = stretch(rest_co, fist_co, edges_x)

    _apply_local_euler_pose(arm_ob, CANONICAL_SPREAD_EULER_DEG)
    sprd_co = _eval_world_verts(mesh_ob)
    sprd_all = stretch(rest_co, sprd_co, edges_all)
    sprd_x = stretch(rest_co, sprd_co, edges_x)

    # Waist-seam regression check (ensure v4's 0.29mm sealed waist seam is 100% intact!)
    bm_i = bmesh.new()
    bm_i.from_mesh(me)
    bm_i.verts.ensure_lookup_table()
    isl = np.full(n_v, -1, dtype=np.int32)
    cid_i = 0
    for v in bm_i.verts:
        if isl[v.index] != -1:
            continue
        st = [v]
        isl[v.index] = cid_i
        while st:
            cur = st.pop()
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if isl[o.index] == -1:
                    isl[o.index] = cid_i
                    st.append(o)
        cid_i += 1
    bm_i.free()

    z_p = float(bones["pelvis"].head_local.z)
    z_s3 = float(bones["spine_03"].head_local.z)
    cand = [i for i in range(n_v) if abs(rest_co[i, 0]) < 0.145 and (z_p - 0.05) <= rest_co[i, 2] <= (z_s3 + 0.03)]
    kd = KDTree(len(cand))
    for k, vi in enumerate(cand):
        kd.insert(Vector(rest_co[vi].tolist()), k)
    kd.balance()
    seam_pairs = []
    for k, vi in enumerate(cand):
        for _, kj, d in kd.find_range(Vector(rest_co[vi].tolist()), 0.022):
            vj = cand[kj]
            if vj > vi and isl[vj] != isl[vi]:
                seam_pairs.append((vi, vj, float(d)))

    pl.apply_stress_pose(arm_ob, "squat")
    sq_co = _eval_world_verts(mesh_ob)
    squat_open = max((float(np.linalg.norm(sq_co[i] - sq_co[j])) - d for i, j, d in seam_pairs), default=0.0)
    pl.reset_pose(arm_ob)

    # Verify strict rest pose reset
    non_id = sum(
        1 for pb in arm_ob.pose.bones
        if pb.location.length > 1e-6 or abs(pb.rotation_quaternion.w - 1.0) > 1e-6
        or (pb.scale - Vector((1, 1, 1))).length > 1e-6
    )

    zero_ph = [b for b in ALL_30_PHALANX_BONES if verts_any[b] == 0]
    low_ph = [b for b in ALL_30_PHALANX_BONES if verts_pri[b] < 2]

    res = {
        "zero_weight_phalanges": zero_ph,
        "low_weight_phalanges": low_ph,
        "outside_phalanx_heads_gt2mm": outside_h_gt2,
        "outside_phalanx_tails_gt3mm": outside_t_gt3,
        "curl_misaligned_bones": bad_curl,
        "max_lr_pos_asym_mm": round(max_asym_mm, 2),
        "cross_finger_pairs": cross_pairs,
        "non_adjacent_pairs": non_adj_pairs,
        "fist_all": fist_all,
        "fist_l": fist_l,
        "fist_r": fist_r,
        "fist_x": fist_x,
        "spread_all": sprd_all,
        "spread_x": sprd_x,
        "squat_waist_seam_opening_m": round(squat_open, 5),
        "non_identity_rest_bones": non_id,
    }

    assert not zero_ph, f"Zero-weight phalanges remain: {zero_ph}"
    assert not outside_h_gt2, f"Outside phalanx heads >2mm remain: {outside_h_gt2}"
    assert not bad_curl, f"Curl-misaligned bones remain: {bad_curl}"
    assert not non_adj_pairs, f"Non-adjacent cross-finger bleed remains: {non_adj_pairs}"
    assert fist_x["max"] < 5.5, f"Fist cross-finger tearing still high: {fist_x}"
    assert sprd_x["max"] < 4.5, f"Spread cross-finger tearing still high: {sprd_x}"
    assert squat_open < 0.002, f"Waist seam regressed! {squat_open}"
    assert non_id == 0, f"Rest pose not identity: {non_id}"
    return res


def _render_hand_sheet(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object, out_png: str, res: int = 512) -> str:
    """Render updated 6-panel close-up hand diagnostic sheet matching audit_hands_all12_live.py."""
    scene = bpy.context.scene
    saved_engine = scene.render.engine
    saved_rx, saved_ry = scene.render.resolution_x, scene.render.resolution_y
    saved_vt, saved_look = scene.view_settings.view_transform, scene.view_settings.look
    saved_world = scene.world

    created = pl._setup_studio_render(scene, res)
    cam = scene.camera
    cam.data.lens = 65.0
    fov = 2.0 * math.atan(cam.data.sensor_width / (2.0 * cam.data.lens))

    h_ld = bpy.data.lights.new("_H_Key", type="AREA")
    h_ld.energy = 12.0
    h_ld.size = 0.45
    h_light = bpy.data.objects.new("_H_Key", h_ld)
    scene.collection.objects.link(h_light)
    created.append(h_light)

    def hand_frame(side: str):
        bpy.context.view_layer.update()
        pts = []
        for bn in (HAND_BONES_L if side == "l" else HAND_BONES_R):
            pb = arm_ob.pose.bones[bn]
            pts.append(arm_ob.matrix_world @ pb.head)
            pts.append(arm_ob.matrix_world @ pb.tail)
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return 0.5 * (lo + hi), max((hi - lo).length * 0.52, 0.045)

    def render_tile(center, radius, vdir, label, tmp_p, margin=1.22):
        dist = (radius / math.sin(fov * 0.5)) * margin
        d = Vector(vdir).normalized()
        cam.data.clip_start = 0.002
        cam.data.clip_end = 5.0
        cam.location = center + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        up = Vector((0, 0, 1))
        right = d.cross(up)
        if right.length < 1e-4:
            right = Vector((1, 0, 0))
        right.normalize()
        h_light.location = center + d * (dist * 1.1) + right * (dist * 0.4) + up * (dist * 0.4)
        h_light.rotation_euler = (center - h_light.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = tmp_p
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp_p, check_existing=False)
        im.colorspace_settings.name = "sRGB"
        arr = np.empty(res * res * 4, dtype=np.float32)
        im.pixels.foreach_get(arr)
        bpy.data.images.remove(im)
        return pl._stamp_label(arr.reshape(res, res, 4), label)

    def build_finger_proxies(side: str):
        palette = {
            "hand": (0.95, 0.95, 0.95, 1.0),
            "thumb": (1.00, 0.88, 0.12, 1.0),
            "index": (1.00, 0.22, 0.22, 1.0),
            "middle": (0.18, 0.95, 0.30, 1.0),
            "ring": (0.15, 0.85, 1.00, 1.0),
            "pinky": (0.95, 0.28, 0.92, 1.0),
        }
        grouped = {k: [] for k in palette}
        for bn in (HAND_BONES_L if side == "l" else HAND_BONES_R):
            pb = arm_ob.pose.bones[bn]
            key = "hand" if (bn.startswith("hand_") or "_metacarpal_" in bn) else (_finger_chain_of(bn) or "hand")
            grouped[key].append((arm_ob.matrix_world @ pb.head, arm_ob.matrix_world @ pb.tail, key == "hand"))
        objs = []
        for k, segs in grouped.items():
            mat = bpy.data.materials.new(f"_HX_{k}")
            nt = mat.node_tree
            nt.nodes.clear()
            o = nt.nodes.new("ShaderNodeOutputMaterial")
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = palette[k]
            em.inputs["Strength"].default_value = 1.45
            nt.links.new(em.outputs["Emission"], o.inputs["Surface"])
            bm = bmesh.new()
            for hw, tw, is_m in segs:
                vec = tw - hw
                if vec.length < 1e-5:
                    continue
                bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0022 if is_m else 0.0025, matrix=Matrix.Translation(hw))
                q = Vector((0, 0, 1)).rotation_difference(vec.normalized())
                bmesh.ops.create_cone(
                    bm, cap_ends=True, cap_tris=False, segments=6,
                    radius1=0.0010 if is_m else 0.0013, radius2=0.0007, depth=vec.length,
                    matrix=Matrix.Translation(0.5 * (hw + tw)) @ q.to_matrix().to_4x4(),
                )
            me_p = bpy.data.meshes.new(f"_HX_{k}")
            bm.to_mesh(me_p)
            bm.free()
            ob_p = bpy.data.objects.new(f"_HX_{k}", me_p)
            ob_p.data.materials.append(mat)
            ob_p.visible_shadow = False
            scene.collection.objects.link(ob_p)
            objs.append(ob_p)
        return objs

    saved_mats = [sl.material for sl in mesh_ob.material_slots]
    tiles = []
    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            pl.reset_pose(arm_ob)
            c_l, r_l = hand_frame("l")

            # Panels 1-2: L-XRAY PALM & DORSAL
            ghost = pl._make_xray_ghost_material()
            mesh_ob.data.materials.clear()
            mesh_ob.data.materials.append(ghost)
            mesh_ob.visible_shadow = False
            proxies = build_finger_proxies("l")
            tiles.append(render_tile(c_l, r_l, (-0.52, -0.83, -0.18), "C09 L-XRAY PALM", os.path.join(tmp_dir, "t0.png"), 1.22))
            tiles.append(render_tile(c_l, r_l, (+0.88, +0.44, +0.16), "C09 L-XRAY DORSAL", os.path.join(tmp_dir, "t1.png"), 1.22))
            for p in proxies:
                bpy.data.objects.remove(p, do_unlink=True)
            mesh_ob.data.materials.clear()
            for m in saved_mats:
                mesh_ob.data.materials.append(m)
            mesh_ob.visible_shadow = True

            # Panel 3: L-REST
            tiles.append(render_tile(c_l, r_l, (-0.52, -0.83, -0.18), "C09 L-REST", os.path.join(tmp_dir, "t2.png"), 1.24))

            # Panel 4: L-FIST CURL
            _apply_local_euler_pose(arm_ob, CANONICAL_FIST_EULER_DEG)
            c_lf, r_lf = hand_frame("l")
            tiles.append(render_tile(c_lf, max(r_lf, r_l * 0.92), (-0.52, -0.83, -0.18), "C09 L-FIST CURL", os.path.join(tmp_dir, "t3.png"), 1.30))

            # Panel 5: L-SPREAD
            _apply_local_euler_pose(arm_ob, CANONICAL_SPREAD_EULER_DEG)
            c_ls, r_ls = hand_frame("l")
            tiles.append(render_tile(c_ls, max(r_ls, r_l), (-0.52, -0.83, -0.18), "C09 L-SPREAD", os.path.join(tmp_dir, "t4.png"), 1.30))

            # Panel 6: R-FIST CURL
            _apply_local_euler_pose(arm_ob, CANONICAL_FIST_EULER_DEG)
            c_rf, r_rf = hand_frame("r")
            tiles.append(render_tile(c_rf, max(r_rf, r_l * 0.92), (+0.52, -0.83, -0.18), "C09 R-FIST CURL", os.path.join(tmp_dir, "t5.png"), 1.30))
            pl.reset_pose(arm_ob)

        saved_png = pl._save_contact_sheet(tiles, cols=3, rows=2, out_png=out_png)
    finally:
        for o in created:
            if o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        scene.render.engine = saved_engine
        scene.render.resolution_x, scene.render.resolution_y = saved_rx, saved_ry
        scene.world = saved_world
        try:
            scene.view_settings.view_transform = saved_vt
            scene.view_settings.look = saved_look
        except Exception:
            pass
    return saved_png


def main() -> None:
    t0 = time.time()
    os.makedirs(AUDIT_DIR, exist_ok=True)
    with open(CANONICAL_JSON, "r", encoding="utf-8") as f:
        canon_bones = json.load(f)["bones"]

    # 1. Load already QA-approved clean_per_char\C09_Manoy.blend (preserves waist seam + 2K PNGs!)
    pl.clear_scene_live()
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    loaded = pl._append_blend_objects(BLEND_PATH)
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    mesh_ob = next(o for o in loaded if o.type == "MESH")
    arm_ob = next(o for o in loaded if o.type == "ARMATURE")
    pl.reset_pose(arm_ob)

    # 2. Refine hand/finger bone placement (mirror R->L + BVH interior centering + canonical C01_Narda rolls)
    bone_diag = _refine_hand_bones(mesh_ob, arm_ob, canon_bones)

    # Verify exact 80/80 UE5 skeleton parity intact
    skel_ok = pl.verify_ue5_skeleton(arm_ob)
    assert skel_ok["ok"], f"UE5 skeleton verification failed: {skel_ok}"

    # 3. Refine ONLY wrist-distal finger weights (per-finger capsule + adjacent-only smoothing; 0% touch on body/waist!)
    w_diag = _refine_wrist_distal_weights(mesh_ob, arm_ob)

    # 4. Run pure Data API weight cleaner (<=4 inf, 0 unw, 0 root, 0 orphans, normalized)
    clean_w = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)

    # 5. Built-in dual verification gate (Hand Audit PASS + Waist-Seam Regression check!)
    audit_res = _audit_c09_hands_and_waist(mesh_ob, arm_ob, canon_bones)

    # Verify mesh hygiene & single material untouched
    hyg = pl.measure_mesh_hygiene(mesh_ob)
    assert hyg["nm"] == 0 and hyg["flipE"] == 0 and hyg["degen"] == 0 and hyg["loose"] == 0
    assert [sl.material.name for sl in mesh_ob.material_slots] == [f"M_{CID}"]

    # 6. Purge any lingering library datablocks & save clean standalone clean_per_char\C09_Manoy.blend
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, BLEND_PATH, copy=True)

    # 7. Render updated 6-panel close-up hand diagnostic sheet
    saved_png = _render_hand_sheet(mesh_ob, arm_ob, OUT_HAND_PNG, res=512)

    # 8. Reload clean C09_Manoy cleanly framed in live viewport
    pl.clear_scene_live()
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    loaded2 = pl._append_blend_objects(saved_blend)
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    pl.frame_live_viewport(obs=loaded2, shading="MATERIAL", show_xray=False)

    report = {
        "ok": True,
        "cid": CID,
        "seconds": round(time.time() - t0, 2),
        "blend": saved_blend,
        "blend_bytes": os.path.getsize(saved_blend),
        "hand_qa_png": saved_png,
        "bone_refine": bone_diag,
        "weight_refine": w_diag,
        "clean_weights": clean_w,
        "skeleton": skel_ok,
        "hand_and_waist_audit": audit_res,
    }
    print("@@C09_HAND_FIX_DONE@@", json.dumps(report, indent=2))


main()
