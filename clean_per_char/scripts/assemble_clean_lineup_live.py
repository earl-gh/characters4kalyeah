"""Live Blender 5.3 MCP lightweight 12-character UE5 clean master lineup assembler + renderer.

Run inside the open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\assemble_clean_lineup_live.py").read())

NEVER spawns headless `blender.exe -b` and NEVER calls `read_factory_settings` or `open_mainfile`.
Delivers:
  1. Lightweight, lag-free `c:\\Users\\Jnorlynne\\Downloads\\characters\\characters_ue5_clean.blend`:
       - Appends ONLY the 12 QA-approved characters into `Characters / C01_Narda` .. `C12_Domeng`.
       - Arranged neatly left-to-right at 0.85 m spacing (`X = -4.675 .. +4.675`, `Y = 0`, `Z = 0`, facing `-Y`).
       - Armatures set to `display_type = 'STICK'`, `show_in_front = False`, hidden via eye toggle (`hide_set(True)`).
       - ZERO `Source_HighPoly` copies, ZERO default Cube clutter, ZERO packed/unused 4K/8K textures,
         ZERO orphan datablocks, ZERO leftover `bpy.data.libraries`.
       - Clean `Studio` collection with framed `Lineup_Camera` + soft wide 3-point lighting,
         live 3D Viewport set to `MATERIAL` preview framed cleanly on all 12 characters.
       - Saved cleanly via `bpy.ops.wm.save_as_mainfile(..., copy=True, compress=True)`.
  2. Crisp final full-cast lineup render sheet (Front full cast + 3/4 full cast + 2x close-up halves)
     saved into ue5-exporter's brain folder (`final_ue5_lineup_12chars.png`) + `lineup_report.json`.
"""

from __future__ import annotations

import importlib
import json
import math
import os
import sys
import tempfile
import time
from typing import Dict, List, Tuple

import bpy
import numpy as np
from mathutils import Matrix, Vector

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
TEX_DIR = os.path.join(WORKSPACE, "export_ue5", "Textures")
OUT_MASTER_BLEND = os.path.join(WORKSPACE, "characters_ue5_clean.blend")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\2ef0822a-668f-4a2f-920e-8faa732cd91a"
OUT_LINEUP_PNG = os.path.join(BRAIN_DIR, "final_ue5_lineup_12chars.png")
REPORT_JSON = os.path.join(BRAIN_DIR, "lineup_report.json")

SPACING_X = 0.85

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

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)


def _purge_libraries() -> None:
    """Remove any leftover bpy.data.libraries entries cleanly."""
    for lib in list(bpy.data.libraries):
        try:
            bpy.data.libraries.remove(lib)
        except Exception:
            pass


def _clear_scene_and_libraries() -> None:
    """Live-MCP-safe full scene + orphan + library purge without resetting UI/MCP."""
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
    u = bpy.context.scene.unit_settings
    u.system = "METRIC"
    u.scale_length = 1.0
    u.length_unit = "METERS"


def _normalize_material_images(mesh_ob: bpy.types.Object, cid: str) -> List[str]:
    """Ensure M_<CID> uses unpacked external 2K PNGs in export_ue5/Textures with exact colorspaces."""
    expected_mat = f"M_{cid}"
    mats = [sl.material for sl in mesh_ob.material_slots if sl.material is not None]
    if len(mats) != 1 or mats[0].name != expected_mat:
        raise RuntimeError(f"{cid}: expected single material {expected_mat}, got {[m.name for m in mats]}")

    mat = mats[0]
    expected_tex = {
        "BC": (os.path.join(TEX_DIR, f"T_{cid}_BC.png"), "sRGB"),
        "N": (os.path.join(TEX_DIR, f"T_{cid}_N.png"), "Non-Color"),
        "ORM": (os.path.join(TEX_DIR, f"T_{cid}_ORM.png"), "Non-Color"),
    }

    verified_imgs: List[str] = []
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
            if not os.path.isfile(path):
                raise FileNotFoundError(f"Missing texture {path}")
            if im.packed_file is not None:
                im.unpack(method="REMOVE")
            im.name = f"T_{cid}_{suffix}.png"
            im.filepath = path
            im.reload()
            im.colorspace_settings.name = cs
            if list(im.size) != [2048, 2048]:
                raise RuntimeError(f"{cid}: {path} size {list(im.size)} != [2048, 2048]")
            verified_imgs.append(im.name)

    expected_img_names = [f"T_{cid}_BC.png", f"T_{cid}_N.png", f"T_{cid}_ORM.png"]
    if matched_suffixes != {"BC", "N", "ORM"} or sorted(verified_imgs) != expected_img_names:
        raise RuntimeError(f"{cid}: expected exact images {expected_img_names}, got {sorted(verified_imgs)}")
    return sorted(verified_imgs)


