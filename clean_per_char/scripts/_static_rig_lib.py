"""Shared surgical static-to-UE5 rigging helpers for C04_Jopay and C08_Karding.

Owned by @static-rigger-a. Runs LIVE inside Blender 5.3 via Blender MCP
(never launches headless blender.exe, never calls read_factory_settings/open_mainfile).
"""

from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl  # noqa: E402


ARM_BONES_PREFIX = (
    "clavicle_",
    "upperarm_",
    "lowerarm_",
    "hand_",
    "thumb_",
    "index_",
    "middle_",
    "ring_",
    "pinky_",
)

LEG_BONES_PREFIX = (
    "thigh_",
    "calf_",
    "foot_",
    "ball_",
)


def _mesh_world_coords(mesh_ob: bpy.types.Object) -> np.ndarray:
    me = mesh_ob.data
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    mw = np.array(mesh_ob.matrix_world, dtype=np.float64)
    return co @ mw[:3, :3].T + mw[:3, 3]


def find_connected_islands(mesh_ob: bpy.types.Object) -> List[Dict]:
    """Return all connected vertex islands sorted largest-first, including vertex indices & bbox."""
    pl._ensure_object_mode()
    me = mesh_ob.data
    co = _mesh_world_coords(mesh_ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()

    visited = np.zeros(len(bm.verts), dtype=bool)
    islands: List[Dict] = []
    for v in bm.verts:
        if visited[v.index]:
            continue
        stack = [v]
        visited[v.index] = True
        idxs: List[int] = []
        while stack:
            cur = stack.pop()
            idxs.append(cur.index)
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if not visited[o.index]:
                    visited[o.index] = True
                    stack.append(o)
        pts = co[idxs]
        lo = pts.min(axis=0)
        hi = pts.max(axis=0)
        cen = pts.mean(axis=0)
        islands.append({
            "verts": len(idxs),
            "indices": idxs,
            "bbox_min": [round(float(x), 4) for x in lo],
            "bbox_max": [round(float(x), 4) for x in hi],
            "centroid": [round(float(x), 4) for x in cen],
            "size": [round(float(hi[i] - lo[i]), 4) for i in range(3)],
        })
    bm.free()
    islands.sort(key=lambda d: d["verts"], reverse=True)
    for rank, isl in enumerate(islands):
        isl["rank"] = rank
    return islands


def analyze_mesh_anatomy(mesh_ob: bpy.types.Object) -> Dict:
    """Measure cross-sections, islands, facing direction, arms, and legs for surgical joint fitting."""
    co = _mesh_world_coords(mesh_ob)
    lo = co.min(axis=0)
    hi = co.max(axis=0)
    H = float(hi[2] - lo[2])

    # Facing direction check from feet (lowest 5% of height)
    foot_pts = co[co[:, 2] < lo[2] + 0.05 * H]
    ankle_pts = co[(co[:, 2] >= lo[2] + 0.06 * H) & (co[:, 2] <= lo[2] + 0.11 * H)]
    foot_y_min = float(foot_pts[:, 1].min()) if len(foot_pts) else 0.0
    foot_y_max = float(foot_pts[:, 1].max()) if len(foot_pts) else 0.0
    ankle_y_med = float(np.median(ankle_pts[:, 1])) if len(ankle_pts) else 0.0
    toe_ext_neg_y = ankle_y_med - foot_y_min
    toe_ext_pos_y = foot_y_max - ankle_y_med
    facing_guess = "-Y" if toe_ext_neg_y >= toe_ext_pos_y else "+Y"

    # Connected islands summary (without huge index arrays)
    islands_full = find_connected_islands(mesh_ob)
    islands_summary = [
        {k: v for k, v in isl.items() if k != "indices"}
        for isl in islands_full[:25]
    ]

    # 34 Z-slices from bottom to top
    z_slices = []
    n_slices = 34
    for i in range(n_slices):
        f0 = i / n_slices
        f1 = (i + 1) / n_slices
        z0 = lo[2] + f0 * H
        z1 = lo[2] + f1 * H
        m = (co[:, 2] >= z0) & (co[:, 2] < z1)
        pts = co[m]
        if len(pts) == 0:
            continue
        row = {
            "z_frac": round(0.5 * (f0 + f1), 3),
            "z": round(0.5 * (z0 + z1), 4),
            "n": int(len(pts)),
            "x": [round(float(pts[:, 0].min()), 4), round(float(pts[:, 0].max()), 4)],
            "y": [round(float(pts[:, 1].min()), 4), round(float(pts[:, 1].max()), 4)],
        }
        # Center band (|x| < 0.08*H)
        cm = np.abs(pts[:, 0]) < 0.08 * H
        if cm.any():
            cpts = pts[cm]
            row["center_y"] = [
                round(float(cpts[:, 1].min()), 4),
                round(float(np.median(cpts[:, 1])), 4),
                round(float(cpts[:, 1].max()), 4),
            ]
        # Left (+X) and Right (-X) leg centroids below 52% H
        if 0.5 * (f0 + f1) < 0.54:
            lm = pts[:, 0] > 0.015 * H
            rm = pts[:, 0] < -0.015 * H
            if lm.any():
                lp = pts[lm]
                row["L_xy"] = [round(float(np.median(lp[:, 0])), 4), round(float(np.median(lp[:, 1])), 4)]
            if rm.any():
                rp = pts[rm]
                row["R_xy"] = [round(float(np.median(rp[:, 0])), 4), round(float(np.median(rp[:, 1])), 4)]
        z_slices.append(row)

    # X-profile for arms (Z in 0.25*H .. 0.85*H) on both +X (L) and -X (R)
    arm_band = co[(co[:, 2] >= lo[2] + 0.25 * H) & (co[:, 2] <= lo[2] + 0.85 * H)]
    max_abs_x = float(np.abs(arm_band[:, 0]).max()) if len(arm_band) else 0.3 * H
    x_bins_l = []
    x_bins_r = []
    n_xb = 16
    x_start = 0.07 * H
    if max_abs_x > x_start + 0.01:
        edges = np.linspace(x_start, max_abs_x, n_xb + 1)
        for i in range(n_xb):
            a, b = edges[i], edges[i + 1]
            lp = arm_band[(arm_band[:, 0] >= a) & (arm_band[:, 0] < b)]
            if len(lp) >= 5:
                x_bins_l.append({
                    "x": round(0.5 * (a + b), 4),
                    "n": int(len(lp)),
                    "y_med": round(float(np.median(lp[:, 1])), 4),
                    "y_rng": [round(float(lp[:, 1].min()), 4), round(float(lp[:, 1].max()), 4)],
                    "z_med": round(float(np.median(lp[:, 2])), 4),
                    "z_rng": [round(float(lp[:, 2].min()), 4), round(float(lp[:, 2].max()), 4)],
                })
            rp = arm_band[(arm_band[:, 0] <= -a) & (arm_band[:, 0] > -b)]
            if len(rp) >= 5:
                x_bins_r.append({
                    "x": round(-0.5 * (a + b), 4),
                    "n": int(len(rp)),
                    "y_med": round(float(np.median(rp[:, 1])), 4),
                    "y_rng": [round(float(rp[:, 1].min()), 4), round(float(rp[:, 1].max()), 4)],
                    "z_med": round(float(np.median(rp[:, 2])), 4),
                    "z_rng": [round(float(rp[:, 2].min()), 4), round(float(rp[:, 2].max()), 4)],
                })

    return {
        "verts": int(len(co)),
        "bbox_min": [round(float(x), 5) for x in lo],
        "bbox_max": [round(float(x), 5) for x in hi],
        "height": round(H, 5),
        "width_x": round(float(hi[0] - lo[0]), 5),
        "depth_y": round(float(hi[1] - lo[1]), 5),
        "facing_check": {
            "guess": facing_guess,
            "ankle_y_med": round(ankle_y_med, 4),
            "foot_y_min": round(foot_y_min, 4),
            "foot_y_max": round(foot_y_max, 4),
            "toe_ext_neg_y": round(toe_ext_neg_y, 4),
            "toe_ext_pos_y": round(toe_ext_pos_y, 4),
        },
        "island_count": len(islands_full),
        "islands_top25": islands_summary,
        "z_slices": z_slices,
        "arm_x_bins_L": x_bins_l,
        "arm_x_bins_R": x_bins_r,
    }


def estimate_initial_landmarks(mesh_ob: bpy.types.Object) -> Dict:
    """Estimate initial symmetric anatomical landmarks from mesh cross-sections for Stage 1 X-ray preview."""
    co = _mesh_world_coords(mesh_ob)
    lo = co.min(axis=0)
    hi = co.max(axis=0)
    H = float(hi[2] - lo[2])

    def _med_xy(z_center: float, z_half: float, x_min: float = -10.0, x_max: float = 10.0, y_pct: float = 50.0):
        m = (
            (co[:, 2] >= z_center - z_half)
            & (co[:, 2] <= z_center + z_half)
            & (co[:, 0] >= x_min)
            & (co[:, 0] <= x_max)
        )
        pts = co[m]
        if len(pts) < 3:
            return None
        return float(np.median(pts[:, 0])), float(np.percentile(pts[:, 1], y_pct))

    # Torso centerline Y (use front-biased 45th percentile in mid-torso so rear capes don't pull spine out the back)
    torso_y_samples = []
    for zf in (0.50, 0.56, 0.62, 0.68):
        r = _med_xy(zf * H, 0.025 * H, -0.07 * H, 0.07 * H, y_pct=45.0)
        if r:
            torso_y_samples.append(r[1])
    y_torso = float(np.median(torso_y_samples)) if torso_y_samples else 0.0

    # Crotch detection: lowest Z in [0.35*H, 0.55*H] where center band |x|<0.012*H has vertices
    z_crotch = 0.45 * H
    for zf in np.linspace(0.34, 0.55, 43):
        m = (
            (co[:, 2] >= (zf - 0.006) * H)
            & (co[:, 2] <= (zf + 0.006) * H)
            & (np.abs(co[:, 0]) < 0.012 * H)
            & (np.abs(co[:, 1] - y_torso) < 0.10 * H)
        )
        if int(m.sum()) >= 6:
            z_crotch = float(zf * H)
            break
    z_crotch = max(0.38 * H, min(0.52 * H, z_crotch))

    # Head center (top 18% of height)
    head_pts = co[(co[:, 2] >= 0.80 * H) & (co[:, 2] <= 0.96 * H) & (np.abs(co[:, 0]) < 0.12 * H)]
    y_head = float(np.percentile(head_pts[:, 1], 45.0)) if len(head_pts) >= 10 else y_torso

    # Neck pinch detection between 0.68*H and 0.84*H (front half y <= y_head + 0.03*H to avoid long back hair/cape)
    z_neck = 0.74 * H
    best_w = 1e9
    for zf in np.linspace(0.69, 0.83, 29):
        m = (
            (co[:, 2] >= (zf - 0.008) * H)
            & (co[:, 2] <= (zf + 0.008) * H)
            & (np.abs(co[:, 0]) < 0.14 * H)
            & (co[:, 1] <= y_head + 0.04 * H)
        )
        pts = co[m]
        if len(pts) >= 8:
            w = float(np.percentile(pts[:, 0], 95) - np.percentile(pts[:, 0], 5))
            if w < best_w:
                best_w = w
                z_neck = float(zf * H)

    # Legs (average symmetric L & R measurements)
    z_hip = min(z_crotch + 0.025 * H, 0.52 * H)
    z_knee = 0.53 * z_hip
    z_ankle = 0.065 * H

    def _sym_leg_xy(z_c: float, z_h: float, default_x: float):
        l = _med_xy(z_c, z_h, 0.015 * H, 0.22 * H, y_pct=50.0)
        r = _med_xy(z_c, z_h, -0.22 * H, -0.015 * H, y_pct=50.0)
        xs, ys = [], []
        if l:
            xs.append(abs(l[0]))
            ys.append(l[1])
        if r:
            xs.append(abs(r[0]))
            ys.append(r[1])
        return (float(np.mean(xs)) if xs else default_x, float(np.mean(ys)) if ys else y_torso)

    hip_x, hip_y = _sym_leg_xy(z_hip - 0.02 * H, 0.025 * H, 0.055 * H)
    hip_x = max(0.038 * H, min(0.085 * H, hip_x))
    knee_x, knee_y = _sym_leg_xy(z_knee, 0.025 * H, 0.065 * H)
    ankle_x, ankle_y = _sym_leg_xy(z_ankle, 0.020 * H, 0.075 * H)

    # Feet front/ball/toe
    lfoot = co[(co[:, 2] < 0.05 * H) & (co[:, 0] > 0.01 * H)]
    rfoot = co[(co[:, 2] < 0.05 * H) & (co[:, 0] < -0.01 * H)]
    f_ys = []
    f_xs = []
    if len(lfoot) >= 5:
        f_ys.append(float(np.percentile(lfoot[:, 1], 4)))
        f_xs.append(float(np.median(lfoot[:, 0])))
    if len(rfoot) >= 5:
        f_ys.append(float(np.percentile(rfoot[:, 1], 4)))
        f_xs.append(float(abs(np.median(rfoot[:, 0]))))
    toe_y = float(np.mean(f_ys)) if f_ys else (ankle_y - 0.09 * H)
    foot_x = float(np.mean(f_xs)) if f_xs else ankle_x
    ball_y = ankle_y + 0.60 * (toe_y - ankle_y)
    toe_tip_y = ankle_y + 0.88 * (toe_y - ankle_y)

    # Arms: trace outer vertices beyond torso half-width
    arm_pts = co[(co[:, 2] >= 0.25 * H) & (co[:, 2] <= z_neck + 0.03 * H)]
    max_x_l = float(np.percentile(arm_pts[:, 0], 99.7)) if len(arm_pts) else 0.28 * H
    max_x_r = float(abs(np.percentile(arm_pts[:, 0], 0.3))) if len(arm_pts) else 0.28 * H
    x_tip = 0.5 * (max_x_l + max_x_r)

    sh_x = min(max(0.088 * H, 0.32 * x_tip), 0.125 * H)
    sh_z = z_neck - 0.032 * H
    wrist_x = max(sh_x + 0.08 * H, x_tip - 0.055 * H)
    elbow_x = sh_x + 0.48 * (wrist_x - sh_x)

    def _sym_arm_yz(x_target: float, x_half: float, fallback_y: float, fallback_z: float):
        lp = arm_pts[(arm_pts[:, 0] >= x_target - x_half) & (arm_pts[:, 0] <= x_target + x_half)]
        rp = arm_pts[(arm_pts[:, 0] <= -(x_target - x_half)) & (arm_pts[:, 0] >= -(x_target + x_half))]
        pts = np.vstack([lp, rp]) if (len(lp) and len(rp)) else (lp if len(lp) else rp)
        if len(pts) < 5:
            return fallback_y, fallback_z
        # Use front-biased 45th percentile Y so cape behind arm doesn't pull arm joints backward
        return float(np.percentile(pts[:, 1], 45.0)), float(np.median(pts[:, 2]))

    sh_y, sh_z_m = _sym_arm_yz(sh_x + 0.015 * H, 0.02 * H, y_torso, sh_z)
    sh_z = 0.5 * sh_z + 0.5 * min(sh_z_m, z_neck - 0.015 * H)
    elbow_y, elbow_z = _sym_arm_yz(elbow_x, 0.02 * H, sh_y + 0.005 * H, sh_z - 0.10 * H)
    wrist_y, wrist_z = _sym_arm_yz(wrist_x, 0.02 * H, elbow_y - 0.01 * H, elbow_z - 0.09 * H)
    tip_y, tip_z = _sym_arm_yz(x_tip - 0.012 * H, 0.018 * H, wrist_y - 0.01 * H, wrist_z - 0.05 * H)

    # Slight anatomical IK bend hints (elbow slightly +Y back, knee slightly -Y forward)
    line_elbow_y = 0.5 * (sh_y + wrist_y)
    if elbow_y < line_elbow_y + 0.003 * H:
        elbow_y = line_elbow_y + 0.004 * H
    line_knee_y = 0.5 * (hip_y + ankle_y)
    if knee_y > line_knee_y - 0.003 * H:
        knee_y = line_knee_y - 0.004 * H

    return {
        "height": round(H, 5),
        "pelvis": [0.0, round(y_torso, 4), round(z_hip + 0.028 * H, 4)],
        "spine_01": [0.0, round(y_torso, 4), round(z_hip + 0.055 * H, 4)],
        "spine_top": [0.0, round(0.5 * (y_torso + y_head), 4), round(z_neck - 0.012 * H, 4)],
        "neck_01": [0.0, round(0.4 * y_torso + 0.6 * y_head, 4), round(z_neck, 4)],
        "neck_02": [0.0, round(y_head, 4), round(z_neck + 0.032 * H, 4)],
        "head_pivot": [0.0, round(y_head, 4), round(z_neck + 0.062 * H, 4)],
        "head_top": [0.0, round(y_head, 4), round(min(z_neck + 0.165 * H, 0.94 * H), 4)],
        "clavicle_head": [round(0.024 * H, 4), round(sh_y, 4), round(z_neck - 0.018 * H, 4)],
        "shoulder": [round(sh_x, 4), round(sh_y, 4), round(sh_z, 4)],
        "elbow": [round(elbow_x, 4), round(elbow_y, 4), round(elbow_z, 4)],
        "wrist": [round(wrist_x, 4), round(wrist_y, 4), round(wrist_z, 4)],
        "hand_tip": [round(x_tip - 0.006 * H, 4), round(tip_y, 4), round(tip_z, 4)],
        "hip": [round(hip_x, 4), round(hip_y, 4), round(z_hip, 4)],
        "knee": [round(knee_x, 4), round(knee_y, 4), round(z_knee, 4)],
        "ankle": [round(ankle_x, 4), round(ankle_y, 4), round(z_ankle, 4)],
        "ball": [round(foot_x, 4), round(ball_y, 4), round(0.020 * H, 4)],
        "toe": [round(foot_x, 4), round(toe_tip_y, 4), round(0.016 * H, 4)],
    }


def _v(p: Sequence[float]) -> Vector:
    return Vector((float(p[0]), float(p[1]), float(p[2])))


def _mirror_x(v: Vector) -> Vector:
    return Vector((-v.x, v.y, v.z))


def _lerp(a: Vector, b: Vector, t: float) -> Vector:
    return a.lerp(b, t)


def fit_ue5_skeleton_from_landmarks(
    arm_ob: bpy.types.Object,
    lm: Dict,
    canonical_json: str = pl.CANONICAL_SKELETON_JSON,
) -> Dict:
    """Fit all 80 UE5 canonical bones to exact anatomical landmarks with strict L/R symmetry & mirrored rolls.

    Preserves the EXACT 80 bone names and exact parent-child hierarchy from `_ue5_canonical_skeleton.json`,
    keeps `root` strictly at (0,0,0), and guarantees zero-length == 0 and mirrored L/R rolls == 0 warnings.
    """
    pl._ensure_object_mode()
    with open(canonical_json, "r", encoding="utf-8") as f:
        canon = json.load(f)
    canon_parents = canon["parent_map"]

    pelvis = _v(lm["pelvis"])
    spine_01 = _v(lm["spine_01"])
    spine_top = _v(lm["spine_top"])
    neck_01 = _v(lm["neck_01"])
    neck_02 = _v(lm["neck_02"])
    head_pivot = _v(lm["head_pivot"])
    head_top = _v(lm["head_top"])

    clav_h = _v(lm["clavicle_head"])
    sh = _v(lm["shoulder"])
    el = _v(lm["elbow"])
    wr = _v(lm["wrist"])
    htip = _v(lm["hand_tip"])

    hip = _v(lm["hip"])
    knee = _v(lm["knee"])
    ankle = _v(lm["ankle"])
    ball = _v(lm["ball"])
    toe = _v(lm["toe"])

    # Spine points: 5 connected segments from spine_01 -> spine_top
    sp_pts = [_lerp(spine_01, spine_top, i / 5.0) for i in range(6)]
    # Slight anatomical S-curve optional from landmarks
    if "spine_mid_y" in lm:
        for i in range(1, 5):
            w = math.sin(math.pi * i / 5.0)
            sp_pts[i].y = sp_pts[i].y * (1.0 - w) + float(lm["spine_mid_y"]) * w

    # Construct left hand local orthonormal basis
    hand_vec = htip - wr
    hand_len = max(hand_vec.length, 0.045)
    u_fwd = hand_vec.normalized()
    # Thumb direction points forward (-Y) orthogonalized to u_fwd
    thumb_ref = _v(lm.get("thumb_dir", (0.0, -1.0, 0.0)))
    u_thumb = thumb_ref - u_fwd * thumb_ref.dot(u_fwd)
    if u_thumb.length < 1e-4:
        u_thumb = Vector((0.0, -1.0, 0.0)) - u_fwd * (-u_fwd.y)
    u_thumb.normalize()
    # Back of left hand (dorsal normal): u_thumb x u_fwd (check outward +X / +Z orientation)
    u_dorsal = u_thumb.cross(u_fwd).normalized()
    if u_dorsal.x < 0.0:
        u_dorsal = -u_dorsal

    hand_w = float(lm.get("hand_width", 0.42 * hand_len))
    finger_curl = float(lm.get("finger_curl", 0.08))

    # Build bone specification dict: name -> (head_vec, tail_vec, z_align_vec)
    # Centerline bones (X=0, Z aligned to (-1,0,0) matching canonical UE5 Mannequin)
    z_center = Vector((-1.0, 0.0, 0.0))
    specs: Dict[str, Tuple[Vector, Vector, Vector]] = {
        "root": (Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.25, 0.0)), Vector((0.0, 0.0, 1.0))),
        "pelvis": (pelvis, sp_pts[1], z_center),
        "spine_01": (sp_pts[0], sp_pts[1], z_center),
        "spine_02": (sp_pts[1], sp_pts[2], z_center),
        "spine_03": (sp_pts[2], sp_pts[3], z_center),
        "spine_04": (sp_pts[3], sp_pts[4], z_center),
        "spine_05": (sp_pts[4], sp_pts[5], z_center),
        "neck_01": (neck_01, neck_02, z_center),
        "neck_02": (neck_02, head_pivot, z_center),
        "head": (head_pivot, head_top, z_center),
    }

    # Left limb bones (+X), with clean anatomical roll vectors (auto-mirrored to _r!)
    # Arm roll: local +Z points upward/outward in XZ plane (matches canonical UE5 upperarm/lowerarm!)
    u_arm_z = Vector((0.0, 0.0, 1.0))
    # Ensure non-collinear with upperarm/lowerarm
    ua_dir = (el - sh).normalized()
    z_ua = Vector((0.0, 0.0, 1.0)) if abs(ua_dir.z) < 0.92 else Vector((1.0, 0.0, 0.0))
    la_dir = (wr - el).normalized()
    z_la = Vector((0.0, 0.0, 1.0)) if abs(la_dir.z) < 0.92 else Vector((1.0, 0.0, 0.0))

    left_specs: Dict[str, Tuple[Vector, Vector, Vector]] = {
        "clavicle_l": (clav_h, sh, u_arm_z),
        "upperarm_l": (sh, el, z_ua),
        "upperarm_twist_01_l": (_lerp(sh, el, 0.25), _lerp(sh, el, 0.55), z_ua),
        "upperarm_twist_02_l": (_lerp(sh, el, 0.55), _lerp(sh, el, 0.85), z_ua),
        "lowerarm_l": (el, wr, z_la),
        "lowerarm_twist_02_l": (_lerp(el, wr, 0.25), _lerp(el, wr, 0.55), z_la),
        "lowerarm_twist_01_l": (_lerp(el, wr, 0.55), _lerp(el, wr, 0.85), z_la),
        "hand_l": (wr, wr + u_fwd * (0.42 * hand_len), u_dorsal),
    }

    # Four fingers: index, middle, ring, pinky
    finger_layout = [
        # (prefix, lateral_frac, mc_start_frac, knuckle_frac, len_frac)
        ("index",  +0.30, 0.16, 0.54, 0.42),
        ("middle", +0.08, 0.16, 0.56, 0.46),
        ("ring",   -0.14, 0.16, 0.53, 0.41),
        ("pinky",  -0.34, 0.16, 0.49, 0.33),
    ]
    for fname, lat, mc_s, kn_f, flen_f in finger_layout:
        lat_vec = u_thumb * (lat * hand_w)
        mc_h = wr + u_fwd * (mc_s * hand_len) + lat_vec * 0.55
        kn = wr + u_fwd * (kn_f * hand_len) + lat_vec
        flen = flen_f * hand_len
        d1 = (u_fwd - u_dorsal * (finger_curl * 0.5)).normalized()
        d2 = (u_fwd - u_dorsal * (finger_curl * 1.2)).normalized()
        d3 = (u_fwd - u_dorsal * (finger_curl * 1.8)).normalized()
        p1 = kn + d1 * (0.42 * flen)
        p2 = p1 + d2 * (0.31 * flen)
        p3 = p2 + d3 * (0.27 * flen)
        left_specs[f"{fname}_metacarpal_l"] = (mc_h, kn, u_dorsal)
        left_specs[f"{fname}_01_l"] = (kn, p1, u_dorsal)
        left_specs[f"{fname}_02_l"] = (p1, p2, u_dorsal)
        left_specs[f"{fname}_03_l"] = (p2, p3, u_dorsal)

    # Thumb: 3 bones branching forward/thumb-ward from wrist
    th_h = wr + u_fwd * (0.14 * hand_len) + u_thumb * (0.34 * hand_w) - u_dorsal * (0.08 * hand_w)
    th_dir1 = (u_fwd * 0.65 + u_thumb * 0.72 - u_dorsal * 0.22).normalized()
    th_dir2 = (u_fwd * 0.78 + u_thumb * 0.58 - u_dorsal * 0.24).normalized()
    th_len = 0.52 * hand_len
    th1 = th_h + th_dir1 * (0.38 * th_len)
    th2 = th1 + th_dir2 * (0.33 * th_len)
    th3 = th2 + th_dir2 * (0.29 * th_len)
    th_z = u_dorsal.lerp(u_thumb, 0.35).normalized()
    left_specs["thumb_01_l"] = (th_h, th1, th_z)
    left_specs["thumb_02_l"] = (th1, th2, th_z)
    left_specs["thumb_03_l"] = (th2, th3, th_z)

    # Legs (local +Z points forward -Y so knee/ankle X-hinge is super clean & mirrored cleanly!)
    z_leg = Vector((0.0, -1.0, 0.0))
    z_foot = Vector((0.0, 0.0, 1.0))
    left_specs.update({
        "thigh_l": (hip, knee, z_leg),
        "thigh_twist_01_l": (_lerp(hip, knee, 0.25), _lerp(hip, knee, 0.55), z_leg),
        "thigh_twist_02_l": (_lerp(hip, knee, 0.55), _lerp(hip, knee, 0.85), z_leg),
        "calf_l": (knee, ankle, z_leg),
        "calf_twist_02_l": (_lerp(knee, ankle, 0.25), _lerp(knee, ankle, 0.55), z_leg),
        "calf_twist_01_l": (_lerp(knee, ankle, 0.55), _lerp(knee, ankle, 0.85), z_leg),
        "foot_l": (ankle, ball, z_foot),
        "ball_l": (ball, toe, z_foot),
    })

    # Add left and exact X-mirrored right bones
    for lname, (lh, lt, lz) in left_specs.items():
        specs[lname] = (lh, lt, lz)
        assert lname.endswith("_l"), f"Expected _l bone, got {lname}"
        rname = lname[:-2] + "_r"
        specs[rname] = (_mirror_x(lh), _mirror_x(lt), _mirror_x(lz))

    # Sanity check: exact 80 canonical bones
    if set(specs.keys()) != set(canon_parents.keys()):
        missing = sorted(set(canon_parents.keys()) - set(specs.keys()))
        extra = sorted(set(specs.keys()) - set(canon_parents.keys()))
        raise RuntimeError(f"Landmark bone spec mismatch! missing={missing}, extra={extra}")

    # Apply to armature in Edit Mode while preserving exact canonical parent hierarchy
    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")

    ebones = arm_ob.data.edit_bones
    # Disconnect first so editing head/tail never drags parent/child unexpectedly
    for eb in ebones:
        eb.use_connect = False

    # Position every bone
    for bname, (bh, bt, bz) in specs.items():
        eb = ebones[bname]
        eb.head = bh
        eb.tail = bt
        if bname == "root":
            eb.roll = 0.0
        else:
            eb.align_roll(bz)
        eb.use_deform = True

    # Verify exact canonical parent hierarchy & reconnect strictly adjacent chains
    for bname, pname in canon_parents.items():
        eb = ebones[bname]
        if pname is None:
            eb.parent = None
        else:
            eb.parent = ebones[pname]
            # Connect only when head strictly equals parent tail (clean chain, excluding twist bones)
            if "twist" not in bname and (eb.head - eb.parent.tail).length < 1e-4:
                eb.use_connect = True

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    # Verify UE5 skeleton parity + exact L/R roll symmetry
    sk_check = pl.verify_ue5_skeleton(arm_ob, canonical_json=canonical_json)
    roll_bad = []
    pos_bad = []
    bones = arm_ob.data.bones
    for b in bones:
        if b.name.endswith("_l"):
            rname = b.name[:-2] + "_r"
            rb = bones[rname]
            za = b.matrix_local.to_3x3().col[2]
            zb = rb.matrix_local.to_3x3().col[2]
            if abs(za.x + zb.x) > 0.02 or abs(za.y - zb.y) > 0.02 or abs(za.z - zb.z) > 0.02:
                roll_bad.append(b.name)
            dh = (b.head_local - _mirror_x(rb.head_local)).length
            dt = (b.tail_local - _mirror_x(rb.tail_local)).length
            if dh > 1e-4 or dt > 1e-4:
                pos_bad.append((b.name, round(dh, 5), round(dt, 5)))

    if not sk_check["ok"]:
        raise RuntimeError(f"UE5 skeleton verification FAILED after fit: {sk_check}")
    if roll_bad or pos_bad:
        raise RuntimeError(f"L/R symmetry check FAILED: roll_bad={roll_bad}, pos_bad={pos_bad}")

    return {
        "skeleton_verify": sk_check,
        "lr_roll_bad": roll_bad,
        "lr_pos_bad": pos_bad,
        "landmarks_used": lm,
    }


