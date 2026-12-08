"""Live Blender MCP script 00: clear stale Textures, extract canonical 80-bone UE5 skeleton & template.

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\00_extract_canonical.py").read())

Safe for live Blender sessions: NEVER calls `read_factory_settings` or `open_mainfile`.
"""

import importlib
import json
import os
import shutil
import sys
import bpy

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
TEX_DIR = os.path.join(WORKSPACE, "export_ue5", "Textures")
C1_FBX = os.path.join(
    WORKSPACE,
    r"models\C1 Narda\tripo_convert_57a38203-4bad-4e4a-ab7f-c3b718c8a8b7.fbx",
)

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)

# 1. Clean any stale files in export_ue5\Textures\
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(CLEAN_DIR, exist_ok=True)
removed_stale = []
for entry in os.listdir(TEX_DIR):
    p = os.path.join(TEX_DIR, entry)
    if os.path.isdir(p):
        shutil.rmtree(p)
    else:
        os.remove(p)
    removed_stale.append(entry)

# 2. Clear live scene safely (preserves user UI, viewport, preferences & Blender MCP)
pl.clear_scene_live()

# 3. Import untouched C1 Narda FBX live
mesh_ob, arm_ob = pl.import_fresh_fbx(C1_FBX, clear_scene=False)
assert arm_ob is not None, "C1 Narda FBX missing Armature!"
assert len(arm_ob.data.bones) == 80, f"Expected 80 bones, got {len(arm_ob.data.bones)}"

# 4. Snap root bone strictly to (0, 0, 0) with clean zero-roll Identity tail (0, 0.25, 0)
snap_info = pl.snap_root_bone_to_origin(arm_ob, tail=(0.0, 0.25, 0.0))

# 5. Extract all 80 canonical UE5 bones (names, parent map, rest head/tail/roll/length/matrix)
bpy.ops.object.select_all(action="DESELECT")
arm_ob.select_set(True)
bpy.context.view_layer.objects.active = arm_ob
bpy.ops.object.mode_set(mode="EDIT")

bone_names = []
parent_map = {}
bones_data = {}
for eb in arm_ob.data.edit_bones:
    eb.use_deform = True
    bname = eb.name
    pname = eb.parent.name if eb.parent else None
    bone_names.append(bname)
    parent_map[bname] = pname
    bones_data[bname] = {
        "parent": pname,
        "use_connect": bool(eb.use_connect),
        "use_deform": bool(eb.use_deform),
        "head": [round(float(x), 7) for x in eb.head],
        "tail": [round(float(x), 7) for x in eb.tail],
        "roll": round(float(eb.roll), 7),
        "length": round(float(eb.length), 7),
        "matrix": [[round(float(v), 7) for v in row] for row in eb.matrix],
    }

bpy.ops.object.mode_set(mode="OBJECT")

assert len(bone_names) == 80, f"Expected 80 bones, got {len(bone_names)}"
assert bones_data["root"]["head"] == [0.0, 0.0, 0.0], f"Root head not origin: {bones_data['root']['head']}"
assert bones_data["root"]["parent"] is None

canon_payload = {
    "source_fbx": "models/C1 Narda/tripo_convert_57a38203-4bad-4e4a-ab7f-c3b718c8a8b7.fbx",
    "bone_count": len(bone_names),
    "bone_names": bone_names,
    "parent_map": parent_map,
    "bones": bones_data,
}
with open(pl.CANONICAL_SKELETON_JSON, "w", encoding="utf-8") as f:
    json.dump(canon_payload, f, indent=2)

# 6. Prepare clean Armature-only template and save _ue5_template.blend (copy=True keeps live session clean)
arm_ob.name = "Armature"
arm_ob.data.name = "UE5_Canonical_Armature"
arm_ob.data.display_type = "STICK"
arm_ob.show_in_front = True
arm_ob.location = (0.0, 0.0, 0.0)
arm_ob.rotation_euler = (0.0, 0.0, 0.0)
arm_ob.scale = (1.0, 1.0, 1.0)

for ob in list(bpy.data.objects):
    if ob != arm_ob:
        bpy.data.objects.remove(ob, do_unlink=True)
pl._purge_orphans()

bpy.ops.wm.save_as_mainfile(filepath=pl.CANONICAL_TEMPLATE_BLEND, copy=True)

# 7. Verify template parity and frame live viewport cleanly
v_tpl = pl.verify_ue5_skeleton(arm_ob)
assert v_tpl["ok"], f"Canonical template verification FAILED: {v_tpl}"
pl.frame_live_viewport([arm_ob], shading="SOLID", show_xray=False)

report = {
    "ok": True,
    "stale_textures_removed": len(removed_stale),
    "textures_dir_remaining": len(os.listdir(TEX_DIR)),
    "canonical_json": pl.CANONICAL_SKELETON_JSON,
    "canonical_json_bytes": os.path.getsize(pl.CANONICAL_SKELETON_JSON),
    "template_blend": pl.CANONICAL_TEMPLATE_BLEND,
    "template_blend_bytes": os.path.getsize(pl.CANONICAL_TEMPLATE_BLEND),
    "snap_info": snap_info,
    "skeleton_verify": v_tpl,
}
print("@@CANONICAL_EXTRACT_DONE@@", json.dumps(report, indent=2))