def _setup_lineup_studio(scene: bpy.types.Scene) -> Tuple[bpy.types.Collection, bpy.types.Object]:
    """Create clean Studio collection with wide 3-point lineup lighting, neutral world, and hero Camera."""
    studio_col = bpy.data.collections.new("Studio")
    scene.collection.children.link(studio_col)

    try:
        scene.render.engine = "BLENDER_EEVEE"
        if hasattr(scene, "eevee"):
            scene.eevee.taa_render_samples = 24
    except Exception:
        scene.render.engine = "BLENDER_WORKBENCH"

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    pl._set_png_output(scene)

    try:
        scene.view_settings.view_transform = "Khronos PBR Neutral"
        scene.view_settings.look = "None"
    except Exception:
        try:
            scene.view_settings.view_transform = "Standard"
        except Exception:
            pass
    scene.view_settings.exposure = 0.0

    # Clean neutral studio world (matched to _pipeline_lib studio lighting)
    world = bpy.data.worlds.new("Studio_World")
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.15, 0.17, 1.0)
        bg.inputs["Strength"].default_value = 0.75
    scene.world = world

    # Wide soft rectangular area lights calibrated to match _pipeline_lib studio illuminance across ~10m
    lights_spec = [
        ("Studio_Key", (1.8, -5.2, 3.6), (0.0, 0.0, 0.50), 380.0, 12.0, 2.4, (1.0, 0.985, 0.96)),
        ("Studio_Fill", (-2.6, -4.5, 2.2), (0.0, 0.0, 0.50), 180.0, 12.0, 2.8, (0.90, 0.95, 1.0)),
        ("Studio_Rim", (0.0, 5.0, 3.4), (0.0, 0.0, 0.55), 240.0, 13.0, 2.0, (1.0, 1.0, 1.0)),
    ]
    for name, loc, target, energy, sx, sy, col in lights_spec:
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        studio_col.objects.link(lo)
        # Keep studio lights active for rendering while hiding huge area-light wireframes from 3D Viewport
        lo.hide_render = False
        lo.hide_viewport = False
        lo.hide_set(True)

    # Hero lineup camera cleanly framing all 12 characters (X = -4.675 .. +4.675)
    cam_d = bpy.data.cameras.new("Lineup_Camera")
    cam_d.lens = 50.0
    cam_d.sensor_width = 36.0
    cam_d.sensor_fit = "HORIZONTAL"
    cam_d.clip_start = 0.1
    cam_d.clip_end = 200.0
    cam = bpy.data.objects.new("Lineup_Camera", cam_d)
    cam.location = Vector((0.0, -14.8, 0.90))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.50)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    studio_col.objects.link(cam)
    scene.camera = cam

    return studio_col, cam


def _frame_lineup_viewport(mesh_obs: List[bpy.types.Object]) -> None:
    """Frame live 3D Viewports in MATERIAL preview squarely on the full 12-character lineup."""
    try:
        lo, hi = pl._world_bbox(mesh_obs)
        center = 0.5 * (lo + hi)
        width = max(hi.x - lo.x, 1.0)
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type != "VIEW_3D":
                    continue
                for space in area.spaces:
                    if space.type != "VIEW_3D":
                        continue
                    space.shading.type = "MATERIAL"
                    space.shading.show_xray = False
                    if space.region_3d:
                        space.region_3d.view_perspective = "PERSP"
                        space.region_3d.view_location = center
                        space.region_3d.view_distance = width * 1.15
                        space.region_3d.view_rotation = (
                            Vector((0.12, -0.99, 0.09)).normalized().to_track_quat("Z", "Y")
                        )
    except Exception:
        pass


