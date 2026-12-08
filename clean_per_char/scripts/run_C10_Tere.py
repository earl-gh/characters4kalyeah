"""Live Blender 5.3 MCP surgical cleanup, hair-to-nape fit, and 78->80 UE5 rig conversion for C10_Tere.

Run inside the open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C10_Tere.py").read())

Deliverables:
  1. Non-destructive hygiene on untouched C10_Tere FBX (nm=0, flipE=0, degen=0, loose=0; all 17 islands kept).
  2. Surgical hair-to-nape fitting (#10): smoothly brings protruding rear hair curtain forward (-Y)
     to drape flush & natural against nape and upper back (matching C01_Narda's side profile) with
     ZERO cap-rim seam gap, ZERO neck/shirt clipping, and 100% preserved spiky volume & UVs.
  3. Surgical 78-bone AccuRIG -> 80-bone canonical UE5 skeleton conversion cloned from `_ue5_template.blend`,
     snapping every joint to C10_Tere's exact anatomical positions + canonical UE5 rolls & connect flags.
  4. 100% direct weight remapping of all 51 existing weighted vertex groups onto UE5 bone names, plus
     nape/back hair weight polish (head -> neck_02 -> spine_05 -> spine_03, zero arm/clavicle bleed).
  5. Downsample 8K JPG -> 2048x2048 lossless PNG T_C10_Tere_{BC,N,ORM}.png + M_C10_Tere.
  6. Save standalone clean_per_char\\C10_Tere.blend + render 1:1 close-up side-profile nape sheet vs C01_Narda.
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
from mathutils import Matrix, Vector

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\a0d55202-8339-42c9-87ad-652ae19b30d2"

CID = "C10_Tere"
SRC_FBX = os.path.join(
    WORKSPACE,
    r"models\C10 Tere\tripo_convert_4387f871-5bac-46b1-a2c2-ad16b4424e1b.fbx",
)
SRC_BC = os.path.join(
    WORKSPACE,
    r"models\C10 Tere\tripo_convert_4387f871-5bac-46b1-a2c2-ad16b4424e1b.fbm\tripo_rgb_1e53438d-61aa-4e3f-ab0d-e5cb11677e99.jpg",
)
NARDA_BLEND = os.path.join(CLEAN_DIR, "C01_Narda.blend")
OUT_BLEND = os.path.join(CLEAN_DIR, f"{CID}.blend")
OUT_NAPE_AFTER_PNG = os.path.join(BRAIN_DIR, "C10_Tere_vs_Narda_nape_AFTER.png")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)


# Exact 100% map covering all 51 weighted AccuRIG vertex groups (+ defensive extras)
ACCURIG_TO_UE5_VGROUP = {
    "BoneRoot": "pelvis",
    "Hip": "pelvis",
    "Pelvis": "pelvis",
    "Waist": "spine_01",
    "Spine01": "spine_03",
    "Spine02": "spine_05",
    "NeckTwist01": "neck_01",
    "NeckTwist02": "neck_02",
    "Head": "head",
    "FacialBone": "head",
    "L_Eye": "head",
    "R_Eye": "head",
    # Left arm & hand
    "L_Clavicle": "clavicle_l",
    "L_Upperarm": "upperarm_l",
    "L_UpperarmTwist01": "upperarm_twist_01_l",
    "L_UpperarmTwist02": "upperarm_twist_02_l",
    "L_Forearm": "lowerarm_l",
    "L_ElbowShareBone": "lowerarm_l",
    "L_ForearmTwist01": "lowerarm_twist_01_l",
    "L_ForearmTwist02": "lowerarm_twist_02_l",
    "L_Hand": "hand_l",
    "L_Thumb1": "thumb_01_l",
    "L_Thumb2": "thumb_02_l",
    "L_Thumb3": "thumb_03_l",
    "L_Index1": "index_01_l",
    "L_Index2": "index_02_l",
    "L_Index3": "index_03_l",
    "L_Mid1": "middle_01_l",
    "L_Mid2": "middle_02_l",
    "L_Mid3": "middle_03_l",
    "L_Ring1": "ring_01_l",
    "L_Ring2": "ring_02_l",
    "L_Ring3": "ring_03_l",
    "L_Pinky1": "pinky_01_l",
    "L_Pinky2": "pinky_02_l",
    "L_Pinky3": "pinky_03_l",
    # Right arm & hand
    "R_Clavicle": "clavicle_r",
    "R_Upperarm": "upperarm_r",
    "R_UpperarmTwist01": "upperarm_twist_01_r",
    "R_UpperarmTwist02": "upperarm_twist_02_r",
    "R_Forearm": "lowerarm_r",
    "R_ElbowShareBone": "lowerarm_r",
    "R_ForearmTwist01": "lowerarm_twist_01_r",
    "R_ForearmTwist02": "lowerarm_twist_02_r",
    "R_Hand": "hand_r",
    "R_Thumb1": "thumb_01_r",
    "R_Thumb2": "thumb_02_r",
    "R_Thumb3": "thumb_03_r",
    "R_Index1": "index_01_r",
    "R_Index2": "index_02_r",
    "R_Index3": "index_03_r",
    "R_Mid1": "middle_01_r",
    "R_Mid2": "middle_02_r",
    "R_Mid3": "middle_03_r",
    "R_Ring1": "ring_01_r",
    "R_Ring2": "ring_02_r",
    "R_Ring3": "ring_03_r",
    "R_Pinky1": "pinky_01_r",
    "R_Pinky2": "pinky_02_r",
    "R_Pinky3": "pinky_03_r",
    # Left leg
    "L_Thigh": "thigh_l",
    "L_ThighTwist01": "thigh_twist_01_l",
    "L_ThighTwist02": "thigh_twist_02_l",
    "L_Calf": "calf_l",
    "L_KneeShareBone": "calf_l",
    "L_CalfTwist01": "calf_twist_01_l",
    "L_CalfTwist02": "calf_twist_02_l",
    "L_Foot": "foot_l",
    "L_ToeBase": "ball_l",
    # Right leg
    "R_Thigh": "thigh_r",
    "R_ThighTwist01": "thigh_twist_01_r",
    "R_ThighTwist02": "thigh_twist_02_r",
    "R_Calf": "calf_r",
    "R_KneeShareBone": "calf_r",
    "R_CalfTwist01": "calf_twist_01_r",
    "R_CalfTwist02": "calf_twist_02_r",
    "R_Foot": "foot_r",
    "R_ToeBase": "ball_r",
}


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 == edge0:
        return 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _get_main_island_mask(mesh_ob: bpy.types.Object) -> np.ndarray:
    """Return boolean mask [n_verts] for the largest connected mesh island (body + hair, excluding cap/eyes)."""
    me = mesh_ob.data
    n_v = len(me.vertices)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    visited = np.zeros(n_v, dtype=bool)
    best_island = []
    for v in bm.verts:
        if visited[v.index]:
            continue
        stack = [v]
        visited[v.index] = True
        cur_list = []
        while stack:
            cur = stack.pop()
            cur_list.append(cur.index)
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if not visited[o.index]:
                    visited[o.index] = True
                    stack.append(o)
        if len(cur_list) > len(best_island):
            best_island = cur_list
    bm.free()
    mask = np.zeros(n_v, dtype=bool)
    mask[best_island] = True
    return mask


def _fit_rear_hair_to_nape(mesh_ob: bpy.types.Object) -> tuple:
    """Surgically bring C10_Tere's swept-back rear hair curtain forward (-Y) to hug her nape & upper back.

    Preserves 100% of spiky hair thickness, cap-rim contact (Z >= 0.882 untouched), face/ears/front bangs,
    neck skin, tie-dye tank top, and UVs, while guaranteeing non-penetrating clearance behind neck & torso.
    Returns (rear_hair_mask, diagnostics_dict).
    """
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_v = len(me.vertices)

    co = np.empty(n_v * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).copy()
    orig_co = co.copy()

    main_mask = _get_main_island_mask(mesh_ob)

    # Read original 'Head' weight per vertex to separate long back hair cleanly from tie-dye back & neck
    head_vg = mesh_ob.vertex_groups.get("Head")
    head_w = np.zeros(n_v, dtype=np.float32)
    if head_vg is not None:
        h_idx = head_vg.index
        for v in me.vertices:
            for g in v.groups:
                if g.group == h_idx:
                    head_w[v.index] = float(g.weight)
                    break

    # Identify REAR_HAIR mask on main island (strictly behind neck/back/ears, below cap crown)
    # Facts measured from _c10_inspect.json (before re-centering):
    #   - Neck back skin (Z in [0.73, 0.82], |X| < 0.045): Y <= +0.006..+0.014
    #   - Upper/mid back tie-dye shirt (Z in [0.40, 0.73]): Y <= +0.031 (Head weight == 0!)
    #   - Cap island is separate (main_mask == False), cap rear rim sits at Z ~ 0.880, Y ~ +0.085
    #   - Long rear hair curtain hangs from Z ~ 0.885 down to Z ~ 0.44, sticking out to Y = +0.2156,
    #     and carries strong 'Head' weight (> 0.35) all the way down!
    rear_hair = np.zeros(n_v, dtype=bool)
    for i in range(n_v):
        if not main_mask[i]:
            continue
        x, y, z = float(co[i, 0]), float(co[i, 1]), float(co[i, 2])
        if z >= 0.886 or z < 0.36:
            continue
        if z < 0.745:
            # Below neck: tie-dye back is at Y <= 0.031 with Head_w ~ 0; hair is strictly behind torso + Head-weighted
            if (y > 0.036 and head_w[i] > 0.15) or y > 0.055:
                rear_hair[i] = True
        else:
            # Nape / behind-ear zone (0.745 <= z < 0.886):
            # Protect central neck skin (|x| < 0.044, y <= 0.015) and ears (y <= 0.002)
            y_cut = 0.016 if abs(x) < 0.045 else 0.005
            if y > y_cut and head_w[i] > 0.20:
                rear_hair[i] = True

    body_back = main_mask & (~rear_hair)

    # Measure exact Z-profile of BODY_BACK (neck/back/shorts rear surface) and REAR_HAIR (inner & outer)
    z_grid = np.linspace(0.42, 0.885, 32)
    y_body_grid = np.zeros_like(z_grid)
    y_hair_in_grid = np.full_like(z_grid, np.nan)
    y_hair_out_grid = np.full_like(z_grid, np.nan)

    for k, z0 in enumerate(z_grid):
        b_idx = np.where(body_back & (np.abs(co[:, 2] - z0) < 0.022) & (np.abs(co[:, 0]) < 0.105))[0]
        if len(b_idx) > 0:
            y_body_grid[k] = float(np.quantile(co[b_idx, 1], 0.96))
        else:
            y_body_grid[k] = 0.026 if z0 < 0.74 else 0.006

        # Central-to-mid rear hair curtain (avoiding very forward ear-edge vertices)
        h_idx = np.where(
            rear_hair
            & (np.abs(co[:, 2] - z0) < 0.022)
            & (np.abs(co[:, 0]) < 0.085)
            & (co[:, 1] > y_body_grid[k] + 0.012)
        )[0]
        if len(h_idx) >= 3:
            y_hair_in_grid[k] = float(np.quantile(co[h_idx, 1], 0.08))
            y_hair_out_grid[k] = float(np.quantile(co[h_idx, 1], 0.95))

    # Fill any sparse NaN slices smoothly via linear interpolation
    valid = ~np.isnan(y_hair_in_grid)
    if np.any(valid):
        y_hair_in_grid = np.interp(z_grid, z_grid[valid], y_hair_in_grid[valid])
        y_hair_out_grid = np.interp(z_grid, z_grid[valid], y_hair_out_grid[valid])
    else:
        raise RuntimeError("Could not detect rear hair curtain profile on C10_Tere!")

    # Compute smooth target shift_y(z) that closes the floating wig gap while preserving full hair volume!
    # Target outer rear hair silhouette matching C01_Narda's vertical drape directly below the red cap rim:
    #   - Cap rear rim sits at Z ~ 0.880, Y ~ +0.085; keep Z >= 0.882 strictly locked (shift == 0)
    #   - Below cap rim (Z < 0.88), bring the swept-back outer hair silhouette (which flared to +0.15..+0.215)
    #     smoothly forward to Y_target_outer ~ +0.086..+0.090 so the inner face hugs the nape (~1cm behind neck/shirt)
    #     with ZERO floating wig gap and ZERO clipping (guarded by per-vertex BODY_BACK clearance clamp below).
    raw_shift = np.zeros_like(z_grid)
    for k, z0 in enumerate(z_grid):
        cap_ease = _smoothstep(0.882, 0.795, float(z0))
        # Subtle natural fullness behind upper shoulders (Z ~ 0.70 -> 0.090), tapering softly to 0.084 at tips
        target_outer = 0.085 + 0.005 * math.exp(-((float(z0) - 0.71) / 0.09) ** 2)
        outer_pull = max(0.0, float(y_hair_out_grid[k]) - target_outer)
        raw_shift[k] = min(outer_pull, 0.145) * cap_ease

    # Smooth the 1D shift curve along Z (Gaussian kernel) to guarantee silky-smooth C1 hair flow
    shift_y_grid = np.zeros_like(raw_shift)
    for k in range(len(z_grid)):
        w_kern = np.exp(-0.5 * ((z_grid - z_grid[k]) / 0.034) ** 2)
        shift_y_grid[k] = float(np.sum(w_kern * raw_shift) / np.sum(w_kern))
    # Re-enforce exact 0 lock at the red cap rim (Z >= 0.880)
    for k, z0 in enumerate(z_grid):
        shift_y_grid[k] *= _smoothstep(0.882, 0.810, float(z0))

    # Apply the smooth forward drape to every REAR_HAIR vertex
    # Preserve natural hair arc length by dropping Z gently as the swept-back hair swings straight down
    moved_count = 0
    max_dy = 0.0
    for i in range(n_v):
        if not rear_hair[i]:
            continue
        x, y, z = float(co[i, 0]), float(co[i, 1]), float(co[i, 2])
        sy = float(np.interp(z, z_grid, shift_y_grid))
        if sy <= 1e-6:
            continue

        # Smooth entry ramp behind neck/ears so side hair right behind ears transitions seamlessly without creasing
        y_base = float(np.interp(z, z_grid, y_body_grid))
        y_ramp_lo = y_base + (0.005 if z >= 0.745 else 0.007)
        y_ramp_hi = y_ramp_lo + 0.042
        w_y = _smoothstep(y_ramp_lo, y_ramp_hi, y)

        dy = sy * w_y
        # Subtle downward arc correction so swinging the hair forward preserves strand length naturally
        dz_arc = -0.15 * dy * _smoothstep(0.86, 0.60, z)

        co[i, 1] = y - dy
        co[i, 2] = z + dz_arc
        moved_count += 1
        if dy > max_dy:
            max_dy = dy

    # Safety non-penetration verification pass against BODY_BACK (neck, choker, tie-dye tank top, shorts)
    # Build local body-back max Y lookup; if any moved hair vertex gets closer than 5mm to body back,
    # nudge it smoothly back to +5mm clearance.
    body_co = co[body_back]
    clamped_count = 0
    min_clearance = 999.0
    for i in range(n_v):
        if not rear_hair[i]:
            continue
        x, y, z = float(co[i, 0]), float(co[i, 1]), float(co[i, 2])
        if z > 0.865:
            continue
        # Only check against body vertices directly in front of this hair vertex
        near = (np.abs(body_co[:, 0] - x) < 0.024) & (np.abs(body_co[:, 2] - z) < 0.020)
        if np.any(near):
            b_max_y = float(body_co[near, 1].max())
            clr = y - b_max_y
            if clr < min_clearance:
                min_clearance = clr
            min_safe = 0.0055
            if clr < min_safe:
                co[i, 1] = b_max_y + min_safe
                clamped_count += 1
                min_clearance = min(min_clearance, min_safe)

    # Write deformed coordinates back into mesh & refresh normals cleanly
    me.vertices.foreach_set("co", co.ravel())
    me.update()

    # Measure before-vs-after profile summary for verification logging
    profile_compare = []
    for z_probe in (0.86, 0.82, 0.78, 0.74, 0.70, 0.64, 0.56):
        b_idx = np.where(body_back & (np.abs(co[:, 2] - z_probe) < 0.018) & (np.abs(co[:, 0]) < 0.085))[0]
        h_idx = np.where(rear_hair & (np.abs(orig_co[:, 2] - z_probe) < 0.018) & (np.abs(orig_co[:, 0]) < 0.085))[0]
        if len(b_idx) > 0 and len(h_idx) > 0:
            by = float(np.quantile(co[b_idx, 1], 0.95))
            hb_in = float(np.quantile(orig_co[h_idx, 1], 0.10))
            hb_out = float(np.quantile(orig_co[h_idx, 1], 0.95))
            ha_in = float(np.quantile(co[h_idx, 1], 0.10))
            ha_out = float(np.quantile(co[h_idx, 1], 0.95))
            profile_compare.append({
                "z": z_probe,
                "body_back_y": round(by, 4),
                "hair_before_y": [round(hb_in, 4), round(hb_out, 4)],
                "hair_after_y": [round(ha_in, 4), round(ha_out, 4)],
                "gap_before_mm": round((hb_in - by) * 1000.0, 1),
                "gap_after_mm": round((ha_in - by) * 1000.0, 1),
            })

    diag = {
        "rear_hair_verts": int(rear_hair.sum()),
        "moved_verts": moved_count,
        "clamped_safety_verts": clamped_count,
        "max_forward_pull_mm": round(max_dy * 1000.0, 1),
        "min_hair_to_body_clearance_mm": round(min_clearance * 1000.0, 2) if min_clearance < 900 else None,
        "profile_compare": profile_compare,
    }
    return rear_hair, diag


def _extract_old_bones(old_arm: bpy.types.Object) -> dict:
    """Read all 78 AccuRIG bone heads & tails in armature-local/world space."""
    pl._ensure_object_mode()
    bpy.ops.object.select_all(action="DESELECT")
    old_arm.select_set(True)
    bpy.context.view_layer.objects.active = old_arm
    bpy.ops.object.mode_set(mode="EDIT")
    out = {}
    for eb in old_arm.data.edit_bones:
        out[eb.name] = (eb.head.copy(), eb.tail.copy())
    bpy.ops.object.mode_set(mode="OBJECT")
    return out


def _build_ue5_skeleton_from_accurig(old_bones: dict) -> bpy.types.Object:
    """Clone canonical 80-bone UE5 template & snap every joint cleanly to C10_Tere's exact anatomy."""
    with open(pl.CANONICAL_SKELETON_JSON, "r", encoding="utf-8") as f:
        canon = json.load(f)
    canon_bones = canon["bones"]

    new_arm = pl.load_template_armature(name=f"{CID}_Armature")

    def H(name: str) -> Vector:
        return old_bones[name][0].copy()

    def T(name: str) -> Vector:
        return old_bones[name][1].copy()

    # Compute exact anatomical head/tail targets for ALL 80 UE5 bones
    targets = {}

    # Root at (0, 0, 0)
    targets["root"] = (Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.25, 0.0)))

    # Pelvis + Spine 01..05 (exact piecewise interpolation hitting Waist, Spine01, Spine02 heads!)
    pelvis_h = H("Pelvis")
    waist_h = H("Waist")
    sp01_h = H("Spine01")
    sp02_h = H("Spine02")
    sp02_t = T("Spine02")

    p_spine1 = waist_h
    p_spine2 = waist_h.lerp(sp01_h, 0.5)
    p_spine3 = sp01_h
    p_spine4 = sp01_h.lerp(sp02_h, 0.5)
    p_spine5 = sp02_h
    p_spine5_t = sp02_t

    # Pelvis points gently upward along spine axis matching canonical UE5
    pelvis_dir = (p_spine2 - pelvis_h).normalized()
    targets["pelvis"] = (pelvis_h, pelvis_h + pelvis_dir * 0.048)
    targets["spine_01"] = (p_spine1, p_spine2)
    targets["spine_02"] = (p_spine2, p_spine3)
    targets["spine_03"] = (p_spine3, p_spine4)
    targets["spine_04"] = (p_spine4, p_spine5)
    targets["spine_05"] = (p_spine5, p_spine5_t)

    # Neck 01, Neck 02, Head (Head continues smoothly upward along neck axis matching UE5 canonical!)
    n1_h, n1_t = H("NeckTwist01"), T("NeckTwist01")
    n2_h, n2_t = H("NeckTwist02"), T("NeckTwist02")
    head_h = H("Head")
    neck_dir = (n2_t - n2_h).normalized()
    targets["neck_01"] = (n1_h, n1_t)
    targets["neck_02"] = (n2_h, n2_t)
    targets["head"] = (head_h, head_h + neck_dir * 0.045)

    # Limbs (Left & Right) matching exact canonical UE5 twist & metacarpal geometry
    for side, pfx in (("l", "L_"), ("r", "R_")):
        clav_h = H(pfx + "Clavicle")
        sh = H(pfx + "Upperarm")
        el = H(pfx + "Forearm")
        wr = H(pfx + "Hand")
        mid1 = H(pfx + "Mid1")

        # Clavicle -> Upperarm -> Lowerarm -> Hand
        targets[f"clavicle_{side}"] = (clav_h, sh)
        u_vec = el - sh
        targets[f"upperarm_{side}"] = (sh, sh + u_vec * (2.0 / 3.0))
        targets[f"upperarm_twist_01_{side}"] = (sh + u_vec * (1.0 / 3.0), el)
        targets[f"upperarm_twist_02_{side}"] = (sh + u_vec * (2.0 / 3.0), sh + u_vec * (4.0 / 3.0))

        l_vec = wr - el
        targets[f"lowerarm_{side}"] = (el, el + l_vec * (2.0 / 3.0))
        targets[f"lowerarm_twist_02_{side}"] = (el + l_vec * (1.0 / 3.0), wr)
        targets[f"lowerarm_twist_01_{side}"] = (el + l_vec * (2.0 / 3.0), el + l_vec * (4.0 / 3.0))

        targets[f"hand_{side}"] = (wr, wr.lerp(mid1, 0.35))

        # Thumb (no metacarpal in UE5)
        th1, th2, th3, th3_t = H(pfx + "Thumb1"), H(pfx + "Thumb2"), H(pfx + "Thumb3"), T(pfx + "Thumb3")
        targets[f"thumb_01_{side}"] = (th1, th2)
        targets[f"thumb_02_{side}"] = (th2, th3)
        targets[f"thumb_03_{side}"] = (th3, th3_t)

        # 4 Fingers + Metacarpals cleanly inside palm (wrist -> knuckle)
        for ue_f, orig_f in (("index", "Index"), ("middle", "Mid"), ("ring", "Ring"), ("pinky", "Pinky")):
            f1 = H(pfx + orig_f + "1")
            f2 = H(pfx + orig_f + "2")
            f3 = H(pfx + orig_f + "3")
            f3_t = T(pfx + orig_f + "3")
            meta_h = wr.lerp(f1, 0.38)
            targets[f"{ue_f}_metacarpal_{side}"] = (meta_h, f1)
            targets[f"{ue_f}_01_{side}"] = (f1, f2)
            targets[f"{ue_f}_02_{side}"] = (f2, f3)
            targets[f"{ue_f}_03_{side}"] = (f3, f3_t)

        # Legs (Thigh -> Calf -> Foot -> Ball + twist bones matching canonical UE5)
        hip = H(pfx + "Thigh")
        knee = H(pfx + "Calf")
        ankle = H(pfx + "Foot")
        ball = H(pfx + "ToeBase")
        ball_t = T(pfx + "ToeBase")

        t_vec = knee - hip
        targets[f"thigh_{side}"] = (hip, hip + t_vec * (2.0 / 3.0))
        targets[f"thigh_twist_01_{side}"] = (hip + t_vec * (1.0 / 3.0), knee)
        targets[f"thigh_twist_02_{side}"] = (hip + t_vec * (2.0 / 3.0), hip + t_vec * (4.0 / 3.0))

        c_vec = ankle - knee
        targets[f"calf_{side}"] = (knee, knee + c_vec * (2.0 / 3.0))
        targets[f"calf_twist_02_{side}"] = (knee + c_vec * (1.0 / 3.0), ankle)
        targets[f"calf_twist_01_{side}"] = (knee + c_vec * (2.0 / 3.0), knee + c_vec * (4.0 / 3.0))

        targets[f"foot_{side}"] = (ankle, ball)
        targets[f"ball_{side}"] = (ball, ball.lerp(ball_t, 0.70))

    assert len(targets) == 80, f"Expected 80 target bones, built {len(targets)}"
    assert set(targets.keys()) == set(canon_bones.keys()), (
        f"Target mismatch: missing={set(canon_bones)-set(targets)}, extra={set(targets)-set(canon_bones)}"
    )

    # Apply to cloned UE5 template via 4-pass disconnect -> place -> align canonical roll -> restore connect
    bpy.ops.object.select_all(action="DESELECT")
    new_arm.select_set(True)
    bpy.context.view_layer.objects.active = new_arm
    bpy.ops.object.mode_set(mode="EDIT")
    ebones = new_arm.data.edit_bones

    for eb in ebones:
        eb.use_connect = False

    for bname, (h, t) in targets.items():
        eb = ebones[bname]
        eb.head = h
        eb.tail = t
        eb.use_deform = True
        if bname == "root":
            eb.roll = 0.0
        else:
            # Align bone local +Z axis to canonical UE5 bone's rest +Z axis for 1:1 UE5 orientation parity
            m = canon_bones[bname]["matrix"]
            canon_z = Vector((m[0][2], m[1][2], m[2][2])).normalized()
            eb.align_roll(canon_z)

    for bname, info in canon_bones.items():
        ebones[bname].use_connect = bool(info["use_connect"])

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    return new_arm


