"""Stage 2 live Blender MCP script: C04_Jopay complete static-to-UE5 rig, bag isolation, 2K textures & QA sheets.

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C04_Jopay.py").read())

Deliverables produced:
  - `clean_per_char\\C04_Jopay.blend` (standalone clean collection `C04_Jopay`, `C04_Jopay_Armature` + `C04_Jopay`)
  - `export_ue5\\Textures\\T_C04_Jopay_{BC,N,ORM}.png` (2048x2048 lossless PNGs) + `M_C04_Jopay`
  - Before-vs-After comparison + X-ray + 4-pose stress sheets in @static-rigger-a's brain dir
  - Live 3D Viewport framed cleanly in MATERIAL preview on C04_Jopay
"""

import importlib
import json
import os
import sys
import time

import bpy
import numpy as np
from mathutils.kdtree import KDTree

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
SCRIPTS_DIR = os.path.join(CLEAN_DIR, "scripts")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\ed5ba523-f7aa-4607-a7ad-faf798376c16"

CID = "C04_Jopay"
FBX_PATH = os.path.join(WORKSPACE, r"models\C4 Jopay\C4_Jopay.fbx")
OUT_BLEND = os.path.join(CLEAN_DIR, f"{CID}.blend")
WIP_BLEND = os.path.join(CLEAN_DIR, f"_wip_{CID}_fit.blend")
OUT_COMPARE = os.path.join(BRAIN_DIR, f"{CID}_compare.png")
OUT_POSES = os.path.join(BRAIN_DIR, f"{CID}_pose_sheet.png")
OUT_REPORT = os.path.join(BRAIN_DIR, f"{CID}_report.json")

