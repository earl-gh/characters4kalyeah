"""Live Blender MCP Stage 1 (Inspect + X-Ray Joint Fit Preview) for C12_Domeng.

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\fit_C12_Domeng_xray.py").read())

Measures C12_Domeng's untouched FBX geometry (broader torso/belly/hip silhouette & wider stance),
islands, facing, cross-sections, fits the exact 80-bone UE5 skeleton with L/R symmetry & mirrored
rolls, checks inside-mesh containment, and renders textured reference + X-ray Front/Side/3-4/Back
sheets to static-rigger-b's brain folder for visual inspection BEFORE finalizing skinning & 2K textures.
"""

import importlib
import json
import os
import sys
import bpy

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
SCRIPTS_DIR = os.path.join(CLEAN_DIR, "scripts")
FBX_PATH = os.path.join(WORKSPACE, r"models\C12 Domeng\C12_Domeng.fbx")
DRAFT_BLEND = os.path.join(CLEAN_DIR, "_draft_C12_Domeng_fit.blend")

for p in (CLEAN_DIR, SCRIPTS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import _pipeline_lib as pl
import _static_rig_b_lib as srb
importlib.reload(pl)
importlib.reload(srb)

CID = "C12_Domeng"
os.makedirs(srb.BRAIN_DIR, exist_ok=True)
REF_PNG = os.path.join(srb.BRAIN_DIR, f"{CID}_ref_views.png")
XRAY_PNG = os.path.join(srb.BRAIN_DIR, f"{CID}_xray_fit.png")

# 1. Clear live scene & import untouched original C12_Domeng.fbx
pl.clear_scene_live()
mesh_ob, raw_arm = pl.import_fresh_fbx(FBX_PATH, clear_scene=False)
raw_info = {
    "name": mesh_ob.name,
    "raw_arm": raw_arm.name if raw_arm else None,
    "loc": [round(x, 4) for x in mesh_ob.location],
    "rot_deg": [round(x * 57.29578, 2) for x in mesh_ob.rotation_euler],
    "scale": [round(x, 4) for x in mesh_ob.scale],
    "dims": [round(x, 4) for x in mesh_ob.dimensions],
    "materials": [sl.material.name for sl in mesh_ob.material_slots if sl.material],
}

# 2. Apply 90-deg X import rotation cleanly, center X/Y at 0, ground Z=0, verify facing -Y
ground_info = pl.ground_and_center(mesh_ob, arm_ob=None)
facing_info = srb.detect_and_fix_facing(mesh_ob)

# 3. Non-destructive mesh hygiene (NO decimation!)
hygiene_info = pl.clean_mesh_nondestructive(mesh_ob)

# 4. Comprehensive landmark & cross-section measurement
analysis = srb.analyze_mesh_landmarks(mesh_ob)
lm = srb.estimate_default_landmarks(mesh_ob, analysis)

# 5. Render textured reference sheet (Front, Side, 3/4, Back) BEFORE replacing materials
ref_res = srb.render_textured_ref_sheet(mesh_ob, REF_PNG, res=512)

# 6. Clone canonical 80-bone UE5 skeleton & fit to measured landmarks
arm_ob = pl.load_template_armature(f"{CID}_Armature")
fit_info = srb.fit_ue5_skeleton_from_landmarks(arm_ob, lm)
contain_info = srb.check_bones_inside_mesh(mesh_ob, arm_ob)

# 7. Save draft fit blend & render 2x2 X-ray joint-fit preview sheet
pl.finalize_character_scene(mesh_ob, arm_ob, CID, DRAFT_BLEND, copy=True)
xray_res = pl.render_xray_sheet(DRAFT_BLEND, XRAY_PNG, res=512)

# 8. Restore live viewport cleanly on the draft fitted rig in X-ray view so user can watch
pl.clear_scene_live()
loaded = pl._append_blend_objects(DRAFT_BLEND)
mesh_live = next(o for o in loaded if o.type == "MESH")
arm_live = next(o for o in loaded if o.type == "ARMATURE")
pl.set_viewport_xray(arm_live, mesh_live, enabled=True)

# 9. Print crisp summary + landmarks + slices for Stage 2 refinement
summary = {
    "cid": CID,
    "raw_info": raw_info,
    "ground_info": ground_info,
    "facing_info": facing_info,
    "hygiene_before": hygiene_info["before"],
    "hygiene_after": hygiene_info["after"],
    "height": analysis["height"],
    "bbox_min": analysis["bbox_min"],
    "bbox_max": analysis["bbox_max"],
    "island_count": analysis["island_count"],
    "islands_top15": analysis["islands"][:15],
    "landmarks_est": lm,
    "fit_info": {
        "mirrored_pairs": fit_info["mirrored_pairs"],
        "max_pos_asym": fit_info["max_pos_asym"],
        "max_roll_asym": fit_info["max_roll_asym"],
        "verify_ok": fit_info["verify"]["ok"],
        "bone_count": fit_info["verify"]["bone_count"],
    },
    "containment": contain_info,
    "ref_png": ref_res["out_png"],
    "xray_png": xray_res["out_png"],
}
METRICS_JSON = os.path.join(srb.BRAIN_DIR, f"{CID}_fit_metrics.json")
with open(METRICS_JSON, "w", encoding="utf-8") as _f:
    json.dump({"summary": summary, "z_slices": analysis["z_slices"], "arm_profile_l": analysis["arm_profile_l"], "arm_profile_r": analysis["arm_profile_r"], "leg_profile": analysis["leg_profile"]}, _f, indent=2)
print("@@C12_FIT_SUMMARY@@")
print(json.dumps(summary, indent=2))
print("METRICS_JSON:", METRICS_JSON)