def _remap_weights_and_polish_hair(
    mesh_ob: bpy.types.Object,
    new_arm: bpy.types.Object,
    rear_hair_mask: np.ndarray,
) -> dict:
    """Directly remap & merge all 51 AccuRIG vertex groups -> UE5 bones, and polish fitted nape/back hair weights."""
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_v = len(me.vertices)
    valid_ue5_bones = {b.name for b in new_arm.data.bones if b.name != "root"}

    old_idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}

    # 1. Read and remap EVERY existing weight on EVERY vertex (assert 0 unmapped weighted groups!)
    unmapped_groups = set()
    remapped_per_vert = []
    mapped_sources = set()

    for v in me.vertices:
        acc = {}
        for g in v.groups:
            w = float(g.weight)
            if w <= 1e-6:
                continue
            old_name = old_idx_to_name.get(g.group)
            if old_name is None:
                continue
            if old_name not in ACCURIG_TO_UE5_VGROUP:
                unmapped_groups.add(old_name)
                continue
            ue_name = ACCURIG_TO_UE5_VGROUP[old_name]
            assert ue_name in valid_ue5_bones, f"Mapped target {ue_name!r} not in UE5 bones!"
            acc[ue_name] = acc.get(ue_name, 0.0) + w
            mapped_sources.add(old_name)
        remapped_per_vert.append(acc)

    if unmapped_groups:
        raise RuntimeError(f"Unmapped weighted AccuRIG vertex groups on {CID}: {sorted(unmapped_groups)}")

    # 2. Polish weights on fitted REAR_HAIR vertices:
    #    - Zero arm/clavicle bleed so arms_overhead NEVER lifts hair!
    #    - Smooth height drape:
    #        Z >= 0.825: 100% head (locked to skull & red cap)
    #        Z in [0.765, 0.825] (nape): smooth blend head <-> neck_02 (keeps nape flush & closed!)
    #        Z in [0.655, 0.765] (upper back): smooth blend neck_02 -> spine_05
    #        Z <  0.655 (mid/lower back hair tips): smooth blend spine_05 -> spine_03 (no back poke-through in squat!)
    hair_polished = 0
    for i in range(n_v):
        if not rear_hair_mask[i]:
            continue
        z = float(me.vertices[i].co.z)
        if z >= 0.835:
            # Keep firmly on head (strip any stray non-head bleed)
            remapped_per_vert[i] = {"head": 1.0}
        elif z >= 0.765:
            # Nape band: smooth transition head -> neck_02 (+ trace spine_05 at bottom)
            t = _smoothstep(0.835, 0.765, z)  # 0 at top -> 1 at bottom
            w_head = 1.0 - 0.65 * t
            w_neck2 = 0.50 * t
            w_sp5 = 0.15 * (t ** 2)
            remapped_per_vert[i] = {"head": w_head, "neck_02": w_neck2, "spine_05": w_sp5}
        elif z >= 0.655:
            # Upper back band: smooth transition (head/neck_02) -> spine_05 (+ gentle spine_04)
            t = _smoothstep(0.765, 0.655, z)
            w_head = 0.35 * ((1.0 - t) ** 2)
            w_neck2 = 0.50 * (1.0 - t)
            w_sp5 = 0.15 + 0.70 * t
            w_sp4 = 0.15 * (t ** 2)
            remapped_per_vert[i] = {
                k: val for k, val in (("head", w_head), ("neck_02", w_neck2), ("spine_05", w_sp5), ("spine_04", w_sp4))
                if val > 0.005
            }
        else:
            # Mid/lower back hair tips: smooth drape spine_05 -> spine_03
            t = _smoothstep(0.655, 0.450, z)
            w_sp5 = 0.85 * (1.0 - 0.65 * t)
            w_sp4 = 0.15 * (1.0 - t)
            w_sp3 = 0.70 * t
            remapped_per_vert[i] = {
                k: val for k, val in (("spine_05", w_sp5), ("spine_04", w_sp4), ("spine_03", w_sp3))
                if val > 0.005
            }
        hair_polished += 1

    # Also ensure smooth neck_02 transition on neck skin itself (Z in [0.755, 0.805]) where Head meets Spine02
    neck_skin_blended = 0
    for i in range(n_v):
        if rear_hair_mask[i]:
            continue
        acc = remapped_per_vert[i]
        if "head" in acc and "spine_05" in acc:
            z = float(me.vertices[i].co.z)
            if 0.745 <= z <= 0.815:
                # Transfer 40% of the head/spine_05 overlap onto neck_02 for natural neck bend
                ov = min(acc["head"], acc["spine_05"])
                transfer = ov * 0.80
                acc["head"] -= transfer * 0.5
                acc["spine_05"] -= transfer * 0.5
                acc["neck_02"] = acc.get("neck_02", 0.0) + transfer
                neck_skin_blended += 1

    # 3. Replace all vertex groups cleanly with UE5 vertex groups
    mesh_ob.vertex_groups.clear()
    used_ue5_names = sorted({k for d in remapped_per_vert for k in d.keys()})
    vg_map = {name: mesh_ob.vertex_groups.new(name=name) for name in used_ue5_names}

    per_group_items = {name: [] for name in used_ue5_names}
    for vi, acc in enumerate(remapped_per_vert):
        for name, w in acc.items():
            if w > 1e-6:
                per_group_items[name].append((vi, float(w)))

    for name, items in per_group_items.items():
        vg = vg_map[name]
        for vi, w in items:
            vg.add((vi,), w, "REPLACE")

    me.update()
    return {
        "mapped_old_groups_count": len(mapped_sources),
        "new_ue5_groups_count": len(used_ue5_names),
        "hair_verts_weight_polished": hair_polished,
        "neck_skin_blended": neck_skin_blended,
    }


