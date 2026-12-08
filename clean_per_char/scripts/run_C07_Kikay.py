"""Live Blender 5.3 MCP cleanup script for C07_Kikay (existing 80-bone UE5 rig).

Run inside the open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C07_Kikay.py").read())

Note: C07_Kikay's untouched FBX has 2 loose 1-vert debris vertices to delete while
STRICTLY preserving all intentional eye / hairclip / clothing face islands!
"""

import importlib
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\a0d55202-8339-42c9-87ad-652ae19b30d2"

CID = "C07_Kikay"
SRC_FBX = os.path.join(
    WORKSPACE,
    r"models\C7 Kikay\tripo_convert_17c2f1c8-f543-4fa4-b714-07609a2518bb.fbx",
)
SRC_BC = os.path.join(
    WORKSPACE,
    r"models\C7 Kikay\tripo_convert_17c2f1c8-f543-4fa4-b714-07609a2518bb.fbm\tripo_rgb_a41ef2aa-b565-4de7-aec2-dfe913b3fdeb.jpg",
)
OUT_BLEND = os.path.join(CLEAN_DIR, f"{CID}.blend")
OUT_COMPARE_PNG = os.path.join(BRAIN_DIR, f"{CID}_compare.png")
OUT_POSES_PNG = os.path.join(BRAIN_DIR, f"{CID}_poses.png")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)


def _is_identity_matrix(mat: Matrix, tol: float = 1e-5) -> bool:
    ident = Matrix.Identity(4)
    return all(abs(mat[r][c] - ident[r][c]) <= tol for r in range(4) for c in range(4))


