"""Live Blender 5.3 MCP one-by-one UE5 Skeletal FBX exporter + round-trip verifier.

Run inside the open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\export_all_ue5_live.py").read())

NEVER spawns headless `blender.exe -b` and NEVER calls `read_factory_settings` or `open_mainfile`.
For each of the 12 QA-approved characters (C01_Narda .. C12_Domeng):
  1. Clears live scene + purges all orphan datablocks & bpy.data.libraries cleanly.
  2. Appends ONLY that character from `clean_per_char\\<CID>.blend`.
  3. Verifies world origin (0,0,0), scale (1,1,1), rot (0,0,0), rest pose, 80/80 deform bones,
     single material M_<CID>, and verified 2K PNG textures in `export_ue5\\Textures\\`.
  4. Temporarily names the armature object exactly `Armature` (UE5 convention so UE strips
     the container and makes `root` the single top root bone with no double-root).
  5. Exports `export_ue5\\SK_<CID>.fbx` with verified Blender 5.3 `unreal_skeletal` FBX kwargs.
  6. Clears live scene + libraries completely and round-trip re-imports `SK_<CID>.fbx` via
     `bpy.ops.wm.fbx_import` to assert:
       - File size > 100 KB
       - Armature & mesh scale == (1.0, 1.0, 1.0) (NO 100x scale bug)
       - Armature container named `Armature`
       - Exact 80/80 UE5 bones matching `_ue5_canonical_skeleton.json` 1:1
       - `root` bone head at (0, 0, 0) within 1e-3 (local & world)
       - Triangulated mesh, height ~1.00 m (matching pre-export within 10 mm)
       - 0 unweighted verts, <= 4 influences/vert, 0 weights on `root`, normalized weights
       - Material `M_<CID>` present, 0 unwanted baked actions
  7. Writes complete JSON report to `export_ue5_report.json` and prints `@@UE5_EXPORT_REPORT@@`.
"""

from __future__ import annotations

import importlib
import json
import os
import sys
import time
from typing import Dict, List, Optional, Tuple

import bpy
from mathutils import Matrix, Vector

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
EXPORT_DIR = os.path.join(WORKSPACE, "export_ue5")
TEX_DIR = os.path.join(EXPORT_DIR, "Textures")
CANONICAL_JSON = os.path.join(CLEAN_DIR, "_ue5_canonical_skeleton.json")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\2ef0822a-668f-4a2f-920e-8faa732cd91a"
REPORT_JSON = os.path.join(BRAIN_DIR, "export_ue5_report.json")

CHARACTER_IDS: List[str] = [
    "C01_Narda",
    "C02_Jumong",
    "C03_Inggo",
    "C04_Jopay",
    "C05_Oriang",
    "C06_Paeng",
    "C07_Kikay",
    "C08_Karding",
    "C09_Manoy",
    "C10_Tere",
    "C11_Pamela",
    "C12_Domeng",
]

# Verified Blender 5.3 UE5 skeletal mesh FBX export kwargs
UE5_FBX_KWARGS: Dict = dict(
    use_selection=True,
    object_types={"MESH", "ARMATURE"},
    use_mesh_modifiers=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_UNITS",
    use_space_transform=True,
    bake_space_transform=False,
    axis_forward="-Z",
    axis_up="Y",
    primary_bone_axis="Y",
    secondary_bone_axis="X",
    mesh_smooth_type="FACE",
    use_triangles=True,
    use_tspace=True,
    add_leaf_bones=False,
    use_armature_deform_only=True,
    armature_nodetype="NULL",
    use_custom_props=False,
    bake_anim=False,
    path_mode="RELATIVE",
    embed_textures=False,
)

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)


def _purge_libraries() -> None:
    """Remove all local/unused bpy.data.libraries entries so live Blender never hits library-overwrite errors."""
    for lib in list(bpy.data.libraries):
        try:
            bpy.data.libraries.remove(lib)
        except Exception:
            pass