for d in (CLEAN_DIR, SCRIPTS_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import _pipeline_lib as pl
import _static_rig_lib as srl
importlib.reload(pl)
importlib.reload(srl)

t0 = time.time()

# ---------------------------------------------------------------------------
# 1. Fresh FBX import, transform apply (90-deg X), ground Z=0, center X/Y=0, non-destructive hygiene
# ---------------------------------------------------------------------------
mesh_ob, _ = pl.import_fresh_fbx(FBX_PATH, clear_scene=True)
src_bc_path = pl._detect_basecolor_path(mesh_ob)
ground_info = pl.ground_and_center(mesh_ob, arm_ob=None)
hygiene_info = pl.clean_mesh_nondestructive(mesh_ob)

# ---------------------------------------------------------------------------
# 2. Visually verified precision 80-bone UE5 landmarks for C04_Jopay (from Stage 1 X-ray + cross-sections)
# ---------------------------------------------------------------------------
C04_LANDMARKS = {
    "height": 1.0,
    "pelvis":        [0.0,    0.012, 0.425],
    "spine_01":      [0.0,    0.012, 0.455],
    "spine_top":     [0.0,    0.012, 0.695],
    "spine_mid_y":   0.014,
    "neck_01":       [0.0,    0.012, 0.706],
    "neck_02":       [0.0,    0.010, 0.736],
    "head_pivot":    [0.0,    0.006, 0.766],
    "head_top":      [0.0,    0.002, 0.915],
    "clavicle_head": [0.024,  0.010, 0.678],
    "shoulder":      [0.098,  0.012, 0.655],
    "elbow":         [0.178,  0.012, 0.578],
    "wrist":         [0.248, -0.024, 0.482],
    "hand_tip":      [0.294, -0.040, 0.416],
    "hand_width":    0.030,
    "finger_curl":   0.10,
    "hip":           [0.068,  0.012, 0.395],
    "knee":          [0.086,  0.010, 0.220],
    "ankle":         [0.114,  0.018, 0.068],
    "ball":          [0.154, -0.042, 0.022],
    "toe":           [0.168, -0.078, 0.016],
}

arm_ob = pl.load_template_armature(name=f"{CID}_Armature")
fit_info = srl.fit_ue5_skeleton_from_landmarks(arm_ob, C04_LANDMARKS)

# ---------------------------------------------------------------------------
# 3. Classify connected islands (front bag, bag details, crossbody strap, bare arms, hair, wristbands, legs)
# ---------------------------------------------------------------------------
islands = srl.find_connected_islands(mesh_ob)
torso_verts = set()
front_bag_verts = set()
bag_detail_verts = set()
strap_verts = set()
hair_verts = set()
head_acc_verts = set()
shorts_verts = set()
left_arm_verts = set()
right_arm_verts = set()
wristband_verts = set()
left_leg_verts = set()
right_leg_verts = set()
sandal_verts = set()

for isl in islands:
    nv = isl["verts"]
    cx, cy, cz = isl["centroid"]
    lo_x, lo_y, lo_z = isl["bbox_min"]
    hi_x, hi_y, hi_z = isl["bbox_max"]
    sz_z = isl["size"][2]
    idxs = isl["indices"]

    if nv > 6000 and hi_z > 0.90:
        torso_verts.update(idxs)
    elif nv > 4000 and cx > 0.03 and 0.35 <= cz <= 0.58:
        front_bag_verts.update(idxs)
    elif nv > 2000 and cz > 0.72 and hi_z > 0.95:
        hair_verts.update(idxs)
    elif nv > 800 and abs(cx) < 0.06 and 0.30 <= cz <= 0.46:
        shorts_verts.update(idxs)
    elif 500 <= nv <= 1500 and cx > 0.18 and 0.38 <= cz <= 0.60:
        left_arm_verts.update(idxs)
    elif 500 <= nv <= 1500 and cx < -0.18 and 0.38 <= cz <= 0.60:
        right_arm_verts.update(idxs)
    elif 400 <= nv <= 1200 and cx > 0.06 and cz < 0.22:
        left_leg_verts.update(idxs)
    elif 400 <= nv <= 1200 and cx < -0.06 and cz < 0.22:
        right_leg_verts.update(idxs)
    elif 150 <= nv <= 500 and sz_z > 0.18 and abs(cx) < 0.06 and 0.50 <= cz <= 0.72:
        strap_verts.update(idxs)
    elif cx < -0.18 and 0.45 <= cz <= 0.56:
        wristband_verts.update(idxs)
    elif lo_z > 0.74:
        head_acc_verts.update(idxs)
    elif hi_z < 0.09:
        sandal_verts.update(idxs)
    elif cx > 0.0 and 0.34 <= cz <= 0.57:
        bag_detail_verts.update(idxs)
    elif hi_z > 0.74:
        head_acc_verts.update(idxs)

assert len(torso_verts) > 6000, f"Failed to detect C04 torso island: {len(torso_verts)}"
assert len(front_bag_verts) > 4000, f"Failed to detect C04 front bag island: {len(front_bag_verts)}"
assert len(left_arm_verts) > 500 and len(right_arm_verts) > 500, "Failed to detect C04 bare arm islands"
assert len(strap_verts) > 150, f"Failed to detect C04 strap island: {len(strap_verts)}"

# ---------------------------------------------------------------------------
# 4. Scaled voxel-proxy skinning (excluding detached bag & strap islands from proxy so left arm stays crisp!)
# ---------------------------------------------------------------------------
proxy_exclude = front_bag_verts | bag_detail_verts | strap_verts
skin_info = srl.skin_via_scaled_voxel_proxy(
    mesh_ob,
    arm_ob,
    voxel_div=160,
    target_height=1.8,
    exclude_vert_indices=proxy_exclude,
)

# ---------------------------------------------------------------------------
# 5. Surgical garment & anatomical weight polish (ZERO arm bleed on bag, strap, hair, lower shirt!)
# ---------------------------------------------------------------------------
co = srl._mesh_world_coords(mesh_ob)
weights = srl._read_weights_dict(mesh_ob)

BAG_RIGID_W = {"pelvis": 0.45, "spine_01": 0.40, "spine_02": 0.15}
SPINE_ANCHORS = [
    (0.425, "pelvis"),
    (0.470, "spine_01"),
    (0.520, "spine_02"),
    (0.575, "spine_03"),
    (0.630, "spine_04"),
    (0.685, "spine_05"),
]

# 5a. Front plush monster bag + all bag detail islands -> cohesive rigid hip/waist weights
for i in (front_bag_verts | bag_detail_verts):
    weights[i] = dict(BAG_RIGID_W)

# 5b. Crossbody strap -> smooth spine weights along Z (0 arm/clavicle/leg bleed!)
for i in strap_verts:
    z = float(co[i, 2])
    weights[i] = srl.smooth_spine_weights_by_z(z, SPINE_ANCHORS, sigma=0.055)
srl.smooth_weights_on_subset(mesh_ob, weights, strap_verts, iterations=3, factor=0.5)

# 5c. Rear plush monster bag & lower shirt inside torso_island (preserving purple sleeve cuffs cleanly!)
rear_bag_verts = set()
lower_torso_verts = set()
for i in torso_verts:
    x, y, z = float(co[i, 0]), float(co[i, 1]), float(co[i, 2])
    is_rear_bag = (z < 0.562 and x > 0.045 and y > 0.025) or (z < 0.545 and x > 0.055) or (z < 0.545 and x > 0.015 and y > 0.045)
    is_lower_shirt = (z < 0.548 and abs(x) < 0.118)
    if is_rear_bag:
        lower_torso_verts.add(i)
        rear_bag_verts.add(i)
        # Smooth transition across x in [0.040, 0.075] from lower torso into rigid bag weights
        t_bag = max(0.0, min(1.0, (x - 0.040) / 0.035))
        if y > 0.055 and x > 0.025:
            t_bag = max(t_bag, 0.85)
        sp_w = srl.smooth_spine_weights_by_z(z, SPINE_ANCHORS, sigma=0.060)
        blended = {}
        for k, v in sp_w.items():
            blended[k] = blended.get(k, 0.0) + v * (1.0 - t_bag)
        for k, v in BAG_RIGID_W.items():
            blended[k] = blended.get(k, 0.0) + v * t_bag
        weights[i] = blended
    elif is_lower_shirt:
        lower_torso_verts.add(i)
        # Lower t-shirt torso: strictly strip all arm/clavicle/leg weights
        d = {
            k: v for k, v in weights[i].items()
            if not k.startswith(srl.ARM_BONES_PREFIX) and not k.startswith(srl.LEG_BONES_PREFIX)
        }
        weights[i] = d if d else srl.smooth_spine_weights_by_z(z, SPINE_ANCHORS, sigma=0.060)
    elif abs(x) < 0.088 and z < 0.715:
        # Medial torso core (front "NEVER GIVE UP" chest & mid-back): strip upperarm/lowerarm/hand/finger bleed
        d = {
            k: v for k, v in weights[i].items()
            if not k.startswith(("upperarm_", "lowerarm_", "hand_", "thumb_", "index_", "middle_", "ring_", "pinky_"))
            and not k.startswith(srl.LEG_BONES_PREFIX)
        }
        if z < 0.635:
            d = {k: v for k, v in d.items() if not k.startswith("clavicle_")}
        weights[i] = d if d else srl.smooth_spine_weights_by_z(z, SPINE_ANCHORS, sigma=0.060)

# Smooth lower shirt + rear bag seam (keep outer rear bag cohesive)
srl.smooth_weights_on_subset(mesh_ob, weights, lower_torso_verts, iterations=3, factor=0.45)

# 5d. Bare arms (rank 4 & 5): strip contralateral / leg / far torso bleed
for side_verts, side, other in ((left_arm_verts, "_l", "_r"), (right_arm_verts, "_r", "_l")):
    for i in side_verts:
        x = float(co[i, 0])
        d = {
            k: v for k, v in weights[i].items()
            if not k.endswith(other) and not k.startswith(srl.LEG_BONES_PREFIX)
        }
        if abs(x) > 0.145:
            d = {k: v for k, v in d.items() if k.endswith(side)}
        if not d:
            d = {f"upperarm{side}" if abs(x) < 0.18 else (f"lowerarm{side}" if abs(x) < 0.25 else f"hand{side}"): 1.0}
        weights[i] = d
    srl.smooth_weights_on_subset(mesh_ob, weights, side_verts, iterations=1, factor=0.25)

# 5e. Right forearm wristbands -> copy cleanly from nearest vertex on right_arm_verts
if wristband_verts:
    r_arm_list = sorted(right_arm_verts)
    kd_arm = KDTree(len(r_arm_list))
    for k_i, v_idx in enumerate(r_arm_list):
        kd_arm.insert(co[v_idx], k_i)
    kd_arm.balance()
    for i in wristband_verts:
        _, k_i, _ = kd_arm.find(co[i])
        weights[i] = dict(weights[r_arm_list[k_i]])

# 5f. Shorts & Legs & Sandals -> zero arm bleed, clean L/R leg separation
for i in shorts_verts:
    x, y, z = float(co[i, 0]), float(co[i, 1]), float(co[i, 2])
    d = {k: v for k, v in weights[i].items() if not k.startswith(srl.ARM_BONES_PREFIX)}
    if z < 0.375:
        if x > 0.015:
            d = {k: v for k, v in d.items() if not k.endswith("_r")}
        elif x < -0.015:
            d = {k: v for k, v in d.items() if not k.endswith("_l")}
    weights[i] = d if d else {"pelvis": 1.0}
srl.smooth_weights_on_subset(mesh_ob, weights, shorts_verts, iterations=2, factor=0.4)

for side_verts, side, other in ((left_leg_verts, "_l", "_r"), (right_leg_verts, "_r", "_l")):
    for i in side_verts:
        d = {
            k: v for k, v in weights[i].items()
            if not k.endswith(other) and not k.startswith(srl.ARM_BONES_PREFIX)
        }
        weights[i] = d if d else {f"calf{side}": 1.0}

# 5g. Hair, Eyes, Eyebrows, Mouth -> rigid head (with tiny smooth neck_02 blend only on lowest hair tips)
for i in head_acc_verts:
    weights[i] = {"head": 1.0}
for i in hair_verts:
    z = float(co[i, 2])
    if z >= 0.725:
        weights[i] = {"head": 1.0}
    else:
        t = max(0.0, min(1.0, (z - 0.680) / 0.045))
        w_head = 0.85 + 0.15 * t
        weights[i] = {"head": w_head, "neck_02": 1.0 - w_head}

# 5h. Common head/neck/feet polish (skipping bag/strap/hair already handled)
common_polish = srl.polish_common_head_and_feet(
    mesh_ob,
    arm_ob,
    weights,
    jaw_z=0.758,
    neck_blend_lo=0.708,
    head_max_abs_x=0.155,
    ankle_z=0.072,
    ball_y=-0.042,
    excluded_verts=front_bag_verts | bag_detail_verts | strap_verts | hair_verts | head_acc_verts,
)

srl._write_weights_dict(mesh_ob, weights)
weight_info = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)