def _render_panel(
    scene: bpy.types.Scene,
    cam: bpy.types.Object,
    cam_loc: Tuple[float, float, float],
    target: Tuple[float, float, float],
    lens: float,
    res_x: int,
    res_y: int,
    label: str,
    tmp_path: str,
) -> np.ndarray:
    """Render one labeled EEVEE panel and return bottom-up [H, W, 4] sRGB float32 array."""
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    cam.data.lens = lens
    cam.data.sensor_fit = "HORIZONTAL"
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector(target) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = tmp_path
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)

    im = bpy.data.images.load(tmp_path, check_existing=False)
    im.colorspace_settings.name = "sRGB"
    arr = np.empty(res_x * res_y * 4, dtype=np.float32)
    im.pixels.foreach_get(arr)
    bpy.data.images.remove(im)
    return pl._stamp_label(arr.reshape(res_y, res_x, 4), label, scale=3)


def _render_final_lineup_sheet(scene: bpy.types.Scene, cam: bpy.types.Object, out_png: str) -> str:
    """Render a crisp 3-row final full-cast lineup inspection sheet (Front + 3/4 + 2x Close-Up Halves)."""
    saved_loc = cam.location.copy()
    saved_rot = cam.rotation_euler.copy()
    saved_lens = float(cam.data.lens)
    saved_rx = int(scene.render.resolution_x)
    saved_ry = int(scene.render.resolution_y)

    full_w, row_h = 2400, 540
    half_w = full_w // 2

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            # Row 1 (Top): Full cast front view (C01_Narda .. C12_Domeng)
            p_front = _render_panel(
                scene, cam,
                cam_loc=(0.0, -14.8, 0.68),
                target=(0.0, 0.0, 0.52),
                lens=50.0,
                res_x=full_w, res_y=row_h,
                label="FINAL UE5 12-CHARACTER LINEUP - FRONT (C01 NARDA TO C12 DOMENG)",
                tmp_path=os.path.join(tmp_dir, "front.png"),
            )

            # Row 2 (Middle): Full cast 3/4 hero angle (exact symmetric u in [-0.304, +0.299] -> all 12 centered!)
            p_three_quarter = _render_panel(
                scene, cam,
                cam_loc=(4.6, -15.2, 1.50),
                target=(0.45, 0.0, 0.50),
                lens=48.0,
                res_x=full_w, res_y=row_h,
                label="FINAL UE5 12-CHARACTER LINEUP - 3/4 HERO VIEW",
                tmp_path=os.path.join(tmp_dir, "three_quarter.png"),
            )

            # Row 3 Left: Close-up C01..C06 (visible X = -5.02 .. +0.02, zero C07 overlap)
            p_left6 = _render_panel(
                scene, cam,
                cam_loc=(-2.50, -7.28, 0.58),
                target=(-2.50, 0.0, 0.50),
                lens=52.0,
                res_x=half_w, res_y=row_h,
                label="CLOSE-UP: C01 NARDA - C06 PAENG",
                tmp_path=os.path.join(tmp_dir, "left6.png"),
            )

            # Row 3 Right: Close-up C07..C12 (visible X = -0.02 .. +5.02, zero C06 overlap)
            p_right6 = _render_panel(
                scene, cam,
                cam_loc=(2.50, -7.28, 0.58),
                target=(2.50, 0.0, 0.50),
                lens=52.0,
                res_x=half_w, res_y=row_h,
                label="CLOSE-UP: C07 KIKAY - C12 DOMENG",
                tmp_path=os.path.join(tmp_dir, "right6.png"),
            )

        row3 = np.concatenate([p_left6, p_right6], axis=1)
        # Bottom-up stack: row3 at bottom, p_three_quarter in middle, p_front on top
        sheet = np.concatenate([row3, p_three_quarter, p_front], axis=0)

        out_abs = os.path.abspath(out_png)
        os.makedirs(os.path.dirname(out_abs), exist_ok=True)
        im = bpy.data.images.new("_Final_Lineup_Sheet", full_w, row_h * 3, alpha=True)
        im.colorspace_settings.name = "sRGB"
        im.pixels.foreach_set(np.ascontiguousarray(sheet, dtype=np.float32).ravel())
        im.file_format = "PNG"
        im.filepath_raw = out_abs
        im.save()
        bpy.data.images.remove(im)
        return out_abs
    finally:
        cam.location = saved_loc
        cam.rotation_euler = saved_rot
        cam.data.lens = saved_lens
        scene.render.resolution_x = saved_rx
        scene.render.resolution_y = saved_ry
        bpy.context.view_layer.update()


