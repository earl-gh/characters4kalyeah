"""Stage 1 live Blender MCP script: C08_Karding anatomy analysis + initial 80-bone UE5 joint-fit & X-ray preview.

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\fit_C08_Karding.py").read())

Inspects untouched `models\\C8 Karding\\C8_Karding.fbx`:
  1. Clears live scene safely (never resets Blender UI/MCP).
  2. Imports fresh FBX, applies 90-deg X rotation & scale, centers X/Y=0, grounds Z=0.
  3. Runs non-destructive hygiene (`clean_mesh_nondestructive`).
  4. Prints full island + Z-slice + arm X-profile + rear cape diagnostics (to isolate flowing cape from arms!).
  5. Fits initial 80-bone UE5 skeleton from measured cross-sections (verified 80 bones + exact L/R symmetry).
  6. Renders 2x2 textured sheet + 2x2 X-ray joint-fit preview into @static-rigger-a's brain dir.
"""

import importlib
import json
import os
import sys
import bpy

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
SCRIPTS_DIR = os.path.join(CLEAN_DIR, "scripts")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\ed5ba523-f7aa-4607-a7ad-faf798376c16"

CID = "C08_Karding"
FBX_PATH = os.path.join(WORKSPACE, r"models\C8 Karding\C8_Karding.fbx")
WIP_BLEND = os.path.join(CLEAN_DIR, f"_wip_{CID}_fit.blend")
OUT_VIEWS = os.path.join(BRAIN_DIR, f"{CID}_fit_views.png")
OUT_XRAY = os.path.join(BRAIN_DIR, f"{CID}_fit_xray.png")
OUT_JSON = os.path.join(BRAIN_DIR, f"{CID}_fit_report.json")

for d in (CLEAN_DIR, SCRIPTS_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import _pipeline_lib as pl
import _static_rig_lib as srl
importlib.reload(pl)
importlib.reload(srl)

# 1. Import fresh untouched FBX cleanly into live Blender
mesh_ob, raw_arm = pl.import_fresh_fbx(FBX_PATH, clear_scene=True)
raw_info = {
    "name": mesh_ob.name,
    "imported_meshes": [(o.name, len(o.data.vertices)) for o in bpy.data.objects if o.type == "MESH"],
    "had_armature": raw_arm is not None,
    "raw_loc": [round(float(x), 5) for x in mesh_ob.location],
    "raw_rot_deg": [round(float(x) * 57.29578, 2) for x in mesh_ob.rotation_euler],
    "raw_scale": [round(float(x), 5) for x in mesh_ob.scale],
    "raw_dims": [round(float(x), 5) for x in mesh_ob.dimensions],
    "detected_bc": pl._detect_basecolor_path(mesh_ob),
}

# 2. Apply transforms (90-deg X rotation & scale), center X/Y at 0, ground Z=0
ground_info = pl.ground_and_center(mesh_ob, arm_ob=None)

# 3. Non-destructive mesh hygiene (NO decimation!)
hygiene_info = pl.clean_mesh_nondestructive(mesh_ob)

# 4. Deep anatomy & island measurement
anatomy = srl.analyze_mesh_anatomy(mesh_ob)
lm = srl.estimate_initial_landmarks(mesh_ob)

# Extra cape-depth diagnostic for C08_Karding: Y-distribution across X bands at mid-body heights
import numpy as np
co = srl._mesh_world_coords(mesh_ob)
H = float(co[:, 2].max() - co[:, 2].min())
cape_diag = []
for zf in (0.20, 0.30, 0.40, 0.50, 0.60, 0.68, 0.74):
    m = (co[:, 2] >= (zf - 0.025) * H) & (co[:, 2] <= (zf + 0.025) * H)
    pts = co[m]
    if len(pts) < 10:
        continue
    # Break down by |x| buckets
    buckets = {}
    for label, xlo, xhi in (("torso", 0.0, 0.10 * H), ("inner_arm", 0.10 * H, 0.18 * H), ("outer_arm", 0.18 * H, 0.40 * H)):
        bm = (np.abs(pts[:, 0]) >= xlo) & (np.abs(pts[:, 0]) < xhi)
        bp = pts[bm]
        if len(bp) >= 4:
            buckets[label] = {
                "n": int(len(bp)),
                "y_p10": round(float(np.percentile(bp[:, 1], 10)), 4),
                "y_p50": round(float(np.percentile(bp[:, 1], 50)), 4),
                "y_p90": round(float(np.percentile(bp[:, 1], 90)), 4),
                "y_max": round(float(bp[:, 1].max()), 4),
            }
    cape_diag.append({"z_frac": zf, "z": round(zf * H, 4), "buckets": buckets})

# 5. Load canonical 80-bone UE5 armature and fit to measured landmarks
arm_ob = pl.load_template_armature(name=f"{CID}_Armature")
fit_info = srl.fit_ue5_skeleton_from_landmarks(arm_ob, lm)

# 6. Render 4-view textured sheet of the mesh BEFORE ghosting
os.makedirs(BRAIN_DIR, exist_ok=True)
views_res = srl.render_4view_textured_sheet([mesh_ob], OUT_VIEWS, title_prefix="C08 ", res=512)

# 7. Save temporary WIP fit blend (copy=True) and render 2x2 X-ray joint-fit preview
pl.finalize_character_scene(mesh_ob, arm_ob, CID, WIP_BLEND, copy=True)
xray_res = pl.render_xray_sheet(WIP_BLEND, OUT_XRAY, res=512)

# 8. Restore clean X-ray view in user's open Blender window
srl.restore_live_preview_from_blend(WIP_BLEND, shading="SOLID", show_xray=True)

report = {
    "cid": CID,
    "stage": "fit_preview",
    "raw": raw_info,
    "ground": ground_info,
    "hygiene_after": hygiene_info["after"],
    "anatomy": anatomy,
    "cape_depth_diag": cape_diag,
    "initial_landmarks": lm,
    "skeleton_verify": fit_info["skeleton_verify"],
    "views_png": views_res["out_png"],
    "xray_png": xray_res["out_png"],
    "report_json": OUT_JSON,
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
summary = {
    "cid": CID,
    "height": anatomy["height"],
    "width_x": anatomy["width_x"],
    "depth_y": anatomy["depth_y"],
    "facing_guess": anatomy["facing_check"]["guess"],
    "island_count": anatomy["island_count"],
    "hygiene_after": hygiene_info["after"],
    "skeleton_ok": fit_info["skeleton_verify"]["ok"],
    "views_png": views_res["out_png"],
    "xray_png": xray_res["out_png"],
    "report_json": OUT_JSON,
}
print("@@C08_FIT_DONE@@", json.dumps(summary, indent=2))
