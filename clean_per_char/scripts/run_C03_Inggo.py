"""Live Blender MCP script: Clean C03_Inggo from untouched original FBX (non-destructive).

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C03_Inggo.py").read())

Safe for live Blender sessions: NEVER calls `read_factory_settings` or `open_mainfile`.
"""

import importlib
import json
import math
import os
import sys
import time
import bpy
import numpy as np
from mathutils import Matrix, Vector

CID = "C03_Inggo"
WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
FBX_PATH = os.path.join(
    WORKSPACE,
    r"models\C3 Inggo\tripo_convert_6f76441a-c59e-4191-aff7-e35edd60127b.fbx",
)
FALLBACK_BC_PATH = os.path.join(
    WORKSPACE,
    r"models\C3 Inggo\tripo_convert_6f76441a-c59e-4191-aff7-e35edd60127b.fbm\tripo_rgb_b1e431c6-675e-41fb-bc2d-bf5ffd8142dd.jpg",
)
OUT_BLEND = os.path.join(CLEAN_DIR, f"{CID}.blend")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)


def _matrix_is_identity(mat: Matrix, tol: float = 1e-5) -> bool:
    ident = Matrix.Identity(4)
    for r in range(4):
        for c in range(4):
            if abs(mat[r][c] - ident[r][c]) > tol:
                return False
    return True