def main() -> None:
    t0 = time.time()
    os.makedirs(BRAIN_DIR, exist_ok=True)

    # 1. Start completely clean (live-MCP safe)
    _clear_scene_and_libraries()
    _enforce_metric_units()
    scene = bpy.context.scene

    chars_root_col = bpy.data.collections.new("Characters")
    scene.collection.children.link(chars_root_col)

    mesh_obs: List[bpy.types.Object] = []
    arm_obs: List[bpy.types.Object] = []
    placements: List[Dict] = []

    # 2. Append ONLY the 12 cleaned characters one-by-one into Characters/<CID>
    for idx, cid in enumerate(CHARACTER_IDS):
        x_pos = round((idx - 5.5) * SPACING_X, 4)
        blend_path = os.path.join(CLEAN_DIR, f"{cid}.blend")
        if not os.path.isfile(blend_path):
            raise FileNotFoundError(f"Missing cleaned character blend: {blend_path}")

        with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
            data_to.objects = list(data_from.objects)

        appended = [o for o in data_to.objects if o is not None]
        meshes = [o for o in appended if o.type == "MESH"]
        arms = [o for o in appended if o.type == "ARMATURE"]
        for o in appended:
            if o.type not in ("MESH", "ARMATURE"):
                bpy.data.objects.remove(o, do_unlink=True)
        if len(meshes) != 1 or len(arms) != 1:
            raise RuntimeError(f"{cid}: expected 1 mesh + 1 arm, got {len(meshes)} / {len(arms)}")

        mesh_ob = meshes[0]
        arm_ob = arms[0]

        # Clear any stray animation data & ensure rest pose
        for id_block in (arm_ob, arm_ob.data, mesh_ob, mesh_ob.data):
            if hasattr(id_block, "animation_data_clear"):
                id_block.animation_data_clear()
        pl.reset_pose(arm_ob)

        # Clean names
        arm_ob.name = f"{cid}_Armature"
        arm_ob.data.name = f"{cid}_Armature"
        mesh_ob.name = cid
        mesh_ob.data.name = cid

        # Organize into Characters/<CID>
        char_col = bpy.data.collections.new(cid)
        chars_root_col.children.link(char_col)
        char_col.objects.link(arm_ob)
        char_col.objects.link(mesh_ob)

        # Clean parenting & lineup transform (grounded Z=0, spaced 0.85m along X, facing -Y)
        mesh_ob.parent = arm_ob
        mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
        mesh_ob.location = (0.0, 0.0, 0.0)
        mesh_ob.rotation_euler = (0.0, 0.0, 0.0)
        mesh_ob.scale = (1.0, 1.0, 1.0)

        arm_ob.location = (x_pos, 0.0, 0.0)
        arm_ob.rotation_euler = (0.0, 0.0, 0.0)
        arm_ob.scale = (1.0, 1.0, 1.0)

        # Armature STICK display, hidden via eye toggle so viewport stays clean
        arm_ob.data.display_type = "STICK"
        arm_ob.show_in_front = False
        arm_ob.hide_viewport = False
        arm_ob.hide_set(True)

        mesh_ob.hide_viewport = False
        mesh_ob.hide_render = False
        mesh_ob.hide_set(False)

        # Ensure single clean M_<CID> with external 2K PNGs (never packed)
        verified_imgs = _normalize_material_images(mesh_ob, cid)

        # Immediately purge library handle after local append
        _purge_libraries()
        bpy.context.view_layer.update()

        lo, hi = pl._world_bbox([mesh_ob])
        assert abs(float(lo.z)) < 1e-3, f"{cid} not grounded at Z=0: lo.z={lo.z}"
        assert abs(0.5 * (lo.x + hi.x) - x_pos) < 5e-3, f"{cid} X center drift: {lo.x}..{hi.x} vs {x_pos}"

        mesh_obs.append(mesh_ob)
        arm_obs.append(arm_ob)
        placements.append({
            "cid": cid,
            "x_m": x_pos,
            "z_min": round(float(lo.z), 5),
            "height_m": round(float(hi.z - lo.z), 5),
            "verts": len(mesh_ob.data.vertices),
            "tris": sum(max(len(p.vertices) - 2, 1) for p in mesh_ob.data.polygons),
            "bones": len(arm_ob.data.bones),
            "material": mesh_ob.material_slots[0].material.name,
            "images": verified_imgs,
            "armature_hidden_eye": bool(arm_ob.hide_get()),
        })

    # 3. Studio lighting, hero Camera, and clean live MATERIAL viewport framing
    _, cam = _setup_lineup_studio(scene)
    bpy.ops.object.select_all(action="DESELECT")
    _frame_lineup_viewport(mesh_obs)

    # 4. Final orphan & library purge + strict lightweight assertions BEFORE saving
    _purge_libraries()
    pl._purge_orphans()
    _purge_libraries()
    bpy.context.view_layer.update()

    bad_objs = [o.name for o in bpy.data.objects if "highpoly" in o.name.lower() or "source_" in o.name.lower()]
    if bad_objs:
        raise RuntimeError(f"Found unwanted source/highpoly objects: {bad_objs}")

    user_images = [
        im for im in bpy.data.images
        if im.name not in ("Render Result", "Viewer Node")
        and getattr(im, "type", "") not in ("RENDER_RESULT", "COMPOSITING")
    ]
    packed_imgs = [im.name for im in user_images if im.packed_file is not None]
    oversized_imgs = [f"{im.name}:{list(im.size)}" for im in user_images if max(im.size) > 2048]
    if packed_imgs:
        raise RuntimeError(f"Found packed images bloating master blend: {packed_imgs}")
    if oversized_imgs:
        raise RuntimeError(f"Found >2K images in master blend: {oversized_imgs}")
    if len(user_images) != 36:
        raise RuntimeError(f"Expected exact 36 2K PNG images, found {len(user_images)}: {[i.name for i in user_images]}")
    if len(bpy.data.materials) != 12:
        raise RuntimeError(f"Expected exact 12 materials, found {len(bpy.data.materials)}: {[m.name for m in bpy.data.materials]}")
    if len(bpy.data.libraries) != 0:
        raise RuntimeError(f"Expected 0 leftover libraries, found {len(bpy.data.libraries)}")

    # 5. Save lightweight master .blend (copy=True keeps live MCP session clean!)
    out_blend_abs = os.path.abspath(OUT_MASTER_BLEND)
    bpy.ops.wm.save_as_mainfile(filepath=out_blend_abs, copy=True, compress=True)
    blend_bytes = os.path.getsize(out_blend_abs)

    # 6. Render crisp final 3-row full-cast lineup screenshot (Front + 3/4 + Close-up halves)
    rendered_png = _render_final_lineup_sheet(scene, cam, OUT_LINEUP_PNG)
    png_bytes = os.path.getsize(rendered_png)

    # Restore clean viewport framing on all 12 characters in MATERIAL preview
    _frame_lineup_viewport(mesh_obs)

    report = {
        "ok": True,
        "master_blend": out_blend_abs,
        "master_blend_bytes": blend_bytes,
        "master_blend_mb": round(blend_bytes / (1024.0 * 1024.0), 2),
        "lineup_png": rendered_png,
        "lineup_png_kb": round(png_bytes / 1024.0, 1),
        "character_count": len(placements),
        "total_verts": sum(p["verts"] for p in placements),
        "total_tris": sum(p["tris"] for p in placements),
        "materials_count": len(bpy.data.materials),
        "images_count": len(user_images),
        "packed_images": len(packed_imgs),
        "libraries_remaining": len(bpy.data.libraries),
        "spacing_x_m": SPACING_X,
        "x_range_m": [placements[0]["x_m"], placements[-1]["x_m"]],
        "seconds": round(time.time() - t0, 2),
        "characters": placements,
    }

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("@@UE5_LINEUP_REPORT@@", json.dumps({
        "ok": report["ok"],
        "master_blend": report["master_blend"],
        "master_blend_mb": report["master_blend_mb"],
        "characters": report["character_count"],
        "total_tris": report["total_tris"],
        "materials": report["materials_count"],
        "images": report["images_count"],
        "lineup_png": report["lineup_png"],
        "lineup_png_kb": report["lineup_png_kb"],
        "seconds": report["seconds"],
    }, indent=2))


main()