# ---------------------------------------------------------------------------
# 6. Built-in Depsgraph Self-Check (ZERO bag/strap tearing in arms_overhead!)
# ---------------------------------------------------------------------------
bag_all = sorted(front_bag_verts | bag_detail_verts | rear_bag_verts)
bag_disp_arms_up = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", bag_all)
strap_disp_arms_up = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", sorted(strap_verts))
lower_shirt_disp = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", sorted(lower_torso_verts))

assert bag_disp_arms_up["max_disp_m"] < 0.005, f"C04 bag moved during arms_overhead: {bag_disp_arms_up}"
assert strap_disp_arms_up["max_disp_m"] < 0.005, f"C04 strap moved during arms_overhead: {strap_disp_arms_up}"

non_id_bones = srl.verify_rest_pose_identity(arm_ob)
assert non_id_bones == 0, f"Armature not in strict rest pose: {non_id_bones} non-identity bones"

# ---------------------------------------------------------------------------
# 7. Uniform 2K PNG PBR Textures (BC, N, ORM) & Material M_C04_Jopay
# ---------------------------------------------------------------------------
tex_info = pl.build_uniform_2k_textures(
    mesh_ob,
    CID,
    out_tex_dir=pl.TEX_DIR,
    src_normal_path=None,
    src_bc_path=src_bc_path,
)