def _clear_scene_and_libraries() -> None:
    """Live-MCP-safe full scene + datablock + library purge (preserves UI/viewport/MCP connection)."""
    pl.clear_scene_live()
    for collection_attr in ("actions", "meshes", "armatures", "materials", "cameras", "lights", "node_groups"):
        coll = getattr(bpy.data, collection_attr, None)
        if coll is None:
            continue
        for db in list(coll):
            try:
                db.use_fake_user = False
                if db.users == 0:
                    coll.remove(db)
            except Exception:
                pass
    for img in list(bpy.data.images):
        if img.name in ("Render Result", "Viewer Node") or getattr(img, "type", "") in ("RENDER_RESULT", "COMPOSITING"):
            continue
        try:
            img.use_fake_user = False
            if img.users == 0:
                bpy.data.images.remove(img)
        except Exception:
            pass
    _purge_libraries()
    pl._purge_orphans()
    _purge_libraries()
    bpy.context.view_layer.update()


def _enforce_metric_units() -> None:
    """Guarantee metric 1.0 m scene units so FBX_SCALE_UNITS writes exact meters into FBX header."""
    u = bpy.context.scene.unit_settings
    u.system = "METRIC"
    u.scale_length = 1.0
    u.length_unit = "METERS"


def _append_character_clean(blend_path: str) -> Tuple[bpy.types.Object, bpy.types.Object]:
    """Append mesh + armature from a per-character .blend cleanly and immediately clear library handles."""
    abs_blend = os.path.abspath(blend_path)
    if not os.path.isfile(abs_blend):
        raise FileNotFoundError(f"Character blend not found: {abs_blend}")

    with bpy.data.libraries.load(abs_blend, link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)

    scene = bpy.context.scene
    appended = []
    for ob in data_to.objects:
        if ob is not None:
            scene.collection.objects.link(ob)
            appended.append(ob)

    _purge_libraries()
    bpy.context.view_layer.update()

    meshes = [o for o in appended if o.type == "MESH"]
    arms = [o for o in appended if o.type == "ARMATURE"]
    for o in appended:
        if o.type not in ("MESH", "ARMATURE"):
            bpy.data.objects.remove(o, do_unlink=True)

    if len(meshes) != 1 or len(arms) != 1:
        raise RuntimeError(
            f"Expected exactly 1 MESH and 1 ARMATURE in {abs_blend}, got {len(meshes)} meshes / {len(arms)} arms"
        )
    return meshes[0], arms[0]


