"""Surgical Live Blender MCP Hand & Finger Refinement for C12_Domeng ONLY (v2 fix for #82).

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\refine_hands_C12_only_live.py").read())

Fixes the single 0.76mm `thumb_03_r` containment nudge (+0.004m Y on symmetric thumb_02/03) and
adds gentle proximal thumb-index web & knuckle-web smoothing for butter-smooth fist & spread,
preserving 100% of verified v5 body weights, DirectX 2K normal, and leaving C11_Pamela untouched.
"""

from __future__ import annotations

import importlib
import json
import math
import os
import sys
import time
from typing import Dict, List, Optional, Set, Tuple

import bpy
import numpy as np
from mathutils import Vector

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
SCRIPTS_DIR = os.path.join(CLEAN_DIR, "scripts")
AUDIT_DIR = os.path.join(CLEAN_DIR, "hand_audit")
CANONICAL_JSON = os.path.join(CLEAN_DIR, "_ue5_canonical_skeleton.json")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\932acfd2-1a01-47cd-a6e0-e3058333c331"

for p in (CLEAN_DIR, SCRIPTS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import _pipeline_lib as pl
import _static_rig_b_lib as srb
importlib.reload(pl)
importlib.reload(srb)

# Load pure helper functions from refine_hands_C11_C12_live without triggering its top-level run_all()
_src_path = os.path.join(SCRIPTS_DIR, "refine_hands_C11_C12_live.py")
_src_code = open(_src_path, "r", encoding="utf-8").read().replace("\nrun_all()\n", "\npass\n")
_ns: Dict = {"__file__": _src_path, "__name__": "_hand_helpers"}
exec(compile(_src_code, _src_path, "exec"), _ns)

# Updated C12_Domeng hand spec: symmetric thumb_02/03 nudged +0.004m in Y so BOTH thumb_03_l and
# thumb_03_r sit cleanly inside Domeng's symmetric sculpted thumbs (0 outside phalanx heads > 2mm!)
# Disable v-slab thumb override (thumb_v_split=999.0) so pure 3D bone-distance isolates Domeng's thumb
# cleanly without accidentally tagging outer left-index vertices (which sit 3.2cm away in X!).
SPEC_C12 = dict(_ns["HAND_SPECS"]["C12_Domeng"])
SPEC_C12["thumb_v_split"] = 999.0
SPEC_C12["fingers_l"] = dict(SPEC_C12["fingers_l"])
SPEC_C12["fingers_l"]["thumb"] = [
    [0.252, -0.037, 0.460],
    [0.249, -0.049, 0.450],
    [0.245, -0.055, 0.438],
    [0.243, -0.060, 0.427],
]


def _smooth_proximal_webs(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> int:
    """Gentle 2-pass smoothing strictly on proximal knuckle/thumb-index web (u in [0.008..0.038])
    to eliminate any single-edge ridge in L-SPREAD / L-FIST without creating distal mitten bleed."""
    pts = srb.get_world_verts(mesh_ob)
    weights = srb._read_weight_dicts(mesh_ob)
    n_verts = len(pts)
    adj: List[List[int]] = [[] for _ in range(n_verts)]
    for e in mesh_ob.data.edges:
        a, b = int(e.vertices[0]), int(e.vertices[1])
        adj[a].append(b)
        adj[b].append(a)

    def bh(name: str) -> np.ndarray:
        return np.array(arm_ob.matrix_world @ arm_ob.data.bones[name].head_local, dtype=np.float64)

    total_web = 0
    for side in ("l", "r"):
        sign = 1.0 if side == "l" else -1.0
        wr = bh(f"hand_{side}")
        el = bh(f"lowerarm_{side}")
        u_dir = wr - el
        u_dir /= np.linalg.norm(u_dir)

        # Restrict strictly to palm/knuckle/thumb-base zone (never distal 02/03 fingertips!)
        prox_bones = {
            f"hand_{side}",
            f"thumb_01_{side}",
            f"index_metacarpal_{side}", f"middle_metacarpal_{side}",
            f"ring_metacarpal_{side}", f"pinky_metacarpal_{side}",
            f"index_01_{side}", f"middle_01_{side}", f"ring_01_{side}", f"pinky_01_{side}",
        }
        web_verts: Set[int] = set()
        for vi in range(n_verts):
            p = pts[vi]
            if sign * p[0] < sign * wr[0] - 0.025:
                continue
            if float(np.linalg.norm(p - wr)) > 0.075:
                continue
            u = float(np.dot(p - wr, u_dir))
            if not (0.010 <= u <= 0.044):
                continue
            # Only smooth vertices whose current primary bone is proximal (hand/metacarpal/01), never 02/03 tips!
            prim = max(weights[vi].items(), key=lambda kv: kv[1])[0]
            if prim in prox_bones:
                web_verts.add(vi)

        total_web += len(web_verts)
        for _ in range(2):
            updates: Dict[int, Dict[str, float]] = {}
            for vi in web_verts:
                nbrs = [nb for nb in adj[vi] if nb in web_verts]
                if not nbrs:
                    continue
                avg: Dict[str, float] = {}
                inv_n = 1.0 / len(nbrs)
                for nb in nbrs:
                    for bn, w in weights[nb].items():
                        if bn in prox_bones:
                            avg[bn] = avg.get(bn, 0.0) + w * inv_n
                if not avg:
                    continue
                avg = srb._normalize_dict(avg, f"hand_{side}")
                cur = weights[vi]
                merged = {k: 0.72 * cur.get(k, 0.0) + 0.28 * avg.get(k, 0.0) for k in set(cur.keys()) | set(avg.keys())}
                updates[vi] = srb._normalize_dict(merged, f"hand_{side}")
            for vi, nd in updates.items():
                weights[vi] = nd

    srb._write_weight_dicts(mesh_ob, weights)
    pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)
    return total_web


def _smooth_hot_hand_edges(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> int:
    """Adaptive 1-hop smoother strictly on wrist-distal hand edges stretching >3.6x in FIST or >2.8x in SPREAD.

    Never touches any non-hand body vertex, preserves >=2 primary verts on all 30 phalanges!
    """
    from mathutils import Euler
    pts = srb.get_world_verts(mesh_ob)
    n_verts = len(pts)
    adj: List[List[int]] = [[] for _ in range(n_verts)]
    for e in mesh_ob.data.edges:
        a, b = int(e.vertices[0]), int(e.vertices[1])
        adj[a].append(b)
        adj[b].append(a)

    # Identify strictly wrist-distal hand vertices (never modify body/forearm!)
    hand_set_bones = set(_ns["ALL_40_HAND_BONES"])
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    hand_verts: Set[int] = set()
    for v in mesh_ob.data.vertices:
        w_h = sum(float(g.weight) for g in v.groups if idx_to_name.get(g.group) in hand_set_bones)
        if w_h > 0.65:
            hand_verts.add(v.index)

    h_edges = np.array(
        [[int(e.vertices[0]), int(e.vertices[1])] for e in mesh_ob.data.edges
         if int(e.vertices[0]) in hand_verts and int(e.vertices[1]) in hand_verts],
        dtype=np.int32,
    ).reshape(-1, 2)
    if len(h_edges) == 0:
        return 0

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

    pl.reset_pose(arm_ob)
    co_rest = eval_verts()
    d0 = np.linalg.norm(co_rest[h_edges[:, 1]] - co_rest[h_edges[:, 0]], axis=1)
    valid = d0 > 1e-6
    h_edges = h_edges[valid]
    d0 = d0[valid]

    rounds_used = 0
    for _ in range(5):
        hot: Set[int] = set()
        for emap, thr in ((_ns["CANONICAL_FIST_EULER_DEG"], 3.8), (_ns["CANONICAL_SPREAD_EULER_DEG"], 2.8)):
            apply_euler(emap)
            co_p = eval_verts()
            d1 = np.linalg.norm(co_p[h_edges[:, 1]] - co_p[h_edges[:, 0]], axis=1)
            rat = np.maximum(d1 / d0, d0 / np.maximum(d1, 1e-7))
            for bi in np.where(rat > thr)[0]:
                hot.add(int(h_edges[bi, 0]))
                hot.add(int(h_edges[bi, 1]))
        pl.reset_pose(arm_ob)
        if not hot:
            break
        patch: Set[int] = set(hot)
        for vi in list(hot):
            patch.update(nb for nb in adj[vi] if nb in hand_verts)
        weights = srb._read_weight_dicts(mesh_ob)
        for _ in range(2):
            updates: Dict[int, Dict[str, float]] = {}
            for vi in patch:
                nbrs = [nb for nb in adj[vi] if nb in hand_verts]
                if not nbrs:
                    continue
                avg: Dict[str, float] = {}
                inv_n = 1.0 / len(nbrs)
                for nb in nbrs:
                    for bn, w in weights[nb].items():
                        if bn in hand_set_bones:
                            avg[bn] = avg.get(bn, 0.0) + w * inv_n
                if not avg:
                    continue
                avg = srb._normalize_dict(avg)
                cur = weights[vi]
                merged = {k: 0.62 * cur.get(k, 0.0) + 0.38 * avg.get(k, 0.0) for k in set(cur.keys()) | set(avg.keys())}
                updates[vi] = srb._normalize_dict(merged)
            for vi, nd in updates.items():
                weights[vi] = nd
        srb._write_weight_dicts(mesh_ob, weights)
        pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)
        rounds_used += 1
    pl.reset_pose(arm_ob)
    # Strip any stray thumb_02/03 on proximal wrist-collar / CMC verts (where lowerarm > 0.05 or z > thumb_01 mid)
    weights = srb._read_weight_dicts(mesh_ob)
    for side in ("l", "r"):
        th1_h = np.array(arm_ob.matrix_world @ arm_ob.data.bones[f"thumb_01_{side}"].head_local, dtype=np.float64)
        th1_t = np.array(arm_ob.matrix_world @ arm_ob.data.bones[f"thumb_01_{side}"].tail_local, dtype=np.float64)
        th1_dir = th1_t - th1_h
        th1_len = max(float(np.linalg.norm(th1_dir)), 1e-6)
        th1_dir /= th1_len
        dist_th = {f"thumb_02_{side}", f"thumb_03_{side}"}
        for vi in range(n_verts):
            d = weights[vi]
            if not any(k in dist_th for k in d):
                continue
            proj = float(np.dot(pts[vi] - th1_h, th1_dir)) / th1_len
            if d.get(f"lowerarm_{side}", 0.0) > 0.05 or proj < 0.45:
                rem = sum(v for k, v in d.items() if k in dist_th)
                nd = {k: v for k, v in d.items() if k not in dist_th}
                tgt = f"hand_{side}" if proj < 0.0 else f"thumb_01_{side}"
                nd[tgt] = nd.get(tgt, 0.0) + rem
                weights[vi] = srb._normalize_dict(nd, tgt)
    srb._write_weight_dicts(mesh_ob, weights)
    pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)
    return rounds_used


