"""Shared static-to-UE5 rigging, landmark measurement, mirrored-roll fitting & surgical weight polish helper.

Owned by static-rigger-b (for C11_Pamela and C12_Domeng).
Safe for live Blender 5.3 MCP sessions (never calls read_factory_settings or open_mainfile).
"""

from __future__ import annotations

import json
import math
import os
import tempfile
from typing import Dict, List, Optional, Set, Tuple

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import _pipeline_lib as pl


BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\932acfd2-1a01-47cd-a6e0-e3058333c331"

ARM_BONES_L = {
    "clavicle_l", "upperarm_l", "upperarm_twist_01_l", "upperarm_twist_02_l",
    "lowerarm_l", "lowerarm_twist_01_l", "lowerarm_twist_02_l", "hand_l",
    "thumb_01_l", "thumb_02_l", "thumb_03_l",
    "index_metacarpal_l", "index_01_l", "index_02_l", "index_03_l",
    "middle_metacarpal_l", "middle_01_l", "middle_02_l", "middle_03_l",
    "ring_metacarpal_l", "ring_01_l", "ring_02_l", "ring_03_l",
    "pinky_metacarpal_l", "pinky_01_l", "pinky_02_l", "pinky_03_l",
}
ARM_BONES_R = {b[:-2] + "_r" for b in ARM_BONES_L}
ARM_NO_CLAV_L = ARM_BONES_L - {"clavicle_l"}
ARM_NO_CLAV_R = ARM_BONES_R - {"clavicle_r"}
ARM_ALL_NO_CLAV = ARM_NO_CLAV_L | ARM_NO_CLAV_R

FINGER_BONES_L = {
    "thumb_01_l", "thumb_02_l", "thumb_03_l",
    "index_metacarpal_l", "index_01_l", "index_02_l", "index_03_l",
    "middle_metacarpal_l", "middle_01_l", "middle_02_l", "middle_03_l",
    "ring_metacarpal_l", "ring_01_l", "ring_02_l", "ring_03_l",
    "pinky_metacarpal_l", "pinky_01_l", "pinky_02_l", "pinky_03_l",
}
FINGER_BONES_R = {b[:-2] + "_r" for b in FINGER_BONES_L}

LEG_BONES_L = {
    "thigh_l", "thigh_twist_01_l", "thigh_twist_02_l",
    "calf_l", "calf_twist_01_l", "calf_twist_02_l",
    "foot_l", "ball_l",
}
LEG_BONES_R = {b[:-2] + "_r" for b in LEG_BONES_L}

TWIST_BONES = {
    "upperarm_twist_01_l", "upperarm_twist_02_l",
    "lowerarm_twist_01_l", "lowerarm_twist_02_l",
    "upperarm_twist_01_r", "upperarm_twist_02_r",
    "lowerarm_twist_01_r", "lowerarm_twist_02_r",
    "thigh_twist_01_l", "thigh_twist_02_l",
    "calf_twist_01_l", "calf_twist_02_l",
    "thigh_twist_01_r", "thigh_twist_02_r",
    "calf_twist_01_r", "calf_twist_02_r",
}


def get_world_verts(mesh_ob: bpy.types.Object) -> np.ndarray:
    """Return [N, 3] float64 world coordinates of mesh_ob vertices."""
    bpy.context.view_layer.update()
    me = mesh_ob.data
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    mw = np.array(mesh_ob.matrix_world, dtype=np.float64)
    return co @ mw[:3, :3].T + mw[:3, 3]


def detect_and_fix_facing(mesh_ob: bpy.types.Object, force_flip_z: Optional[bool] = None) -> Dict:
    """Verify static character faces -Y (toes pointing toward -Y); rotate 180 deg Z if facing +Y."""
    pts = get_world_verts(mesh_ob)
    z_min, z_max = float(pts[:, 2].min()), float(pts[:, 2].max())
    h = max(z_max - z_min, 1e-6)

    foot_mask = (pts[:, 2] >= z_min + 0.005 * h) & (pts[:, 2] <= z_min + 0.075 * h)
    ankle_mask = (pts[:, 2] >= z_min + 0.09 * h) & (pts[:, 2] <= z_min + 0.145 * h)
    foot_pts = pts[foot_mask]
    ankle_pts = pts[ankle_mask]

    y_ankle = float(np.median(ankle_pts[:, 1])) if len(ankle_pts) > 0 else 0.0
    if len(foot_pts) > 0:
        y_foot_min = float(np.percentile(foot_pts[:, 1], 2))
        y_foot_max = float(np.percentile(foot_pts[:, 1], 98))
    else:
        y_foot_min, y_foot_max = -0.05, 0.05

    fwd_neg_y = y_ankle - y_foot_min
    fwd_pos_y = y_foot_max - y_ankle
    detected_facing = "-Y" if fwd_neg_y >= fwd_pos_y else "+Y"

    do_flip = force_flip_z if force_flip_z is not None else (fwd_pos_y > fwd_neg_y * 1.15)
    flipped = False
    if do_flip:
        me = mesh_ob.data
        for v in me.vertices:
            v.co.x = -v.co.x
            v.co.y = -v.co.y
        me.update()
        pl.ground_and_center(mesh_ob, arm_ob=None)
        flipped = True

    return {
        "y_ankle": round(y_ankle, 5),
        "y_foot_min": round(y_foot_min, 5),
        "y_foot_max": round(y_foot_max, 5),
        "fwd_neg_y": round(fwd_neg_y, 5),
        "fwd_pos_y": round(fwd_pos_y, 5),
        "detected_facing_before": detected_facing,
        "flipped_180_z": flipped,
    }


def inspect_islands(mesh_ob: bpy.types.Object) -> List[Dict]:
    """Return all connected vertex islands sorted largest-first with bbox and center."""
    pl._ensure_object_mode()
    bm = bmesh.new()
    bm.from_mesh(mesh_ob.data)
    bm.verts.ensure_lookup_table()
    mw = mesh_ob.matrix_world

    visited = set()
    islands = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        v_indices = []
        pts = []
        while stack:
            cur = stack.pop()
            v_indices.append(cur.index)
            pts.append(mw @ cur.co)
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o.index not in visited:
                    visited.add(o.index)
                    stack.append(o)
        arr = np.array([[p.x, p.y, p.z] for p in pts], dtype=np.float64)
        lo = arr.min(axis=0)
        hi = arr.max(axis=0)
        ctr = arr.mean(axis=0)
        islands.append({
            "verts": len(v_indices),
            "min": [round(float(x), 4) for x in lo],
            "max": [round(float(x), 4) for x in hi],
            "center": [round(float(x), 4) for x in ctr],
            "vert_indices": v_indices,
        })
    bm.free()
    islands.sort(key=lambda d: d["verts"], reverse=True)
    return islands


def analyze_mesh_landmarks(mesh_ob: bpy.types.Object) -> Dict:
    """Measure cross-sections along Z, arm tubes along |X|, leg tubes along Z, and connected islands."""
    pts = get_world_verts(mesh_ob)
    lo = pts.min(axis=0)
    hi = pts.max(axis=0)
    h = float(hi[2] - lo[2])

    # 1. Z slices (every 2% of height)
    z_slices = []
    n_bins = 50
    for i in range(n_bins):
        f0 = i / n_bins
        f1 = (i + 1) / n_bins
        z0 = lo[2] + f0 * h
        z1 = lo[2] + f1 * h
        zm = 0.5 * (z0 + z1)
        m = (pts[:, 2] >= z0) & (pts[:, 2] < z1 + (1e-5 if i == n_bins - 1 else 0.0))
        sl = pts[m]
        if len(sl) == 0:
            continue
        l_pts = sl[sl[:, 0] > 0.004]
        r_pts = sl[sl[:, 0] < -0.004]
        l_xmin = float(l_pts[:, 0].min()) if len(l_pts) > 3 else 0.0
        r_xmax = float(r_pts[:, 0].max()) if len(r_pts) > 3 else 0.0
        center_gap = max(0.0, l_xmin - r_xmax) if (len(l_pts) > 3 and len(r_pts) > 3) else 0.0
        z_slices.append({
            "pct": round(100.0 * (f0 + f1) * 0.5, 1),
            "z": round(float(zm), 4),
            "n": int(len(sl)),
            "x_min": round(float(sl[:, 0].min()), 4),
            "x_max": round(float(sl[:, 0].max()), 4),
            "w": round(float(sl[:, 0].max() - sl[:, 0].min()), 4),
            "y_min": round(float(sl[:, 1].min()), 4),
            "y_max": round(float(sl[:, 1].max()), 4),
            "y_mid": round(float(np.median(sl[:, 1])), 4),
            "gap": round(float(center_gap), 4),
            "l_xmid": round(float(np.median(l_pts[:, 0])), 4) if len(l_pts) > 3 else None,
            "r_xmid": round(float(np.median(r_pts[:, 0])), 4) if len(r_pts) > 3 else None,
            "l_ymid": round(float(np.median(l_pts[:, 1])), 4) if len(l_pts) > 3 else None,
            "r_ymid": round(float(np.median(r_pts[:, 1])), 4) if len(r_pts) > 3 else None,
        })

    # 2. Neck detection: narrowest X-width in 68%..84% H
    neck_candidates = [s for s in z_slices if 68.0 <= s["pct"] <= 84.0]
    neck_slice = min(neck_candidates, key=lambda s: s["w"]) if neck_candidates else {"z": 0.76 * h, "w": 0.1 * h, "y_mid": 0.0}
    neck_z = float(neck_slice["z"])

    # 3. Torso half-width estimate right below armpits / waist (50%..64% H, using inner X points near chest)
    # Track arm tube outward along +X (Left) and -X (Right) in Z in [0.25*H, neck_z]
    max_abs_x = max(abs(float(lo[0])), abs(float(hi[0])))
    arm_profile_l = []
    arm_profile_r = []
    arm_z_lo = 0.25 * h
    arm_z_hi = neck_z + 0.02 * h
    x_edges = np.linspace(0.08 * h, max_abs_x, 22)
    for k in range(len(x_edges) - 1):
        xa, xb = float(x_edges[k]), float(x_edges[k + 1])
        xm = 0.5 * (xa + xb)
        ml = (pts[:, 0] >= xa) & (pts[:, 0] < xb) & (pts[:, 2] >= arm_z_lo) & (pts[:, 2] <= arm_z_hi)
        mr = (pts[:, 0] <= -xa) & (pts[:, 0] > -xb) & (pts[:, 2] >= arm_z_lo) & (pts[:, 2] <= arm_z_hi)
        if ml.sum() >= 5:
            p = pts[ml]
            arm_profile_l.append({
                "x": round(xm, 4),
                "n": int(len(p)),
                "z_med": round(float(np.median(p[:, 2])), 4),
                "z_min": round(float(p[:, 2].min()), 4),
                "z_max": round(float(p[:, 2].max()), 4),
                "z_span": round(float(p[:, 2].max() - p[:, 2].min()), 4),
                "y_med": round(float(np.median(p[:, 1])), 4),
                "y_min": round(float(p[:, 1].min()), 4),
                "y_max": round(float(p[:, 1].max()), 4),
            })
        if mr.sum() >= 5:
            p = pts[mr]
            arm_profile_r.append({
                "x": round(-xm, 4),
                "n": int(len(p)),
                "z_med": round(float(np.median(p[:, 2])), 4),
                "z_min": round(float(p[:, 2].min()), 4),
                "z_max": round(float(p[:, 2].max()), 4),
                "z_span": round(float(p[:, 2].max() - p[:, 2].min()), 4),
                "y_med": round(float(np.median(p[:, 1])), 4),
                "y_min": round(float(p[:, 1].min()), 4),
                "y_max": round(float(p[:, 1].max()), 4),
            })

    # 4. Leg profile along Z in [0.0, 0.55*H]
    leg_profile = []
    z_leg_edges = np.linspace(0.0, 0.56 * h, 29)
    for k in range(len(z_leg_edges) - 1):
        za, zb = float(z_leg_edges[k]), float(z_leg_edges[k + 1])
        zm = 0.5 * (za + zb)
        ml = (pts[:, 2] >= za) & (pts[:, 2] < zb) & (pts[:, 0] > 0.005)
        mr = (pts[:, 2] >= za) & (pts[:, 2] < zb) & (pts[:, 0] < -0.005)
        pl_pts = pts[ml]
        pr_pts = pts[mr]
        if len(pl_pts) >= 5 and len(pr_pts) >= 5:
            gap = float(pl_pts[:, 0].min() - pr_pts[:, 0].max())
            leg_profile.append({
                "z": round(zm, 4),
                "gap": round(gap, 4),
                "lx_med": round(float(np.median(pl_pts[:, 0])), 4),
                "lx_span": round(float(pl_pts[:, 0].max() - pl_pts[:, 0].min()), 4),
                "ly_med": round(float(np.median(pl_pts[:, 1])), 4),
                "ly_min": round(float(pl_pts[:, 1].min()), 4),
                "ly_max": round(float(pl_pts[:, 1].max()), 4),
                "rx_med": round(float(np.median(pr_pts[:, 0])), 4),
                "ry_med": round(float(np.median(pr_pts[:, 1])), 4),
            })

    islands_full = inspect_islands(mesh_ob)
    islands_summary = [
        {"idx": i, "verts": d["verts"], "min": d["min"], "max": d["max"], "center": d["center"]}
        for i, d in enumerate(islands_full[:25])
    ]

    return {
        "height": round(h, 5),
        "bbox_min": [round(float(x), 5) for x in lo],
        "bbox_max": [round(float(x), 5) for x in hi],
        "neck_z_est": round(neck_z, 4),
        "neck_w_est": round(float(neck_slice["w"]), 4),
        "island_count": len(islands_full),
        "islands": islands_summary,
        "z_slices": z_slices,
        "arm_profile_l": arm_profile_l,
        "arm_profile_r": arm_profile_r,
        "leg_profile": leg_profile,
    }