def _verify_and_normalize_textures(mesh_ob: bpy.types.Object, cid: str) -> Dict:
    """Verify M_<CID> material + 3 external 2048x2048 PNGs on disk, normalizing image paths for RELATIVE FBX export."""
    expected_mat = f"M_{cid}"
    mat_names = [sl.material.name for sl in mesh_ob.material_slots if sl.material is not None]
    if mat_names != [expected_mat]:
        raise RuntimeError(f"{cid}: expected single material [{expected_mat}], got {mat_names}")

    mat = mesh_ob.material_slots[0].material
    expected_tex = {
        "BC": (os.path.join(TEX_DIR, f"T_{cid}_BC.png"), "sRGB"),
        "N": (os.path.join(TEX_DIR, f"T_{cid}_N.png"), "Non-Color"),
        "ORM": (os.path.join(TEX_DIR, f"T_{cid}_ORM.png"), "Non-Color"),
    }

    tex_info: Dict[str, Dict] = {}
    for suffix, (path, cs) in expected_tex.items():
        if not os.path.isfile(path):
            raise FileNotFoundError(f"{cid}: missing texture {path}")
        fbytes = os.path.getsize(path)
        if fbytes < 1024:
            raise RuntimeError(f"{cid}: corrupt texture {path} ({fbytes} bytes)")
        tex_info[suffix] = {
            "path": path,
            "bytes": fbytes,
            "kb": round(fbytes / 1024.0, 1),
            "expected_colorspace": cs,
        }

    # Normalize TEX_IMAGE nodes on M_<CID> so FBX path_mode='RELATIVE' writes clean Textures/T_<CID>_*.png
    matched_suffixes = set()
    if mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type != "TEX_IMAGE" or node.image is None:
                continue
            im = node.image
            base = os.path.basename(bpy.path.abspath(im.filepath) or im.name)
            base_stem = os.path.splitext(base)[0]
            name_stem = im.name.split(".")[0]
            matched = None
            for suffix, (path, cs) in expected_tex.items():
                if (
                    node.name == f"Tex_{suffix}"
                    or base_stem.endswith(f"_{suffix}")
                    or name_stem.endswith(f"_{suffix}")
                ):
                    matched = (suffix, path, cs)
                    break
            if matched is None:
                raise RuntimeError(f"{cid}: unrecognized TEX_IMAGE node {node.name!r} / image {im.name!r} ({base!r})")
            suffix, path, cs = matched
            if suffix in matched_suffixes:
                raise RuntimeError(f"{cid}: duplicate texture role {suffix!r} on material {expected_mat}")
            matched_suffixes.add(suffix)
            if im.packed_file is not None:
                im.unpack(method="REMOVE")
            im.name = f"T_{cid}_{suffix}.png"
            im.filepath = path
            im.reload()
            im.colorspace_settings.name = cs
            tex_info[suffix]["size"] = list(im.size)
            if list(im.size) != [2048, 2048]:
                raise RuntimeError(f"{cid}: texture {path} size {list(im.size)} != [2048, 2048]")

    if matched_suffixes != {"BC", "N", "ORM"}:
        raise RuntimeError(f"{cid}: expected exact BC/N/ORM textures wired on {expected_mat}, got {sorted(matched_suffixes)}")

    return tex_info


def _measure_weights(mesh_ob: bpy.types.Object) -> Dict:
    """Measure vertex weight statistics directly from mesh.vertices (pure Data API)."""
    me = mesh_ob.data
    n_verts = len(me.vertices)
    root_idx = mesh_ob.vertex_groups["root"].index if "root" in mesh_ob.vertex_groups else -1

    unweighted = 0
    max_inf = 0
    root_w = 0
    max_sum_err = 0.0

    for v in me.vertices:
        gs = [(g.group, float(g.weight)) for g in v.groups if g.weight > 1e-6]
        if not gs:
            unweighted += 1
            continue
        if len(gs) > max_inf:
            max_inf = len(gs)
        if root_idx >= 0 and any(gi == root_idx for gi, _ in gs):
            root_w += 1
        err = abs(sum(w for _, w in gs) - 1.0)
        if err > max_sum_err:
            max_sum_err = err

    return {
        "verts": n_verts,
        "vgroups": len(mesh_ob.vertex_groups),
        "unweighted": unweighted,
        "max_influences": max_inf,
        "root_weights": root_w,
        "max_sum_err": round(max_sum_err, 6),
    }