def skin_via_scaled_voxel_proxy(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    voxel_div: int = 160,
    target_height: float = 1.8,
    exclude_vert_indices: Optional[Set[int]] = None,
) -> Dict:
    """Skin multi-island Tripo mesh via scaled voxel-remeshed closed proxy + DATA_TRANSFER.

    - Disables `use_deform` on `root` and all `*_twist_*` bones during bone heat so zero weight
      lands on `root` or bleeds across elbows/knees from twist bones!
    - Scales mesh + armature to ~1.8m for Blender bone heat stability.
    - Remeshes closed voxel proxy at `max_dim / voxel_div`, runs `ARMATURE_AUTO`, transfers
      weights back via `DATA_TRANSFER` (`POLYINTERP_NEAREST`), removes proxy, restores 1.0 scale.
    - Re-enables `use_deform = True` on all 80 bones afterward.
    """
    pl._ensure_object_mode()
    scene = bpy.context.scene

    # Clear existing armature modifiers & vertex groups on target mesh
    for m in [m for m in mesh_ob.modifiers if m.type == "ARMATURE"]:
        mesh_ob.modifiers.remove(m)
    mesh_ob.parent = None
    mesh_ob.vertex_groups.clear()

    # Temporarily disable deform on root & twist bones during bone heat
    disabled_bones = []
    for b in arm_ob.data.bones:
        if b.name == "root" or "twist" in b.name:
            if b.use_deform:
                b.use_deform = False
                disabled_bones.append(b.name)

    lo, hi = pl._world_bbox([mesh_ob])
    h = max(float(hi.z - lo.z), 1e-4)
    k = target_height / h

    arm_mw = arm_ob.matrix_world.copy()
    mesh_mw = mesh_ob.matrix_world.copy()

    proxy = None
    proxy_me = None
    proxy_verts = 0
    proxy_unweighted = 0
    used_voxel_div = voxel_div

    try:
        # Scale up to ~1.8m for heat weighting
        S = Matrix.Scale(k, 4)
        arm_ob.matrix_world = S @ arm_mw
        mesh_ob.matrix_world = S @ mesh_mw
        bpy.context.view_layer.update()

        def _try_proxy_bind(div: int):
            nonlocal proxy, proxy_me
            if proxy is not None:
                pm = proxy.data
                bpy.data.objects.remove(proxy, do_unlink=True)
                if pm and pm.users == 0:
                    bpy.data.meshes.remove(pm)
                proxy = None
            proxy = mesh_ob.copy()
            proxy.name = "_TMP_SkinProxy"
            proxy_me = mesh_ob.data.copy()
            proxy_me.name = "_TMP_SkinProxy_Mesh"
            proxy.data = proxy_me
            proxy.modifiers.clear()
            proxy.vertex_groups.clear()
            proxy.parent = None
            proxy.matrix_world = mesh_ob.matrix_world.copy()
            scene.collection.objects.link(proxy)
            bpy.context.view_layer.update()

            # Optionally strip detached garment islands (e.g. cape / plush bag) on proxy ONLY
            # so bone heat weights on body & bare arms have ZERO garment fusion!
            if exclude_vert_indices:
                bm_p = bmesh.new()
                bm_p.from_mesh(proxy.data)
                bm_p.verts.ensure_lookup_table()
                del_verts = [bm_p.verts[i] for i in exclude_vert_indices if 0 <= i < len(bm_p.verts)]
                if del_verts:
                    bmesh.ops.delete(bm_p, geom=del_verts, context="VERTS")
                    bm_p.to_mesh(proxy.data)
                    proxy.data.update()
                bm_p.free()

            # Apply scale on proxy so remesh_voxel_size is exact in scaled meters
            with bpy.context.temp_override(
                object=proxy, active_object=proxy,
                selected_objects=[proxy], selected_editable_objects=[proxy],
            ):
                bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
            bpy.context.view_layer.update()

            max_dim = max(float(d) for d in proxy.dimensions)
            proxy.data.remesh_voxel_size = max_dim / float(div)
            proxy.data.use_remesh_preserve_volume = True
            with bpy.context.temp_override(
                object=proxy, active_object=proxy,
                selected_objects=[proxy], selected_editable_objects=[proxy],
            ):
                res_rm = bpy.ops.object.voxel_remesh()
                if res_rm != {"FINISHED"}:
                    raise RuntimeError(f"voxel_remesh failed: {res_rm}")

            bpy.context.view_layer.update()
            bpy.ops.object.select_all(action="DESELECT")
            proxy.select_set(True)
            arm_ob.select_set(True)
            bpy.context.view_layer.objects.active = arm_ob
            bpy.ops.object.parent_set(type="ARMATURE_AUTO", keep_transform=True)
            bpy.context.view_layer.update()

            deform_set = {b.name for b in arm_ob.data.bones if b.use_deform}
            gi = {g.index for g in proxy.vertex_groups if g.name in deform_set}
            unw = sum(
                1 for v in proxy.data.vertices
                if not any(g.group in gi and g.weight > 1e-4 for g in v.groups)
            )
            return len(proxy.data.vertices), unw

        proxy_verts, proxy_unweighted = _try_proxy_bind(voxel_div)
        if proxy_unweighted > 0.05 * max(proxy_verts, 1):
            # Retry with slightly coarser watertight proxy if heat failed on fine voxels
            used_voxel_div = 110
            proxy_verts, proxy_unweighted = _try_proxy_bind(used_voxel_div)
        if proxy_unweighted > 0.20 * max(proxy_verts, 1):
            raise RuntimeError(
                f"Bone heat weighting failed on voxel proxy! unweighted={proxy_unweighted}/{proxy_verts}"
            )
        if proxy_unweighted > 0:
            # Repair any rare stray proxy verts before data transfer
            pl.clean_weights_data_api(proxy, limit=6, min_w=0.005, arm_ob=arm_ob, repair_unweighted=True)

        # Transfer vertex groups back from proxy to untouched original mesh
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

    finally:
        # Clean up proxy and restore exact 1.0 scale + deform flags
        if proxy is not None and proxy.name in bpy.data.objects:
            pm = proxy.data
            bpy.data.objects.remove(proxy, do_unlink=True)
            if pm and pm.users == 0:
                bpy.data.meshes.remove(pm)
        arm_ob.matrix_world = arm_mw
        mesh_ob.matrix_world = mesh_mw
        for bname in disabled_bones:
            arm_ob.data.bones[bname].use_deform = True
        bpy.context.view_layer.update()

    # Bind mesh cleanly to armature at 1.0 scale
    mesh_ob.parent = arm_ob
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
    mod = mesh_ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_ob
    bpy.context.view_layer.update()

    return {
        "scale_factor": round(k, 4),
        "voxel_div": used_voxel_div,
        "proxy_verts": proxy_verts,
        "proxy_unweighted_before_repair": proxy_unweighted,
        "mesh_vgroups": len(mesh_ob.vertex_groups),
    }