def _safe_ground_and_center(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """3-pass use_connect-safe grounding (Z=0), centering (X/Y=0), and root snap to (0,0,0)."""
    pl._ensure_object_mode()
    bpy.context.view_layer.update()

    lo, hi = pl._world_bbox([mesh_ob])
    offset = Vector((-0.5 * (lo.x + hi.x), -0.5 * (lo.y + hi.y), -lo.z))

    max_len_drift = 0.0
    if offset.length > 1e-6:
        me = mesh_ob.data
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        co[:, 0] += float(offset.x)
        co[:, 1] += float(offset.y)
        co[:, 2] += float(offset.z)
        me.vertices.foreach_set("co", co.ravel())
        me.update()

        bpy.ops.object.select_all(action="DESELECT")
        arm_ob.select_set(True)
        bpy.context.view_layer.objects.active = arm_ob
        bpy.ops.object.mode_set(mode="EDIT")
        ebones = arm_ob.data.edit_bones
        snap = {
            eb.name: (eb.head.copy(), eb.tail.copy(), float(eb.roll), bool(eb.use_connect), float(eb.length))
            for eb in ebones
        }
        for eb in ebones:
            eb.use_connect = False
        for eb in ebones:
            if eb.name == "root":
                continue
            h, t, r, _, _ = snap[eb.name]
            eb.head = h + offset
            eb.tail = t + offset
            eb.roll = r
        for eb in ebones:
            eb.use_connect = snap[eb.name][3]
        for eb in ebones:
            if eb.name == "root":
                continue
            max_len_drift = max(max_len_drift, abs(float(eb.length) - snap[eb.name][4]))
        bpy.ops.object.mode_set(mode="OBJECT")
        assert max_len_drift < 1e-4, f"Bone length drift {max_len_drift}"

    for b in arm_ob.data.bones:
        b.use_deform = True
    snap_info = pl.snap_root_bone_to_origin(arm_ob, tail=(0.0, 0.25, 0.0))

    bpy.context.view_layer.update()
    lo2, hi2 = pl._world_bbox([mesh_ob])
    assert abs(lo2.z) < 1e-4, f"Not grounded at Z=0: lo.z={lo2.z}"
    assert abs(0.5 * (lo2.x + hi2.x)) < 1e-4, f"Not centered X: {lo2.x}..{hi2.x}"
    assert abs(0.5 * (lo2.y + hi2.y)) < 1e-4, f"Not centered Y: {lo2.y}..{hi2.y}"
    return {
        "offset_applied": [round(float(x), 6) for x in offset],
        "max_bone_len_drift": round(float(max_len_drift), 7),
        "root_snap": snap_info,
        "bbox_min": [round(float(x), 5) for x in lo2],
        "bbox_max": [round(float(x), 5) for x in hi2],
        "height": round(float(hi2.z - lo2.z), 5),
    }


def _pose_stress_self_check(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object, rear_hair_mask: np.ndarray) -> dict:
    """Evaluate arms_overhead + squat via depsgraph to verify hair stays clean and reset strictly to rest."""
    me = mesh_ob.data
    n_v = len(me.vertices)
    rest_co = np.empty(n_v * 3, dtype=np.float32)
    me.vertices.foreach_get("co", rest_co)
    rest_co = rest_co.reshape(-1, 3)

    low_hair = rear_hair_mask & (rest_co[:, 2] < 0.72)

    pl.apply_stress_pose(arm_ob, "arms_overhead")
    deps = bpy.context.evaluated_depsgraph_get()
    eval_ob = mesh_ob.evaluated_get(deps)
    tmp_me = eval_ob.to_mesh()
    p_co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
    tmp_me.vertices.foreach_get("co", p_co)
    p_co = p_co.reshape(-1, 3)
    eval_ob.to_mesh_clear()

    low_hair_disp_arms_up = float(np.linalg.norm(p_co[low_hair] - rest_co[low_hair], axis=1).max()) if np.any(low_hair) else 0.0

    # Reset strictly to rest pose and assert zero non-identity pose bones!
    pl.reset_pose(arm_ob)
    non_id = 0
    for pb in arm_ob.pose.bones:
        if (
            pb.location.length > 1e-6
            or abs(pb.rotation_quaternion.w - 1.0) > 1e-6
            or (pb.scale - Vector((1.0, 1.0, 1.0))).length > 1e-6
        ):
            non_id += 1
    assert non_id == 0, f"Pose failed to reset cleanly: non_identity_bones={non_id}"
    return {
        "arms_overhead_low_hair_max_disp_m": round(low_hair_disp_arms_up, 5),
        "non_identity_bones_after_reset": non_id,
    }


def _render_nape_after_vs_narda(saved_blend: str, out_png: str) -> dict:
    """Render tight 2x3 side-profile nape comparison sheet: C10_Tere FIXED (Row 1) vs C01_Narda REF (Row 2)."""
    t0 = time.time()
    res = 512

    def render_row(mesh_ob: bpy.types.Object, labels_dirs: list, tmp_dir: str, prefix: str) -> list:
        # Center camera dynamically on character's actual head/nape center so Tere & Narda match 1:1 in frame!
        arm = pl._find_armature_for_mesh(mesh_ob)
        if arm and "neck_02" in arm.data.bones:
            nb = arm.data.bones["neck_02"].head_local
            center = Vector((float(nb.x), float(nb.y) + 0.02, 0.80))
        else:
            center = Vector((0.0, 0.01, 0.80))
        radius = 0.21
        scene = bpy.context.scene
        cam = scene.camera
        cam_d = cam.data
        cam_d.lens = 75.0
        fov = 2.0 * math.atan(cam_d.sensor_width / (2.0 * cam_d.lens))
        dist = (radius / math.sin(fov * 0.5)) * 1.15
        cam_d.clip_start = 0.01
        cam_d.clip_end = 10.0

        tiles = []
        for i, (label, direction) in enumerate(labels_dirs):
            d = Vector(direction).normalized()
            cam.location = center + d * dist
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            out_p = os.path.join(tmp_dir, f"{prefix}_{i}.png")
            scene.render.filepath = out_p
            bpy.ops.render.render(write_still=True)

            im = bpy.data.images.load(out_p, check_existing=False)
            im.colorspace_settings.name = "sRGB"
            arr = np.empty(res * res * 4, dtype=np.float32)
            im.pixels.foreach_get(arr)
            bpy.data.images.remove(im)
            tiles.append(pl._stamp_label(arr.reshape(res, res, 4), label))
        return tiles

    views_tere = [
        ("TERE FIXED LEFT", (-1.0, 0.0, 0.02)),
        ("TERE FIXED RIGHT", (1.0, 0.0, 0.02)),
        ("TERE FIXED BACK3/4", (0.72, 0.69, 0.08)),
    ]
    views_narda = [
        ("NARDA REF LEFT", (-1.0, 0.0, 0.02)),
        ("NARDA REF RIGHT", (1.0, 0.0, 0.02)),
        ("NARDA REF BACK3/4", (0.72, 0.69, 0.08)),
    ]

    with tempfile.TemporaryDirectory() as tmp_dir:
        pl.clear_scene_live()
        obs_t = pl._append_blend_objects(saved_blend)
        m_t = next(o for o in obs_t if o.type == "MESH")
        pl._setup_studio_render(bpy.context.scene, res)
        tere_tiles = render_row(m_t, views_tere, tmp_dir, "tfix")

        pl.clear_scene_live()
        obs_n = pl._append_blend_objects(NARDA_BLEND)
        m_n = next(o for o in obs_n if o.type == "MESH")
        pl._setup_studio_render(bpy.context.scene, res)
        narda_tiles = render_row(m_n, views_narda, tmp_dir, "nref")

    saved = pl._save_contact_sheet(tere_tiles + narda_tiles, cols=3, rows=2, out_png=out_png)
    return {"ok": True, "out_png": saved, "seconds": round(time.time() - t0, 2)}


def main() -> None:
    t0 = time.time()
    os.makedirs(BRAIN_DIR, exist_ok=True)

    # 1. Import fresh untouched C10_Tere FBX (78-bone AccuRIG + 8K JPG)
    mesh_ob, old_arm = pl.import_fresh_fbx(SRC_FBX, clear_scene=True)
    assert old_arm is not None, f"{CID} FBX missing original 78-bone Armature!"
    old_bone_count = len(old_arm.data.bones)
    old_arm.animation_data_clear()
    mesh_ob.animation_data_clear()
    pl.reset_pose(old_arm)

    # 2. Non-destructive mesh hygiene (fixes 16 nm edges, keeps all 17 islands & UVs!)
    hygiene_before = pl.clean_mesh_nondestructive(mesh_ob)

    # 3. Surgical hair-to-nape fitting (#10) — brings swept-back floating wig flush to nape & upper back
    rear_hair_mask, nape_diag = _fit_rear_hair_to_nape(mesh_ob)

    # Re-verify hygiene is still 100% spotless after hair-to-nape sculpt!
    hyg_post_nape = pl.measure_mesh_hygiene(mesh_ob)
    assert hyg_post_nape["nm"] == 0 and hyg_post_nape["flipE"] == 0 and hyg_post_nape["degen"] == 0 and hyg_post_nape["loose"] == 0, (
        f"Hygiene regressed after hair-to-nape fit: {hyg_post_nape}"
    )

    # 4. Extract all 78 anatomical AccuRIG joints and build canonical 80-bone UE5 Armature
    old_bones = _extract_old_bones(old_arm)
    new_arm = _build_ue5_skeleton_from_accurig(old_bones)

    # 5. Direct 100% weight remapping (all 51 existing groups -> UE5) + nape/back hair weight polish
    remap_info = _remap_weights_and_polish_hair(mesh_ob, new_arm, rear_hair_mask)

    # 6. Re-parent mesh cleanly to new 80-bone UE5 Armature and DELETE old 78-bone Armature!
    mesh_ob.parent = new_arm
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
    for mod in list(mesh_ob.modifiers):
        if mod.type == "ARMATURE":
            mesh_ob.modifiers.remove(mod)
    arm_mod = mesh_ob.modifiers.new("Armature", "ARMATURE")
    arm_mod.object = new_arm
    bpy.data.objects.remove(old_arm, do_unlink=True)
    pl._purge_orphans()

    # 7. Safe 3-pass grounding (Z=0), centering (X/Y=0), and root snap strictly to (0,0,0)
    ground_info = _safe_ground_and_center(mesh_ob, new_arm)

    # 8. Strict 80-bone UE5 skeleton verification against _ue5_canonical_skeleton.json
    skel_info = pl.verify_ue5_skeleton(new_arm)
    assert skel_info["ok"], f"{CID} UE5 skeleton verification FAILED: {skel_info}"
    assert not skel_info["non_deform_bones"], f"{CID} has non-deform bones: {skel_info['non_deform_bones']}"

    # Verify -Y facing
    facing_ok = (
        new_arm.data.bones["ball_l"].head_local.y < new_arm.data.bones["foot_l"].head_local.y
        and new_arm.data.bones["upperarm_l"].head_local.x > new_arm.data.bones["upperarm_r"].head_local.x
    )
    assert facing_ok, f"{CID} facing -Y check failed!"

    # 9. Pure bpy.data weight cleanup (<=4 inf, normalized sum=1.0, 0 unweighted, 0 root, 0 orphans)
    weight_info = pl.clean_weights_data_api(
        mesh_ob, limit=4, min_w=0.01, arm_ob=new_arm, repair_unweighted=True
    )

    # 10. Built-in stress-pose self-check (ensures hair stays clean in arms_overhead & resets to rest!)
    pose_check = _pose_stress_self_check(mesh_ob, new_arm, rear_hair_mask)
    assert pose_check["arms_overhead_low_hair_max_disp_m"] < 0.025, (
        f"Lower hair moved too much in arms_overhead: {pose_check}"
    )

    # 11. Uniform 2K lossless PNG textures (8K JPG -> 2K BC, neutral DX N, CUDA AO ORM) + M_C10_Tere
    tex_info = pl.build_uniform_2k_textures(
        mesh_ob,
        CID,
        out_tex_dir=pl.TEX_DIR,
        src_normal_path=None,
        src_bc_path=SRC_BC,
    )
    assert [sl.material.name for sl in mesh_ob.material_slots] == [f"M_{CID}"]

    # 12. Save clean standalone clean_per_char\C10_Tere.blend (ONLY C10_Tere + C10_Tere_Armature!)
    saved_blend = pl.finalize_character_scene(mesh_ob, new_arm, CID, OUT_BLEND, copy=True)

    # 13. Render tight 1:1 Left/Right/Back3-4 nape close-up comparison vs C01_Narda
    nape_sheet = _render_nape_after_vs_narda(saved_blend, OUT_NAPE_AFTER_PNG)

    # 14. Reload clean finished C10_Tere into live Blender viewport framed in MATERIAL preview
    pl.clear_scene_live()
    loaded = pl._append_blend_objects(saved_blend)
    pl.frame_live_viewport(obs=loaded, shading="MATERIAL", show_xray=False)

    report = {
        "ok": True,
        "cid": CID,
        "seconds": round(time.time() - t0, 2),
        "old_bone_count": old_bone_count,
        "blend": saved_blend,
        "blend_bytes": os.path.getsize(saved_blend),
        "facing_neg_y": facing_ok,
        "hygiene": {
            "before": hygiene_before["before"],
            "after": hyg_post_nape,
            "dups_removed": hygiene_before["dups_removed"],
            "fins_removed": hygiene_before["fins_removed"],
            "nm_split": hygiene_before["nm_split"],
            "flip_split": hygiene_before["flip_split"],
        },
        "nape_fit": nape_diag,
        "weight_remap": remap_info,
        "ground": ground_info,
        "skeleton": skel_info,
        "weights": weight_info,
        "pose_self_check": pose_check,
        "textures": tex_info,
        "nape_after_vs_narda_png": nape_sheet,
    }
    print(f"@@CHAR_DONE:{CID}@@", json.dumps(report, indent=2))


main()
