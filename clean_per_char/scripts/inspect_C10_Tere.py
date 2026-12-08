"""Live Blender 5.3 MCP READ-ONLY inspection script for C10_Tere (78-bone rig + hair-to-nape gap vs C01_Narda).

Run inside the open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\inspect_C10_Tere.py").read())

Outputs:
  - clean_per_char\\scripts\\_c10_inspect.json (all 78 bones, all vertex groups, islands, nape Z-slices vs C01_Narda)
  - C:\\Users\\Jnorlynne\\.gemini\\antigravity\\brain\\a0d55202-8339-42c9-87ad-652ae19b30d2\\C10_Tere_vs_Narda_nape_inspect.png
"""

import importlib
import json
import math
import os
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
BRAIN_DIR = r"C:\Users\Jnorlynne\.gemini\antigravity\brain\a0d55202-8339-42c9-87ad-652ae19b30d2"

TERE_FBX = os.path.join(
    WORKSPACE,
    r"models\C10 Tere\tripo_convert_4387f871-5bac-46b1-a2c2-ad16b4424e1b.fbx",
)
TERE_BC = os.path.join(
    WORKSPACE,
    r"models\C10 Tere\tripo_convert_4387f871-5bac-46b1-a2c2-ad16b4424e1b.fbm\tripo_rgb_1e53438d-61aa-4e3f-ab0d-e5cb11677e99.jpg",
)
NARDA_BLEND = os.path.join(CLEAN_DIR, "C01_Narda.blend")
NARDA_FBX = os.path.join(
    WORKSPACE,
    r"models\C1 Narda\tripo_convert_57a38203-4bad-4e4a-ab7f-c3b718c8a8b7.fbx",
)
OUT_JSON = os.path.join(CLEAN_DIR, "scripts", "_c10_inspect.json")
OUT_NAPE_PNG = os.path.join(BRAIN_DIR, "C10_Tere_vs_Narda_nape_inspect.png")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)


def _is_identity(mat: Matrix, tol: float = 1e-5) -> bool:
    ident = Matrix.Identity(4)
    return all(abs(mat[r][c] - ident[r][c]) <= tol for r in range(4) for c in range(4))


