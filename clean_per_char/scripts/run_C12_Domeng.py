"""Live Blender MCP Production Script for C12_Domeng (Static FBX -> Clean 80-Bone UE5 Character).

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C12_Domeng.py").read())

Preserves C12_Domeng_normal.jpg detail cleanly as lossless 2048x2048 DirectX (Y-) PNG while
harmonizing its glossy Roughness=0.5 to uniform stylized matte ORM (0.86-0.92).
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
FBX_PATH = os.path.join(WORKSPACE, r"models\C12 Domeng\C12_Domeng.fbx")
SRC_BC_PATH = os.path.join(WORKSPACE, r"models\C12 Domeng\C12_Domeng.fbm\C12_Domeng_basecolor.jpg")
SRC_NORMAL_PATH = os.path.join(WORKSPACE, r"models\C12 Domeng\C12_Domeng.fbm\C12_Domeng_normal.jpg")

CID = "C12_Domeng"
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
# 3. Precision visually-tuned 80-bone UE5 skeleton fit for broader torso/belly & wider stance
#    All joints measured directly from Stage-1 cross-sections & X-ray inspection.
# ---------------------------------------------------------------------------
LM_C12 = {
    "height": 1.0,
    # Center spine/neck/head cleanly inside anatomical spine column behind belly (X=0.0)
    "pelvis":        [0.0, +0.026, 0.435],
    "spine_01":      [0.0, +0.025, 0.472],
    "spine_05_head": [0.0, +0.024, 0.658],
    "spine_05_tail": [0.0, +0.018, 0.722],
    "neck_01":       [0.0, +0.014, 0.752],
    "neck_02":       [0.0, +0.014, 0.784],
    "head_base":     [0.0, +0.014, 0.815],
    "head_top":      [0.0, +0.014, 0.960],
    # Left arm (+X) strictly inside broad shoulder/deltoid, chunky elbow, wrist & hand (mirrored to _r)
    "clavicle_l":    [0.032, +0.022, 0.715],
    "shoulder_l":    [0.122, +0.024, 0.674],
    "elbow_l":       [0.198, +0.026, 0.560],
    "wrist_l":       [0.254, -0.020, 0.466],
    "hand_tip_l":    [0.281, -0.034, 0.412],
    "hand_width_scale": 0.42,
    "thumb_fwd_scale": 0.34,
    "finger_curl": 0.03,
    # Left leg (+X) matching Domeng's broader hips & wider stance (mirrored exactly to _r)
    "hip_l":         [0.086, +0.022, 0.415],
    "knee_l":        [0.098, +0.008, 0.245],
    "ankle_l":       [0.106, +0.026, 0.068],
    "ball_l":        [0.128, -0.044, 0.024],
    "toe_l":         [0.138, -0.078, 0.020],
}

arm_ob = pl.load_template_armature(f"{CID}_Armature")
fit_info = srb.fit_ue5_skeleton_from_landmarks(arm_ob, LM_C12, clamp_mesh_ob=mesh_ob)
contain_info = srb.check_bones_inside_mesh(mesh_ob, arm_ob)

# ---------------------------------------------------------------------------
# 4. Scaled voxel-remeshed closed proxy heat weighting + surgical belly/thigh/shoulder polish
# ---------------------------------------------------------------------------
skin_info = srb.skin_via_scaled_voxel_proxy(
    mesh_ob, arm_ob, voxel_div=160, target_height=1.8, deform_fingers=True
)

POLISH_C12 = {
    # Head, face & hair strictly rigid to `head`; smooth neck transition
    "head_rigid_z": 0.798,
    "neck_blend_lo_z": 0.742,
    "force_head_island_z_min": 0.800,
    "head_max_x": 0.135,
    # CRITICAL: Zero arm-to-belly/sando/lower-back/shorts pulling while protecting bare upper arms!
    # Uses bone-capsule guard (`arm_capsule_guard=0.048`) + wider slanted air-gap curve covering
    # lower-back waist (`|x|<=0.145, z<=0.60`), plus smooth shorts crotch above bare leg split (`z=0.275`).
    "armpit_z": 0.575,
    "shoulder_x": 0.122,
    "torso_core_x_max": 0.118,
    "arm_capsule_guard": 0.048,
    "arm_gap_profile": [
        (0.600, 0.145),
        (0.555, 0.152),
        (0.505, 0.162),
        (0.450, 0.175),
        (0.260, 0.190),
    ],
    "arm_gap_z_ramp": 0.035,
    "arm_gap_x_ramp": 0.022,
    "leg_strip_z_lo": 0.445,
    "leg_strip_z_hi": 0.505,
    "axilla_forearm_strip_x_max": 0.162,
    "axilla_forearm_strip_z_min": 0.545,
    "strict_torso_x_max": 0.158,
    "hands_z_min": 0.382,
    # Smooth belly/waist/shorts transition so torso, crotch & thighs deform smoothly without creasing
    "skirt_mode": False,
    "belly_smooth_z_lo": 0.340,
    "belly_smooth_z_hi": 0.560,
    "belly_smooth_iters": 5,
    "pelvis_smooth_z_lo": 0.275,
    "pelvis_smooth_z_hi": 0.475,
    "pelvis_smooth_iters": 5,
    "leg_split_z_max": 0.275,
    "foot_clean_z_max": 0.085,
    "shoulder_smooth_z_lo": 0.515,
    "shoulder_smooth_x_lo": 0.095,
    "shoulder_smooth_x_hi": 0.195,
    "shoulder_smooth_iters": 8,
    "stretch_smooth_target": 2.6,
    "stretch_smooth_rounds": 12,
}
polish_info = srb.polish_weights_surgical(mesh_ob, arm_ob, POLISH_C12)

# Built-in 3-pose deformation self-check (asserts p999 < 4.8 & max < 8.0 + zero belly/shorts pulling + rest reset)
stability_info = srb.measure_all_pose_sanity(
    mesh_ob,
    arm_ob,
    zones={
        "belly_and_sando": {"z_min": 0.430, "z_max": 0.545, "abs_x_max": 0.140},
        "blue_shorts":     {"z_min": 0.270, "z_max": 0.435, "abs_x_max": 0.165},
    },
    max_stretch_limit=8.0,
    p999_limit=4.8,
)

# ---------------------------------------------------------------------------
# 5. Uniform 2K lossless PNG textures:
#    - BC: 2048x2048 sRGB PNG
#    - N:  lossless 2048x2048 DirectX (Y-) PNG converted from C12_Domeng_normal.jpg (OpenGL Y+)
#    - ORM: 2048x2048 Non-Color PNG (CUDA AO + uniform stylized matte Roughness 0.86-0.92, Metal=0)
#    - Wires uniform M_C12_Domeng
# ---------------------------------------------------------------------------
tex_info = pl.build_uniform_2k_textures(
    mesh_ob,
    cid=CID,
    out_tex_dir=pl.TEX_DIR,
    src_normal_path=SRC_NORMAL_PATH,
    src_bc_path=SRC_BC_PATH,
    src_normal_is_opengl=True,
)

# ---------------------------------------------------------------------------
# 6. Save clean standalone clean_per_char\C12_Domeng.blend (and remove Stage-1 draft)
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
# 8. Restore clean C12_Domeng live in Blender viewport in MATERIAL preview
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

print("@@C12_DOMENG_DONE@@")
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
    "normal_mode": tex_info["normal_mode"],
    "ao_mean": tex_info["ao_mean"],
    "orm_means": tex_info["textures"]["ORM"]["rgb_mean"],
    "n_means": tex_info["textures"]["N"]["rgb_mean"],
    "compare_png": COMPARE_PNG,
    "pose_png": POSE_PNG,
    "report_json": REPORT_JSON,
}, indent=2))