def _bake_object_transforms_rigged(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """Apply any non-identity world transforms on mesh + armature cleanly while preserving bone rolls."""
    pl._ensure_object_mode()
    bpy.context.view_layer.update()
    raw_info = {
        "arm_loc": [round(float(x), 6) for x in arm_ob.location],
        "arm_rot_deg": [round(math.degrees(float(x)), 4) for x in arm_ob.rotation_euler],
        "arm_scale": [round(float(x), 6) for x in arm_ob.scale],
        "mesh_loc": [round(float(x), 6) for x in mesh_ob.location],
        "mesh_rot_deg": [round(math.degrees(float(x)), 4) for x in mesh_ob.rotation_euler],
        "mesh_scale": [round(float(x), 6) for x in mesh_ob.scale],
        "baked": False,
    }

    if _matrix_is_identity(arm_ob.matrix_world) and _matrix_is_identity(mesh_ob.matrix_world):
        mesh_ob.parent = arm_ob
        mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
        return raw_info

    mesh_mw = mesh_ob.matrix_world.copy()
    mesh_ob.parent = None
    mesh_ob.matrix_world = mesh_mw
    mesh_ob.data.transform(mesh_mw)
    mesh_ob.location = (0.0, 0.0, 0.0)
    mesh_ob.rotation_euler = (0.0, 0.0, 0.0)
    mesh_ob.scale = (1.0, 1.0, 1.0)
    mesh_ob.data.update()

    if not _matrix_is_identity(arm_ob.matrix_world):
        bpy.ops.object.select_all(action="DESELECT")
        arm_ob.select_set(True)
        bpy.context.view_layer.objects.active = arm_ob
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    mesh_ob.parent = arm_ob
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    raw_info["baked"] = True
    return raw_info


def _ensure_facing_neg_y(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """Verify character faces -Y (toes -Y of ankles, upperarm_l at +X > upperarm_r at -X)."""
    pl._ensure_object_mode()
    bones = arm_ob.data.bones
    foot_l_y = float(bones["foot_l"].head_local.y)
    ball_l_y = float(bones["ball_l"].head_local.y)
    foot_r_y = float(bones["foot_r"].head_local.y)
    ball_r_y = float(bones["ball_r"].head_local.y)
    ua_l_x = float(bones["upperarm_l"].head_local.x)
    ua_r_x = float(bones["upperarm_r"].head_local.x)

    rotated_180 = False
    if ball_l_y > foot_l_y and ball_r_y > foot_r_y and ua_l_x < ua_r_x:
        arm_ob.rotation_euler = (0.0, 0.0, math.pi)
        bpy.context.view_layer.update()
        _bake_object_transforms_rigged(mesh_ob, arm_ob)
        rotated_180 = True
        bones = arm_ob.data.bones
        foot_l_y = float(bones["foot_l"].head_local.y)
        ball_l_y = float(bones["ball_l"].head_local.y)
        foot_r_y = float(bones["foot_r"].head_local.y)
        ball_r_y = float(bones["ball_r"].head_local.y)
        ua_l_x = float(bones["upperarm_l"].head_local.x)
        ua_r_x = float(bones["upperarm_r"].head_local.x)

    facing_ok = (ball_l_y < foot_l_y) and (ball_r_y < foot_r_y) and (ua_l_x > ua_r_x)
    if not facing_ok:
        raise RuntimeError(
            f"{CID} facing -Y check FAILED: ball_l_y={ball_l_y:.4f} vs foot_l_y={foot_l_y:.4f}, "
            f"ball_r_y={ball_r_y:.4f} vs foot_r_y={foot_r_y:.4f}, "
            f"upperarm_l_x={ua_l_x:.4f} vs upperarm_r_x={ua_r_x:.4f}"
        )
    return {
        "facing_neg_y": True,
        "rotated_180": rotated_180,
        "toe_delta_y_l": round(ball_l_y - foot_l_y, 5),
        "toe_delta_y_r": round(ball_r_y - foot_r_y, 5),
        "shoulder_span_x": round(ua_l_x - ua_r_x, 5),
    }


def _safe_ground_and_center_rigged(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """Ground at Z=0 and center X/Y=0 WITHOUT double-shifting use_connect=True child bones,
    ensure all 80 bones have use_deform=True, and snap root bone strictly to (0,0,0).
    """
    pl._ensure_object_mode()
    bpy.context.view_layer.update()
    lo, hi = pl._world_bbox([mesh_ob])
    offset = Vector((-0.5 * (lo.x + hi.x), -0.5 * (lo.y + hi.y), -lo.z))

    # 1. Shift mesh vertices in object/world space (identities already baked)
    if offset.length > 1e-6:
        me = mesh_ob.data
        n_verts = len(me.vertices)
        co = np.empty(n_verts * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        co[:, 0] += float(offset.x)
        co[:, 1] += float(offset.y)
        co[:, 2] += float(offset.z)
        me.vertices.foreach_set("co", co.ravel())
        me.update()

    # 2. Shift all non-root bones using 3-pass disconnect -> shift -> reconnect (ZERO double-shift!)
    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")

    ebones = arm_ob.data.edit_bones
    saved = {}
    for eb in ebones:
        eb.use_deform = True
        if eb.name == "root":
            continue
        saved[eb.name] = (
            eb.head.copy(),
            eb.tail.copy(),
            float(eb.roll),
            bool(eb.use_connect),
        )

    if offset.length > 1e-6:
        for bname in saved:
            ebones[bname].use_connect = False
        for bname, (h0, t0, r0, _) in saved.items():
            eb = ebones[bname]
            eb.head = h0 + offset
            eb.tail = t0 + offset
            eb.roll = r0
        for bname, (_, _, _, was_conn) in saved.items():
            ebones[bname].use_connect = was_conn

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    # Verify exact single-shift (0 double-shift drift across all 79 non-root bones)
    max_bone_drift = 0.0
    for bname, (h0, t0, _, _) in saved.items():
        b = arm_ob.data.bones[bname]
        dh = (b.head_local - (h0 + offset)).length
        dt = (b.tail_local - (t0 + offset)).length
        max_bone_drift = max(max_bone_drift, dh, dt)
    if max_bone_drift > 1e-5:
        raise RuntimeError(
            f"{CID} bone translation drift {max_bone_drift:.6f} > 1e-5 after grounding!"
        )

    # 3. Snap root bone head strictly to (0,0,0) with zero-roll Identity tail (0, 0.25, 0)
    snap_info = pl.snap_root_bone_to_origin(arm_ob, tail=(0.0, 0.25, 0.0))

    # Re-verify use_deform=True on all bones
    for b in arm_ob.data.bones:
        b.use_deform = True

    bpy.context.view_layer.update()
    lo2, hi2 = pl._world_bbox([mesh_ob])
    cx = 0.5 * (lo2.x + hi2.x)
    cy = 0.5 * (lo2.y + hi2.y)
    if abs(lo2.z) > 1e-4 or abs(cx) > 1e-4 or abs(cy) > 1e-4:
        raise RuntimeError(
            f"{CID} grounding/centering failed: lo={list(lo2)}, hi={list(hi2)}"
        )

    return {
        "offset_applied": [round(float(x), 6) for x in offset],
        "max_bone_shift_drift": round(float(max_bone_drift), 7),
        "snap_root": snap_info,
        "bbox_min": [round(float(x), 5) for x in lo2],
        "bbox_max": [round(float(x), 5) for x in hi2],
        "center_xy": [round(float(cx), 5), round(float(cy), 5)],
        "height": round(float(hi2.z - lo2.z), 5),
    }


def run() -> dict:
    t0 = time.time()

    # 1. Clear previous character objects cleanly from live Blender (keeps UI/MCP alive)
    pl.clear_scene_live()

    # 2. Import untouched original FBX
    mesh_ob, arm_ob = pl.import_fresh_fbx(FBX_PATH, clear_scene=False)
    imported_meshes = [o.name for o in bpy.data.objects if o.type == "MESH"]
    imported_arms = [o.name for o in bpy.data.objects if o.type == "ARMATURE"]
    assert arm_ob is not None, f"{CID} FBX missing Armature!"
    assert len(imported_meshes) == 1, f"{CID} expected 1 mesh, got {imported_meshes}"

    # Clear any stray animation data & ensure strict rest pose
    arm_ob.animation_data_clear()
    mesh_ob.animation_data_clear()
    pl.reset_pose(arm_ob)

    # 3. Bake any non-identity transforms & confirm -Y facing
    xform_info = _bake_object_transforms_rigged(mesh_ob, arm_ob)
    facing_info = _ensure_facing_neg_y(mesh_ob, arm_ob)

    # 4. Non-destructive mesh hygiene (NO decimation, NO face collapse, NO island deletion)
    hyg = pl.clean_mesh_nondestructive(mesh_ob)
    f_bef = max(hyg["before"]["faces"], 1)
    f_aft = hyg["after"]["faces"]
    face_retention_pct = round(100.0 * f_aft / f_bef, 3)
    assert hyg["after"]["uv_layers"] >= 1, f"{CID} has no UV layers!"
    assert face_retention_pct >= 98.5, (
        f"{CID} face retention {face_retention_pct}% unexpectedly low ({f_bef} -> {f_aft})!"
    )

    # 5. Safe grounding (Z=0), centering (X=0, Y=0), root snap (0,0,0), deform flags
    ground_info = _safe_ground_and_center_rigged(mesh_ob, arm_ob)

    # 6. Verify exact 80-bone UE5 skeleton parity against canonical JSON
    skel = pl.verify_ue5_skeleton(arm_ob)
    assert skel["ok"], f"{CID} UE5 skeleton verification FAILED: {skel}"
    assert not skel["non_deform_bones"], f"{CID} has non-deform bones: {skel['non_deform_bones']}"

    # 7. Pure Data API weight cleanup (limit=4, min_w=0.01, 0 unweighted, 0 root weights)
    weights = pl.clean_weights_data_api(
        mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True
    )

    # 8. Build uniform 2K lossless PNG textures (BC, N, ORM) & wire M_<CID>
    detected_bc = pl._detect_basecolor_path(mesh_ob)
    src_bc = detected_bc if (detected_bc and os.path.isfile(detected_bc)) else FALLBACK_BC_PATH
    tex = pl.build_uniform_2k_textures(
        mesh_ob,
        CID,
        out_tex_dir=pl.TEX_DIR,
        src_normal_path=None,
        src_bc_path=src_bc,
    )
    assert len(mesh_ob.material_slots) == 1 and mesh_ob.material_slots[0].material.name == f"M_{CID}"

    # 9. Finalize standalone .blend (collection <CID>, <CID>_Armature STICK, <CID> mesh, copy=True)
    saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, OUT_BLEND, copy=True)
    assert os.path.isfile(saved_blend) and os.path.getsize(saved_blend) > 50_000

    # Verify final object transforms strictly identity
    for ob in (arm_ob, mesh_ob):
        assert tuple(round(float(x), 5) for x in ob.location) == (0.0, 0.0, 0.0), f"{ob.name} loc != 0"
        assert tuple(round(float(x), 5) for x in ob.rotation_euler) == (0.0, 0.0, 0.0), f"{ob.name} rot != 0"
        assert tuple(round(float(x), 5) for x in ob.scale) == (1.0, 1.0, 1.0), f"{ob.name} scale != 1"

    # 10. Frame live 3D Viewport cleanly in MATERIAL preview
    pl.frame_live_viewport([mesh_ob, arm_ob], shading="MATERIAL", show_xray=False)

    report = {
        "ok": True,
        "cid": CID,
        "seconds": round(time.time() - t0, 2),
        "source_fbx": FBX_PATH,
        "out_blend": saved_blend,
        "out_blend_bytes": os.path.getsize(saved_blend),
        "imported_meshes": imported_meshes,
        "imported_arms": imported_arms,
        "raw_transforms": xform_info,
        "facing": facing_info,
        "hygiene": {
            "verts_before": hyg["before"]["verts"],
            "verts_after": hyg["after"]["verts"],
            "faces_before": f_bef,
            "faces_after": f_aft,
            "face_retention_pct": face_retention_pct,
            "tris_before": hyg["before"]["tris"],
            "tris_after": hyg["after"]["tris"],
            "nm_before": hyg["before"]["nm"],
            "nm_after": hyg["after"]["nm"],
            "flipE_before": hyg["before"]["flipE"],
            "flipE_after": hyg["after"]["flipE"],
            "degen_before": hyg["before"]["degen"],
            "degen_after": hyg["after"]["degen"],
            "loose_before": hyg["before"]["loose"],
            "loose_after": hyg["after"]["loose"],
            "islands_before": hyg["before"]["island_count"],
            "islands_after": hyg["after"]["island_count"],
            "dups_removed": hyg["dups_removed"],
            "fins_removed": hyg["fins_removed"],
            "nm_split": hyg["nm_split"],
            "flip_split": hyg["flip_split"],
            "uv_layers": hyg["after"]["uv_layers"],
        },
        "grounding": ground_info,
        "skeleton": skel,
        "weights": weights,
        "textures": {
            "material": tex["material"],
            "src_bc_size": tex["src_bc_size"],
            "normal_mode": tex["normal_mode"],
            "bake_device": tex["bake_device"],
            "bake_seconds": tex["bake_seconds"],
            "ao_mean": tex["ao_mean"],
            "ao_std": tex["ao_std"],
            "BC": tex["textures"]["BC"],
            "N": tex["textures"]["N"],
            "ORM": tex["textures"]["ORM"],
        },
    }
    print(f"@@CLEAN_DONE_{CID}@@", json.dumps(report, indent=2))
    return report


run()