def _normalize_in_memory(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> dict:
    """Bake object transforms, verify -Y facing, ground Z=0, center X/Y=0 (safe connected bones)."""
    pl._ensure_object_mode()
    if arm_ob is not None:
        pl.reset_pose(arm_ob)
    bpy.context.view_layer.update()

    raw = {
        "arm_loc": [round(float(x), 6) for x in arm_ob.location] if arm_ob else None,
        "arm_rot": [round(float(x), 6) for x in arm_ob.rotation_euler] if arm_ob else None,
        "arm_scale": [round(float(x), 6) for x in arm_ob.scale] if arm_ob else None,
        "mesh_loc": [round(float(x), 6) for x in mesh_ob.location],
        "mesh_rot": [round(float(x), 6) for x in mesh_ob.rotation_euler],
        "mesh_scale": [round(float(x), 6) for x in mesh_ob.scale],
    }

    needs_bake = (
        (arm_ob is not None and not _is_identity(arm_ob.matrix_world))
        or not _is_identity(mesh_ob.matrix_world)
        or (arm_ob is not None and mesh_ob.parent == arm_ob and not _is_identity(mesh_ob.matrix_parent_inverse))
    )
    if needs_bake:
        mw_mesh = mesh_ob.matrix_world.copy()
        if mesh_ob.parent is not None:
            mesh_ob.parent = None
            mesh_ob.matrix_world = mw_mesh
        bpy.context.view_layer.update()
        for ob in ([arm_ob, mesh_ob] if arm_ob else [mesh_ob]):
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if arm_ob is not None:
            mesh_ob.parent = arm_ob
            mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
        bpy.context.view_layer.update()

    # Ground Z=0 and center X/Y=0 safely
    lo, hi = pl._world_bbox([mesh_ob])
    offset = Vector((-0.5 * (lo.x + hi.x), -0.5 * (lo.y + hi.y), -lo.z))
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

        if arm_ob is not None:
            bpy.ops.object.select_all(action="DESELECT")
            arm_ob.select_set(True)
            bpy.context.view_layer.objects.active = arm_ob
            bpy.ops.object.mode_set(mode="EDIT")
            ebones = arm_ob.data.edit_bones
            snap = {
                eb.name: (eb.head.copy(), eb.tail.copy(), float(eb.roll), bool(eb.use_connect))
                for eb in ebones
            }
            for eb in ebones:
                eb.use_connect = False
            for eb in ebones:
                h, t, r, _ = snap[eb.name]
                eb.head = h + offset
                eb.tail = t + offset
                eb.roll = r
            for eb in ebones:
                eb.use_connect = snap[eb.name][3]
            bpy.ops.object.mode_set(mode="OBJECT")

    bpy.context.view_layer.update()
    lo2, hi2 = pl._world_bbox([mesh_ob])
    raw["offset"] = [round(float(x), 6) for x in offset]
    raw["bbox_min"] = [round(float(x), 5) for x in lo2]
    raw["bbox_max"] = [round(float(x), 5) for x in hi2]
    raw["height"] = round(float(hi2.z - lo2.z), 5)
    return raw


def _sample_vertex_rgb(mesh_ob: bpy.types.Object, img_path: str) -> np.ndarray:
    """Sample vertex RGB (float 0..1) from an image via UV layer using a fast 512x512 in-memory copy."""
    me = mesh_ob.data
    n_v = len(me.vertices)
    out_rgb = np.full((n_v, 3), 0.5, dtype=np.float32)
    if not me.uv_layers or not img_path or not os.path.isfile(img_path):
        return out_rgb

    im = bpy.data.images.load(img_path, check_existing=False)
    im.colorspace_settings.name = "sRGB"
    _ = float(im.pixels[0])
    im.scale(512, 512)
    px = np.empty(512 * 512 * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(512, 512, 4)  # [row=v, col=u, rgba]
    bpy.data.images.remove(im)

    uv_data = me.uv_layers.active.data
    v_u = np.zeros(n_v, dtype=np.float32)
    v_v = np.zeros(n_v, dtype=np.float32)
    v_cnt = np.zeros(n_v, dtype=np.int32)
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            u, v = uv_data[li].uv
            v_u[vi] += u
            v_v[vi] += v
            v_cnt[vi] += 1
    mask = v_cnt > 0
    v_u[mask] /= v_cnt[mask]
    v_v[mask] /= v_cnt[mask]
    ui = np.clip((v_u % 1.0) * 511.0, 0, 511).astype(np.int32)
    vi_px = np.clip((v_v % 1.0) * 511.0, 0, 511).astype(np.int32)
    out_rgb[mask] = px[vi_px[mask], ui[mask], :3]
    return out_rgb


def _measure_nape_profile(mesh_ob: bpy.types.Object, bc_path: str = None) -> dict:
    """Measure horizontal Z-slices across the neck/nape/rear hair region."""
    me = mesh_ob.data
    n_v = len(me.vertices)
    co = np.empty(n_v * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)

    no = np.empty(n_v * 3, dtype=np.float32)
    me.vertices.foreach_get("normal", no)
    no = no.reshape(-1, 3)

    rgb = _sample_vertex_rgb(mesh_ob, bc_path) if bc_path else None
    lum = (0.299 * rgb[:, 0] + 0.587 * rgb[:, 1] + 0.114 * rgb[:, 2]) if rgb is not None else None

    slices = []
    for z0 in np.arange(0.64, 0.99, 0.015):
        z_mask = np.abs(co[:, 2] - z0) < 0.008
        center_mask = z_mask & (np.abs(co[:, 0]) < 0.035)
        side_mask = z_mask & (np.abs(co[:, 0]) >= 0.035) & (np.abs(co[:, 0]) < 0.085)

        entry = {"z": round(float(z0), 4)}
        for tag, m in (("center", center_mask), ("side", side_mask)):
            idx = np.where(m)[0]
            if len(idx) == 0:
                entry[tag] = None
                continue
            ys = co[idx, 1]
            nys = no[idx, 1]
            # Look at rear (+Y) vertices: split into forward-facing inner shells (ny < -0.25)
            # and back-facing outer shells (ny > +0.25)
            back_facing = ys[nys > 0.25]
            front_facing_rear = ys[(nys < -0.25) & (ys > 0.0)]
            info = {
                "n": int(len(idx)),
                "y_min": round(float(ys.min()), 4),
                "y_max": round(float(ys.max()), 4),
                "rear_backface_ys": [round(float(x), 4) for x in np.quantile(back_facing, [0.05, 0.25, 0.5, 0.75, 0.95])] if len(back_facing) >= 3 else [],
                "rear_inner_ys": [round(float(x), 4) for x in np.quantile(front_facing_rear, [0.1, 0.5, 0.9])] if len(front_facing_rear) >= 3 else [],
            }
            if lum is not None:
                # Separate dark (hair, lum < 0.28) vs lighter (skin/clothes, lum >= 0.30) on rear side (y > -0.02)
                rear_idx = idx[ys > -0.02]
                if len(rear_idx) > 0:
                    r_ys = co[rear_idx, 1]
                    r_lum = lum[rear_idx]
                    dark_ys = r_ys[r_lum < 0.28]
                    light_ys = r_ys[r_lum >= 0.30]
                    info["dark_hair_y_range"] = [round(float(dark_ys.min()), 4), round(float(dark_ys.max()), 4), int(len(dark_ys))] if len(dark_ys) > 0 else None
                    info["light_skin_y_range"] = [round(float(light_ys.min()), 4), round(float(light_ys.max()), 4), int(len(light_ys))] if len(light_ys) > 0 else None
                    if len(dark_ys) > 0 and len(light_ys) > 0:
                        info["est_gap_hair_minus_skin"] = round(float(dark_ys.min() - light_ys.max()), 4)
            entry[tag] = info
        slices.append(entry)

    # Also summarize rear-hair bounding box (dark vertices above Z=0.60 with Y > 0.01)
    hair_summary = None
    if lum is not None:
        h_mask = (co[:, 2] > 0.60) & (lum < 0.28)
        h_idx = np.where(h_mask)[0]
        if len(h_idx) > 0:
            h_co = co[h_idx]
            # Check vertex groups on rear dark vertices (Z in [0.64, 0.88], Y > 0.03)
            nape_h_idx = np.where((co[:, 2] >= 0.64) & (co[:, 2] <= 0.88) & (co[:, 1] > 0.03) & (lum < 0.28))[0]
            vg_counts = {}
            vg_names = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
            for vi in nape_h_idx:
                for g in me.vertices[int(vi)].groups:
                    if g.weight > 0.01:
                        nm = vg_names.get(g.group, f"idx_{g.group}")
                        vg_counts[nm] = vg_counts.get(nm, 0) + 1
            hair_summary = {
                "all_dark_head_verts": int(len(h_idx)),
                "all_dark_bbox_min": [round(float(x), 4) for x in h_co.min(axis=0)],
                "all_dark_bbox_max": [round(float(x), 4) for x in h_co.max(axis=0)],
                "rear_nape_hair_verts": int(len(nape_h_idx)),
                "rear_nape_hair_vgroups": dict(sorted(vg_counts.items(), key=lambda kv: -kv[1])),
            }

    return {"slices": slices, "hair_summary": hair_summary}


def _inspect_islands(mesh_ob: bpy.types.Object) -> list:
    me = mesh_ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    visited = set()
    islands = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        pts = []
        while stack:
            cur = stack.pop()
            pts.append(cur.co.copy())
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o.index not in visited:
                    visited.add(o.index)
                    stack.append(o)
        arr = np.array([[p.x, p.y, p.z] for p in pts], dtype=np.float32)
        islands.append({
            "verts": len(pts),
            "bbox_min": [round(float(x), 4) for x in arr.min(axis=0)],
            "bbox_max": [round(float(x), 4) for x in arr.max(axis=0)],
        })
    bm.free()
    islands.sort(key=lambda d: -d["verts"])
    return islands[:20]


def _render_closeup_row(
    mesh_ob: bpy.types.Object,
    labels_dirs: list,
    res: int,
    tmp_dir: str,
    prefix: str,
    center: Vector,
    radius: float,
) -> list:
    scene = bpy.context.scene
    cam = scene.camera
    cam_d = cam.data
    cam_d.lens = 75.0
    fov = 2.0 * math.atan(cam_d.sensor_width / (2.0 * cam_d.lens))
    dist = (radius / math.sin(fov * 0.5)) * 1.15
    cam_d.clip_start = 0.01
    cam_d.clip_end = 10.0

    tiles = []
    for i, (label, direction) in enumerate(labels_dirs):
        d = Vector(direction).normalized()
        cam.location = center + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        out_p = os.path.join(tmp_dir, f"{prefix}_{i}.png")
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)

        im = bpy.data.images.load(out_p, check_existing=False)
        im.colorspace_settings.name = "sRGB"
        arr = np.empty(res * res * 4, dtype=np.float32)
        im.pixels.foreach_get(arr)
        bpy.data.images.remove(im)
        tiles.append(pl._stamp_label(arr.reshape(res, res, 4), label))
    return tiles


def main() -> None:
    os.makedirs(BRAIN_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

    # ---- 1. Import & inspect C10_Tere ----
    mesh_ob, arm_ob = pl.import_fresh_fbx(TERE_FBX, clear_scene=True)
    assert arm_ob is not None, "C10_Tere FBX missing Armature!"

    xform_info = _normalize_in_memory(mesh_ob, arm_ob)
    hygiene = pl.measure_mesh_hygiene(mesh_ob)
    islands = _inspect_islands(mesh_ob)

    # Extract all 78 bones in normalized world space
    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    bones_list = []
    for eb in arm_ob.data.edit_bones:
        bones_list.append({
            "name": eb.name,
            "parent": eb.parent.name if eb.parent else None,
            "use_connect": bool(eb.use_connect),
            "head": [round(float(x), 5) for x in eb.head],
            "tail": [round(float(x), 5) for x in eb.tail],
            "length": round(float(eb.length), 5),
            "roll": round(float(eb.roll), 4),
        })
    bpy.ops.object.mode_set(mode="OBJECT")

    # Extract ALL vertex groups with exact vertex counts, weight sums, centroids
    me = mesh_ob.data
    vg_stats = {
        vg.index: {
            "name": vg.name,
            "verts": 0,
            "w_sum": 0.0,
            "max_w": 0.0,
            "pos_sum": Vector((0.0, 0.0, 0.0)),
        }
        for vg in mesh_ob.vertex_groups
    }
    for v in me.vertices:
        for g in v.groups:
            if g.weight > 1e-6 and g.group in vg_stats:
                st = vg_stats[g.group]
                st["verts"] += 1
                st["w_sum"] += float(g.weight)
                if g.weight > st["max_w"]:
                    st["max_w"] = float(g.weight)
                st["pos_sum"] += v.co * float(g.weight)

    vgroups_out = []
    for st in vg_stats.values():
        cent = (st["pos_sum"] / st["w_sum"]) if st["w_sum"] > 1e-6 else Vector((0, 0, 0))
        vgroups_out.append({
            "name": st["name"],
            "verts": st["verts"],
            "w_sum": round(st["w_sum"], 3),
            "max_w": round(st["max_w"], 4),
            "centroid": [round(float(x), 4) for x in cent],
        })
    vgroups_out.sort(key=lambda d: -d["verts"])

    tere_nape = _measure_nape_profile(mesh_ob, bc_path=TERE_BC)

    # Render Row 1: C10_Tere side-profile close-ups (LEFT, RIGHT, BACK 3/4)
    # Tightly centered on head + neck + upper shoulders
    head_center = Vector((0.0, 0.01, 0.80))
    head_radius = 0.21
    res = 512
    views_tere = [
        ("TERE RAW LEFT", (-1.0, 0.0, 0.02)),
        ("TERE RAW RIGHT", (1.0, 0.0, 0.02)),
        ("TERE RAW BACK3/4", (0.72, 0.69, 0.08)),
    ]
    views_narda = [
        ("NARDA REF LEFT", (-1.0, 0.0, 0.02)),
        ("NARDA REF RIGHT", (1.0, 0.0, 0.02)),
        ("NARDA REF BACK3/4", (0.72, 0.69, 0.08)),
    ]

    with tempfile.TemporaryDirectory() as tmp_dir:
        pl._setup_studio_render(bpy.context.scene, res)
        tere_tiles = _render_closeup_row(mesh_ob, views_tere, res, tmp_dir, "tere", head_center, head_radius)

        # ---- 2. Load C01_Narda for 1:1 nape profile comparison ----
        pl.clear_scene_live()
        if os.path.isfile(NARDA_BLEND):
            loaded_n = pl._append_blend_objects(NARDA_BLEND)
            narda_mesh = next(o for o in loaded_n if o.type == "MESH")
            narda_arm = next((o for o in loaded_n if o.type == "ARMATURE"), None)
            narda_src = NARDA_BLEND
        else:
            narda_mesh, narda_arm = pl.import_fresh_fbx(NARDA_FBX, clear_scene=True)
            _normalize_in_memory(narda_mesh, narda_arm)
            narda_src = NARDA_FBX

        narda_bc = pl._detect_basecolor_path(narda_mesh)
        narda_nape = _measure_nape_profile(narda_mesh, bc_path=narda_bc)
        pl._setup_studio_render(bpy.context.scene, res)
        narda_tiles = _render_closeup_row(narda_mesh, views_narda, res, tmp_dir, "narda", head_center, head_radius)

    saved_png = pl._save_contact_sheet(tere_tiles + narda_tiles, cols=3, rows=2, out_png=OUT_NAPE_PNG)

    # Restore C10_Tere live in viewport for visual inspection
    mesh_ob2, arm_ob2 = pl.import_fresh_fbx(TERE_FBX, clear_scene=True)
    _normalize_in_memory(mesh_ob2, arm_ob2)
    pl.frame_live_viewport(obs=[mesh_ob2, arm_ob2], shading="MATERIAL", show_xray=False)

    payload = {
        "ok": True,
        "xform": xform_info,
        "hygiene_before": hygiene,
        "bone_count": len(bones_list),
        "bones": bones_list,
        "vgroup_count": len(vgroups_out),
        "weighted_vgroup_count": sum(1 for v in vgroups_out if v["verts"] > 0),
        "vgroups": vgroups_out,
        "islands": islands,
        "tere_nape": tere_nape,
        "narda_src": narda_src,
        "narda_nape": narda_nape,
        "nape_sheet_png": saved_png,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    summary = {
        "ok": True,
        "inspect_json": OUT_JSON,
        "nape_sheet_png": saved_png,
        "bone_count": len(bones_list),
        "weighted_vgroups": payload["weighted_vgroup_count"],
        "islands": len(islands),
        "height": xform_info["height"],
        "tere_hair_summary": tere_nape["hair_summary"],
    }
    print("@@C10_INSPECT_DONE@@", json.dumps(summary, indent=2))


main()