def _get_or_create_vg(mesh_ob: bpy.types.Object, name: str) -> bpy.types.VertexGroup:
    vg = mesh_ob.vertex_groups.get(name)
    if vg is None:
        vg = mesh_ob.vertex_groups.new(name=name)
    return vg


def _read_weights_dict(mesh_ob: bpy.types.Object) -> List[Dict[str, float]]:
    """Read per-vertex weights into a list of {bone_name: weight} dicts (fast pure Data API)."""
    idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    out: List[Dict[str, float]] = []
    for v in mesh_ob.data.vertices:
        d = {}
        for g in v.groups:
            nm = idx_to_name.get(g.group)
            if nm and g.weight > 1e-6:
                d[nm] = float(g.weight)
        out.append(d)
    return out


def _write_weights_dict(mesh_ob: bpy.types.Object, weights: List[Dict[str, float]]) -> None:
    """Write per-vertex {bone_name: weight} dicts back cleanly via pure Data API."""
    n_verts = len(mesh_ob.data.vertices)
    assert len(weights) == n_verts
    # Ensure all referenced groups exist
    all_names: Set[str] = set()
    for d in weights:
        all_names.update(d.keys())
    for nm in sorted(all_names):
        _get_or_create_vg(mesh_ob, nm)

    all_idx = list(range(n_verts))
    for vg in mesh_ob.vertex_groups:
        vg.remove(all_idx)

    by_group: Dict[str, List[Tuple[int, float]]] = {}
    for v_idx, d in enumerate(weights):
        s = sum(w for w in d.values() if w > 1e-6)
        if s <= 1e-9:
            continue
        for nm, w in d.items():
            if w > 1e-6:
                by_group.setdefault(nm, []).append((v_idx, w / s))

    for nm, pairs in by_group.items():
        vg = mesh_ob.vertex_groups[nm]
        for v_idx, w in pairs:
            vg.add((v_idx,), w, "REPLACE")
    mesh_ob.data.update()


