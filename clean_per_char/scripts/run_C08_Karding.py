"""Stage 2 live Blender MCP script: C08_Karding complete static-to-UE5 rig, cape isolation, 2K textures & QA sheets.

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C08_Karding.py").read())

Deliverables produced:
  - `clean_per_char\\C08_Karding.blend` (standalone clean collection `C08_Karding`, `C08_Karding_Armature` + `C08_Karding`)
  - `export_ue5\\Textures\\T_C08_Karding_{BC,N,ORM}.png` (2048x2048 lossless PNGs) + `M_C08_Karding`
  - Before-vs-After comparison + X-ray + 4-pose stress sheets in @static-rigger-a's brain dir
  - Live 3D Viewport framed cleanly in MATERIAL preview on C08_Karding
"""

import importlib
import json
import os
import sys
import time

import bpy

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
SCRIPTS_DIR = os.path.join(CLEAN_DIR, "scripts")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\ed5ba523-f7aa-4607-a7ad-faf798376c16"

CID = "C08_Karding"
FBX_PATH = os.path.join(WORKSPACE, r"models\C8 Karding\C8_Karding.fbx")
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
# 2. Visually verified precision 80-bone UE5 landmarks for C08_Karding (from Stage 1 X-ray + cross-sections)
# ---------------------------------------------------------------------------
C08_LANDMARKS = {
    "height": 1.0,
    "pelvis":        [0.0,   -0.088, 0.430],
    "spine_01":      [0.0,   -0.088, 0.460],
    "spine_top":     [0.0,   -0.086, 0.726],
    "spine_mid_y":   -0.086,
    "neck_01":       [0.0,   -0.086, 0.738],
    "neck_02":       [0.0,   -0.088, 0.766],
    "head_pivot":    [0.0,   -0.088, 0.795],
    "head_top":      [0.0,   -0.084, 0.930],
    "clavicle_head": [0.025, -0.080, 0.716],
    "shoulder":      [0.098, -0.074, 0.672],
    "elbow":         [0.172, -0.068, 0.565],
    "wrist":         [0.248, -0.114, 0.466],
    "hand_tip":      [0.296, -0.124, 0.416],
    "hand_width":    0.030,
    "finger_curl":   0.10,
    "hip":           [0.070, -0.085, 0.405],
    "knee":          [0.092, -0.086, 0.220],
    "ankle":         [0.114, -0.068, 0.068],
    "ball":          [0.156, -0.132, 0.022],
    "toe":           [0.170, -0.164, 0.016],
}

arm_ob = pl.load_template_armature(name=f"{CID}_Armature")
fit_info = srl.fit_ue5_skeleton_from_landmarks(arm_ob, C08_LANDMARKS)

# ---------------------------------------------------------------------------
# 3. Classify connected islands (cape is ONE completely detached 1,424-vert island!)
# ---------------------------------------------------------------------------
islands = srl.find_connected_islands(mesh_ob)
body_verts = set()
cape_verts = set()
hair_verts = set()
head_acc_verts = set()
left_leg_verts = set()
right_leg_verts = set()
sandal_verts = set()

for isl in islands:
    nv = isl["verts"]
    cx, cy, cz = isl["centroid"]
    lo_x, lo_y, lo_z = isl["bbox_min"]
    hi_x, hi_y, hi_z = isl["bbox_max"]
    idxs = isl["indices"]

    if nv > 2500 and hi_y < 0.06:
        body_verts.update(idxs)
    elif nv > 1000 and hi_y > 0.12 and lo_z < 0.20:
        cape_verts.update(idxs)
    elif nv > 1000 and lo_z > 0.75:
        hair_verts.update(idxs)
    elif 200 <= nv <= 800 and cx > 0.05 and hi_z > 0.25:
        left_leg_verts.update(idxs)
    elif 200 <= nv <= 800 and cx < -0.05 and hi_z > 0.25:
        right_leg_verts.update(idxs)
    elif lo_z > 0.75:
        head_acc_verts.update(idxs)
    elif hi_z < 0.08:
        sandal_verts.update(idxs)

