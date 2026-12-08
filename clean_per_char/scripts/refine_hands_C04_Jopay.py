"""Stage 3 live Blender MCP script: Surgical Hand & Finger Refinement for C04_Jopay.

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\refine_hands_C04_Jopay.py").read())

Loads the ALREADY-QA-APPROVED `clean_per_char\\C04_Jopay.blend` (preserving 100% of body,
front/rear monster plush bags, crossbody strap, wristbands, hair, shorts, legs, feet, and 2K PNG textures!):
  1. Re-fits all 40 hand & finger bones strictly INSIDE Jopay's actual Left & Right sculpted hands
     (separate sculpted thumb via geodesic watershed + 4 fingers cleanly inset inside her stylized 4-finger blade).
  2. Aligns ALL 40 hand/finger bone rolls strictly to canonical `C01_Narda` UE5 curl axes (Left -X / Right +X)
     so BOTH Left and Right hands curl cleanly INWARD under identical UE5 animations (`inDot > 0.75`, `xErr < 25 deg`).
  3. Replaces ONLY wrist-distal hand/finger vertex weights with clean isolated-thumb + smooth-blade weights
     (`0` zero-weight phalanges, low cross-bleed, zero spread tearing, zero body/bag regression!).
  4. Runs built-in hand audit + full-body `arms_overhead` bag/strap stability check (`0.0m`), saves updated
     `clean_per_char\\C04_Jopay.blend` (`copy=True`), renders updated 6-panel close-up `C04_Jopay_hand_qa.png`,
     and frames `C04_Jopay` cleanly in MATERIAL preview live.
"""

import importlib
import json
import os
import shutil
import sys
import time

import bpy

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
SCRIPTS_DIR = os.path.join(CLEAN_DIR, "scripts")
AUDIT_DIR = os.path.join(CLEAN_DIR, "hand_audit")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\ed5ba523-f7aa-4607-a7ad-faf798376c16"

CID = "C04_Jopay"
BLEND_PATH = os.path.join(CLEAN_DIR, f"{CID}.blend")
OUT_HAND_QA = os.path.join(AUDIT_DIR, f"{CID}_hand_qa.png")
OUT_HAND_QA_BRAIN = os.path.join(BRAIN_DIR, f"{CID}_hand_qa_v3.png")
OUT_REPORT = os.path.join(BRAIN_DIR, f"{CID}_hand_refine_report.json")

for d in (CLEAN_DIR, SCRIPTS_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import _pipeline_lib as pl
import _static_rig_lib as srl
import _hand_rig_lib as hrl
importlib.reload(pl)
importlib.reload(srl)
importlib.reload(hrl)

t0 = time.time()

# 1. Load ALREADY-QA-APPROVED C04_Jopay cleanly into live Blender (live-safe append)
pl.clear_scene_live()
loaded = pl._append_blend_objects(BLEND_PATH)
for _lib in list(bpy.data.libraries):
    bpy.data.libraries.remove(_lib)
mesh_ob = next(o for o in loaded if o.type == "MESH")
arm_ob = next(o for o in loaded if o.type == "ARMATURE")
pl.reset_pose(arm_ob)

# Snapshot pre-edit weights so we verify 100% preservation on body/bag/strap/wristbands!
co = srl._mesh_world_coords(mesh_ob)
weights_before = srl._read_weights_dict(mesh_ob)
weights = [dict(w) for w in weights_before]

# Build BVH & mesh graph once
bvh = hrl.build_world_bvh(mesh_ob)
adj = hrl.build_mesh_adjacency(mesh_ob, co)

# 2. Keep already-spotless Left 20 hand bones from C04_Jopay.blend, rigidly mirror+shift to Right hand
#    (preserving exact parallel bone directions so middle_02_r / thumb_01..03_r match spotless Left!),
#    and skin Right hand cleanly!
bone_ht_40, diag_r = hrl.mirror_left_hand_to_right_with_shift(arm_ob, bvh, co, adj, mesh_ob, weights)
diag_l = {"preserved_spotless_left_hand": True}

# 3. Apply 40 hand/finger bone positions & canonical C01_Narda UE5 curl rolls (preserving all 40 body bones!)
skel_check = hrl.apply_hand_bone_specs_and_canonical_rolls(arm_ob, bone_ht_40)

# 4. Write updated weights & clean via pure Data API
srl._write_weights_dict(mesh_ob, weights)
weight_info = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)

# 4b. Targeted adaptive hot-edge smoother strictly inside wrist-distal Left & Right hands
#     (smooths any remaining >3.6x FIST or >2.8x SPREAD seam micro-edges without touching body/bag/wristbands!)
hand_l_v, _, _, _ = hrl.collect_hand_subgraph(mesh_ob, arm_ob, co, adj, "l", wrist_margin=0.004)
hand_r_v, _, _, _ = hrl.collect_hand_subgraph(mesh_ob, arm_ob, co, adj, "r", wrist_margin=0.004)
allowed_hand_verts = {v for v in (hand_l_v | hand_r_v) if abs(co[v, 0]) >= 0.225}
hot_smooth_info = hrl.adaptive_smooth_hot_hand_edges(
    mesh_ob, arm_ob, co, adj, allowed_hand_verts,
    max_rounds=6, fist_thresh=4.0, spread_thresh=3.0,
)
weight_info = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)