def smooth_weights_on_subset(
    mesh_ob: bpy.types.Object,
    weights: List[Dict[str, float]],
    vert_indices: Iterable[int],
    iterations: int = 3,
    factor: float = 0.5,
) -> None:
    """Laplacian-smooth weights strictly within a subset of vertices (in-place)."""
    subset = set(vert_indices)
    if not subset or iterations <= 0:
        return
    bm = bmesh.new()
    bm.from_mesh(mesh_ob.data)
    bm.verts.ensure_lookup_table()
    adj: Dict[int, List[int]] = {}
    for idx in subset:
        v = bm.verts[idx]
        adj[idx] = [e.other_vert(v).index for e in v.link_edges if e.other_vert(v).index in subset]
    bm.free()

    for _ in range(iterations):
        nxt: Dict[int, Dict[str, float]] = {}
        for idx in subset:
            nbrs = adj.get(idx)
            if not nbrs:
                continue
            acc: Dict[str, float] = {}
            for nm, w in weights[idx].items():
                acc[nm] = acc.get(nm, 0.0) + w * (1.0 - factor)
            inv_n = factor / len(nbrs)
            for nb in nbrs:
                for nm, w in weights[nb].items():
                    acc[nm] = acc.get(nm, 0.0) + w * inv_n
            nxt[idx] = acc
        for idx, d in nxt.items():
            weights[idx] = d