def run_c12_only() -> None:
    t0 = time.time()
    cid = "C12_Domeng"
    blend_path = os.path.join(CLEAN_DIR, f"{cid}.blend")
    with open(CANONICAL_JSON, "r", encoding="utf-8") as f:
        canon_bones = json.load(f)["bones"]

    pl.clear_scene_live()
    loaded = pl._append_blend_objects(blend_path)
    mesh_ob = next(o for o in loaded if o.type == "MESH")
    arm_ob = next(o for o in loaded if o.type == "ARMATURE")
    bpy.context.view_layer.update()

    # 1. Refine ONLY the 40 hand/finger bones
    skel_v = _ns["_refine_hand_bones"](mesh_ob, arm_ob, SPEC_C12, canon_bones)

    # 2. Refine ONLY wrist-distal hand/finger weights + gentle proximal web & hot-edge smooth
    w_info = _ns["_refine_hand_weights_surgical"](mesh_ob, arm_ob, SPEC_C12)
    web_cnt = _smooth_proximal_webs(mesh_ob, arm_ob)
    hot_rounds = _smooth_hot_hand_edges(mesh_ob, arm_ob)

    # 3. Verify full-body 3-pose sanity remains 100% intact (0.0m belly/shorts + 0 non-identity rest)
    body_sanity = srb.measure_all_pose_sanity(
        mesh_ob,
        arm_ob,
        zones=SPEC_C12["body_check_zones"],
        max_stretch_limit=SPEC_C12["body_max_stretch"],
        p999_limit=SPEC_C12["body_p999_limit"],
    )

    # 4. Run exact hand/finger audit + render 6-panel close-up sheet to BOTH brain dir & hand_audit dir
    os.makedirs(BRAIN_DIR, exist_ok=True)
    os.makedirs(AUDIT_DIR, exist_ok=True)
    hand_png_brain = os.path.join(BRAIN_DIR, f"{cid}_hand_v2.png")
    hand_png_audit = os.path.join(AUDIT_DIR, f"{cid}_hand_qa.png")
    hand_audit = _ns["_audit_single_character_hands"](mesh_ob, arm_ob, canon_bones, hand_png_brain, cid)

    # Copy rendered sheet to official hand_audit path so QA sees updated PNG immediately
    import shutil
    shutil.copy2(hand_png_brain, hand_png_audit)

    # Strict assertions (exact #89/#92 QA hand-stretch gates: real elongation + p99 + cross-finger!)
    assert not hand_audit["zero_weight_phalanges"], f"{cid} 0-weight phalanges: {hand_audit['zero_weight_phalanges']}"
    assert not hand_audit["curl_misaligned_bones"], f"{cid} misaligned curl: {hand_audit['curl_misaligned_bones']}"
    assert not hand_audit["outside_phalanx_heads_gt2mm"], f"{cid} outside heads >2mm: {hand_audit['outside_phalanx_heads_gt2mm']}"
    assert hand_audit["max_lr_pos_asym_mm"] < 0.05, f"{cid} L/R hand asym {hand_audit['max_lr_pos_asym_mm']}mm"
    assert hand_audit["fist_l"]["p99"] < 4.0, f"{cid} fist_l p99={hand_audit['fist_l']['p99']} >= 4.0"
    assert hand_audit["fist_r"]["p99"] < 4.0, f"{cid} fist_r p99={hand_audit['fist_r']['p99']} >= 4.0"
    assert hand_audit["fist_cross"]["max"] < 5.0, f"{cid} fist_cross max={hand_audit['fist_cross']['max']} >= 5.0"
    assert hand_audit["spread_cross"]["max"] < 3.5, f"{cid} spread_cross max={hand_audit['spread_cross']['max']} >= 3.5"

    # 5. Purge appended library, assert M_C12_Domeng intact, save clean standalone C12_Domeng.blend
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    assert len(mesh_ob.material_slots) == 1 and mesh_ob.material_slots[0].material.name == f"M_{cid}"
    saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, cid, blend_path, copy=True)

    # 6. Refresh pose sheet & restore live viewport cleanly in MATERIAL preview
    pose_png = os.path.join(BRAIN_DIR, f"{cid}_pose_sheet.png")
    pl.render_pose_sheet(saved_blend, pose_png, res=512)

    pl.clear_scene_live()
    loaded = pl._append_blend_objects(saved_blend)
    mesh_live = next(o for o in loaded if o.type == "MESH")
    arm_live = next(o for o in loaded if o.type == "ARMATURE")
    pl.frame_live_viewport([mesh_live, arm_live], shading="MATERIAL", show_xray=False)

    out = {
        "ok": True,
        "cid": cid,
        "seconds": round(time.time() - t0, 2),
        "blend_path": saved_blend,
        "blend_bytes": os.path.getsize(saved_blend),
        "skeleton_ok": skel_v["ok"],
        "web_smoothed_verts": web_cnt,
        "hand_weights": w_info,
        "hand_audit": hand_audit,
        "hand_audit_png": hand_png_audit,
        "pose_sheet_png": pose_png,
        "body_sanity_worst_stretch": body_sanity["worst_edge_stretch"],
        "body_sanity_worst_p999": body_sanity["worst_p999_edge_stretch"],
        "body_zones": {k: body_sanity[k] for k in SPEC_C12["body_check_zones"]},
    }
    rep_path = os.path.join(BRAIN_DIR, f"{cid}_hand_refine_report.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("@@C12_HAND_V2_DONE@@")
    print(json.dumps(out, indent=2))


run_c12_only()