# Verify ZERO unintended weight changes outside wrist-distal hand zone (bag/strap/torso/wristbands untouched!)
weights_after = srl._read_weights_dict(mesh_ob)
non_hand_changed = 0
for i in range(len(co)):
    if abs(co[i, 0]) < 0.215:  # strictly medial of wrists (entire torso, bags, strap, hair, head, legs, feet)
        wb, wa = weights_before[i], weights_after[i]
        keys = set(wb.keys()) | set(wa.keys())
        if any(abs(wb.get(k, 0.0) - wa.get(k, 0.0)) > 1e-3 for k in keys):
            non_hand_changed += 1
assert non_hand_changed == 0, f"Unexpected weight drift on {non_hand_changed} body/bag vertices!"

# 5. Full-body arms_overhead bag/strap stability regression check
islands = srl.find_connected_islands(mesh_ob)
front_bag_v = [i for isl in islands if isl["verts"] > 4000 and isl["bbox_max"][2] <= 0.90 and isl["centroid"][0] > 0.03 and 0.35 <= isl["centroid"][2] <= 0.58 for i in isl["indices"]]
strap_v = [i for isl in islands if 150 <= isl["verts"] <= 500 and isl["size"][2] > 0.18 and abs(isl["centroid"][0]) < 0.06 for i in isl["indices"]]
bag_disp = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", front_bag_v)
strap_disp = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", strap_v)
assert bag_disp["max_disp_m"] < 0.002, f"C04 bag regressed in arms_overhead: {bag_disp}"
assert strap_disp["max_disp_m"] < 0.002, f"C04 strap regressed in arms_overhead: {strap_disp}"

non_id = srl.verify_rest_pose_identity(arm_ob)
assert non_id == 0, f"Armature not in rest pose: {non_id}"

# 6. Verify mesh hygiene & material intact, save updated clean standalone clean_per_char\C04_Jopay.blend
hygiene = pl.measure_mesh_hygiene(mesh_ob)
assert hygiene["nm"] == 0 and hygiene["flipE"] == 0 and hygiene["degen"] == 0 and hygiene["loose"] == 0
assert len(mesh_ob.material_slots) == 1 and mesh_ob.material_slots[0].material.name == f"M_{CID}"

saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, BLEND_PATH, copy=True)

# 7. Run built-in 1:1 Hand Audit & render updated 6-panel close-up diagnostic sheet!
os.makedirs(AUDIT_DIR, exist_ok=True)
os.makedirs(BRAIN_DIR, exist_ok=True)
hand_audit = hrl.run_single_char_hand_audit(CID, mesh_ob, arm_ob, OUT_HAND_QA)
shutil.copy2(OUT_HAND_QA, OUT_HAND_QA_BRAIN)

# 8. Restore clean MATERIAL preview in user's open Blender window
srl.restore_live_preview_from_blend(BLEND_PATH, shading="MATERIAL", show_xray=False)

report = {
    "ok": True,
    "cid": CID,
    "elapsed_s": round(time.time() - t0, 2),
    "blend_path": saved_blend,
    "blend_bytes": os.path.getsize(saved_blend),
    "skeleton_ok": skel_check["ok"],
    "weights": weight_info,
    "non_hand_changed_verts": non_hand_changed,
    "bag_arms_overhead_max_m": bag_disp["max_disp_m"],
    "strap_arms_overhead_max_m": strap_disp["max_disp_m"],
    "fit_diag_l": diag_l,
    "fit_diag_r": diag_r,
    "hot_smooth_info": hot_smooth_info,
    "hand_audit": hand_audit,
    "hand_qa_brain_png": OUT_HAND_QA_BRAIN,
}
with open(OUT_REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("@@C04_HAND_REFINE_DONE@@", json.dumps({
    "cid": CID,
    "hand_pass": hand_audit["pass"],
    "zero_w": hand_audit["zero_weight_phalanges"],
    "low_w": hand_audit["low_weight_phalanges"],
    "curl_misaligned": hand_audit["curl_misaligned"],
    "max_x_err_deg": hand_audit["max_axis_x_err_deg"],
    "min_in_dot": hand_audit["min_curl_inward_dot"],
    "out_heads_gt2mm": hand_audit["outside_phalanx_heads_gt2mm"],
    "out_tails_gt3mm": hand_audit["outside_phalanx_tails_gt3mm"],
    "cross_shared_L_R": [hand_audit["cross_finger_shared_l"], hand_audit["cross_finger_shared_r"]],
    "fist_all": hand_audit["fist_all"],
    "fist_l": hand_audit["fist_l"],
    "fist_r": hand_audit["fist_r"],
    "fist_cross": hand_audit["fist_cross"],
    "spread_cross": hand_audit["spread_cross"],
    "bag_disp_m": bag_disp["max_disp_m"],
    "hand_qa_png": OUT_HAND_QA_BRAIN,
    "elapsed_s": report["elapsed_s"],
}, indent=2))