def polish_common_head_and_feet(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    weights: List[Dict[str, float]],
    jaw_z: float,
    neck_blend_lo: float,
    head_max_abs_x: float = 0.16,
    ankle_z: float = 0.075,
    ball_y: float = -0.04,
    excluded_verts: Optional[Set[int]] = None,
) -> Dict:
    """Enforce rigid 100% head above jawline (with smooth neck ramp) and clean L/R foot separation."""
    co = _mesh_world_coords(mesh_ob)
    excl = excluded_verts or set()
    head_rigid_cnt = 0
    neck_ramp_cnt = 0
    foot_fixed_cnt = 0

    for i in range(len(co)):
        if i in excl:
            continue
        x, y, z = float(co[i, 0]), float(co[i, 1]), float(co[i, 2])

        # Rigid head above jawline (within head X span so raised/T-pose hands aren't touched)
        if z >= jaw_z and abs(x) <= head_max_abs_x:
            weights[i] = {"head": 1.0}
            head_rigid_cnt += 1
        elif neck_blend_lo <= z < jaw_z and abs(x) <= head_max_abs_x:
            # Strip any accidental arm/hand bleed on neck/chin/ear area and blend smoothly toward head
            t = (z - neck_blend_lo) / max(jaw_z - neck_blend_lo, 1e-5)
            t = t * t * (3.0 - 2.0 * t)  # smoothstep
            d = {k: v for k, v in weights[i].items() if not k.startswith(ARM_BONES_PREFIX)}
            if not d:
                d = {"neck_02": 1.0}
            s = sum(d.values())
            d = {k: (v / s) * (1.0 - t) for k, v in d.items()}
            d["head"] = d.get("head", 0.0) + t
            weights[i] = d
            neck_ramp_cnt += 1

        # Clean feet below ankle: eliminate cross-leg L/R bleed & stray torso/hand weights
        if z <= ankle_z:
            side = "_l" if x >= 0.0 else "_r"
            other = "_r" if side == "_l" else "_l"
            d = {
                k: v for k, v in weights[i].items()
                if not k.endswith(other) and not k.startswith(ARM_BONES_PREFIX)
            }
            if not d or z <= 0.045:
                # Smooth foot -> ball blend around ball_y (character faces -Y, so y < ball_y is toes)
                blend_half = 0.018
                w_ball = max(0.0, min(1.0, (ball_y + blend_half - y) / (2.0 * blend_half)))
                w_ball = w_ball * w_ball * (3.0 - 2.0 * w_ball)
                if z > 0.045:
                    # Near ankle: keep calf blend if present
                    w_calf = d.get(f"calf{side}", 0.0)
                    rem = max(0.0, 1.0 - w_calf)
                    nd = {}
                    if w_calf > 0.01:
                        nd[f"calf{side}"] = w_calf
                    nd[f"foot{side}"] = rem * (1.0 - w_ball)
                    if w_ball > 0.01:
                        nd[f"ball{side}"] = rem * w_ball
                    weights[i] = nd
                else:
                    nd = {}
                    if 1.0 - w_ball > 0.01:
                        nd[f"foot{side}"] = 1.0 - w_ball
                    if w_ball > 0.01:
                        nd[f"ball{side}"] = w_ball
                    weights[i] = nd or {f"foot{side}": 1.0}
                foot_fixed_cnt += 1
            else:
                weights[i] = d

    return {
        "head_rigid_verts": head_rigid_cnt,
        "neck_ramp_verts": neck_ramp_cnt,
        "foot_polished_verts": foot_fixed_cnt,
    }