# ---------------------------------------------------------------------------
# 8. Final verification + Save clean standalone clean_per_char\C04_Jopay.blend
# ---------------------------------------------------------------------------
final_hygiene = pl.measure_mesh_hygiene(mesh_ob)
final_skel = pl.verify_ue5_skeleton(arm_ob)
assert final_skel["ok"], f"Final skeleton check failed: {final_skel}"
assert final_hygiene["nm"] == 0 and final_hygiene["flipE"] == 0 and final_hygiene["degen"] == 0 and final_hygiene["loose"] == 0

saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, OUT_BLEND, copy=True)

# Clean up Stage 1 temporary WIP blend if present
if os.path.isfile(WIP_BLEND):
    try:
        os.remove(WIP_BLEND)
    except Exception:
        pass

# ---------------------------------------------------------------------------
# 9. Render Before-vs-After + X-ray + 4-pose stress sheets into brain dir
# ---------------------------------------------------------------------------
os.makedirs(BRAIN_DIR, exist_ok=True)
cmp_res = pl.render_qa_sheet(FBX_PATH, OUT_BLEND, OUT_COMPARE, mode="compare", res=512)
pose_res = pl.render_pose_sheet(OUT_BLEND, OUT_POSES, res=512)

# 10. Restore ONLY clean standalone C04_Jopay into user's live Blender viewport in MATERIAL preview!
srl.restore_live_preview_from_blend(OUT_BLEND, shading="MATERIAL", show_xray=False)

