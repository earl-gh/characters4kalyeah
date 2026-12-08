"""Live Blender MCP Production Script for C11_Pamela (Static FBX -> Clean 80-Bone UE5 Character).

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C11_Pamela.py").read())

Safe for live Blender sessions: NEVER calls read_factory_settings or open_mainfile.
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
FBX_PATH = os.path.join(WORKSPACE, r"models\C11 Pamela\C11_Pamela.fbx")
SRC_BC_PATH = os.path.join(WORKSPACE, r"models\C11 Pamela\C11_Pamela.fbm\C11_Pamela_basecolor.jpg")

CID = "C11_Pamela"
OUT_BLEND = os.path.join(CLEAN_DIR, f"{CID}.blend")
DRAFT_BLEND = os.path.join(CLEAN_DIR, f"_draft_{CID}_fit.blend")

for p in (CLEAN_DIR, SCRIPTS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import _pipeline_lib as pl
import _static_rig_b_lib as srb
importlib.reload(pl)
importlib.reload(srb)

t0 = time.time()
os.makedirs(srb.BRAIN_DIR, exist_ok=True)
COMPARE_PNG = os.path.join(srb.BRAIN_DIR, f"{CID}_compare.png")
POSE_PNG = os.path.join(srb.BRAIN_DIR, f"{CID}_pose_sheet.png")
REPORT_JSON = os.path.join(srb.BRAIN_DIR, f"{CID}_run_report.json")

# ---------------------------------------------------------------------------
# 1. Fresh untouched FBX import + 90-deg X transform apply + Z=0 ground + -Y check
# ---------------------------------------------------------------------------
pl.clear_scene_live()
mesh_ob, _ = pl.import_fresh_fbx(FBX_PATH, clear_scene=False)
ground_info = pl.ground_and_center(mesh_ob, arm_ob=None)
facing_info = srb.detect_and_fix_facing(mesh_ob)

# ---------------------------------------------------------------------------
# 2. Non-destructive mesh hygiene (0 decimation, nm=0, flipE=0, degen=0, loose=0)
# ---------------------------------------------------------------------------
hygiene_info = pl.clean_mesh_nondestructive(mesh_ob)

# ---------------------------------------------------------------------------
# 3. Precision visually-tuned 80-bone UE5 skeleton fit (strict L/R symmetry & mirrored rolls)
#    All joints measured directly from Stage-1 cross-sections & X-ray inspection.
# ---------------------------------------------------------------------------
LM_C11 = {
    "height": 1.0,
    # Center spine/neck/head down the true interior centerline (X=0.0)
    "pelvis":        [0.0, -0.004, 0.435],
    "spine_01":      [0.0, -0.005, 0.470],
    "spine_05_head": [0.0, -0.001, 0.655],
    "spine_05_tail": [0.0, +0.004, 0.720],
    "neck_01":       [0.0, +0.006, 0.746],
    "neck_02":       [0.0, +0.004, 0.782],
    "head_base":     [0.0, +0.002, 0.815],
    "head_top":      [0.0, +0.002, 0.960],
    # Left arm (+X) strictly inside shoulder/elbow/wrist/hand volume (mirrored exactly to _r)
    "clavicle_l":    [0.022, +0.004, 0.718],
    "shoulder_l":    [0.094, +0.014, 0.688],
    "elbow_l":       [0.172, +0.022, 0.604],
    "wrist_l":       [0.244, -0.018, 0.514],
    "hand_tip_l":    [0.273, -0.024, 0.476],
    "hand_width_scale": 0.30,
    "thumb_fwd_scale": 0.24,
    "finger_curl": 0.00,
    # Left leg (+X) strictly inside shorts/knee/ankle/sandal volume (mirrored exactly to _r)
    "hip_l":         [0.064, +0.002, 0.415],
    "knee_l":        [0.075, -0.006, 0.248],
    "ankle_l":       [0.098, +0.012, 0.068],
    "ball_l":        [0.118, -0.052, 0.024],
    "toe_l":         [0.126, -0.088, 0.020],
}

arm_ob = pl.load_template_armature(f"{CID}_Armature")
fit_info = srb.fit_ue5_skeleton_from_landmarks(arm_ob, LM_C11, clamp_mesh_ob=mesh_ob)
contain_info = srb.check_bones_inside_mesh(mesh_ob, arm_ob)

# ---------------------------------------------------------------------------
# 4. Scaled voxel-remeshed closed proxy heat weighting + surgical weight polish
# ---------------------------------------------------------------------------
skin_info = srb.skin_via_scaled_voxel_proxy(
    mesh_ob, arm_ob, voxel_div=160, target_height=1.8, deform_fingers=True
)

POLISH_C11 = {
    # Head, face, butterfly hair clips & upper pigtails strictly rigid to `head`
    "head_rigid_z": 0.808,
    "neck_blend_lo_z": 0.742,
    "force_head_island_z_min": 0.810,
    "head_max_x": 0.135,
    # Hanging braided pigtails behind neck/shoulders (y >= 0.056, z in [0.635..0.815]) -> 100% head!
    "pigtail_rule": {
        "z_min": 0.635,
        "z_max": 0.815,
        "y_min": 0.054,
        "abs_x_min": 0.058,
        "abs_x_max": 0.132,
    },
    # Front beaded necklace on upper chest -> stays cleanly on chest (spine_05/neck_01), never head/arms!
    "chest_accessory_rule": {
        "z_min": 0.685,
        "z_max": 0.795,
        "y_max": -0.020,
        "abs_x_max": 0.064,
    },
    # Protect slender pink tank top & shorts strictly INSIDE the slanted air gap (never clipping bare underarm!)
    "armpit_z": 0.625,
    "shoulder_x": 0.094,
    "torso_core_x_max": 0.072,
    "arm_capsule_guard": 0.042,
    "arm_gap_profile": [
        (0.600, 0.092),
        (0.560, 0.108),
        (0.510, 0.130),
        (0.440, 0.155),
        (0.270, 0.165),
    ],
    "arm_gap_z_ramp": 0.035,
    "arm_gap_x_ramp": 0.020,
    "strict_torso_x_max": 0.115,
    "hands_z_min": 0.435,
    # Smooth shorts waist/pelvis/thigh transition (shorts legs separate cleanly below z=0.345!)
    "skirt_mode": False,
    "pelvis_smooth_z_lo": 0.340,
    "pelvis_smooth_z_hi": 0.475,
    "pelvis_smooth_iters": 4,
    "leg_split_z_max": 0.345,
    "foot_clean_z_max": 0.085,
    "shoulder_smooth_z_lo": 0.575,
    "shoulder_smooth_iters": 4,
    "stretch_smooth_target": 2.9,
    "stretch_smooth_rounds": 6,
}
polish_info = srb.polish_weights_surgical(mesh_ob, arm_ob, POLISH_C11)

# Built-in 3-pose deformation self-check (asserts max_edge_stretch < 4.5x + zero torso/shorts pulling + rest reset)
stability_info = srb.measure_all_pose_sanity(
    mesh_ob,
    arm_ob,
    zones={
        "tank_and_shorts": {"z_min": 0.275, "z_max": 0.585, "abs_x_max": 0.105},
        "pigtails_hanging": {"z_min": 0.640, "z_max": 0.805, "y_min": 0.058, "abs_x_min": 0.060, "abs_x_max": 0.130},
    },
    max_stretch_limit=4.5,
)

# ---------------------------------------------------------------------------
# 5. Uniform 2K lossless PNG textures (BC, neutral DX N, matte CUDA AO ORM) + M_C11_Pamela
# ---------------------------------------------------------------------------
tex_info = pl.build_uniform_2k_textures(
    mesh_ob,
    cid=CID,
    out_tex_dir=pl.TEX_DIR,
    src_normal_path=None,
    src_bc_path=SRC_BC_PATH,
)

# ---------------------------------------------------------------------------
# 6. Save clean standalone clean_per_char\C11_Pamela.blend (and remove Stage-1 draft)
# ---------------------------------------------------------------------------
saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, OUT_BLEND, copy=True)
if os.path.isfile(DRAFT_BLEND):
    try:
        os.remove(DRAFT_BLEND)
    except OSError:
        pass

# ---------------------------------------------------------------------------
# 7. Render Before-vs-After (3x2) and X-ray + 4-Pose Stress Sheet (3x2) into brain dir
# ---------------------------------------------------------------------------
compare_res = pl.render_qa_sheet(FBX_PATH, saved_blend, COMPARE_PNG, mode="compare", res=512)
pose_res = pl.render_pose_sheet(saved_blend, POSE_PNG, res=512)

# ---------------------------------------------------------------------------
# 8. Restore clean C11_Pamela live in Blender viewport in MATERIAL preview
# ---------------------------------------------------------------------------
pl.clear_scene_live()
loaded = pl._append_blend_objects(saved_blend)
mesh_live = next(o for o in loaded if o.type == "MESH")
arm_live = next(o for o in loaded if o.type == "ARMATURE")
arm_live.data.display_type = "STICK"
arm_live.show_in_front = True
pl.frame_live_viewport([mesh_live, arm_live], shading="MATERIAL", show_xray=False)

report = {
    "ok": True,
    "cid": CID,
    "blend_path": saved_blend,
    "blend_bytes": os.path.getsize(saved_blend),
    "seconds": round(time.time() - t0, 2),
    "ground_info": ground_info,
    "facing_info": facing_info,
    "hygiene_before": hygiene_info["before"],
    "hygiene_after": hygiene_info["after"],
    "fit_info": fit_info,
    "containment": contain_info,
    "skin_info": skin_info,
    "polish_info": polish_info,
    "stability_info": stability_info,
    "textures": tex_info,
    "compare_png": compare_res["out_png"],
    "pose_png": pose_res["out_png"],
}
with open(REPORT_JSON, "w", encoding="utf-8") as _f:
    json.dump(report, _f, indent=2)

print("@@C11_PAMELA_DONE@@")
print(json.dumps({
    "ok": True,
    "cid": CID,
    "blend_bytes": report["blend_bytes"],
    "seconds": report["seconds"],
    "hygiene_after": hygiene_info["after"],
    "skeleton_ok": fit_info["verify"]["ok"],
    "bones": fit_info["verify"]["bone_count"],
    "pos_asym": fit_info["max_pos_asym"],
    "roll_asym": fit_info["max_roll_asym"],
    "outside_heads": contain_info["outside_head_count"],
    "outside_head_names": [x["bone"] for x in contain_info["outside_heads"]],
    "weights": polish_info["clean_weights"],
    "polish_counts": {k: v for k, v in polish_info.items() if k != "clean_weights"},
    "stability": stability_info,
    "ao_mean": tex_info["ao_mean"],
    "orm_means": tex_info["textures"]["ORM"]["rgb_mean"],
    "compare_png": COMPARE_PNG,
    "pose_png": POSE_PNG,
    "report_json": REPORT_JSON,
}, indent=2))