assert len(body_verts) > 2500, f"Failed to detect C08 body island: {len(body_verts)}"
assert len(cape_verts) > 1000, f"Failed to detect C08 cape island: {len(cape_verts)}"
assert len(left_leg_verts) > 200 and len(right_leg_verts) > 200, "Failed to detect C08 leg islands"

# ---------------------------------------------------------------------------
# 4. Scaled voxel-proxy skinning EXCLUDING the cape island from the proxy!
#    -> Bare arms, shoulders, armpits, shorts & torso get 100% pure, cape-free bone heat!
# ---------------------------------------------------------------------------
skin_info = srl.skin_via_scaled_voxel_proxy(
    mesh_ob,
    arm_ob,
    voxel_div=160,
    target_height=1.8,
    exclude_vert_indices=cape_verts,
)

# ---------------------------------------------------------------------------
# 5. Surgical cape, torso, head/mask & foot weight polish
# ---------------------------------------------------------------------------
co = srl._mesh_world_coords(mesh_ob)
weights = srl._read_weights_dict(mesh_ob)

# 5a. CAPE ISOLATION (all 1,424 cape vertices!):
#     Smoothly bind strictly to pelvis / spine_01..05 by height Z — ZERO arm/clavicle/hand/leg weights!
#     -> Raising Karding's arms leaves his cape draping naturally with 0.000m lift!
#     -> Squatting lowers pelvis & tilts upper spine so cape drapes naturally with his back!
CAPE_SPINE_ANCHORS = [
    (0.360, "pelvis"),
    (0.455, "spine_01"),
    (0.515, "spine_02"),
    (0.575, "spine_03"),
    (0.635, "spine_04"),
    (0.710, "spine_05"),
]
for i in cape_verts:
    z = float(co[i, 2])
    weights[i] = srl.smooth_spine_weights_by_z(
        z,
        CAPE_SPINE_ANCHORS,
        sigma=0.068,
        clamp_below=(0.330, "pelvis"),
    )
srl.smooth_weights_on_subset(mesh_ob, weights, cape_verts, iterations=4, factor=0.5)

# 5b. Body torso / shorts / arm cleanliness (prevent any arm bleed onto tank-top or shorts!)
torso_core_verts = set()
lower_torso_verts = set()
for i in body_verts:
    x, y, z = float(co[i, 0]), float(co[i, 1]), float(co[i, 2])
    # Shorts & lower waist (below z=0.53 and inside |x|<0.145 -> strictly torso/pelvis/thigh, zero arm!)
    if z < 0.530 and abs(x) < 0.145:
        torso_core_verts.add(i)
        lower_torso_verts.add(i)
        d = {k: v for k, v in weights[i].items() if not k.startswith(srl.ARM_BONES_PREFIX)}
        if z < 0.380:
            if x > 0.015:
                d = {k: v for k, v in d.items() if not k.endswith("_r")}
            elif x < -0.015:
                d = {k: v for k, v in d.items() if not k.endswith("_l")}
        weights[i] = d if d else srl.smooth_spine_weights_by_z(z, CAPE_SPINE_ANCHORS, sigma=0.060, clamp_below=(0.36, "pelvis"))
    # Medial chest/back tank-top (|x| < 0.088, z < 0.725): strip upperarm/lowerarm/hand/finger bleed
    elif abs(x) < 0.088 and z < 0.725:
        torso_core_verts.add(i)
        d = {
            k: v for k, v in weights[i].items()
            if not k.startswith(("upperarm_", "lowerarm_", "hand_", "thumb_", "index_", "middle_", "ring_", "pinky_"))
            and not k.startswith(srl.LEG_BONES_PREFIX)
        }
        if z < 0.640:
            d = {k: v for k, v in d.items() if not k.startswith("clavicle_")}
        weights[i] = d if d else srl.smooth_spine_weights_by_z(z, CAPE_SPINE_ANCHORS, sigma=0.060)
    # Bare arms beyond shoulder: strip contralateral & leg bleed
    elif abs(x) > 0.135 and z < 0.72:
        side = "_l" if x > 0.0 else "_r"
        other = "_r" if side == "_l" else "_l"
        d = {
            k: v for k, v in weights[i].items()
            if not k.endswith(other) and not k.startswith(srl.LEG_BONES_PREFIX)
        }
        if abs(x) > 0.165:
            d = {k: v for k, v in d.items() if k.endswith(side)}
        if d:
            weights[i] = d