def render_4view_textured_sheet(
    target_obs: List[bpy.types.Object],
    out_png: str,
    title_prefix: str = "",
    res: int = 512,
) -> Dict:
    """Render a crisp 2x2 textured multi-angle inspection sheet (Front, Side L, 3/4, Back) in live Blender."""
    scene = bpy.context.scene
    created = pl._setup_studio_render(scene, res)
    views = [
        (f"{title_prefix}FRONT", (0.0, -1.0, 0.04)),
        (f"{title_prefix}SIDE L", (1.0, 0.0, 0.04)),
        (f"{title_prefix}3/4", (0.68, -0.73, 0.14)),
        (f"{title_prefix}BACK", (0.0, 1.0, 0.04)),
    ]
    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            rendered = pl._render_views_in_current_scene(target_obs, views, res, tmp_dir, "v4")
        tiles = [t for _, t in rendered]
        saved = pl._save_contact_sheet(tiles, cols=2, rows=2, out_png=out_png)
    finally:
        for ob in created:
            if ob.name in bpy.data.objects:
                bpy.data.objects.remove(ob, do_unlink=True)
    return {"ok": True, "out_png": saved}


def smooth_spine_weights_by_z(
    z: float,
    anchors: Sequence[Tuple[float, str]],
    sigma: float = 0.06,
    clamp_below: Optional[Tuple[float, str]] = None,
) -> Dict[str, float]:
    """Compute smooth normalized Gaussian weights along vertical spine/pelvis anchors (<=4 bones)."""
    if clamp_below is not None and z <= clamp_below[0]:
        return {clamp_below[1]: 1.0}
    inv_2s2 = 1.0 / max(2.0 * sigma * sigma, 1e-8)
    raw = [(bn, math.exp(-((z - az) ** 2) * inv_2s2)) for az, bn in anchors]
    raw.sort(key=lambda pair: pair[1], reverse=True)
    top = [(bn, w) for bn, w in raw[:4] if w > 1e-4]
    if not top:
        top = [raw[0]]
    s = sum(w for _, w in top)
    return {bn: w / s for bn, w in top}