def estimate_default_landmarks(mesh_ob: bpy.types.Object, analysis: Dict) -> Dict:
    """Derive a strong initial 80-bone UE5 landmark set directly from measured mesh cross-sections."""
    pts = get_world_verts(mesh_ob)
    h = float(analysis["height"])
    neck_z = float(analysis["neck_z_est"])

    def center_y_at_z(z_val: float, x_lim: float, band: float = 0.025) -> float:
        m = (np.abs(pts[:, 2] - z_val) <= band * h) & (np.abs(pts[:, 0]) <= x_lim)
        if m.sum() >= 5:
            return float(np.median(pts[m, 1]))
        m2 = np.abs(pts[:, 2] - z_val) <= band * h * 2.0
        return float(np.median(pts[m2, 1])) if m2.sum() > 0 else 0.0

    # Torso / head Y centerlines
    torso_xlim = max(0.08 * h, float(analysis["neck_w_est"]) * 0.75)
    head_y = center_y_at_z(0.5 * (neck_z + h), 0.14 * h, band=0.05)
    neck_y = center_y_at_z(neck_z, torso_xlim, band=0.02)
    chest_z = neck_z - 0.08 * h
    chest_y = center_y_at_z(chest_z, torso_xlim, band=0.03)

    # Detect highest Z with clean gap between L and R legs (crotch or skirt hem)
    split_legs = [r for r in analysis["leg_profile"] if r["gap"] > 0.008 * h and r["z"] > 0.05 * h]
    crotch_or_hem_z = max((r["z"] for r in split_legs), default=0.42 * h)

    # Pelvis Z: at least 0.48*H (or crotch + 0.06*H), capped at 0.56*H
    pelvis_z = min(max(crotch_or_hem_z + 0.07 * h, 0.49 * h), 0.56 * h)
    pelvis_y = center_y_at_z(pelvis_z, torso_xlim * 1.2, band=0.03)
    waist_z = 0.5 * (pelvis_z + chest_z)
    waist_y = center_y_at_z(waist_z, torso_xlim * 1.1, band=0.03)

    # Ankle: narrowest leg slice in [0.05*H, 0.14*H]
    ankle_cands = [r for r in analysis["leg_profile"] if 0.05 * h <= r["z"] <= 0.14 * h]
    ankle_row = min(ankle_cands, key=lambda r: r["lx_span"]) if ankle_cands else None
    ankle_z = float(ankle_row["z"]) if ankle_row else 0.07 * h
    ankle_x = 0.5 * (abs(ankle_row["lx_med"]) + abs(ankle_row["rx_med"])) if ankle_row else 0.085 * h
    ankle_y = 0.5 * (ankle_row["ly_med"] + ankle_row["ry_med"]) if ankle_row else 0.01 * h

    # Foot / ball / toe from low Z slice [0.005*H, 0.05*H] on +X side
    foot_l_pts = pts[(pts[:, 2] >= 0.003 * h) & (pts[:, 2] <= 0.05 * h) & (pts[:, 0] > 0.01 * h)]
    if len(foot_l_pts) >= 10:
        toe_y = float(np.percentile(foot_l_pts[:, 1], 3))
        heel_y = float(np.percentile(foot_l_pts[:, 1], 97))
        foot_x_front = float(np.median(foot_l_pts[foot_l_pts[:, 1] <= toe_y + 0.04 * h, 0]))
    else:
        toe_y, heel_y, foot_x_front = ankle_y - 0.10 * h, ankle_y + 0.04 * h, ankle_x * 1.15
    ball_y = ankle_y + 0.65 * (toe_y - ankle_y)
    ball_x = ankle_x + 0.70 * (foot_x_front - ankle_x)
    ball_z = max(0.018 * h, ankle_z * 0.30)

    # Hip & Knee
    hip_z = pelvis_z - 0.03 * h
    knee_z = 0.52 * hip_z + 0.48 * ankle_z
    # Measure leg X/Y at knee_z (or highest visible split leg below hem if skirt covers knee!)
    knee_cands = [r for r in split_legs if abs(r["z"] - knee_z) <= 0.04 * h]
    if knee_cands:
        kr = min(knee_cands, key=lambda r: abs(r["z"] - knee_z))
        knee_x = 0.5 * (abs(kr["lx_med"]) + abs(kr["rx_med"]))
        knee_y = 0.5 * (kr["ly_med"] + kr["ry_med"]) - 0.006 * h
    else:
        # Interpolate cleanly from ankle upward if skirt covers knee
        knee_x = ankle_x * 0.85
        knee_y = 0.5 * (pelvis_y + ankle_y) - 0.008 * h

    hip_x = max(knee_x * 0.72, 0.048 * h)
    hip_y = pelvis_y

    # Arm tube extraction: isolate clean arm points where z_span is tube-like (< 0.14*H)
    arm_l = analysis["arm_profile_l"]
    arm_r = analysis["arm_profile_r"]
    # Average symmetric bins
    tube_bins = []
    for bl in arm_l:
        if bl["z_span"] < 0.14 * h and bl["n"] >= 8:
            # Find matching right bin
            br = min(arm_r, key=lambda r: abs(abs(r["x"]) - abs(bl["x"]))) if arm_r else None
            if br and abs(abs(br["x"]) - abs(bl["x"])) < 0.025 * h and br["z_span"] < 0.16 * h:
                z_m = 0.5 * (bl["z_med"] + br["z_med"])
                y_m = 0.5 * (bl["y_med"] + br["y_med"])
                span = 0.5 * (bl["z_span"] + br["z_span"])
            else:
                z_m, y_m, span = bl["z_med"], bl["y_med"], bl["z_span"]
            tube_bins.append((abs(bl["x"]), y_m, z_m, span))

    shoulder_z = neck_z - 0.038 * h
    if len(tube_bins) >= 4:
        # First clean arm tube bin is just outside shoulder/armpit; last is near fingertip
        x0, y0, z0, _ = tube_bins[0]
        x_tip, y_tip, z_tip, _ = tube_bins[-1]
        # Shoulder pivot slightly medial & slightly higher than first free-arm bin
        shoulder_x = max(x0 - 0.035 * h, float(analysis["neck_w_est"]) * 0.85, 0.08 * h)
        shoulder_z = min(max(z0 + 0.025 * h, neck_z - 0.055 * h), neck_z - 0.02 * h)
        shoulder_y = y0

        # Wrist: ~78% along tube from shoulder to fingertip
        wrist_x = shoulder_x + 0.78 * (x_tip - shoulder_x)
        # Find nearest tube bin to wrist_x
        wb = min(tube_bins, key=lambda t: abs(t[0] - wrist_x))
        wrist_x, wrist_y, wrist_z = wb[0], wb[1], wb[2]

        # Elbow: ~48% from shoulder to wrist, snapped to tube bin + slight +Y bend
        eb_target_x = 0.52 * shoulder_x + 0.48 * wrist_x
        eb = min(tube_bins, key=lambda t: abs(t[0] - eb_target_x))
        elbow_x, elbow_y, elbow_z = eb[0], eb[1] + 0.008 * h, eb[2]

        # Hand tip: furthest arm point in +X or lowest Z beyond wrist
        hand_pts = pts[(pts[:, 0] >= wrist_x - 0.01 * h) & (pts[:, 2] >= 0.25 * h) & (pts[:, 2] <= shoulder_z)]
        if len(hand_pts) >= 10:
            # Farthest point along arm direction from wrist
            arm_dir = Vector((wrist_x - elbow_x, wrist_y - elbow_y, wrist_z - elbow_z)).normalized()
            rel = hand_pts - np.array([wrist_x, wrist_y, wrist_z])
            proj = rel @ np.array([arm_dir.x, arm_dir.y, arm_dir.z])
            tip_idx = int(np.argmax(proj))
            tip_pt = hand_pts[tip_idx]
            # Pull fingertip slightly inside (90% of max reach)
            hand_tip = Vector((wrist_x, wrist_y, wrist_z)).lerp(Vector(tip_pt.tolist()), 0.88)
        else:
            arm_dir = Vector((wrist_x - elbow_x, wrist_y - elbow_y, wrist_z - elbow_z)).normalized()
            hand_tip = Vector((wrist_x, wrist_y, wrist_z)) + arm_dir * (0.085 * h)
    else:
        # Fallback proportional A-pose estimate
        shoulder_x = 0.095 * h
        shoulder_y = chest_y + 0.005 * h
        elbow_x, elbow_y, elbow_z = 0.175 * h, shoulder_y + 0.008 * h, shoulder_z - 0.11 * h
        wrist_x, wrist_y, wrist_z = 0.245 * h, shoulder_y - 0.012 * h, elbow_z - 0.09 * h
        arm_dir = Vector((wrist_x - elbow_x, wrist_y - elbow_y, wrist_z - elbow_z)).normalized()
        hand_tip = Vector((wrist_x, wrist_y, wrist_z)) + arm_dir * (0.085 * h)

    clavicle_x = max(0.022 * h, shoulder_x * 0.28)
    clavicle_y = 0.5 * (chest_y + shoulder_y)
    clavicle_z = shoulder_z + 0.014 * h

    # Spine points from pelvis to neck_01
    spine_05_z = neck_z - 0.025 * h
    head_base_z = neck_z + 0.055 * h
    head_top_z = min(h - 0.04 * h, head_base_z + 0.14 * h)

    return {
        "height": round(h, 5),
        "crotch_or_hem_z": round(crotch_or_hem_z, 4),
        "pelvis": [0.0, round(pelvis_y, 5), round(pelvis_z, 5)],
        "spine_01": [0.0, round(pelvis_y * 0.8 + waist_y * 0.2, 5), round(pelvis_z + 0.03 * h, 5)],
        "spine_05_head": [0.0, round(chest_y, 5), round(spine_05_z - 0.055 * h, 5)],
        "spine_05_tail": [0.0, round(0.5 * (chest_y + neck_y), 5), round(spine_05_z, 5)],
        "neck_01": [0.0, round(neck_y, 5), round(neck_z, 5)],
        "neck_02": [0.0, round(0.5 * (neck_y + head_y), 5), round(0.5 * (neck_z + head_base_z), 5)],
        "head_base": [0.0, round(head_y, 5), round(head_base_z, 5)],
        "head_top": [0.0, round(head_y, 5), round(head_top_z, 5)],
        "clavicle_l": [round(clavicle_x, 5), round(clavicle_y, 5), round(clavicle_z, 5)],
        "shoulder_l": [round(shoulder_x, 5), round(shoulder_y, 5), round(shoulder_z, 5)],
        "elbow_l": [round(elbow_x, 5), round(elbow_y, 5), round(elbow_z, 5)],
        "wrist_l": [round(wrist_x, 5), round(wrist_y, 5), round(wrist_z, 5)],
        "hand_tip_l": [round(float(hand_tip.x), 5), round(float(hand_tip.y), 5), round(float(hand_tip.z), 5)],
        "hip_l": [round(hip_x, 5), round(hip_y, 5), round(hip_z, 5)],
        "knee_l": [round(knee_x, 5), round(knee_y, 5), round(knee_z, 5)],
        "ankle_l": [round(ankle_x, 5), round(ankle_y, 5), round(ankle_z, 5)],
        "ball_l": [round(ball_x, 5), round(ball_y, 5), round(ball_z, 5)],
        "toe_l": [round(ball_x + 0.45 * (ball_x - ankle_x), 5), round(toe_y + 0.008 * h, 5), round(max(0.012 * h, ball_z * 0.8), 5)],
        "hand_width_scale": 1.0,
        "hand_thickness_offset_y": 0.0,
    }