def _bake_rigged_transforms(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """Apply any non-identity object transforms cleanly to arm_ob and mesh_ob without double-transform."""
    pl._ensure_object_mode()
    pl.reset_pose(arm_ob)
    bpy.context.view_layer.update()

    arm_raw = {
        "loc": [round(float(x), 6) for x in arm_ob.location],
        "rot": [round(float(x), 6) for x in arm_ob.rotation_euler],
        "scale": [round(float(x), 6) for x in arm_ob.scale],
    }
    mesh_raw = {
        "loc": [round(float(x), 6) for x in mesh_ob.location],
        "rot": [round(float(x), 6) for x in mesh_ob.rotation_euler],
        "scale": [round(float(x), 6) for x in mesh_ob.scale],
    }

    needs_bake = (
        not _is_identity_matrix(arm_ob.matrix_world)
        or not _is_identity_matrix(mesh_ob.matrix_world)
        or (mesh_ob.parent == arm_ob and not _is_identity_matrix(mesh_ob.matrix_parent_inverse))
    )
    if needs_bake:
        mw_mesh = mesh_ob.matrix_world.copy()
        mesh_ob.parent = None
        mesh_ob.matrix_world = mw_mesh
        bpy.context.view_layer.update()

        for ob in (arm_ob, mesh_ob):
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

        mesh_ob.parent = arm_ob
        mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
        bpy.context.view_layer.update()

    flipped_180 = False
    if "ball_l" in arm_ob.data.bones and "foot_l" in arm_ob.data.bones:
        foot_y = arm_ob.data.bones["foot_l"].head_local.y
        ball_y = arm_ob.data.bones["ball_l"].head_local.y
        if ball_y > foot_y:
            flipped_180 = True
            rot_z = Matrix.Rotation(math.pi, 4, "Z")
            mesh_ob.parent = None
            arm_ob.matrix_world = rot_z @ arm_ob.matrix_world
            mesh_ob.matrix_world = rot_z @ mesh_ob.matrix_world
            bpy.context.view_layer.update()
            for ob in (arm_ob, mesh_ob):
                bpy.ops.object.select_all(action="DESELECT")
                ob.select_set(True)
                bpy.context.view_layer.objects.active = ob
                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            mesh_ob.parent = arm_ob
            mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
            bpy.context.view_layer.update()

    return {
        "arm_raw": arm_raw,
        "mesh_raw": mesh_raw,
        "baked": needs_bake,
        "flipped_180_to_neg_y": flipped_180,
    }


def _safe_ground_and_center(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """Center X/Y at 0, ground Z=0, shifting connected bones safely with ZERO double-shift, then snap root."""
    pl._ensure_object_mode()
    bpy.context.view_layer.update()

    lo, hi = pl._world_bbox([mesh_ob])
    offset = Vector((-0.5 * (lo.x + hi.x), -0.5 * (lo.y + hi.y), -lo.z))

    max_len_drift = 0.0
    if offset.length > 1e-6:
        me = mesh_ob.data
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        co[:, 0] += float(offset.x)
        co[:, 1] += float(offset.y)
        co[:, 2] += float(offset.z)
        me.vertices.foreach_set("co", co.ravel())
        me.update()

        bpy.ops.object.select_all(action="DESELECT")
        arm_ob.select_set(True)
        bpy.context.view_layer.objects.active = arm_ob
        bpy.ops.object.mode_set(mode="EDIT")
        ebones = arm_ob.data.edit_bones
        snap = {
            eb.name: (eb.head.copy(), eb.tail.copy(), float(eb.roll), bool(eb.use_connect), float(eb.length))
            for eb in ebones
        }
        for eb in ebones:
            eb.use_connect = False
        for eb in ebones:
            if eb.name == "root":
                continue
            h, t, r, _, _ = snap[eb.name]
            eb.head = h + offset
            eb.tail = t + offset
            eb.roll = r
        for eb in ebones:
            eb.use_connect = snap[eb.name][3]
        for eb in ebones:
            if eb.name == "root":
                continue
            max_len_drift = max(max_len_drift, abs(float(eb.length) - snap[eb.name][4]))
        bpy.ops.object.mode_set(mode="OBJECT")
        if max_len_drift > 1e-4:
            raise RuntimeError(f"Bone length drift detected during grounding: {max_len_drift:.6f}")

    for b in arm_ob.data.bones:
        b.use_deform = True
    snap_info = pl.snap_root_bone_to_origin(arm_ob, tail=(0.0, 0.25, 0.0))

    bpy.context.view_layer.update()
    lo2, hi2 = pl._world_bbox([mesh_ob])
    assert abs(lo2.z) < 1e-4, f"Not grounded at Z=0: lo.z={lo2.z}"
    assert abs(0.5 * (lo2.x + hi2.x)) < 1e-4, f"Not centered X: {lo2.x}..{hi2.x}"
    assert abs(0.5 * (lo2.y + hi2.y)) < 1e-4, f"Not centered Y: {lo2.y}..{hi2.y}"
    return {
        "offset_applied": [round(float(x), 6) for x in offset],
        "max_bone_len_drift": round(float(max_len_drift), 7),
        "root_snap": snap_info,
        "bbox_min": [round(float(x), 5) for x in lo2],
        "bbox_max": [round(float(x), 5) for x in hi2],
        "height": round(float(hi2.z - lo2.z), 5),
    }


def main() -> None:
    os.makedirs(BRAIN_DIR, exist_ok=True)

    # 1. Import fresh untouched FBX cleanly
    mesh_ob, arm_ob = pl.import_fresh_fbx(SRC_FBX, clear_scene=True)
    assert arm_ob is not None, f"{CID} FBX missing Armature!"
    arm_ob.animation_data_clear()
    mesh_ob.animation_data_clear()
    pl.reset_pose(arm_ob)

    # 2. Bake any non-identity transforms & verify -Y facing
    xform_info = _bake_rigged_transforms(mesh_ob, arm_ob)

    # 3. Non-destructive mesh hygiene (deletes 2 loose 1-vert debris ONLY; keeps all eye/hairclip face islands!)
    hygiene_info = pl.clean_mesh_nondestructive(mesh_ob)
    # Sanity check: ensure face count preserved (>=99% of original faces) and min_island_verts >= 3
    face_ratio = hygiene_info["after"]["faces"] / max(hygiene_info["before"]["faces"], 1)
    assert face_ratio >= 0.985, f"{CID} lost too many faces ({face_ratio:.4f})!"
    assert hygiene_info["after"]["min_island_verts"] >= 3, (
        f"{CID} still has degenerate/loose island: {hygiene_info['after']}"
    )

    # 4. Safe grounding Z=0, centering X/Y=0, and root bone snapped to (0,0,0)
    ground_info = _safe_ground_and_center(mesh_ob, arm_ob)

    # 5. Verify exact 80-bone UE5 parity
    skel_info = pl.verify_ue5_skeleton(arm_ob)
    assert skel_info["ok"], f"{CID} UE5 skeleton check FAILED: {skel_info}"

    # 6. Pure bpy.data weight cleaning (<=4 inf, normalized, 0 unweighted, 0 root, 0 orphans)
    weight_info = pl.clean_weights_data_api(
        mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True
    )

    # 7. Uniform 2K lossless PNG textures (BC, neutral DirectX N, CUDA AO ORM) + M_C07_Kikay
    tex_info = pl.build_uniform_2k_textures(
        mesh_ob,
        CID,
        out_tex_dir=pl.TEX_DIR,
        src_normal_path=None,
        src_bc_path=SRC_BC,
    )

    # 8. Organize clean standalone collection & save clean_per_char\C07_Kikay.blend
    saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, OUT_BLEND, copy=True)

    assert [sl.material.name for sl in mesh_ob.material_slots] == [f"M_{CID}"]
    facing_ok = arm_ob.data.bones["ball_l"].head_local.y < arm_ob.data.bones["foot_l"].head_local.y
    assert facing_ok, f"{CID} not facing -Y!"

    # 9. Frame live 3D Viewport cleanly in MATERIAL preview (ready for live MCP `look`!)
    pl.frame_live_viewport(obs=[mesh_ob, arm_ob], shading="MATERIAL", show_xray=False)

    report = {
        "ok": True,
        "cid": CID,
        "blend": saved_blend,
        "blend_bytes": os.path.getsize(saved_blend),
        "facing_neg_y": facing_ok,
        "face_keep_ratio": round(face_ratio, 5),
        "xform": xform_info,
        "hygiene": hygiene_info,
        "ground": ground_info,
        "skeleton": skel_info,
        "weights": weight_info,
        "textures": tex_info,
    }
    print(f"@@CHAR_DONE:{CID}@@", json.dumps(report, indent=2))


main()