def measure_pose_displacement(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    pose_name: str,
    vert_indices: Sequence[int],
) -> Dict:
    """Evaluate deformed mesh in `pose_name` via depsgraph and measure displacement on `vert_indices`."""
    pl._ensure_object_mode()
    pl.reset_pose(arm_ob)
    rest_co = _mesh_world_coords(mesh_ob)

    pl.apply_stress_pose(arm_ob, pose_name)
    deps = bpy.context.evaluated_depsgraph_get()
    eval_ob = mesh_ob.evaluated_get(deps)
    tmp_me = eval_ob.to_mesh()
    n = len(tmp_me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    tmp_me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    mw = np.array(eval_ob.matrix_world, dtype=np.float64)
    deformed_co = co @ mw[:3, :3].T + mw[:3, 3]
    eval_ob.to_mesh_clear()

    pl.reset_pose(arm_ob)

    idx = np.asarray(list(vert_indices), dtype=np.int64)
    if len(idx) == 0:
        return {"pose": pose_name, "count": 0, "max_disp_m": 0.0, "p95_disp_m": 0.0, "mean_disp_m": 0.0}
    disp = np.linalg.norm(deformed_co[idx] - rest_co[idx], axis=1)
    return {
        "pose": pose_name,
        "count": int(len(idx)),
        "max_disp_m": round(float(disp.max()), 5),
        "p95_disp_m": round(float(np.percentile(disp, 95)), 5),
        "mean_disp_m": round(float(disp.mean()), 5),
    }


def verify_rest_pose_identity(arm_ob: bpy.types.Object) -> int:
    """Assert all 80 pose bones are strictly in identity rest pose; return count of non-identity bones."""
    pl.reset_pose(arm_ob)
    non_id = 0
    for pb in arm_ob.pose.bones:
        loc_err = pb.location.length
        q = pb.rotation_quaternion
        rot_err = min(
            abs(q.w - 1.0) + abs(q.x) + abs(q.y) + abs(q.z),
            abs(q.w + 1.0) + abs(q.x) + abs(q.y) + abs(q.z),
        )
        scl_err = (pb.scale - Vector((1.0, 1.0, 1.0))).length
        if loc_err > 1e-5 or rot_err > 1e-5 or scl_err > 1e-5:
            non_id += 1
    return non_id


def restore_live_preview_from_blend(blend_path: str, shading: str = "MATERIAL", show_xray: bool = False) -> None:
    """Reload ONLY the clean saved character .blend into live Blender and frame 3D Viewport nicely."""
    pl.clear_scene_live()
    objs = pl._append_blend_objects(blend_path)
    arms = [o for o in objs if o.type == "ARMATURE"]
    meshes = [o for o in objs if o.type == "MESH"]
    for a in arms:
        a.data.display_type = "STICK"
        a.show_in_front = show_xray
    pl.frame_live_viewport(obs=meshes + arms, shading=shading, show_xray=show_xray)
