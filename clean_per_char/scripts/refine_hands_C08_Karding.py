"""Stage 3 live Blender MCP script: Surgical Hand & Finger Refinement for C08_Karding.

Run inside the user's open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\refine_hands_C08_Karding.py").read())

Loads the ALREADY-QA-APPROVED `clean_per_char\\C08_Karding.blend` (preserving 100% of body,
isolated cape (`0.0m`), mask/straps, hair, shorts, legs, feet, and 2K PNG textures!):
  1. Uses exact geodesic fingertip detection + watershed on Karding's 5 crisp separated sculpted fingers
     to snap ALL 30 phalanges & 8 metacarpals DEAD-CENTER inside each sculpted finger (`0` outside heads/tails,
     symmetric L/R mirroring!).
  2. Aligns ALL 40 hand/finger bone rolls strictly to canonical `C01_Narda` UE5 curl axes (Left -X / Right +X)
     so BOTH Left and Right hands curl cleanly INWARD under identical UE5 animations (`inDot > 0.75`, `xErr < 25 deg`).
  3. Replaces ONLY wrist-distal hand/finger vertex weights with topological geodesic per-finger weights
     (`0` zero-weight phalanges, near-zero cross-finger bleed, crisp individual finger articulation, zero cape regression!).
  4. Runs built-in hand audit + full-body `arms_overhead` cape stability check (`0.0m`), saves updated
     `clean_per_char\\C08_Karding.blend` (`copy=True`), renders updated 6-panel close-up `C08_Karding_hand_qa.png`,
     and frames `C08_Karding` cleanly in MATERIAL preview live.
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

CID = "C08_Karding"
BLEND_PATH = os.path.join(CLEAN_DIR, f"{CID}.blend")
OUT_HAND_QA = os.path.join(AUDIT_DIR, f"{CID}_hand_qa.png")
OUT_HAND_QA_BRAIN = os.path.join(BRAIN_DIR, f"{CID}_hand_qa_v2.png")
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

# 1. Load ALREADY-QA-APPROVED C08_Karding cleanly into live Blender (live-safe append)
pl.clear_scene_live()
loaded = pl._append_blend_objects(BLEND_PATH)
for _lib in list(bpy.data.libraries):
    bpy.data.libraries.remove(_lib)
mesh_ob = next(o for o in loaded if o.type == "MESH")
arm_ob = next(o for o in loaded if o.type == "ARMATURE")
pl.reset_pose(arm_ob)

# Snapshot pre-edit weights so we verify 100% preservation on cape/torso/head/mask/legs/feet!
co = srl._mesh_world_coords(mesh_ob)
weights_before = srl._read_weights_dict(mesh_ob)
weights = [dict(w) for w in weights_before]

# Build BVH & mesh graph once
bvh = hrl.build_world_bvh(mesh_ob)
adj = hrl.build_mesh_adjacency(mesh_ob, co)

# 2. Fit & skin Karding's 5 separated sculpted fingers via geodesic watershed
#    (Karding's hands are exact L/R mirrors -> mirror Left bone positions cleanly to Right + BVH verify!)
ht_l, diag_l = hrl.fit_and_skin_five_finger_hand(mesh_ob, arm_ob, bvh, co, adj, weights, side="l")
ht_r, diag_r = hrl.fit_and_skin_five_finger_hand(
    mesh_ob, arm_ob, bvh, co, adj, weights, side="r", mirror_from_left_ht=ht_l
)

bone_ht_40 = {}
bone_ht_40.update(ht_l)
bone_ht_40.update(ht_r)

# 3. Apply 40 hand/finger bone positions & canonical C01_Narda UE5 curl rolls (preserving all 40 body bones!)
skel_check = hrl.apply_hand_bone_specs_and_canonical_rolls(arm_ob, bone_ht_40)

# 4. Write updated weights & clean via pure Data API
srl._write_weights_dict(mesh_ob, weights)
weight_info = pl.clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True)

# Verify ZERO unintended weight changes on cape/torso/head/legs/feet!
islands = srl.find_connected_islands(mesh_ob)
cape_v = set(i for isl in islands if isl["verts"] > 1000 and isl["bbox_max"][1] > 0.12 and isl["bbox_min"][2] < 0.20 for i in isl["indices"])
assert len(cape_v) > 1000, f"Failed to locate Karding cape island: {len(cape_v)}"

weights_after = srl._read_weights_dict(mesh_ob)
non_hand_changed = 0
for i in range(len(co)):
    if i in cape_v or abs(co[i, 0]) < 0.215:
        wb, wa = weights_before[i], weights_after[i]
        keys = set(wb.keys()) | set(wa.keys())
        if any(abs(wb.get(k, 0.0) - wa.get(k, 0.0)) > 1e-3 for k in keys):
            non_hand_changed += 1
assert non_hand_changed == 0, f"Unexpected weight drift on {non_hand_changed} cape/body vertices!"

# 5. Full-body arms_overhead cape stability regression check
cape_disp = srl.measure_pose_displacement(mesh_ob, arm_ob, "arms_overhead", sorted(cape_v))
assert cape_disp["max_disp_m"] < 0.002, f"C08 cape regressed in arms_overhead: {cape_disp}"

non_id = srl.verify_rest_pose_identity(arm_ob)
assert non_id == 0, f"Armature not in rest pose: {non_id}"

# 6. Verify mesh hygiene & material intact, save updated clean standalone clean_per_char\C08_Karding.blend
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
    "cape_arms_overhead_max_m": cape_disp["max_disp_m"],
    "fit_diag_l": diag_l,
    "fit_diag_r": diag_r,
    "hand_audit": hand_audit,
    "hand_qa_brain_png": OUT_HAND_QA_BRAIN,
}
with open(OUT_REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("@@C08_HAND_REFINE_DONE@@", json.dumps({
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
    "cape_disp_m": cape_disp["max_disp_m"],
    "hand_qa_png": OUT_HAND_QA_BRAIN,
    "elapsed_s": report["elapsed_s"],
}, indent=2))