report = {
    "ok": True,
    "cid": CID,
    "elapsed_s": round(time.time() - t0, 2),
    "blend_path": saved_blend,
    "blend_bytes": os.path.getsize(saved_blend),
    "hygiene_before": hygiene_info["before"],
    "hygiene_after": final_hygiene,
    "skeleton": final_skel,
    "skin_proxy": skin_info,
    "island_counts": {
        "torso": len(torso_verts),
        "front_bag": len(front_bag_verts),
        "rear_bag": len(rear_bag_verts),
        "bag_details": len(bag_detail_verts),
        "strap": len(strap_verts),
        "hair": len(hair_verts),
        "head_acc": len(head_acc_verts),
        "shorts": len(shorts_verts),
        "left_arm": len(left_arm_verts),
        "right_arm": len(right_arm_verts),
        "wristbands": len(wristband_verts),
    },
    "common_polish": common_polish,
    "weights": weight_info,
    "stress_self_check": {
        "bag_arms_overhead": bag_disp_arms_up,
        "strap_arms_overhead": strap_disp_arms_up,
        "lower_shirt_arms_overhead": lower_shirt_disp,
        "rest_non_identity_bones": non_id_bones,
    },
    "textures": tex_info,
    "compare_png": cmp_res["out_png"],
    "pose_sheet_png": pose_res["out_png"],
}
with open(OUT_REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("@@C04_RUN_DONE@@", json.dumps({
    "ok": True,
    "cid": CID,
    "elapsed_s": report["elapsed_s"],
    "blend_bytes": report["blend_bytes"],
    "verts": final_hygiene["verts"],
    "tris": final_hygiene["tris"],
    "nm": final_hygiene["nm"],
    "flipE": final_hygiene["flipE"],
    "degen": final_hygiene["degen"],
    "loose": final_hygiene["loose"],
    "height": final_hygiene["height"],
    "bones": final_skel["bone_count"],
    "root_err": final_skel["root_origin_err"],
    "unweighted": weight_info["unweighted"],
    "max_inf": weight_info["max_influences"],
    "root_w": weight_info["root_weights"],
    "bag_max_disp_arms_up_m": bag_disp_arms_up["max_disp_m"],
    "strap_max_disp_arms_up_m": strap_disp_arms_up["max_disp_m"],
    "ao_mean": tex_info["ao_mean"],
    "compare_png": OUT_COMPARE,
    "pose_sheet_png": OUT_POSES,
    "report_json": OUT_REPORT,
}, indent=2))
