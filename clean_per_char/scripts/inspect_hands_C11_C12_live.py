"""Read-only live Blender MCP hand geometry inspector for C11_Pamela and C12_Domeng.

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\inspect_hands_C11_C12_live.py").read())

Extracts exact 3D hand vertex clouds (left hand +X, since meshes are symmetric) and slices along
the forearm->fingertip axis and anterior-posterior Y axis so we can place all 19 thumb/index/middle/
ring/pinky bones dead-center inside every actual sculpted finger lobe on C11_Pamela and C12_Domeng.
"""

import importlib
import json
import os
import sys
import bpy
import numpy as np
from mathutils import Vector

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\932acfd2-1a01-47cd-a6e0-e3058333c331"
OUT_JSON = os.path.join(BRAIN_DIR, "hands_geometry_C11_C12.json")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)

results = {}

for cid in ("C11_Pamela", "C12_Domeng"):
    blend_path = os.path.join(CLEAN_DIR, f"{cid}.blend")
    pl.clear_scene_live()
    loaded = pl._append_blend_objects(blend_path)
    mesh_ob = next(o for o in loaded if o.type == "MESH")
    arm_ob = next(o for o in loaded if o.type == "ARMATURE")
    bpy.context.view_layer.update()

    # Read world verts
    me = mesh_ob.data
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    pts = co.reshape(-1, 3).astype(np.float64)
    mw = np.array(mesh_ob.matrix_world, dtype=np.float64)
    pts = pts @ mw[:3, :3].T + mw[:3, 3]

    # Current wrist / elbow / arm direction on Left (+X)
    el_l = np.array(arm_ob.matrix_world @ arm_ob.data.bones["lowerarm_l"].head_local, dtype=np.float64)
    wr_l = np.array(arm_ob.matrix_world @ arm_ob.data.bones["hand_l"].head_local, dtype=np.float64)
    arm_dir = wr_l - el_l
    arm_dir = arm_dir / np.linalg.norm(arm_dir)

    # Extract all vertices distal to wrist - 1.5cm on Left (+X) side
    rel = pts - wr_l
    u_along = rel @ arm_dir
    hand_mask = (pts[:, 0] > wr_l[0] - 0.025) & (u_along >= -0.015) & (pts[:, 2] >= 0.30) & (pts[:, 2] <= 0.60)
    h_pts = pts[hand_mask]
    h_u = u_along[hand_mask]

    # Build orthonormal hand basis: u = arm_dir (wrist->tip), v_fwd = anterior (-Y orth), w_dors = dorsal (+X/+Z)
    fwd_raw = np.array([0.0, -1.0, 0.0])
    v_fwd = fwd_raw - np.dot(fwd_raw, arm_dir) * arm_dir
    v_fwd = v_fwd / np.linalg.norm(v_fwd)
    w_dors = np.cross(v_fwd, arm_dir)
    if w_dors[0] < 0:
        w_dors = -w_dors
    w_dors = w_dors / np.linalg.norm(w_dors)

    h_v = (h_pts - wr_l) @ v_fwd   # + = toward thumb/index (-Y), - = toward pinky (+Y)
    h_w = (h_pts - wr_l) @ w_dors  # + = dorsal (back of hand), - = palm (inside)

    # 1. Slices along u (from -0.01 to max u) to find exact wrist, thumb split, knuckle line, fingertip reach
    u_max = float(h_u.max())
    u_slices = []
    u_edges = np.linspace(-0.010, u_max + 0.001, 18)
    for i in range(len(u_edges) - 1):
        ua, ub = float(u_edges[i]), float(u_edges[i + 1])
        m = (h_u >= ua) & (h_u < ub)
        if m.sum() == 0:
            continue
        sp = h_pts[m]
        sv = h_v[m]
        sw = h_w[m]
        u_slices.append({
            "u": round(0.5 * (ua + ub), 4),
            "n": int(m.sum()),
            "v_min": round(float(sv.min()), 4),
            "v_max": round(float(sv.max()), 4),
            "v_span": round(float(sv.max() - sv.min()), 4),
            "w_min": round(float(sw.min()), 4),
            "w_max": round(float(sw.max()), 4),
            "w_mid": round(float(0.5 * (sw.min() + sw.max())), 4),
            "x_range": [round(float(sp[:, 0].min()), 4), round(float(sp[:, 0].max()), 4)],
            "y_range": [round(float(sp[:, 1].min()), 4), round(float(sp[:, 1].max()), 4)],
            "z_range": [round(float(sp[:, 2].min()), 4), round(float(sp[:, 2].max()), 4)],
        })

    # 2. Fine strips along v_fwd (from pinky -v to thumb +v) for distal hand (u > 0.012)
    #    This directly reveals EVERY sculpted finger lobe & the thumb peak!
    distal_m = h_u >= 0.012
    dv = h_v[distal_m]
    du = h_u[distal_m]
    dw = h_w[distal_m]
    dpts = h_pts[distal_m]
    v_bins = []
    v_edges = np.linspace(float(dv.min()), float(dv.max()) + 1e-5, 25)
    for i in range(len(v_edges) - 1):
        va, vb = float(v_edges[i]), float(v_edges[i + 1])
        m = (dv >= va) & (dv < vb)
        if m.sum() == 0:
            continue
        idx_tip = int(np.argmax(du[m]))
        tip_pt = dpts[m][idx_tip]
        # Mid-finger center at 65% of max u in this v-strip
        u_hi = float(du[m].max())
        mid_m = m & (du >= u_hi * 0.55) & (du <= u_hi * 0.85)
        mid_pt = dpts[mid_m].mean(axis=0) if mid_m.sum() > 0 else dpts[m].mean(axis=0)
        knk_m = m & (du >= u_hi * 0.30) & (du <= u_hi * 0.55)
        knk_pt = dpts[knk_m].mean(axis=0) if knk_m.sum() > 0 else dpts[m].mean(axis=0)
        v_bins.append({
            "v": round(0.5 * (va + vb), 4),
            "n": int(m.sum()),
            "u_max": round(u_hi, 4),
            "w_mid": round(float(0.5 * (dw[m].min() + dw[m].max())), 4),
            "w_span": round(float(dw[m].max() - dw[m].min()), 4),
            "knk_pt": [round(float(x), 4) for x in knk_pt],
            "mid_pt": [round(float(x), 4) for x in mid_pt],
            "tip_pt": [round(float(x), 4) for x in tip_pt],
        })

    # 3. Also check R-hand symmetry of the mesh vertices themselves!
    r_mask = (pts[:, 0] < -(wr_l[0] - 0.025)) & (pts[:, 2] >= 0.30) & (pts[:, 2] <= 0.60)
    r_pts = pts[r_mask]

    results[cid] = {
        "hand_vert_count_l": int(len(h_pts)),
        "hand_vert_count_r": int(len(r_pts)),
        "elbow_l": [round(float(x), 5) for x in el_l],
        "wrist_l": [round(float(x), 5) for x in wr_l],
        "arm_dir": [round(float(x), 5) for x in arm_dir],
        "v_fwd": [round(float(x), 5) for x in v_fwd],
        "w_dors": [round(float(x), 5) for x in w_dors],
        "u_max": round(u_max, 5),
        "hand_bbox_l_min": [round(float(x), 4) for x in h_pts.min(axis=0)],
        "hand_bbox_l_max": [round(float(x), 4) for x in h_pts.max(axis=0)],
        "hand_bbox_r_min": [round(float(x), 4) for x in r_pts.min(axis=0)],
        "hand_bbox_r_max": [round(float(x), 4) for x in r_pts.max(axis=0)],
        "u_slices": u_slices,
        "v_bins": v_bins,
    }

os.makedirs(BRAIN_DIR, exist_ok=True)
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("@@HAND_INSPECT_C11_C12_DONE@@", OUT_JSON)
for cid, r in results.items():
    print(f"=== {cid}: L_verts={r['hand_vert_count_l']} R_verts={r['hand_vert_count_r']} u_max={r['u_max']} bboxL={r['hand_bbox_l_min']}..{r['hand_bbox_l_max']} ===")