srl.smooth_weights_on_subset(mesh_ob, weights, torso_core_verts, iterations=2, factor=0.4)

# 5c. Rigid Head, Hair, Mask, Mask Straps, Eyes, Eyebrows, Mouth -> 100% head!
for i in (hair_verts | head_acc_verts):
    weights[i] = {"head": 1.0}

# 5d. Legs & Flip-Flops -> strict L/R separation, zero arm/cape bleed
for side_verts, side, other in ((left_leg_verts, "_l", "_r"), (right_leg_verts, "_r", "_l")):
    for i in side_verts:
        d = {
            k: v for k, v in weights[i].items()
            if not k.endswith(other) and not k.startswith(srl.ARM_BONES_PREFIX)
        }
        weights[i] = d if d else {f"calf{side}": 1.0}

common_polish = srl.polish_common_head_and_feet(
    mesh_ob,
    arm_ob,
    weights,
    jaw_z=0.778,
    neck_blend_lo=0.736,
    head_max_abs_x=0.140,
    ankle_z=0.072,
    ball_y=-0.132,
    excluded_verts=cape_verts | hair_verts | head_acc_verts,
)

srl._write_weights_dict(mesh_ob, weights)
weight_info = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)

# ---------------------------------------------------------------------------
# 6. Built-in Depsgraph Self-Check (ZERO cape lift or lower-torso pull in arms_overhead!)
# ---------------------------------------------------------------------------
cape_disp_arms_up = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", sorted(cape_verts))
torso_disp_arms_up = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", sorted(lower_torso_verts))

assert cape_disp_arms_up["max_disp_m"] < 0.002, f"C08 cape lifted during arms_overhead: {cape_disp_arms_up}"
assert torso_disp_arms_up["max_disp_m"] < 0.005, f"C08 lower torso pulled during arms_overhead: {torso_disp_arms_up}"

non_id_bones = srl.verify_rest_pose_identity(arm_ob)
assert non_id_bones == 0, f"Armature not in strict rest pose: {non_id_bones} non-identity bones"

# ---------------------------------------------------------------------------
# 7. Uniform 2K PNG PBR Textures (BC, N, ORM) & Material M_C08_Karding
# ---------------------------------------------------------------------------
tex_info = pl.build_uniform_2k_textures(
    mesh_ob,
    CID,
    out_tex_dir=pl.TEX_DIR,
    src_normal_path=None,
    src_bc_path=src_bc_path,
)

# ---------------------------------------------------------------------------
# 8. Final verification + Save clean standalone clean_per_char\C08_Karding.blend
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

# 10. Restore ONLY clean standalone C08_Karding into user's live Blender viewport in MATERIAL preview!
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
        "body": len(body_verts),
        "cape": len(cape_verts),
        "hair": len(hair_verts),
        "head_acc": len(head_acc_verts),
        "left_leg": len(left_leg_verts),
        "right_leg": len(right_leg_verts),
        "sandals": len(sandal_verts),
    },
    "common_polish": common_polish,
    "weights": weight_info,
    "stress_self_check": {
        "cape_arms_overhead": cape_disp_arms_up,
        "torso_arms_overhead": torso_disp_arms_up,
        "rest_non_identity_bones": non_id_bones,
    },
    "textures": tex_info,
    "compare_png": cmp_res["out_png"],
    "pose_sheet_png": pose_res["out_png"],
}
with open(OUT_REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("@@C08_RUN_DONE@@", json.dumps({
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
    "cape_max_disp_arms_up_m": cape_disp_arms_up["max_disp_m"],
    "torso_max_disp_arms_up_m": torso_disp_arms_up["max_disp_m"],
    "ao_mean": tex_info["ao_mean"],
    "compare_png": OUT_COMPARE,
    "pose_sheet_png": OUT_POSES,
    "report_json": OUT_REPORT,
}, indent=2))