def _set_bone(eb: bpy.types.EditBone, head: Vector, tail: Vector, z_hint: Vector) -> None:
    """Position an EditBone cleanly and align its roll to z_hint (ensuring non-zero length)."""
    vec = tail - head
    if vec.length < 1e-4:
        tail = head + Vector((0.0, 0.0, 0.01))
    eb.head = head.copy()
    eb.tail = tail.copy()
    # Align roll using z_hint orthogonalized against bone axis
    y_axis = (eb.tail - eb.head).normalized()
    z_proj = z_hint - y_axis * z_hint.dot(y_axis)
    if z_proj.length < 1e-4:
        fallback = Vector((0.0, 0.0, 1.0)) if abs(y_axis.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        z_proj = fallback - y_axis * fallback.dot(y_axis)
    eb.align_roll(z_proj.normalized())


def fit_ue5_skeleton_from_landmarks(
    arm_ob: bpy.types.Object,
    lm: Dict,
    canonical_json: str = pl.CANONICAL_SKELETON_JSON,
    clamp_mesh_ob: Optional[bpy.types.Object] = None,
) -> Dict:
    """Fit all 80 canonical UE5 bones to measured anatomical landmarks with exact L/R symmetry & mirrored rolls.

    If `clamp_mesh_ob` is provided, any `_l` finger joint that falls slightly outside the mesh surface
    is gently nudged inside the hand volume BEFORE exact L->R mirroring, ensuring 0 outside heads
    while maintaining 0.0 L/R symmetry error.
    """
    pl._ensure_object_mode()

    # Optional BVH for micro-clamping finger joints strictly inside hand mesh volume
    bvh = None
    inv_mw = None
    ray_dirs = [
        Vector((0.831, 0.371, 0.415)).normalized(),
        Vector((-0.712, 0.591, -0.379)).normalized(),
        Vector((0.289, -0.892, 0.348)).normalized(),
        Vector((-0.443, -0.278, 0.852)).normalized(),
        Vector((0.517, 0.742, -0.427)).normalized(),
        Vector((-0.629, -0.641, -0.440)).normalized(),
        Vector((0.173, 0.489, 0.855)).normalized(),
    ]
    if clamp_mesh_ob is not None:
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        bvh = BVHTree.FromObject(clamp_mesh_ob, deps)
        inv_mw = clamp_mesh_ob.matrix_world.inverted()

    def _pt_inside(pt_w: Vector) -> bool:
        if bvh is None:
            return True
        pt_l = inv_mw @ pt_w
        odd = 0
        for d in ray_dirs:
            orig = pt_l + d * 1e-5
            hits = 0
            for _ in range(16):
                loc, _, _, _ = bvh.ray_cast(orig, d)
                if loc is None:
                    break
                hits += 1
                orig = loc + d * 1e-4
            if hits % 2 == 1:
                odd += 1
        return odd >= 4

    def _clamp_inside_hand(pt_w: Vector, anchor_w: Vector) -> Vector:
        if bvh is None or _pt_inside(pt_w):
            return pt_w
        cur = pt_w.copy()
        # First try pulling toward interior anchor (palm center) in small increments
        for t in (0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84):
            cand = pt_w.lerp(anchor_w, t)
            if _pt_inside(cand):
                return cand
        # Fallback: project to nearest surface and step slightly inward toward anchor
        near_loc, near_n, _, _ = bvh.find_nearest(inv_mw @ cur)
        if near_loc is not None:
            near_w = clamp_mesh_ob.matrix_world @ near_loc
            inward = (anchor_w - near_w)
            if inward.length > 1e-5:
                inward.normalize()
                for step in (0.004, 0.008, 0.012):
                    cand = near_w + inward * step
                    if _pt_inside(cand):
                        return cand
        return pt_w.lerp(anchor_w, 0.5)

    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")

    ebones = arm_ob.data.edit_bones
    # Temporarily disconnect all bones so setting heads/tails never drags parent/child bones
    for eb in ebones:
        eb.use_connect = False

    def V(k: str) -> Vector:
        return Vector(lm[k])

    # ---- 1. Root ----
    eb_root = ebones["root"]
    eb_root.head = Vector((0.0, 0.0, 0.0))
    eb_root.tail = Vector((0.0, 0.25, 0.0))
    eb_root.roll = 0.0

    # ---- 2. Center Spine / Neck / Head (X = 0.0, Z_axis = (-1, 0, 0) matching UE5 canonical roll=-pi/2) ----
    spine_z = Vector((-1.0, 0.0, 0.0))
    pelvis_h = V("pelvis")
    s1_h = V("spine_01")
    s5_t = V("spine_05_tail")
    n1_h = V("neck_01")
    n2_h = V("neck_02")
    hd_h = V("head_base")
    hd_t = V("head_top")

    # Pelvis points up toward spine_02
    s_pts = [s1_h.lerp(s5_t, t) for t in (0.0, 0.16, 0.34, 0.52, 0.72, 1.0)]
    # Add slight natural lumbar/thoracic curve if spine_05_head specified
    if "spine_05_head" in lm:
        s5_h = V("spine_05_head")
        s_pts = [
            s1_h,
            s1_h.lerp(s5_h, 0.25),
            s1_h.lerp(s5_h, 0.50),
            s1_h.lerp(s5_h, 0.75),
            s5_h,
            s5_t,
        ]

    _set_bone(ebones["pelvis"], pelvis_h, s_pts[1], spine_z)
    _set_bone(ebones["spine_01"], s_pts[0], s_pts[1], spine_z)
    _set_bone(ebones["spine_02"], s_pts[1], s_pts[2], spine_z)
    _set_bone(ebones["spine_03"], s_pts[2], s_pts[3], spine_z)
    _set_bone(ebones["spine_04"], s_pts[3], s_pts[4], spine_z)
    _set_bone(ebones["spine_05"], s_pts[4], s_pts[5], spine_z)
    _set_bone(ebones["neck_01"], n1_h, n2_h, spine_z)
    _set_bone(ebones["neck_02"], n2_h, hd_h, spine_z)
    _set_bone(ebones["head"], hd_h, hd_t, spine_z)

    # ---- 3. Left Arm + Twist + 19 Hand/Finger Bones ----
    clav_h = V("clavicle_l")
    sh_l = V("shoulder_l")
    el_l = V("elbow_l")
    wr_l = V("wrist_l")
    ht_l = V("hand_tip_l")

    def arm_z_hint(h_pt: Vector, t_pt: Vector) -> Vector:
        # Local +X toward -Y (forward) -> Z = (-Y) x Y_bone
        y_b = (t_pt - h_pt).normalized()
        z_h = Vector((0.0, -1.0, 0.0)).cross(y_b)
        return z_h.normalized() if z_h.length > 1e-4 else Vector((0.0, 0.0, 1.0))

    _set_bone(ebones["clavicle_l"], clav_h, sh_l, arm_z_hint(clav_h, sh_l))
    _set_bone(ebones["upperarm_l"], sh_l, el_l, arm_z_hint(sh_l, el_l))
    _set_bone(ebones["upperarm_twist_01_l"], sh_l.lerp(el_l, 0.25), sh_l.lerp(el_l, 0.65), arm_z_hint(sh_l, el_l))
    _set_bone(ebones["upperarm_twist_02_l"], sh_l.lerp(el_l, 0.55), sh_l.lerp(el_l, 0.95), arm_z_hint(sh_l, el_l))

    _set_bone(ebones["lowerarm_l"], el_l, wr_l, arm_z_hint(el_l, wr_l))
    _set_bone(ebones["lowerarm_twist_02_l"], el_l.lerp(wr_l, 0.25), el_l.lerp(wr_l, 0.65), arm_z_hint(el_l, wr_l))
    _set_bone(ebones["lowerarm_twist_01_l"], el_l.lerp(wr_l, 0.55), el_l.lerp(wr_l, 0.95), arm_z_hint(el_l, wr_l))

    # Hand frame: axis_len = wrist -> hand_tip, axis_fwd = forward (-Y orthogonalized, toward thumb/index), axis_up = dorsal (+X/+Z)
    hand_vec = ht_l - wr_l
    hand_len = max(hand_vec.length, 0.045)
    h_dir = hand_vec.normalized()
    # Palm faces inward (-X/-Z), back of hand faces outward (+X/+Z); thumb is on anterior (-Y) edge
    h_fwd = Vector((0.0, -1.0, 0.0)) - h_dir * Vector((0.0, -1.0, 0.0)).dot(h_dir)
    if h_fwd.length < 1e-4:
        h_fwd = Vector((0.0, 0.0, 1.0))
    h_fwd.normalize()
    h_dorsal = h_fwd.cross(h_dir).normalized()  # points outward from back of left hand!
    if h_dorsal.x < 0:
        h_dorsal = -h_dorsal

    hand_w_scale = float(lm.get("hand_width_scale", 0.48))
    thumb_fwd_scale = float(lm.get("thumb_fwd_scale", hand_w_scale * 0.85))
    finger_curl = float(lm.get("finger_curl", 0.04))
    # Finger layout (strictly inside hand volume, proportional to hand_len)
    # Find deepest interior point along wr_l -> ht_l so all fingers fit cleanly inside thin/small hands
    deep_tip = ht_l.copy()
    if bvh is not None and not _pt_inside(deep_tip):
        for t in (0.90, 0.82, 0.74, 0.66, 0.58, 0.50):
            cand = wr_l.lerp(ht_l, t)
            if _pt_inside(cand):
                deep_tip = cand
                break
    eff_len = max((deep_tip - wr_l).length, 0.028)
    eff_dir = (deep_tip - wr_l).normalized()
    palm_anchor = _clamp_inside_hand(wr_l + eff_dir * (eff_len * 0.35), wr_l)
    palm_end = wr_l + eff_dir * (eff_len * 0.40)
    _set_bone(ebones["hand_l"], wr_l, palm_end, h_dorsal)

    # (name_prefix, lateral_fwd_offset_in_eff_len, meta_start_t, knuckle_t, tip_t)
    finger_specs = [
        ("index",  +0.14 * hand_w_scale, 0.14, 0.42, 0.88),
        ("middle", +0.03 * hand_w_scale, 0.14, 0.44, 0.94),
        ("ring",   -0.06 * hand_w_scale, 0.14, 0.42, 0.86),
        ("pinky",  -0.14 * hand_w_scale, 0.14, 0.40, 0.78),
    ]
    for prefix, fwd_off, t_meta, t_knuck, t_tip in finger_specs:
        p_meta = _clamp_inside_hand(wr_l + eff_dir * (eff_len * t_meta) + h_fwd * (eff_len * fwd_off * 0.45), palm_anchor)
        p_knuck = _clamp_inside_hand(wr_l + eff_dir * (eff_len * t_knuck) + h_fwd * (eff_len * fwd_off), palm_anchor)
        f_len = eff_len * (t_tip - t_knuck)
        p_j2 = _clamp_inside_hand(p_knuck + eff_dir * (f_len * 0.38) - h_dorsal * (f_len * finger_curl * 0.4), p_knuck)
        p_j3 = _clamp_inside_hand(p_knuck + eff_dir * (f_len * 0.70) - h_dorsal * (f_len * finger_curl * 0.8), p_j2)
        p_tip = _clamp_inside_hand(p_knuck + eff_dir * f_len - h_dorsal * (f_len * finger_curl), p_j3)
        # Ensure non-zero bone length without stepping outside the mesh
        if (p_knuck - p_meta).length < 0.0025:
            p_knuck = _clamp_inside_hand(p_meta + eff_dir * 0.004, palm_anchor)
        if (p_j2 - p_knuck).length < 0.0025:
            p_j2 = _clamp_inside_hand(p_knuck + eff_dir * 0.004, palm_anchor)
        if (p_j3 - p_j2).length < 0.0025:
            p_j3 = _clamp_inside_hand(p_j2 + eff_dir * 0.004, palm_anchor)
        if (p_tip - p_j3).length < 0.0025:
            p_tip = p_j3 + eff_dir * 0.004
        _set_bone(ebones[f"{prefix}_metacarpal_l"], p_meta, p_knuck, h_dorsal)
        _set_bone(ebones[f"{prefix}_01_l"], p_knuck, p_j2, h_dorsal)
        _set_bone(ebones[f"{prefix}_02_l"], p_j2, p_j3, h_dorsal)
        _set_bone(ebones[f"{prefix}_03_l"], p_j3, p_tip, h_dorsal)

    # Thumb on anterior (-Y / +h_fwd) side of palm
    th_1 = _clamp_inside_hand(wr_l + eff_dir * (eff_len * 0.14) + h_fwd * (eff_len * 0.14 * thumb_fwd_scale), palm_anchor)
    th_2 = _clamp_inside_hand(wr_l + eff_dir * (eff_len * 0.30) + h_fwd * (eff_len * 0.24 * thumb_fwd_scale) - h_dorsal * (eff_len * 0.02), th_1)
    th_3 = _clamp_inside_hand(wr_l + eff_dir * (eff_len * 0.46) + h_fwd * (eff_len * 0.30 * thumb_fwd_scale) - h_dorsal * (eff_len * 0.03), th_2)
    th_tip = _clamp_inside_hand(wr_l + eff_dir * (eff_len * 0.60) + h_fwd * (eff_len * 0.34 * thumb_fwd_scale) - h_dorsal * (eff_len * 0.04), th_3)
    if (th_2 - th_1).length < 0.0025:
        th_2 = _clamp_inside_hand(th_1 + (eff_dir * 0.8 + h_fwd * 0.6).normalized() * 0.004, palm_anchor)
    if (th_3 - th_2).length < 0.0025:
        th_3 = _clamp_inside_hand(th_2 + (eff_dir * 0.8 + h_fwd * 0.6).normalized() * 0.004, palm_anchor)
    if (th_tip - th_3).length < 0.0025:
        th_tip = th_3 + (eff_dir * 0.8 + h_fwd * 0.6).normalized() * 0.004
    th_z = (h_dorsal + h_fwd * 0.5).normalized()
    _set_bone(ebones["thumb_01_l"], th_1, th_2, th_z)
    _set_bone(ebones["thumb_02_l"], th_2, th_3, th_z)
    _set_bone(ebones["thumb_03_l"], th_3, th_tip, th_z)

    # ---- 4. Left Leg + Twist + Foot + Ball ----
    hip_l = V("hip_l")
    kn_l = V("knee_l")
    an_l = V("ankle_l")
    ba_l = V("ball_l")
    to_l = V("toe_l")

    def leg_z_hint(h_pt: Vector, t_pt: Vector) -> Vector:
        # Local +X forward (-Y) -> Z = (-Y) x Y_bone (points +X outward on left leg!)
        y_b = (t_pt - h_pt).normalized()
        z_h = Vector((0.0, -1.0, 0.0)).cross(y_b)
        return z_h.normalized() if z_h.length > 1e-4 else Vector((1.0, 0.0, 0.0))

    _set_bone(ebones["thigh_l"], hip_l, kn_l, leg_z_hint(hip_l, kn_l))
    _set_bone(ebones["thigh_twist_01_l"], hip_l.lerp(kn_l, 0.25), hip_l.lerp(kn_l, 0.65), leg_z_hint(hip_l, kn_l))
    _set_bone(ebones["thigh_twist_02_l"], hip_l.lerp(kn_l, 0.55), hip_l.lerp(kn_l, 0.95), leg_z_hint(hip_l, kn_l))

    _set_bone(ebones["calf_l"], kn_l, an_l, leg_z_hint(kn_l, an_l))
    _set_bone(ebones["calf_twist_02_l"], kn_l.lerp(an_l, 0.25), kn_l.lerp(an_l, 0.65), leg_z_hint(kn_l, an_l))
    _set_bone(ebones["calf_twist_01_l"], kn_l.lerp(an_l, 0.55), kn_l.lerp(an_l, 0.95), leg_z_hint(kn_l, an_l))

    foot_z_hint = Vector((0.25, 0.0, 1.0)).normalized()
    _set_bone(ebones["foot_l"], an_l, ba_l, foot_z_hint)
    _set_bone(ebones["ball_l"], ba_l, to_l, foot_z_hint)

    # ---- 5. EXACT Mathematical X-Mirror to ALL 35 Right (*_r) Bones ----
    mirrored_count = 0
    for eb_l in list(ebones):
        if not eb_l.name.endswith("_l"):
            continue
        r_name = eb_l.name[:-2] + "_r"
        if r_name not in ebones:
            raise KeyError(f"Missing mirrored bone {r_name} for {eb_l.name}")
        eb_r = ebones[r_name]
        eb_r.head = Vector((-eb_l.head.x, eb_l.head.y, eb_l.head.z))
        eb_r.tail = Vector((-eb_l.tail.x, eb_l.tail.y, eb_l.tail.z))
        za = eb_l.z_axis.copy()
        eb_r.align_roll(Vector((-za.x, za.y, za.z)))
        mirrored_count += 1

    # ---- 6. Re-enable clean use_connect on continuous primary chains ----
    connect_chains = [
        "spine_02", "spine_03", "spine_04", "spine_05", "neck_02", "head",
        "upperarm_l", "lowerarm_l", "hand_l",
        "upperarm_r", "lowerarm_r", "hand_r",
        "calf_l", "foot_l", "ball_l",
        "calf_r", "foot_r", "ball_r",
    ]
    for side in ("_l", "_r"):
        for pref in ("index", "middle", "ring", "pinky"):
            connect_chains.extend([f"{pref}_01{side}", f"{pref}_02{side}", f"{pref}_03{side}"])
        connect_chains.extend([f"thumb_02{side}", f"thumb_03{side}"])

    for bname in connect_chains:
        eb = ebones.get(bname)
        if eb and eb.parent and (eb.head - eb.parent.tail).length < 1e-4:
            eb.use_connect = True

    # Ensure every single bone is deform=True in rest state
    for eb in ebones:
        eb.use_deform = True

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    # Verify exact L/R mirror symmetry & canonical 80-bone parity
    max_pos_asym = 0.0
    max_roll_asym = 0.0
    for b in arm_ob.data.bones:
        if b.name.endswith("_l"):
            br = arm_ob.data.bones[b.name[:-2] + "_r"]
            pos_err = max(
                abs(b.head_local.x + br.head_local.x),
                abs(b.head_local.y - br.head_local.y),
                abs(b.head_local.z - br.head_local.z),
                abs(b.tail_local.x + br.tail_local.x),
                abs(b.tail_local.y - br.tail_local.y),
                abs(b.tail_local.z - br.tail_local.z),
            )
            za = b.matrix_local.to_3x3().col[2]
            zb = br.matrix_local.to_3x3().col[2]
            roll_err = max(abs(za.x + zb.x), abs(za.y - zb.y), abs(za.z - zb.z))
            max_pos_asym = max(max_pos_asym, pos_err)
            max_roll_asym = max(max_roll_asym, roll_err)

    v_skel = pl.verify_ue5_skeleton(arm_ob, canonical_json)
    if not v_skel["ok"]:
        raise RuntimeError(f"UE5 skeleton parity check FAILED: {v_skel}")
    if max_pos_asym > 1e-4 or max_roll_asym > 1e-3:
        raise RuntimeError(f"L/R symmetry check FAILED: pos_asym={max_pos_asym}, roll_asym={max_roll_asym}")

    return {
        "mirrored_pairs": mirrored_count,
        "max_pos_asym": round(float(max_pos_asym), 6),
        "max_roll_asym": round(float(max_roll_asym), 6),
        "verify": v_skel,
    }


def check_bones_inside_mesh(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> Dict:
    """Multi-ray parity containment check + nearest surface distance for every non-root bone head."""
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(mesh_ob, deps)
    inv_mw = mesh_ob.matrix_world.inverted()

    # 7 non-axis-aligned ray directions for robust majority-vote inside/outside test
    ray_dirs = [
        Vector((0.831, 0.371, 0.415)).normalized(),
        Vector((-0.712, 0.591, -0.379)).normalized(),
        Vector((0.289, -0.892, 0.348)).normalized(),
        Vector((-0.443, -0.278, 0.852)).normalized(),
        Vector((0.517, 0.742, -0.427)).normalized(),
        Vector((-0.629, -0.641, -0.440)).normalized(),
        Vector((0.173, 0.489, 0.855)).normalized(),
    ]

    def is_inside(pt_local: Vector) -> Tuple[bool, float]:
        odd_votes = 0
        for d in ray_dirs:
            origin = pt_local + d * 1e-5
            hits = 0
            for _ in range(16):
                loc, _, _, dist = bvh.ray_cast(origin, d)
                if loc is None:
                    break
                hits += 1
                origin = loc + d * 1e-4
            if hits % 2 == 1:
                odd_votes += 1
        near_loc, _, _, near_dist = bvh.find_nearest(pt_local)
        return (odd_votes >= 4), float(near_dist if near_dist is not None else 0.0)

    outside_heads = []
    outside_tails = []
    checked = 0
    for b in arm_ob.data.bones:
        if b.name == "root":
            continue
        checked += 1
        h_w = arm_ob.matrix_world @ b.head_local
        t_w = arm_ob.matrix_world @ b.tail_local
        in_h, d_h = is_inside(inv_mw @ h_w)
        in_t, d_t = is_inside(inv_mw @ t_w)
        if not in_h:
            outside_heads.append({"bone": b.name, "head": [round(x, 4) for x in h_w], "surf_dist": round(d_h, 4)})
        if not in_t and b.name not in ("head", "ball_l", "ball_r") and not any(k in b.name for k in ("_03_",)):
            outside_tails.append({"bone": b.name, "tail": [round(x, 4) for x in t_w], "surf_dist": round(d_t, 4)})

    return {
        "checked_bones": checked,
        "outside_head_count": len(outside_heads),
        "outside_heads": outside_heads,
        "outside_tail_count": len(outside_tails),
        "outside_tails": outside_tails[:15],
    }


def render_textured_ref_sheet(mesh_ob: bpy.types.Object, out_png: str, res: int = 512) -> Dict:
    """Render 2x2 textured reference sheet (Front, Side, 3/4, Back) cleanly in live Blender."""
    scene = bpy.context.scene
    saved_engine = scene.render.engine
    saved_world = scene.world
    saved_cam = scene.camera
    saved_res_x, saved_res_y = scene.render.resolution_x, scene.render.resolution_y

    temp_obs = pl._setup_studio_render(scene, res)
    temp_world = scene.world
    views = [
        ("REF FRONT", (0.0, -1.0, 0.05)),
        ("REF SIDE", (1.0, 0.0, 0.05)),
        ("REF 3/4", (0.65, -0.76, 0.14)),
        ("REF BACK", (0.0, 1.0, 0.05)),
    ]
    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            rendered = pl._render_views_in_current_scene([mesh_ob], views, res, tmp_dir, "ref")
        tiles = [t for _, t in rendered]
        saved = pl._save_contact_sheet(tiles, cols=2, rows=2, out_png=out_png)
    finally:
        scene.camera = saved_cam
        scene.world = saved_world
        scene.render.engine = saved_engine
        scene.render.resolution_x = saved_res_x
        scene.render.resolution_y = saved_res_y
        for o in temp_obs:
            if o.name in bpy.data.objects:
                data = o.data
                bpy.data.objects.remove(o, do_unlink=True)
                if data and data.users == 0:
                    if isinstance(data, bpy.types.Light):
                        bpy.data.lights.remove(data)
                    elif isinstance(data, bpy.types.Camera):
                        bpy.data.cameras.remove(data)
        if temp_world and temp_world != saved_world and temp_world.users == 0:
            bpy.data.worlds.remove(temp_world)

    return {"ok": True, "out_png": saved, "layout": "2x2"}


def skin_via_scaled_voxel_proxy(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    voxel_div: int = 160,
    target_height: float = 1.8,
    deform_fingers: bool = True,
) -> Dict:
    """Skin mesh_ob to arm_ob using scaled closed voxel-remeshed proxy + heat weighting + DATA_TRANSFER.

    Disables `root` and all 16 `*_twist_*` bones during heat solve so twist/root bones NEVER pollute
    primary limb/foot weights, then re-enables `use_deform = True` on all 80 bones afterward.
    """
    pl._ensure_object_mode()

    # Remove old armature modifiers / groups
    for m in [m for m in mesh_ob.modifiers if m.type == "ARMATURE"]:
        mesh_ob.modifiers.remove(m)
    mesh_ob.vertex_groups.clear()
    mesh_ob.parent = None
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)

    # Temporarily disable deform on root & twist bones (and fingers if mittens/fused)
    disabled_bones: Set[str] = {"root"} | TWIST_BONES
    if not deform_fingers:
        disabled_bones |= FINGER_BONES_L | FINGER_BONES_R

    for b in arm_ob.data.bones:
        b.use_deform = (b.name not in disabled_bones)

    lo, hi = pl._world_bbox([mesh_ob])
    cur_h = max(float(hi.z - lo.z), 1e-4)
    scale_k = target_height / cur_h

    # Scale both armature and mesh up to ~1.8m for Blender bone heat weighting
    arm_mw0 = arm_ob.matrix_world.copy()
    mesh_mw0 = mesh_ob.matrix_world.copy()
    S = Matrix.Scale(scale_k, 4)
    arm_ob.matrix_world = S @ arm_mw0
    mesh_ob.matrix_world = S @ mesh_mw0
    bpy.context.view_layer.update()

    # Build closed voxel-remeshed proxy
    proxy = mesh_ob.copy()
    proxy.data = mesh_ob.data.copy()
    proxy.name = f"_TMP_PROXY_{mesh_ob.name}"
    proxy.modifiers.clear()
    proxy.vertex_groups.clear()
    proxy.parent = None
    proxy.matrix_world = mesh_ob.matrix_world.copy()
    bpy.context.scene.collection.objects.link(proxy)
    bpy.context.view_layer.update()

    # Apply scale on proxy so voxel size matches world meters cleanly
    with bpy.context.temp_override(
        object=proxy, active_object=proxy,
        selected_objects=[proxy], selected_editable_objects=[proxy],
    ):
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    bpy.context.view_layer.update()
    max_dim = max(proxy.dimensions)
    proxy.data.remesh_voxel_size = max_dim / float(voxel_div)
    with bpy.context.temp_override(
        object=proxy, active_object=proxy,
        selected_objects=[proxy], selected_editable_objects=[proxy],
    ):
        bpy.ops.object.voxel_remesh()
    bpy.context.view_layer.update()
    proxy_verts = len(proxy.data.vertices)

    # Run bone heat weighting on closed voxel proxy
    bpy.ops.object.select_all(action="DESELECT")
    proxy.select_set(True)
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    res = bpy.ops.object.parent_set(type="ARMATURE_AUTO", keep_transform=True)
    bpy.context.view_layer.update()

    # Check proxy unweighted ratio
    deform_names = {b.name for b in arm_ob.data.bones if b.use_deform}
    proxy_gi = {g.index for g in proxy.vertex_groups if g.name in deform_names}
    proxy_unw = sum(
        1 for v in proxy.data.vertices
        if not any(g.group in proxy_gi and g.weight > 1e-4 for g in v.groups)
    )
    if proxy_unw > 0.05 * max(proxy_verts, 1):
        # Retry slightly coarser voxel grid if heat weighting failed on fine voxel creases
        proxy.parent = None
        for m in list(proxy.modifiers):
            proxy.modifiers.remove(m)
        proxy.vertex_groups.clear()
        proxy.data.remesh_voxel_size = max_dim / 110.0
        with bpy.context.temp_override(
            object=proxy, active_object=proxy,
            selected_objects=[proxy], selected_editable_objects=[proxy],
        ):
            bpy.ops.object.voxel_remesh()
        bpy.ops.object.select_all(action="DESELECT")
        proxy.select_set(True)
        arm_ob.select_set(True)
        bpy.context.view_layer.objects.active = arm_ob
        bpy.ops.object.parent_set(type="ARMATURE_AUTO", keep_transform=True)
        bpy.context.view_layer.update()
        proxy_verts = len(proxy.data.vertices)
        proxy_gi = {g.index for g in proxy.vertex_groups if g.name in deform_names}
        proxy_unw = sum(
            1 for v in proxy.data.vertices
            if not any(g.group in proxy_gi and g.weight > 1e-4 for g in v.groups)
        )

    # Transfer vertex weights from proxy back to real mesh via POLYINTERP_NEAREST
    mesh_ob.vertex_groups.clear()
    dt = mesh_ob.modifiers.new("WeightTransfer", "DATA_TRANSFER")
    dt.object = proxy
    dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "POLYINTERP_NEAREST"
    dt.layers_vgroup_select_src = "ALL"
    dt.layers_vgroup_select_dst = "NAME"
    with bpy.context.temp_override(
        object=mesh_ob, active_object=mesh_ob,
        selected_objects=[mesh_ob], selected_editable_objects=[mesh_ob],
    ):
        bpy.ops.object.datalayout_transfer(modifier=dt.name)
        bpy.ops.object.modifier_move_to_index(modifier=dt.name, index=0)
        bpy.ops.object.modifier_apply(modifier=dt.name)

    # Delete proxy & its mesh datablock
    proxy_me = proxy.data
    bpy.data.objects.remove(proxy, do_unlink=True)
    if proxy_me and proxy_me.users == 0:
        bpy.data.meshes.remove(proxy_me)

    # Restore exact 1.0 scale on armature & mesh, then parent cleanly
    arm_ob.matrix_world = arm_mw0
    mesh_ob.matrix_world = mesh_mw0
    bpy.context.view_layer.update()

    # Re-enable use_deform = True on ALL 80 canonical bones
    for b in arm_ob.data.bones:
        b.use_deform = True

    mesh_ob.parent = arm_ob
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
    mod = mesh_ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_ob
    bpy.context.view_layer.update()

    # Count initial unweighted on real mesh before polish
    real_unw = sum(
        1 for v in mesh_ob.data.vertices
        if not any(g.weight > 1e-4 for g in v.groups)
    )
    return {
        "scale_k": round(scale_k, 4),
        "voxel_div": voxel_div,
        "proxy_verts": proxy_verts,
        "proxy_unweighted": proxy_unw,
        "real_unweighted_raw": real_unw,
        "vgroups_created": len(mesh_ob.vertex_groups),
    }


def _read_weight_dicts(mesh_ob: bpy.types.Object) -> List[Dict[str, float]]:
    """Read per-vertex weights as list of {bone_name: weight} dicts."""
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    out: List[Dict[str, float]] = []
    for v in mesh_ob.data.vertices:
        d: Dict[str, float] = {}
        for g in v.groups:
            if g.weight > 1e-6 and g.group in idx_to_name:
                d[idx_to_name[g.group]] = float(g.weight)
        out.append(d)
    return out


def _write_weight_dicts(mesh_ob: bpy.types.Object, weights: List[Dict[str, float]]) -> None:
    """Write per-vertex {bone_name: weight} dicts back cleanly via pure bpy.data."""
    needed_names: Set[str] = set()
    for d in weights:
        needed_names.update(d.keys())

    # Ensure vertex groups exist
    vg_map: Dict[str, bpy.types.VertexGroup] = {vg.name: vg for vg in mesh_ob.vertex_groups}
    for name in sorted(needed_names):
        if name not in vg_map:
            vg_map[name] = mesh_ob.vertex_groups.new(name=name)

    n_verts = len(mesh_ob.data.vertices)
    all_idx = list(range(n_verts))
    for vg in mesh_ob.vertex_groups:
        vg.remove(all_idx)

    per_group: Dict[str, List[Tuple[int, float]]] = {}
    for v_idx, d in enumerate(weights):
        for bname, w in d.items():
            if w > 1e-6:
                per_group.setdefault(bname, []).append((v_idx, w))

    for bname, items in per_group.items():
        vg = vg_map[bname]
        for v_idx, w in items:
            vg.add((v_idx,), w, "REPLACE")

    mesh_ob.data.update()


def _normalize_dict(d: Dict[str, float], fallback_bone: str = "pelvis") -> Dict[str, float]:
    s = sum(v for v in d.values() if v > 1e-6)
    if s <= 1e-6:
        return {fallback_bone: 1.0}
    return {k: v / s for k, v in d.items() if v > 1e-6}


def _point_to_seg_dist(pts: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Vectorized Euclidean distance from [N,3] pts to line segment [a, b]."""
    ab = b - a
    denom = float(np.dot(ab, ab))
    if denom < 1e-12:
        return np.linalg.norm(pts - a, axis=1)
    t = np.clip(((pts - a) @ ab) / denom, 0.0, 1.0)
    proj = a + t[:, None] * ab[None, :]
    return np.linalg.norm(pts - proj, axis=1)


def _laplacian_smooth_weights(
    mesh_ob: bpy.types.Object,
    weights: List[Dict[str, float]],
    mask_indices: Set[int],
    iterations: int = 3,
    factor: float = 0.5,
    allowed_bones: Optional[Set[str]] = None,
) -> None:
    """Topological Laplacian smoothing of vertex weights restricted to mask_indices."""
    if not mask_indices or iterations <= 0:
        return
    # Build adjacency list once
    adj: Dict[int, List[int]] = {i: [] for i in mask_indices}
    for e in mesh_ob.data.edges:
        a, b = e.vertices[0], e.vertices[1]
        if a in adj:
            adj[a].append(b)
        if b in adj:
            adj[b].append(a)

    for _ in range(iterations):
        updates: Dict[int, Dict[str, float]] = {}
        for vi in mask_indices:
            nbrs = adj[vi]
            if not nbrs:
                continue
            avg: Dict[str, float] = {}
            inv_n = 1.0 / len(nbrs)
            for nb in nbrs:
                for bn, w in weights[nb].items():
                    if allowed_bones is not None and bn not in allowed_bones:
                        continue
                    avg[bn] = avg.get(bn, 0.0) + w * inv_n
            if not avg:
                continue
            avg = _normalize_dict(avg)
            cur = weights[vi]
            merged: Dict[str, float] = {}
            all_keys = set(cur.keys()) | set(avg.keys())
            for bn in all_keys:
                if allowed_bones is not None and bn not in allowed_bones:
                    continue
                merged[bn] = (1.0 - factor) * cur.get(bn, 0.0) + factor * avg.get(bn, 0.0)
            updates[vi] = _normalize_dict(merged)
        for vi, nd in updates.items():
            weights[vi] = nd


def polish_weights_surgical(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    config: Dict,
) -> Dict:
    """Surgical per-character weight polish: rigid head/hair/eyes, zero arm-to-torso/belly/skirt bleed,
    zero cross-leg bleed, smooth skirt hem blend, clean feet, then clean_weights_data_api.

    `config` keys (all optional with safe defaults derived from armature bones):
      - head_rigid_z: float (Z above which mesh is 100% rigid `head`)
      - neck_blend_lo_z: float (Z where neck_01/02 -> head blend begins)
      - force_head_island_z_min: float (any detached island with center.z >= this gets 100% `head`)
      - arm_bleed_protect_z_max: float (Z below which torso/belly/skirt vertices strip all arm weights)
      - arm_bleed_torso_x_max: float (|X| inside which vertices below armpit are torso/belly/skirt, not arm!)
      - armpit_z: float (exact armpit Z height)
      - shoulder_x: float (shoulder joint |X|)
      - skirt_mode: bool (True for C11_Pamela dress/skirt hem polish)
      - skirt_z_lo: float (bottom hem of skirt)
      - skirt_z_hi: float (waist / top of skirt)
      - skirt_pelvis_top: float (pelvis weight anchor near waist, e.g. 0.70)
      - skirt_pelvis_hem: float (pelvis weight anchor at skirt hem, e.g. 0.25)
      - skirt_midline_half_w: float (half-width over which thigh_l/thigh_r blend smoothly across X=0)
      - skirt_smooth_iters: int (Laplacian smoothing passes in skirt zone)
      - leg_split_z_max: float (Z below which L/R legs strictly strip opposite-side weights)
      - foot_clean_z_max: float (Z below which feet strip non-foot/calf/ball weights)
      - belly_smooth_z_lo / belly_smooth_z_hi: float (optional torso/belly smooth zone for C12_Domeng)
      - shoulder_smooth_iters: int (Laplacian smoothing passes at shoulder/armpit crease)
    """
    pl._ensure_object_mode()
    pts = get_world_verts(mesh_ob)
    n_verts = len(pts)
    weights = _read_weight_dicts(mesh_ob)

    def b_head(name: str) -> np.ndarray:
        return np.array(arm_ob.matrix_world @ arm_ob.data.bones[name].head_local, dtype=np.float64)

    def b_tail(name: str) -> np.ndarray:
        return np.array(arm_ob.matrix_world @ arm_ob.data.bones[name].tail_local, dtype=np.float64)

    neck1_z = float(b_head("neck_01")[2])
    neck2_z = float(b_head("neck_02")[2])
    head_z = float(b_head("head")[2])
    sh_l_h = b_head("upperarm_l")
    sh_r_h = b_head("upperarm_r")
    el_l_h = b_head("lowerarm_l")
    el_r_h = b_head("lowerarm_r")
    wr_l_h = b_head("hand_l")
    wr_r_h = b_head("hand_r")
    pel_h = b_head("pelvis")
    s1_h = b_head("spine_01")
    s2_h = b_head("spine_02")
    s3_h = b_head("spine_03")
    s4_h = b_head("spine_04")
    s5_h = b_head("spine_05")
    s5_t = b_tail("spine_05")
    an_z = float(b_head("foot_l")[2])

    head_rigid_z = float(config.get("head_rigid_z", head_z + 0.01))
    neck_blend_lo_z = float(config.get("neck_blend_lo_z", neck1_z - 0.015))
    armpit_z = float(config.get("armpit_z", sh_l_h[2] - 0.045))
    shoulder_x = float(config.get("shoulder_x", abs(sh_l_h[0])))
    leg_split_z_max = float(config.get("leg_split_z_max", pel_h[2] - 0.05))
    foot_clean_z_max = float(config.get("foot_clean_z_max", an_z + 0.015))

    stats = {
        "head_rigid_verts": 0,
        "head_island_verts": 0,
        "arm_bleed_cleaned": 0,
        "cross_leg_cleaned": 0,
        "skirt_verts_polished": 0,
        "foot_cleaned": 0,
    }

    # Nearest torso bone lookup helper for reassigning stripped arm weights on torso/belly/skirt
    torso_bones = [
        ("pelvis", pel_h[2]),
        ("spine_01", s1_h[2]),
        ("spine_02", s2_h[2]),
        ("spine_03", s3_h[2]),
        ("spine_04", s4_h[2]),
        ("spine_05", 0.5 * (s5_h[2] + s5_t[2])),
    ]

    def nearest_torso_blend(z: float) -> Dict[str, float]:
        # Smooth linear blend between the two closest torso bones along Z
        if z <= torso_bones[0][1]:
            return {torso_bones[0][0]: 1.0}
        if z >= torso_bones[-1][1]:
            return {torso_bones[-1][0]: 1.0}
        for i in range(len(torso_bones) - 1):
            b0, z0 = torso_bones[i]
            b1, z1 = torso_bones[i + 1]
            if z0 <= z <= z1:
                t = (z - z0) / max(z1 - z0, 1e-6)
                return {b0: 1.0 - t, b1: t}
        return {"spine_03": 1.0}

    # ---- 1. Head / Hair / Eyes / Ribbon Rigidity ----
    # Detached islands in the head region (eyes, hair ribbons, hair strands, glasses, earrings)
    islands = inspect_islands(mesh_ob)
    head_island_verts: Set[int] = set()
    force_head_island_z = float(config.get("force_head_island_z_min", neck1_z))
    for isl in islands[1:]:  # skip main body island [0]
        if isl["center"][2] >= force_head_island_z:
            head_island_verts.update(isl["vert_indices"])

    for vi in head_island_verts:
        weights[vi] = {"head": 1.0}
    stats["head_island_verts"] = len(head_island_verts)

    # Rigid head above head_rigid_z (excluding raised hands/arms if ever above it, by |X| bound)
    head_max_x = float(config.get("head_max_x", shoulder_x * 1.35))
    for vi in range(n_verts):
        if vi in head_island_verts:
            continue
        x, y, z = pts[vi]
        if abs(x) > head_max_x:
            continue
        if z >= head_rigid_z:
            weights[vi] = {"head": 1.0}
            stats["head_rigid_verts"] += 1
        elif z >= neck_blend_lo_z:
            # Strip any arm/lower-body weights from neck cylinder
            d = {k: v for k, v in weights[vi].items() if k in ("spine_05", "neck_01", "neck_02", "head", "clavicle_l", "clavicle_r")}
            if not d:
                t = (z - neck_blend_lo_z) / max(head_rigid_z - neck_blend_lo_z, 1e-6)
                d = {"neck_01": max(0.0, 1.0 - 2.0 * t), "neck_02": 1.0 - abs(2.0 * t - 1.0), "head": max(0.0, 2.0 * t - 1.0)}
            # Smoothly push upper neck toward head
            t = (z - neck_blend_lo_z) / max(head_rigid_z - neck_blend_lo_z, 1e-6)
            if t > 0.55:
                s_h = (t - 0.55) / 0.45
                s_h = s_h * s_h * (3.0 - 2.0 * s_h)
                d = {k: v * (1.0 - s_h) for k, v in d.items()}
                d["head"] = d.get("head", 0.0) + s_h
            weights[vi] = _normalize_dict(d, "neck_02")

    # ---- 1b. Hanging Pigtail / Braid Isolation (e.g. C11_Pamela braids behind neck/shoulders) ----
    pigtail_rule = config.get("pigtail_rule")
    pigtail_verts: Set[int] = set()
    if pigtail_rule:
        pz_lo, pz_hi = float(pigtail_rule["z_min"]), float(pigtail_rule["z_max"])
        py_min = float(pigtail_rule["y_min"])
        px_min, px_max = float(pigtail_rule["abs_x_min"]), float(pigtail_rule["abs_x_max"])
        # Capture direct pigtail verts + any detached bead islands inside pigtail box
        for isl in islands[1:]:
            cx, cy, cz = isl["center"]
            if pz_lo <= cz <= pz_hi and cy >= py_min - 0.008 and px_min - 0.01 <= abs(cx) <= px_max + 0.01:
                pigtail_verts.update(isl["vert_indices"])
        for vi in range(n_verts):
            x, y, z = pts[vi]
            if pz_lo <= z <= pz_hi and y >= py_min and px_min <= abs(x) <= px_max:
                pigtail_verts.add(vi)
        for vi in pigtail_verts:
            weights[vi] = {"head": 1.0}
    stats["pigtail_verts"] = len(pigtail_verts)

    # ---- 1c. Chest Accessory Protection (e.g. C11_Pamela front beaded necklace -> spine_05) ----
    chest_rule = config.get("chest_accessory_rule")
    chest_acc_verts = 0
    if chest_rule:
        cz_lo, cz_hi = float(chest_rule["z_min"]), float(chest_rule["z_max"])
        cy_max = float(chest_rule["y_max"])
        cx_max = float(chest_rule["abs_x_max"])
        chest_island_verts: Set[int] = set()
        for isl in islands[1:]:
            cx, cy, cz = isl["center"]
            if cz_lo <= cz <= cz_hi and cy <= cy_max and abs(cx) <= cx_max:
                chest_island_verts.update(isl["vert_indices"])
        for vi in range(n_verts):
            x, y, z = pts[vi]
            if vi in chest_island_verts or (cz_lo <= z <= cz_hi and y <= cy_max and abs(x) <= cx_max):
                d = {k: v for k, v in weights[vi].items() if k in ("spine_03", "spine_04", "spine_05", "neck_01", "clavicle_l", "clavicle_r")}
                if not d:
                    d = {"spine_05": 0.85, "neck_01": 0.15}
                weights[vi] = _normalize_dict(d, "spine_05")
                chest_acc_verts += 1
    stats["chest_acc_verts"] = chest_acc_verts

    # ---- 2. Smooth Slanted Air-Gap + Arm-Capsule-Guarded Bleed Removal ----
    # Protects bare upper-arm / elbow / forearm skin using bone-capsule distance `arm_capsule_guard`,
    # while cleanly stripping stray arm bleed from torso/belly/shorts inside the slanted air gap.
    ht_l_t = b_tail("middle_03_l")
    ht_r_t = b_tail("middle_03_r")
    sh_l_arm = sh_l_h + 0.14 * (el_l_h - sh_l_h)
    sh_r_arm = sh_r_h + 0.14 * (el_r_h - sh_r_h)
    d_arm_l = np.minimum(
        np.minimum(
            _point_to_seg_dist(pts, sh_l_arm, el_l_h),
            _point_to_seg_dist(pts, el_l_h, wr_l_h),
        ),
        _point_to_seg_dist(pts, wr_l_h, ht_l_t),
    )
    d_arm_r = np.minimum(
        np.minimum(
            _point_to_seg_dist(pts, sh_r_arm, el_r_h),
            _point_to_seg_dist(pts, el_r_h, wr_r_h),
        ),
        _point_to_seg_dist(pts, wr_r_h, ht_r_t),
    )
    arm_gap_profile = config.get("arm_gap_profile")  # list of (z, x_gap) sorted high-to-low Z
    gap_z_ramp = float(config.get("arm_gap_z_ramp", 0.035))
    gap_x_ramp = float(config.get("arm_gap_x_ramp", 0.022))
    arm_capsule_guard = float(config.get("arm_capsule_guard", 0.045))
    core_x_max = float(config.get("torso_core_x_max", shoulder_x * 0.68))
    hands_z_min = float(config.get("hands_z_min", wr_l_h[2] - 0.12))
    strict_torso_x_max = float(config.get("strict_torso_x_max", shoulder_x * 1.25))

    def _x_gap_at_z(z: float) -> float:
        if not arm_gap_profile:
            return strict_torso_x_max
        if z >= arm_gap_profile[0][0]:
            return float(arm_gap_profile[0][1])
        if z <= arm_gap_profile[-1][0]:
            return float(arm_gap_profile[-1][1])
        for i in range(len(arm_gap_profile) - 1):
            z0, x0 = arm_gap_profile[i]
            z1, x1 = arm_gap_profile[i + 1]
            if z1 <= z <= z0:
                t = (z0 - z) / max(z0 - z1, 1e-6)
                return float(x0 + t * (x1 - x0))
        return float(arm_gap_profile[-1][1])

    def _smoothstep(edge0: float, edge1: float, val: float) -> float:
        if abs(edge1 - edge0) < 1e-6:
            return 1.0 if val >= edge1 else 0.0
        t = max(0.0, min(1.0, (val - edge0) / (edge1 - edge0)))
        return t * t * (3.0 - 2.0 * t)

    gap_top_z = float(arm_gap_profile[0][0]) if arm_gap_profile else float(config.get("arm_bleed_protect_z_max", armpit_z))
    locked_torso_verts: Set[int] = set()

    for vi in range(n_verts):
        if vi in head_island_verts or vi in pigtail_verts:
            continue
        x, y, z = pts[vi]
        d = weights[vi]
        arm_w = sum(v for k, v in d.items() if k in ARM_ALL_NO_CLAV)
        if arm_w <= 1e-5:
            continue

        # 2a. Strictly strip opposite-side arm weights everywhere
        opp_set: Set[str] = set()
        if x > 0.02:
            opp_set = ARM_BONES_R
        elif x < -0.02:
            opp_set = ARM_BONES_L
        if opp_set and any(k in opp_set for k in d):
            d = {k: v for k, v in d.items() if k not in opp_set}
            weights[vi] = _normalize_dict(d, "pelvis")
            d = weights[vi]

        # 2b. Arm-capsule guard: vertices close to the arm bone centerline are bare arm skin!
        min_arm_d = float(min(d_arm_l[vi], d_arm_r[vi]))
        cap_allow = _smoothstep(arm_capsule_guard * 0.82, arm_capsule_guard * 1.18, min_arm_d)

        strip_factor = 0.0
        if z < hands_z_min:
            strip_factor = 1.0
            locked_torso_verts.add(vi)
        else:
            if z < neck1_z:
                f_core = 1.0 - _smoothstep(core_x_max - 0.015, core_x_max + 0.012, abs(x))
                strip_factor = max(strip_factor, f_core * cap_allow)
            if z < gap_top_z + gap_z_ramp:
                xg = _x_gap_at_z(z)
                fz = 1.0 - _smoothstep(gap_top_z - gap_z_ramp * 0.35, gap_top_z + gap_z_ramp, z)
                fx = 1.0 - _smoothstep(xg - gap_x_ramp * 0.5, xg + gap_x_ramp * 0.5, abs(x))
                f_gap = fz * fx * cap_allow
                if f_gap > 0.95 and z < armpit_z - 0.085:
                    locked_torso_verts.add(vi)
                strip_factor = max(strip_factor, f_gap)

        if strip_factor > 1e-4:
            keep_scale = 1.0 - strip_factor
            removed_mass = 0.0
            nd: Dict[str, float] = {}
            for k, v in d.items():
                if k in ARM_ALL_NO_CLAV:
                    nv = v * keep_scale
                    removed_mass += (v - nv)
                    if nv > 1e-5:
                        nd[k] = nv
                else:
                    nd[k] = v
            if removed_mass > 1e-5:
                non_arm_sum = sum(v for k, v in nd.items() if k not in ARM_ALL_NO_CLAV)
                if non_arm_sum > 0.08:
                    for k in list(nd.keys()):
                        if k not in ARM_ALL_NO_CLAV:
                            nd[k] += removed_mass * (nd[k] / non_arm_sum)
                else:
                    if z < pel_h[2] - 0.06:
                        leg_b = "thigh_l" if x >= 0 else "thigh_r"
                        fallback = {leg_b: 0.7, "pelvis": 0.3}
                    else:
                        fallback = nearest_torso_blend(z)
                    for fk, fv in fallback.items():
                        nd[fk] = nd.get(fk, 0.0) + removed_mass * fv
                weights[vi] = _normalize_dict(nd, "pelvis")
                stats["arm_bleed_cleaned"] += 1

    # ---- 2c. Zero Leg-Bone Bleed Above Waist & Stray Lowerarm/Hand Bleed on Upper Ribcage/Axilla ----
    leg_strip_lo = float(config.get("leg_strip_z_lo", pel_h[2] + 0.045))
    leg_strip_hi = float(config.get("leg_strip_z_hi", pel_h[2] + 0.085))
    leg_all = LEG_BONES_L | LEG_BONES_R
    forearm_hand_l = ARM_NO_CLAV_L - {"upperarm_l", "upperarm_twist_01_l", "upperarm_twist_02_l"}
    forearm_hand_r = ARM_NO_CLAV_R - {"upperarm_r", "upperarm_twist_01_r", "upperarm_twist_02_r"}
    forearm_hand_all = forearm_hand_l | forearm_hand_r
    axilla_x_max = float(config.get("axilla_forearm_strip_x_max", abs(el_l_h[0]) - 0.032))
    axilla_z_min = float(config.get("axilla_forearm_strip_z_min", el_l_h[2] - 0.015))

    def _enforce_anatomy_guards(indices: Optional[Set[int]] = None) -> Tuple[int, int]:
        lc, fc = 0, 0
        it = indices if indices is not None else range(n_verts)
        for vi in it:
            x, y, z = pts[vi]
            d = weights[vi]
            # (a) Strip leg bones smoothly above leg_strip_lo (100% zero above leg_strip_hi)
            if z > leg_strip_lo and any(k in leg_all for k in d):
                sf = _smoothstep(leg_strip_lo, leg_strip_hi, z)
                keep = 1.0 - sf
                removed = 0.0
                nd = {}
                for k, v in d.items():
                    if k in leg_all:
                        nv = v * keep
                        removed += (v - nv)
                        if nv > 1e-5:
                            nd[k] = nv
                    else:
                        nd[k] = v
                if removed > 1e-5:
                    non_leg_sum = sum(v for k, v in nd.items() if k not in leg_all)
                    if non_leg_sum > 0.08:
                        for k in list(nd.keys()):
                            if k not in leg_all:
                                nd[k] += removed * (nd[k] / non_leg_sum)
                    else:
                        for fk, fv in nearest_torso_blend(z).items():
                            nd[fk] = nd.get(fk, 0.0) + removed * fv
                    weights[vi] = _normalize_dict(nd, "spine_01")
                    d = weights[vi]
                    lc += 1
            # (b) Strip stray lowerarm/hand/finger bleed on upper ribcage/axilla -> redirect to upperarm
            if z >= axilla_z_min and abs(x) <= axilla_x_max and any(k in forearm_hand_all for k in d):
                removed = sum(v for k, v in d.items() if k in forearm_hand_all)
                if removed > 1e-5:
                    nd = {k: v for k, v in d.items() if k not in forearm_hand_all}
                    ua = "upperarm_l" if x >= 0.0 else "upperarm_r"
                    nd[ua] = nd.get(ua, 0.0) + removed
                    weights[vi] = _normalize_dict(nd, ua)
                    fc += 1
        return lc, fc

    leg_bleed_cleaned, forearm_bleed_cleaned = _enforce_anatomy_guards()
    stats["leg_bleed_above_waist_cleaned"] = leg_bleed_cleaned
    stats["axilla_forearm_bleed_cleaned"] = forearm_bleed_cleaned

    # ---- 3. Skirt / Dress Hem Smooth Pelvis-to-Thigh Polish (C11_Pamela) ----
    if config.get("skirt_mode", False):
        sk_lo = float(config["skirt_z_lo"])
        sk_hi = float(config["skirt_z_hi"])
        pel_top = float(config.get("skirt_pelvis_top", 0.75))
        pel_hem = float(config.get("skirt_pelvis_hem", 0.25))
        mid_hw = float(config.get("skirt_midline_half_w", 0.055))
        sk_smooth_iters = int(config.get("skirt_smooth_iters", 4))
        sk_x_max = float(config.get("skirt_x_max", torso_x_max * 1.35))

        skirt_verts: Set[int] = set()
        for vi in range(n_verts):
            x, y, z = pts[vi]
            if sk_lo <= z <= sk_hi and abs(x) <= sk_x_max:
                # Exclude hands/arms if they dip into skirt Z range (they have larger |X| and closer to arm!)
                if min(d_arm_l[vi], d_arm_r[vi]) < arm_tube_radius * 0.75 and abs(x) > shoulder_x * 1.1:
                    continue
                skirt_verts.add(vi)
                # Normalized height along skirt: 0 at hem, 1 at waist
                tz = (z - sk_lo) / max(sk_hi - sk_lo, 1e-6)
                # Smooth pelvis anchor weight: pel_hem at hem -> pel_top at waist -> blends into spine_01 at very top
                w_pel = pel_hem + (pel_top - pel_hem) * (tz ** 0.85)
                w_s1 = 0.0
                if tz > 0.72:
                    ts = (tz - 0.72) / 0.28
                    w_s1 = 0.35 * (ts * ts)
                    w_pel = max(0.0, w_pel - w_s1 * 0.5)
                w_legs = max(0.0, 1.0 - w_pel - w_s1)

                # Smooth L/R thigh split across X=0 (cosine S-curve over [-mid_hw, +mid_hw])
                # Avoids jagged center-seam zippering when one thigh raises!
                u = max(-1.0, min(1.0, x / max(mid_hw, 1e-4)))
                frac_l = 0.5 + 0.5 * math.sin(0.5 * math.pi * u)
                frac_r = 1.0 - frac_l

                # Preserve small calf bleed ONLY very close to hem if original heat had calf on legs
                orig = weights[vi]
                d_new: Dict[str, float] = {"pelvis": w_pel}
                if w_s1 > 1e-4:
                    d_new["spine_01"] = w_s1
                if w_legs * frac_l > 1e-4:
                    d_new["thigh_l"] = w_legs * frac_l
                if w_legs * frac_r > 1e-4:
                    d_new["thigh_r"] = w_legs * frac_r

                # Keep smooth blend with original near bottom hem edge if vertex is on actual leg inside/under hem
                if tz < 0.12 and (orig.get("calf_l", 0.0) + orig.get("calf_r", 0.0)) > 0.15:
                    # Leg vertex peeking right under skirt hem
                    blend = tz / 0.12
                    merged: Dict[str, float] = {}
                    for k in set(orig.keys()) | set(d_new.keys()):
                        if k in ARM_ALL_NO_CLAV:
                            continue
                        merged[k] = (1.0 - blend) * orig.get(k, 0.0) + blend * d_new.get(k, 0.0)
                    weights[vi] = _normalize_dict(merged, "pelvis")
                else:
                    weights[vi] = _normalize_dict(d_new, "pelvis")

        # Topological Laplacian smooth across the skirt zone for butter-smooth fold deformation
        _laplacian_smooth_weights(
            mesh_ob, weights, skirt_verts,
            iterations=sk_smooth_iters, factor=0.5,
            allowed_bones={"pelvis", "spine_01", "thigh_l", "thigh_r", "calf_l", "calf_r"},
        )
        stats["skirt_verts_polished"] = len(skirt_verts)

    # ---- 4. Zero Cross-Leg Bleed (below leg_split_z_max) ----
    for vi in range(n_verts):
        x, y, z = pts[vi]
        if z >= leg_split_z_max:
            continue
        d = weights[vi]
        if x > 0.008:
            bad = LEG_BONES_R | ARM_ALL_NO_CLAV
            if any(k in bad for k in d):
                nd = {k: v for k, v in d.items() if k not in bad}
                weights[vi] = _normalize_dict(nd, "calf_l" if z < 0.5 * leg_split_z_max else "thigh_l")
                stats["cross_leg_cleaned"] += 1
        elif x < -0.008:
            bad = LEG_BONES_L | ARM_ALL_NO_CLAV
            if any(k in bad for k in d):
                nd = {k: v for k, v in d.items() if k not in bad}
                weights[vi] = _normalize_dict(nd, "calf_r" if z < 0.5 * leg_split_z_max else "thigh_r")
                stats["cross_leg_cleaned"] += 1

    # ---- 5. Clean Feet (foot_l/r + ball_l/r below ankle) ----
    ball_y = float(b_head("ball_l")[1])
    for vi in range(n_verts):
        x, y, z = pts[vi]
        if z > foot_clean_z_max:
            continue
        side = "_l" if x >= 0.0 else "_r"
        allowed = {f"calf{side}", f"foot{side}", f"ball{side}"}
        d = {k: v for k, v in weights[vi].items() if k in allowed}
        if not d:
            # Front of ball -> ball, rear -> foot
            if y < ball_y:
                d = {f"ball{side}": 0.8, f"foot{side}": 0.2}
            else:
                d = {f"foot{side}": 1.0}
        # Below 0.55 * ankle_z, strip calf so sole doesn't lag behind foot rotation
        if z < an_z * 0.55 and f"calf{side}" in d:
            d.pop(f"calf{side}", None)
            if not d:
                d = {f"ball{side}": 0.85, f"foot{side}": 0.15} if y < ball_y else {f"foot{side}": 1.0}
        weights[vi] = _normalize_dict(d, f"foot{side}")
        stats["foot_cleaned"] += 1

    # ---- 6. Optional Smooth Passes on Shoulders / Armpit / Belly / Hips ----
    sh_smooth = int(config.get("shoulder_smooth_iters", 3))
    if sh_smooth > 0:
        sh_z_lo = float(config.get("shoulder_smooth_z_lo", armpit_z - 0.06))
        sh_x_lo = float(config.get("shoulder_smooth_x_lo", shoulder_x * 0.60))
        sh_x_hi = float(config.get("shoulder_smooth_x_hi", shoulder_x * 1.65))
        sh_mask = {
            vi for vi in range(n_verts)
            if (vi not in head_island_verts and vi not in pigtail_verts)
            and (sh_z_lo <= pts[vi, 2] <= neck1_z)
            and (sh_x_lo <= abs(pts[vi, 0]) <= sh_x_hi)
        }
        _laplacian_smooth_weights(mesh_ob, weights, sh_mask, iterations=sh_smooth, factor=0.45)

    if "pelvis_smooth_z_lo" in config and "pelvis_smooth_z_hi" in config:
        pz_lo = float(config["pelvis_smooth_z_lo"])
        pz_hi = float(config["pelvis_smooth_z_hi"])
        pel_mask = {
            vi for vi in range(n_verts)
            if (pz_lo <= pts[vi, 2] <= pz_hi) and (abs(pts[vi, 0]) <= strict_torso_x_max + 0.01)
        }
        _laplacian_smooth_weights(
            mesh_ob, weights, pel_mask,
            iterations=int(config.get("pelvis_smooth_iters", 3)),
            factor=0.45,
            allowed_bones={"pelvis", "spine_01", "spine_02", "thigh_l", "thigh_r"},
        )

    if "belly_smooth_z_lo" in config and "belly_smooth_z_hi" in config:
        bz_lo = float(config["belly_smooth_z_lo"])
        bz_hi = float(config["belly_smooth_z_hi"])
        belly_mask = {
            vi for vi in range(n_verts)
            if (bz_lo <= pts[vi, 2] <= bz_hi)
            and (abs(pts[vi, 0]) <= strict_torso_x_max)
            and (min(d_arm_l[vi], d_arm_r[vi]) > arm_capsule_guard * 1.15)
        }
        _laplacian_smooth_weights(
            mesh_ob, weights, belly_mask,
            iterations=int(config.get("belly_smooth_iters", 4)),
            factor=0.45,
            allowed_bones={"pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "thigh_l", "thigh_r"},
        )

    # Re-enforce strict anatomy & zero cross-leg bleed after Step 6 smoothing
    _enforce_anatomy_guards()
    for vi in range(n_verts):
        x, y, z = pts[vi]
        if z >= leg_split_z_max:
            continue
        d = weights[vi]
        if x > 0.008 and any(k in LEG_BONES_R for k in d):
            nd = {k: v for k, v in d.items() if k not in LEG_BONES_R}
            weights[vi] = _normalize_dict(nd, "thigh_l")
        elif x < -0.008 and any(k in LEG_BONES_L for k in d):
            nd = {k: v for k, v in d.items() if k not in LEG_BONES_L}
            weights[vi] = _normalize_dict(nd, "thigh_r")

    # Write polished weights via pure bpy.data and run strict canonical cleaner
    _write_weight_dicts(mesh_ob, weights)
    clean_rep = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)

    # ---- 7. Adaptive High-Stretch Crease Smoother across ALL 3 Stress Poses ----
    # Detects any remaining localized armpit/crease weight cliff (> 2.8x edge stretch) and
    # iteratively smooths its bounded 2-hop neighborhood (preserving rigid head/pigtails/legs)
    # until all 3 stress poses deform smoothly without spikes or batwings!
    stretch_target = float(config.get("stretch_smooth_target", 3.0))
    stretch_rounds = int(config.get("stretch_smooth_rounds", 5))
    locked_all = head_island_verts | pigtail_verts | locked_torso_verts
    if stretch_rounds > 0:
        edges_arr = np.array([[e.vertices[0], e.vertices[1]] for e in mesh_ob.data.edges], dtype=np.int32)
        rest_elen = np.linalg.norm(pts[edges_arr[:, 0]] - pts[edges_arr[:, 1]], axis=1)
        valid_e = rest_elen >= 0.002
        v_edges = edges_arr[valid_e]
        v_rest_len = rest_elen[valid_e]
        adj_full: List[List[int]] = [[] for _ in range(n_verts)]
        for a, b in edges_arr:
            adj_full[int(a)].append(int(b))
            adj_full[int(b)].append(int(a))

        smooth_rounds_used = 0
        for rnd in range(stretch_rounds):
            hot_verts: Set[int] = set()
            worst_r = 1.0
            for pname in ("arms_overhead", "elbows_knees_110", "squat"):
                pl.apply_stress_pose(arm_ob, pname)
                deps = bpy.context.evaluated_depsgraph_get()
                eval_ob = mesh_ob.evaluated_get(deps)
                tmp_me = eval_ob.to_mesh()
                co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
                tmp_me.vertices.foreach_get("co", co)
                co = co.reshape(-1, 3).astype(np.float64)
                mw = np.array(eval_ob.matrix_world, dtype=np.float64)
                posed_pts = co @ mw[:3, :3].T + mw[:3, 3]
                eval_ob.to_mesh_clear()

                ratios = np.linalg.norm(posed_pts[v_edges[:, 0]] - posed_pts[v_edges[:, 1]], axis=1) / v_rest_len
                if len(ratios) > 0:
                    worst_r = max(worst_r, float(ratios.max()))
                    bad_idx = np.where(ratios > stretch_target)[0]
                    for bi in bad_idx:
                        hot_verts.add(int(v_edges[bi, 0]))
                        hot_verts.add(int(v_edges[bi, 1]))
            pl.reset_pose(arm_ob)
            if not hot_verts:
                break
            # Expand 3 hops around hot vertices, excluding rigid head/pigtails & locked lower torso/shorts
            patch: Set[int] = set(hot_verts)
            for _ in range(3):
                nxt = set(patch)
                for vi in patch:
                    nxt.update(adj_full[vi])
                patch = nxt
            patch = {vi for vi in patch if vi not in locked_all and pts[vi, 2] < head_rigid_z}
            if not patch:
                break
            weights = _read_weight_dicts(mesh_ob)
            _laplacian_smooth_weights(mesh_ob, weights, patch, iterations=4, factor=0.5)
            # Re-enforce anatomy guards (zero leg bleed > waist, zero axilla lowerarm, zero cross-leg)
            _enforce_anatomy_guards(patch)
            for vi in patch:
                if pts[vi, 2] < leg_split_z_max:
                    if pts[vi, 0] > 0.008:
                        weights[vi] = _normalize_dict({k: v for k, v in weights[vi].items() if k not in LEG_BONES_R}, "thigh_l")
                    elif pts[vi, 0] < -0.008:
                        weights[vi] = _normalize_dict({k: v for k, v in weights[vi].items() if k not in LEG_BONES_L}, "thigh_r")
            _write_weight_dicts(mesh_ob, weights)
            clean_rep = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)
            smooth_rounds_used += 1

        # Focused final polish on any remaining localized micro-edge > 5.0x (2-hop patch, 5 iters)
        focused_used = 0
        for _ in range(4):
            hot_hi: Set[int] = set()
            for pname in ("arms_overhead", "elbows_knees_110", "squat"):
                pl.apply_stress_pose(arm_ob, pname)
                deps = bpy.context.evaluated_depsgraph_get()
                eval_ob = mesh_ob.evaluated_get(deps)
                tmp_me = eval_ob.to_mesh()
                co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
                tmp_me.vertices.foreach_get("co", co)
                co = co.reshape(-1, 3).astype(np.float64)
                mw = np.array(eval_ob.matrix_world, dtype=np.float64)
                posed_pts = co @ mw[:3, :3].T + mw[:3, 3]
                eval_ob.to_mesh_clear()
                ratios = np.linalg.norm(posed_pts[v_edges[:, 0]] - posed_pts[v_edges[:, 1]], axis=1) / v_rest_len
                for bi in np.where(ratios > 5.0)[0]:
                    hot_hi.add(int(v_edges[bi, 0]))
                    hot_hi.add(int(v_edges[bi, 1]))
            pl.reset_pose(arm_ob)
            if not hot_hi:
                break
            patch2: Set[int] = set(hot_hi)
            for _ in range(2):
                nxt = set(patch2)
                for vi in patch2:
                    nxt.update(adj_full[vi])
                patch2 = nxt
            patch2 = {vi for vi in patch2 if vi not in locked_all and pts[vi, 2] < head_rigid_z}
            if not patch2:
                break
            weights = _read_weight_dicts(mesh_ob)
            _laplacian_smooth_weights(mesh_ob, weights, patch2, iterations=5, factor=0.55)
            _enforce_anatomy_guards(patch2)
            _write_weight_dicts(mesh_ob, weights)
            clean_rep = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)
            focused_used += 1
        stats["stretch_smooth_rounds_used"] = smooth_rounds_used
        stats["focused_hot_rounds_used"] = focused_used

    stats["clean_weights"] = clean_rep
    return stats


def measure_all_pose_sanity(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    zones: Dict[str, Dict],
    max_stretch_limit: float = 8.0,
    p999_limit: float = 4.8,
) -> Dict:
    """Evaluate depsgraph across ALL 3 stress poses (`arms_overhead`, `elbows_knees_110`, `squat`):
      - Measures max & p95 vertex displacement of protected zones in `arms_overhead`
      - Measures max, p999 & p99 edge stretch ratio (posed_len / rest_len for rest edges >= 2mm)
      - Asserts `worst_p999 < p999_limit` and `worst_stretch < max_stretch_limit`
      - Resets armature strictly to rest pose and verifies `non_identity_bones == 0`
    """
    pl._ensure_object_mode()
    pl.reset_pose(arm_ob)
    rest_pts = get_world_verts(mesh_ob)

    # Precompute rest edges >= 2mm
    edges = np.array([[e.vertices[0], e.vertices[1]] for e in mesh_ob.data.edges], dtype=np.int32)
    rest_elen = np.linalg.norm(rest_pts[edges[:, 0]] - rest_pts[edges[:, 1]], axis=1)
    valid_e = rest_elen >= 0.002
    v_edges = edges[valid_e]
    v_rest_len = rest_elen[valid_e]

    report: Dict = {"poses": {}}
    worst_stretch = 0.0
    worst_p999 = 0.0

    for pname in ("arms_overhead", "elbows_knees_110", "squat"):
        pl.apply_stress_pose(arm_ob, pname)
        deps = bpy.context.evaluated_depsgraph_get()
        eval_ob = mesh_ob.evaluated_get(deps)
        tmp_me = eval_ob.to_mesh()
        co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
        tmp_me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3).astype(np.float64)
        mw = np.array(eval_ob.matrix_world, dtype=np.float64)
        posed_pts = co @ mw[:3, :3].T + mw[:3, 3]
        eval_ob.to_mesh_clear()

        posed_elen = np.linalg.norm(posed_pts[v_edges[:, 0]] - posed_pts[v_edges[:, 1]], axis=1)
        ratios = posed_elen / v_rest_len
        top_idx = np.argsort(ratios)[-5:][::-1]
        top_edges = []
        for idx in top_idx:
            va, vb = int(v_edges[idx, 0]), int(v_edges[idx, 1])
            top_edges.append({
                "ratio": round(float(ratios[idx]), 3),
                "va": va,
                "vb": vb,
                "pa": [round(float(x), 4) for x in rest_pts[va]],
                "pb": [round(float(x), 4) for x in rest_pts[vb]],
            })
        pmax = float(ratios[top_idx[0]]) if len(top_idx) > 0 else 1.0
        p999 = float(np.percentile(ratios, 99.9)) if len(ratios) > 0 else 1.0
        worst_stretch = max(worst_stretch, pmax)
        worst_p999 = max(worst_p999, p999)
        report["poses"][pname] = {
            "max_edge_stretch": round(pmax, 3),
            "p999_edge_stretch": round(p999, 3),
            "p99_edge_stretch": round(float(np.percentile(ratios, 99)), 3),
            "top_edges": top_edges[:3],
        }

        if pname == "arms_overhead":
            disp = np.linalg.norm(posed_pts - rest_pts, axis=1)
            for zname, b in zones.items():
                m = np.ones(len(rest_pts), dtype=bool)
                if "z_min" in b:
                    m &= rest_pts[:, 2] >= float(b["z_min"])
                if "z_max" in b:
                    m &= rest_pts[:, 2] <= float(b["z_max"])
                if "abs_x_min" in b:
                    m &= np.abs(rest_pts[:, 0]) >= float(b["abs_x_min"])
                if "abs_x_max" in b:
                    m &= np.abs(rest_pts[:, 0]) <= float(b["abs_x_max"])
                if "y_min" in b:
                    m &= rest_pts[:, 1] >= float(b["y_min"])
                if "y_max" in b:
                    m &= rest_pts[:, 1] <= float(b["y_max"])
                cnt = int(m.sum())
                report[zname] = {
                    "verts": cnt,
                    "max_disp_m": round(float(disp[m].max()), 5) if cnt > 0 else 0.0,
                    "p95_disp_m": round(float(np.percentile(disp[m], 95)), 5) if cnt > 0 else 0.0,
                }

    # Strictly reset to rest pose and verify zero non-identity pose bones
    pl.reset_pose(arm_ob)
    non_id = 0
    for pb in arm_ob.pose.bones:
        if pb.location.length > 1e-6 or abs(pb.rotation_quaternion.w - 1.0) > 1e-6 or (pb.scale - Vector((1, 1, 1))).length > 1e-6:
            non_id += 1
    assert non_id == 0, f"Rest pose reset failed: {non_id} non-identity bones!"
    report["worst_edge_stretch"] = round(worst_stretch, 3)
    report["worst_p999_edge_stretch"] = round(worst_p999, 3)
    report["rest_pose_non_identity_bones"] = non_id
    if worst_p999 > p999_limit or worst_stretch > max_stretch_limit:
        raise RuntimeError(
            f"Pose deformation self-check FAILED on {mesh_ob.name}: worst_p999={worst_p999:.3f} (lim {p999_limit}), "
            f"worst_edge_stretch={worst_stretch:.3f} (lim {max_stretch_limit})\n"
            + json.dumps(report["poses"], indent=2)
        )
    return report


# Backwards-compatible alias
measure_arms_overhead_stability = measure_all_pose_sanity