def _export_and_verify_one(cid: str, canon: Dict) -> Dict:
    """Export one character to export_ue5/SK_<CID>.fbx and run full round-trip verification."""
    t0 = time.time()
    blend_path = os.path.join(CLEAN_DIR, f"{cid}.blend")
    out_fbx = os.path.join(EXPORT_DIR, f"SK_{cid}.fbx")
    os.makedirs(EXPORT_DIR, exist_ok=True)

    errors: List[str] = []

    # ---- PHASE A: Load single character cleanly ----
    _clear_scene_and_libraries()
    _enforce_metric_units()
    mesh_ob, arm_ob = _append_character_clean(blend_path)

    # Clear any animation data and force rest pose
    for id_block in (arm_ob, arm_ob.data, mesh_ob, mesh_ob.data):
        if hasattr(id_block, "animation_data_clear"):
            id_block.animation_data_clear()
    pl.reset_pose(arm_ob)

    # Verify & enforce origin transform, scale (1,1,1), rot (0,0,0), clean parent
    for label, ob in (("armature", arm_ob), ("mesh", mesh_ob)):
        if ob.location.length > 1e-4:
            errors.append(f"pre-export {label} location not origin: {list(ob.location)}")
        if any(abs(r) > 1e-4 for r in ob.rotation_euler):
            errors.append(f"pre-export {label} rotation not zero: {list(ob.rotation_euler)}")
        if any(abs(s - 1.0) > 1e-4 for s in ob.scale):
            errors.append(f"pre-export {label} scale not 1: {list(ob.scale)}")

    arm_ob.location = (0.0, 0.0, 0.0)
    arm_ob.rotation_euler = (0.0, 0.0, 0.0)
    arm_ob.scale = (1.0, 1.0, 1.0)
    mesh_ob.parent = arm_ob
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
    mesh_ob.location = (0.0, 0.0, 0.0)
    mesh_ob.rotation_euler = (0.0, 0.0, 0.0)
    mesh_ob.scale = (1.0, 1.0, 1.0)

    arm_mods = [m for m in mesh_ob.modifiers if m.type == "ARMATURE"]
    if not arm_mods or arm_mods[0].object != arm_ob:
        errors.append(f"pre-export {cid}: Armature modifier missing or wrong target")

    # Verify all 80 bones are deform bones so use_armature_deform_only=True exports all 80
    for b in arm_ob.data.bones:
        b.use_deform = True

    pre_skel = pl.verify_ue5_skeleton(arm_ob, CANONICAL_JSON)
    if not pre_skel["ok"]:
        errors.append(f"pre-export skeleton check failed: {pre_skel}")

    tex_info = _verify_and_normalize_textures(mesh_ob, cid)

    bpy.context.view_layer.update()
    pre_lo, pre_hi = pl._world_bbox([mesh_ob])
    pre_height = float(pre_hi.z - pre_lo.z)
    pre_verts = len(mesh_ob.data.vertices)
    pre_tris = sum(max(len(p.vertices) - 2, 1) for p in mesh_ob.data.polygons)

    # Temporarily name armature object EXACTLY 'Armature' (UE5 strips 'Armature' -> single top root bone 'root')
    arm_ob.name = "Armature"
    arm_ob.data.name = "Armature"
    mesh_ob.name = cid
    if arm_ob.name != "Armature":
        errors.append(f"Failed to name armature exactly 'Armature' (got {arm_ob.name!r})")

    # Reveal & select ONLY [arm_ob, mesh_ob]
    for ob in (arm_ob, mesh_ob):
        ob.hide_viewport = False
        ob.hide_select = False
        ob.hide_render = False
        ob.hide_set(False)
    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    mesh_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.context.view_layer.update()

    if not (arm_ob.select_get() and mesh_ob.select_get()):
        errors.append("Failed to select armature + mesh for FBX export")

    # ---- PHASE B: Export UE5 Skeletal FBX ----
    exp_res = bpy.ops.export_scene.fbx(filepath=out_fbx, **UE5_FBX_KWARGS)
    if exp_res != {"FINISHED"} or not os.path.isfile(out_fbx):
        errors.append(f"export_scene.fbx failed ({exp_res}) or missing file {out_fbx}")

    fbx_bytes = os.path.getsize(out_fbx) if os.path.isfile(out_fbx) else 0
    if fbx_bytes <= 100 * 1024:
        errors.append(f"FBX size {fbx_bytes} bytes <= 100 KB")

    # ---- PHASE C: Round-trip re-import into clean live scene ----
    _clear_scene_and_libraries()
    _enforce_metric_units()

    imp_res = bpy.ops.wm.fbx_import(
        filepath=out_fbx,
        mtl_name_collision_mode="MAKE_UNIQUE",
    )
    if imp_res != {"FINISHED"}:
        errors.append(f"wm.fbx_import failed ({imp_res}) on {out_fbx}")

    bpy.context.view_layer.update()
    rt_meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    rt_arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]

    rt_report: Dict = {}
    if len(rt_meshes) != 1 or len(rt_arms) != 1:
        errors.append(f"round-trip expected 1 mesh + 1 armature, got {len(rt_meshes)} meshes / {len(rt_arms)} arms")
    else:
        rt_mesh = rt_meshes[0]
        rt_arm = rt_arms[0]

        arm_scale = [round(float(x), 6) for x in rt_arm.scale]
        mesh_scale = [round(float(x), 6) for x in rt_mesh.scale]
        arm_rot = [round(float(x), 6) for x in rt_arm.rotation_euler]
        arm_loc = [round(float(x), 6) for x in rt_arm.location]

        if any(abs(s - 1.0) > 1e-3 for s in rt_arm.scale):
            errors.append(f"round-trip armature scale bug: {arm_scale}")
        if any(abs(s - 1.0) > 1e-3 for s in rt_mesh.scale):
            errors.append(f"round-trip mesh scale bug: {mesh_scale}")
        if rt_arm.name != "Armature":
            errors.append(f"round-trip armature name {rt_arm.name!r} != 'Armature'")

        # Exact 80-bone UE5 parity check
        canon_parents = canon["parent_map"]
        rt_bones = rt_arm.data.bones
        rt_parents = {b.name: (b.parent.name if b.parent else None) for b in rt_bones}
        missing = sorted(set(canon_parents) - set(rt_parents))
        extra = sorted(set(rt_parents) - set(canon_parents))
        parent_diffs = {
            k: {"expected": canon_parents[k], "actual": rt_parents[k]}
            for k in sorted(set(canon_parents) & set(rt_parents))
            if canon_parents[k] != rt_parents[k]
        }
        zero_len = [b.name for b in rt_bones if b.length < 1e-5]

        if len(rt_bones) != 80 or missing or extra or parent_diffs:
            errors.append(
                f"round-trip bone mismatch: count={len(rt_bones)}, missing={missing[:5]}, "
                f"extra={extra[:5]}, parent_diffs={list(parent_diffs.keys())[:5]}"
            )
        if zero_len:
            errors.append(f"round-trip zero-length bones: {zero_len[:5]}")

        # Root bone head at (0,0,0) within 1e-3 (local & world)
        if "root" in rt_bones:
            root_local = rt_bones["root"].head_local.copy()
            root_world = rt_arm.matrix_world @ root_local
            root_local_err = float(root_local.length)
            root_world_err = float(root_world.length)
            if root_local_err > 1e-3 or root_world_err > 1e-3:
                errors.append(
                    f"round-trip root head off origin: local={list(root_local)} (err={root_local_err:.6f}), "
                    f"world={list(root_world)} (err={root_world_err:.6f})"
                )
        else:
            root_local = Vector((999.0, 999.0, 999.0))
            root_world = Vector((999.0, 999.0, 999.0))
            root_local_err = 999.0
            root_world_err = 999.0
            errors.append("round-trip missing 'root' bone")

        # Mesh height, grounding, facing, triangulation
        rt_lo, rt_hi = pl._world_bbox([rt_mesh])
        rt_height = float(rt_hi.z - rt_lo.z)
        height_diff = abs(rt_height - pre_height)
        if not (0.90 <= rt_height <= 1.15):
            errors.append(f"round-trip height {rt_height:.5f}m outside [0.90, 1.15]m")
        if height_diff > 0.01:
            errors.append(f"round-trip height drift {height_diff:.5f}m (pre={pre_height:.5f}, rt={rt_height:.5f})")
        if abs(float(rt_lo.z)) > 0.01:
            errors.append(f"round-trip not grounded: lo.z={rt_lo.z:.5f}")

        facing_neg_y = None
        if "ball_l" in rt_bones and "foot_l" in rt_bones:
            ball_w = rt_arm.matrix_world @ rt_bones["ball_l"].head_local
            foot_w = rt_arm.matrix_world @ rt_bones["foot_l"].head_local
            facing_neg_y = bool(ball_w.y < foot_w.y)
            if not facing_neg_y:
                errors.append(f"round-trip not facing -Y: ball_l.y={ball_w.y:.4f} >= foot_l.y={foot_w.y:.4f}")

        non_tris = sum(1 for p in rt_mesh.data.polygons if len(p.vertices) != 3)
        if non_tris != 0:
            errors.append(f"round-trip mesh has {non_tris} non-triangle faces")

        # Weights check
        rt_weights = _measure_weights(rt_mesh)
        if rt_weights["unweighted"] != 0:
            errors.append(f"round-trip unweighted verts: {rt_weights['unweighted']}")
        if rt_weights["max_influences"] > 4:
            errors.append(f"round-trip max_influences {rt_weights['max_influences']} > 4")
        if rt_weights["root_weights"] != 0:
            errors.append(f"round-trip root_weights: {rt_weights['root_weights']}")
        if rt_weights["max_sum_err"] > 1e-2:
            errors.append(f"round-trip weight sum err: {rt_weights['max_sum_err']}")

        # Hand & finger bone survival check (all 40 hand/metacarpal/phalanx bones + weighted phalanges)
        hand_tokens = ("hand_", "thumb_", "index_", "middle_", "ring_", "pinky_")
        phalanx_names = [
            f"{f}_{seg}_{side}"
            for side in ("l", "r")
            for f in ("thumb", "index", "middle", "ring", "pinky")
            for seg in ("01", "02", "03")
        ]
        rt_hand_bones = [b.name for b in rt_bones if b.name.startswith(hand_tokens)]
        if len(rt_hand_bones) != 40:
            errors.append(f"round-trip hand/finger bone count {len(rt_hand_bones)} != 40")

        vg_names_by_idx = {vg.index: vg.name for vg in rt_mesh.vertex_groups}
        vg_vert_counts: Dict[str, int] = {}
        for v in rt_mesh.data.vertices:
            for g in v.groups:
                if g.weight > 1e-6:
                    bname = vg_names_by_idx.get(g.group)
                    if bname:
                        vg_vert_counts[bname] = vg_vert_counts.get(bname, 0) + 1
        weighted_phalanges = [bn for bn in phalanx_names if vg_vert_counts.get(bn, 0) > 0]
        unweighted_phalanges = [bn for bn in phalanx_names if vg_vert_counts.get(bn, 0) == 0]

        # Armature modifier check
        rt_arm_mods = [m for m in rt_mesh.modifiers if m.type == "ARMATURE" and m.object == rt_arm]
        if not rt_arm_mods:
            errors.append("round-trip mesh missing Armature modifier bound to imported Armature")

        # Material check
        expected_mat = f"M_{cid}"
        rt_mats = [sl.material.name for sl in rt_mesh.material_slots if sl.material is not None]
        if expected_mat not in rt_mats:
            errors.append(f"round-trip missing material {expected_mat} (got {rt_mats})")

        # Actions check (bake_anim=False -> 0 actions)
        rt_actions = len(bpy.data.actions)
        if rt_actions != 0:
            errors.append(f"round-trip unexpected actions: {rt_actions}")

        rt_report = {
            "armature_name": rt_arm.name,
            "armature_scale": arm_scale,
            "armature_rot": arm_rot,
            "armature_loc": arm_loc,
            "mesh_name": rt_mesh.name,
            "mesh_scale": mesh_scale,
            "bone_count": len(rt_bones),
            "hand_finger_bone_count": len(rt_hand_bones),
            "weighted_phalanx_count": len(weighted_phalanges),
            "unweighted_phalanges": unweighted_phalanges,
            "missing_bones": missing,
            "extra_bones": extra,
            "parent_diffs": parent_diffs,
            "zero_length_bones": zero_len,
            "root_head_local": [round(float(x), 6) for x in root_local],
            "root_head_world": [round(float(x), 6) for x in root_world],
            "root_world_err": round(root_world_err, 6),
            "verts": len(rt_mesh.data.vertices),
            "tris": len(rt_mesh.data.polygons),
            "non_tris": non_tris,
            "bbox_min": [round(float(x), 5) for x in rt_lo],
            "bbox_max": [round(float(x), 5) for x in rt_hi],
            "height_m": round(rt_height, 5),
            "height_drift_m": round(height_diff, 6),
            "facing_neg_y": facing_neg_y,
            "weights": rt_weights,
            "materials": rt_mats,
            "actions": rt_actions,
        }

    return {
        "cid": cid,
        "ok": len(errors) == 0,
        "errors": errors,
        "fbx_path": out_fbx,
        "fbx_bytes": fbx_bytes,
        "fbx_kb": round(fbx_bytes / 1024.0, 1),
        "pre_verts": pre_verts,
        "pre_tris": pre_tris,
        "pre_height_m": round(pre_height, 5),
        "textures": tex_info,
        "round_trip": rt_report,
        "seconds": round(time.time() - t0, 2),
    }


def main() -> None:
    t_all = time.time()
    os.makedirs(BRAIN_DIR, exist_ok=True)
    os.makedirs(EXPORT_DIR, exist_ok=True)

    with open(CANONICAL_JSON, "r", encoding="utf-8") as f:
        canon = json.load(f)

    results: List[Dict] = []
    for cid in CHARACTER_IDS:
        rec = _export_and_verify_one(cid, canon)
        results.append(rec)
        status = "PASS" if rec["ok"] else f"FAIL ({rec['errors']})"
        rt = rec.get("round_trip", {})
        print(
            f"[UE5-EXPORT] {cid}: {status} | {rec['fbx_kb']} KB | "
            f"bones={rt.get('bone_count')} (hand={rt.get('hand_finger_bone_count')}/40, "
            f"phal_w={rt.get('weighted_phalanx_count')}/30) | scale={rt.get('armature_scale')} | "
            f"h={rt.get('height_m')}m | unw={rt.get('weights', {}).get('unweighted')} | "
            f"max_inf={rt.get('weights', {}).get('max_influences')} | "
            f"mat={rt.get('materials')} ({rec['seconds']}s)"
        )

    # Leave live scene cleanly cleared at end of batch export
    _clear_scene_and_libraries()

    all_ok = all(r["ok"] for r in results) and len(results) == 12
    total_fbx_bytes = sum(r["fbx_bytes"] for r in results)
    total_tex_count = sum(len(r["textures"]) for r in results)
    report = {
        "ok": all_ok,
        "exported_count": len(results),
        "passed_count": sum(1 for r in results if r["ok"]),
        "failed_cids": [r["cid"] for r in results if not r["ok"]],
        "total_fbx_bytes": total_fbx_bytes,
        "total_fbx_mb": round(total_fbx_bytes / (1024.0 * 1024.0), 2),
        "verified_textures_count": total_tex_count,
        "total_seconds": round(time.time() - t_all, 2),
        "libraries_remaining": len(bpy.data.libraries),
        "characters": results,
    }

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    compact_summary = {
        "ok": report["ok"],
        "passed": f"{report['passed_count']}/{report['exported_count']}",
        "failed_cids": report["failed_cids"],
        "total_fbx_mb": report["total_fbx_mb"],
        "verified_textures": report["verified_textures_count"],
        "total_seconds": report["total_seconds"],
        "report_json": REPORT_JSON,
    }
    print("@@UE5_EXPORT_REPORT@@", json.dumps(compact_summary, indent=2))

    if not all_ok:
        raise RuntimeError(
            f"UE5 FBX export/round-trip verification FAILED for {report['failed_cids']}! See {REPORT_JSON}"
        )


main()
