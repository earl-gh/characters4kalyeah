"""Shared Blender 5.3 LIVE MCP & script cleanup, UE5 skeleton, 2K PBR texture, and QA library.

Workspace: c:\\Users\\Jnorlynne\\Downloads\\characters
Target: Blender 5.3.x LIVE MCP (`execute_blender_code`) — safe for open Blender windows
        (NEVER calls read_factory_settings or open_mainfile, preserving UI, viewport & MCP!).

Public API:
  - clear_scene_live() -> None
  - import_fresh_fbx(fbx_path, clear_scene=True) -> (mesh_ob, arm_ob)
  - load_template_armature(name='Armature', template_blend=CANONICAL_TEMPLATE_BLEND) -> arm_ob
  - measure_mesh_hygiene(mesh_ob) -> dict
  - clean_mesh_nondestructive(mesh_ob) -> dict
  - clean_weights_data_api(mesh_ob, limit=4, min_w=0.01, arm_ob=None, repair_unweighted=True) -> dict
  - snap_root_bone_to_origin(arm_ob, tail=(0.0, 0.25, 0.0)) -> dict
  - ground_and_center(mesh_ob, arm_ob=None) -> dict
  - verify_ue5_skeleton(arm_ob, canonical_json=CANONICAL_SKELETON_JSON) -> dict
  - finalize_character_scene(mesh_ob, arm_ob, cid, out_blend_path, copy=True) -> str
  - build_uniform_2k_textures(mesh_ob, cid, out_tex_dir=TEX_DIR, src_normal_path=None,
                              src_bc_path=None, src_normal_is_opengl=True) -> dict
  - apply_stress_pose(arm_ob, pose_name) -> None
  - reset_pose(arm_ob) -> None
  - frame_live_viewport(obs=None, shading='MATERIAL', show_xray=False) -> None
  - set_viewport_xray(arm_ob, mesh_ob=None, enabled=True) -> None
  - render_qa_sheet(before_fbx, after_blend, out_png, mode='compare', res=512) -> dict
  - render_xray_sheet(blend_path, out_png, res=512) -> dict
  - render_pose_sheet(blend_path, out_png, res=512) -> dict
"""

from __future__ import annotations

import json
import math
import os
import tempfile
import time
from typing import Dict, List, Optional, Tuple

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
TEX_DIR = os.path.join(WORKSPACE, "export_ue5", "Textures")
CANONICAL_SKELETON_JSON = os.path.join(CLEAN_DIR, "_ue5_canonical_skeleton.json")
CANONICAL_TEMPLATE_BLEND = os.path.join(CLEAN_DIR, "_ue5_template.blend")


# ---------------------------------------------------------------------------
# Internal utilities
# ---------------------------------------------------------------------------

def _ensure_object_mode() -> None:
    if bpy.context.mode != "OBJECT":
        try:
            bpy.ops.object.mode_set(mode="OBJECT")
        except Exception:
            pass


def _find_armature_for_mesh(mesh_ob: bpy.types.Object) -> Optional[bpy.types.Object]:
    for mod in mesh_ob.modifiers:
        if mod.type == "ARMATURE" and mod.object and mod.object.type == "ARMATURE":
            return mod.object
    if mesh_ob.parent and mesh_ob.parent.type == "ARMATURE":
        return mesh_ob.parent
    return None


def _world_bbox(objs: List[bpy.types.Object]) -> Tuple[Vector, Vector]:
    bpy.context.view_layer.update()
    pts: List[Vector] = []
    for ob in objs:
        if ob.type == "MESH" and ob.data and len(ob.data.vertices) > 0:
            mw = ob.matrix_world
            # Use actual mesh vertices for accurate grounding/centering
            verts = ob.data.vertices
            co = np.empty(len(verts) * 3, dtype=np.float32)
            verts.foreach_get("co", co)
            co = co.reshape(-1, 3)
            m_np = np.array(mw, dtype=np.float64)
            w_co = co @ m_np[:3, :3].T + m_np[:3, 3]
            pts.append(Vector(w_co.min(axis=0).tolist()))
            pts.append(Vector(w_co.max(axis=0).tolist()))
        else:
            for c in ob.bound_box:
                pts.append(ob.matrix_world @ Vector(c))
    if not pts:
        return Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0))
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def _configure_cycles_cuda(scene: bpy.types.Scene) -> str:
    """Enable Cycles CUDA GPU baking (avoid OptiX AO hangs); fallback safely to CPU."""
    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        cuda_devs = [d for d in prefs.devices if d.type == "CUDA"]
        if cuda_devs:
            for d in prefs.devices:
                d.use = (d.type == "CUDA")
            scene.cycles.device = "GPU"
            return "CUDA"
    except Exception:
        pass
    scene.cycles.device = "CPU"
    return "CPU"


def _set_png_output(scene: bpy.types.Scene) -> None:
    img_set = scene.render.image_settings
    if hasattr(img_set, "media_type"):
        img_set.media_type = "IMAGE"
    img_set.file_format = "PNG"
    img_set.color_mode = "RGBA"
    img_set.color_depth = "8"
    img_set.compression = 15


# ---------------------------------------------------------------------------
# 1. Import
# ---------------------------------------------------------------------------

def _purge_orphans() -> None:
    """Purge orphaned datablocks safely in both live Blender MCP and headless mode."""
    for _ in range(3):
        if hasattr(bpy.data, "orphans_purge"):
            bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        else:
            try:
                bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
            except Exception:
                break


def clear_scene_live() -> None:
    """Clear all objects, child collections, and orphan datablocks WITHOUT resetting UI/MCP/prefs."""
    _ensure_object_mode()
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    _purge_orphans()
    bpy.context.view_layer.update()


def _append_blend_objects(blend_path: str) -> List[bpy.types.Object]:
    """Append all objects from `blend_path` into the active scene cleanly (never calls open_mainfile)."""
    abs_blend = os.path.abspath(blend_path)
    if not os.path.isfile(abs_blend):
        raise FileNotFoundError(f"Blend file not found: {abs_blend}")
    with bpy.data.libraries.load(abs_blend, link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)
    scene = bpy.context.scene
    linked: List[bpy.types.Object] = []
    for ob in data_to.objects:
        if ob is not None:
            scene.collection.objects.link(ob)
            linked.append(ob)
    bpy.context.view_layer.update()
    return linked


def load_template_armature(
    name: str = "Armature",
    template_blend: str = CANONICAL_TEMPLATE_BLEND,
) -> bpy.types.Object:
    """Append a fresh copy of the canonical 80-bone UE5 Armature from `_ue5_template.blend`."""
    _ensure_object_mode()
    loaded = _append_blend_objects(template_blend)
    arms = [o for o in loaded if o.type == "ARMATURE"]
    for o in loaded:
        if o not in arms:
            bpy.data.objects.remove(o, do_unlink=True)
    if not arms:
        raise RuntimeError(f"No ARMATURE found in template {template_blend}")
    arm_ob = arms[0]
    arm_ob.name = name
    arm_ob.data.name = name
    arm_ob.data.display_type = "STICK"
    arm_ob.show_in_front = True
    arm_ob.location = (0.0, 0.0, 0.0)
    arm_ob.rotation_euler = (0.0, 0.0, 0.0)
    arm_ob.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()
    return arm_ob


def import_fresh_fbx(
    fbx_path: str,
    clear_scene: bool = True,
) -> Tuple[bpy.types.Object, Optional[bpy.types.Object]]:
    """Import an untouched original FBX via wm.fbx_import(mtl_name_collision_mode='MAKE_UNIQUE').

    Uses live-safe `clear_scene_live()` when `clear_scene=True` (never resets Blender UI/MCP!).
    Returns (mesh_ob, arm_ob), where arm_ob is None for static unrigged FBXs.
    """
    abs_path = os.path.abspath(fbx_path)
    if not os.path.isfile(abs_path):
        raise FileNotFoundError(f"FBX not found: {abs_path}")

    if clear_scene:
        clear_scene_live()
    else:
        _ensure_object_mode()

    before = set(bpy.data.objects)
    res = bpy.ops.wm.fbx_import(
        filepath=abs_path,
        mtl_name_collision_mode="MAKE_UNIQUE",
    )
    if res != {"FINISHED"}:
        raise RuntimeError(f"wm.fbx_import failed ({res}) on {abs_path}")

    bpy.context.view_layer.update()
    created = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in created if o.type == "MESH"]
    arms = [o for o in created if o.type == "ARMATURE"]

    if not meshes:
        raise RuntimeError(f"No MESH object imported from {abs_path}")

    # Pick main mesh (largest vertex count if multiple ever appeared)
    mesh_ob = max(meshes, key=lambda o: len(o.data.vertices))
    arm_ob = arms[0] if arms else None
    return mesh_ob, arm_ob


# ---------------------------------------------------------------------------
# 2. Non-destructive mesh hygiene
# ---------------------------------------------------------------------------

def measure_mesh_hygiene(mesh_ob: bpy.types.Object) -> Dict:
    """Measure non-manifold edges, flipped edges, degenerate faces, loose geo, islands, bbox."""
    _ensure_object_mode()
    me = mesh_ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    nm = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    bnd = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    wire = sum(1 for e in bm.edges if len(e.link_faces) == 0)
    loose_v = sum(1 for v in bm.verts if len(v.link_edges) == 0)
    degen = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
    flip_e = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    tris = sum(max(len(f.verts) - 2, 1) for f in bm.faces)

    # Connected vertex islands
    visited = set()
    islands: List[int] = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        cnt = 0
        while stack:
            cur = stack.pop()
            cnt += 1
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o.index not in visited:
                    visited.add(o.index)
                    stack.append(o)
        islands.append(cnt)
    islands.sort(reverse=True)
    bm.free()

    lo, hi = _world_bbox([mesh_ob])
    return {
        "verts": len(me.vertices),
        "faces": len(me.polygons),
        "tris": tris,
        "nm": nm,
        "bnd": bnd,
        "wire": wire,
        "loose_verts": loose_v,
        "loose": loose_v + wire,
        "degen": degen,
        "flipE": flip_e,
        "uv_layers": len(me.uv_layers),
        "island_count": len(islands),
        "min_island_verts": islands[-1] if islands else 0,
        "bbox_min": [round(float(x), 5) for x in lo],
        "bbox_max": [round(float(x), 5) for x in hi],
        "height": round(float(hi.z - lo.z), 5),
    }


def clean_mesh_nondestructive(mesh_ob: bpy.types.Object) -> Dict:
    """Strictly non-destructive mesh hygiene (NO decimation, NO face collapse, NO island deletion).

    Steps:
      1. Delete exact duplicate faces (identical vertex set).
      2. Dissolve degenerate zero-area faces (dist=1e-4).
      3. Remove tiny interior non-manifold fins (all-nm OR nm>=1 & area<5e-5 & bnd>=1).
      4. Split remaining T-junction non-manifold edges via bmesh.ops.split_edges (0 deleted surfaces).
      5. Delete ONLY loose edges (0 faces) and loose verts (0 edges) — NEVER delete small face islands!
      6. Recalculate consistent face normals; split any remaining non-orientable flipE edges & recalc.
      7. Clear stale custom split normals and apply smooth shading via Data API.
      8. Strictly assert nm==0, flipE==0, degen==0, loose==0.
    """
    _ensure_object_mode()
    if mesh_ob.type != "MESH":
        raise TypeError(f"Expected MESH object, got {mesh_ob.type}")

    before = measure_mesh_hygiene(mesh_ob)

    bm = bmesh.new()
    bm.from_mesh(mesh_ob.data)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    # 1. Exact duplicate faces (same vertex set)
    seen = set()
    dup_faces = []
    for f in bm.faces:
        key = frozenset(v.index for v in f.verts)
        if key in seen:
            dup_faces.append(f)
        else:
            seen.add(key)
    dups_removed = len(dup_faces)
    if dup_faces:
        bmesh.ops.delete(bm, geom=dup_faces, context="FACES_ONLY")

    # 2. Dissolve degenerate zero-area faces / zero-length edges
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])

    # 3. Remove tiny interior non-manifold fins
    fins_removed = 0
    for _ in range(6):
        fins = []
        for f in bm.faces:
            nm_c = sum(1 for e in f.edges if len(e.link_faces) > 2)
            bnd_c = sum(1 for e in f.edges if len(e.link_faces) == 1)
            if nm_c == len(f.edges) or (nm_c >= 1 and f.calc_area() < 5e-5 and bnd_c >= 1):
                fins.append(f)
        if not fins:
            break
        fins_removed += len(fins)
        bmesh.ops.delete(bm, geom=fins, context="FACES_ONLY")

    # 4. Split remaining T-junction non-manifold edges (0 surfaces deleted, 0 holes)
    nm_split = 0
    for _ in range(5):
        nm_edges = [e for e in bm.edges if len(e.link_faces) > 2]
        if not nm_edges:
            break
        nm_split += len(nm_edges)
        bmesh.ops.split_edges(bm, edges=nm_edges)

    # 5. Delete ONLY loose edges (0 faces) and loose verts (0 edges)
    loose_e = [e for e in bm.edges if len(e.link_faces) == 0]
    if loose_e:
        bmesh.ops.delete(bm, geom=loose_e, context="EDGES")
    loose_v = [v for v in bm.verts if len(v.link_edges) == 0]
    if loose_v:
        bmesh.ops.delete(bm, geom=loose_v, context="VERTS")

    # 6. Recalculate consistent normals (split any non-orientable pinched edge if needed)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    flip_split = 0
    for _ in range(4):
        bad_e = [e for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous]
        if not bad_e:
            break
        flip_split += len(bad_e)
        bmesh.ops.split_edges(bm, edges=bad_e)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

    # 7. Final degenerate sliver sweep + loose sweep
    degen_f = [f for f in bm.faces if f.calc_area() < 1e-8]
    if degen_f:
        bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
        degen_f = [f for f in bm.faces if f.calc_area() < 1e-8]
        if degen_f:
            bmesh.ops.delete(bm, geom=degen_f, context="FACES_ONLY")
    loose_e = [e for e in bm.edges if len(e.link_faces) == 0]
    if loose_e:
        bmesh.ops.delete(bm, geom=loose_e, context="EDGES")
    loose_v = [v for v in bm.verts if len(v.link_edges) == 0]
    if loose_v:
        bmesh.ops.delete(bm, geom=loose_v, context="VERTS")

    bm.to_mesh(mesh_ob.data)
    bm.free()
    mesh_ob.data.update()

    # Clear stale custom split normals so fixed face normals govern smooth shading cleanly
    if getattr(mesh_ob.data, "has_custom_normals", False):
        try:
            with bpy.context.temp_override(
                object=mesh_ob,
                active_object=mesh_ob,
                selected_objects=[mesh_ob],
                selected_editable_objects=[mesh_ob],
            ):
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception:
            pass

    # Smooth shading via Data API (no operator dependency)
    n_polys = len(mesh_ob.data.polygons)
    if n_polys > 0:
        mesh_ob.data.polygons.foreach_set("use_smooth", [True] * n_polys)
    mesh_ob.data.update()

    after = measure_mesh_hygiene(mesh_ob)
    if not (after["nm"] == 0 and after["flipE"] == 0 and after["degen"] == 0 and after["loose"] == 0):
        raise RuntimeError(
            f"clean_mesh_nondestructive failed hygiene check on {mesh_ob.name}: {after}"
        )

    return {
        "before": before,
        "after": after,
        "dups_removed": dups_removed,
        "fins_removed": fins_removed,
        "nm_split": nm_split,
        "flip_split": flip_split,
    }


# ---------------------------------------------------------------------------
# 3. Pure bpy.data weight cleaner
# ---------------------------------------------------------------------------

def clean_weights_data_api(
    mesh_ob: bpy.types.Object,
    limit: int = 4,
    min_w: float = 0.01,
    arm_ob: Optional[bpy.types.Object] = None,
    repair_unweighted: bool = True,
) -> Dict:
    """Pure bpy.data vertex weight cleaner (avoids operator DeformGroup bugs).

    - Strips any weight on 'root' and removes 'root' vertex group.
    - Removes orphan vertex groups not matching armature deform bones (if armature exists).
    - Removes weights < min_w while keeping >= 1 weight per vertex.
    - Keeps top `limit` influences per vertex and normalizes sum strictly to 1.0.
    - If `repair_unweighted=True`, repairs any unweighted vertex via nearest weighted vertex (KDTree).
    - Asserts 0 unweighted verts, <= limit influences, 0 root weights, 0 orphan groups, normalized.
    """
    _ensure_object_mode()
    if arm_ob is None:
        arm_ob = _find_armature_for_mesh(mesh_ob)

    valid_bone_names = None
    if arm_ob is not None and arm_ob.type == "ARMATURE":
        valid_bone_names = {b.name for b in arm_ob.data.bones if b.name != "root"}

    # Remove 'root' group and orphan groups first (pure data API)
    removed_groups: List[str] = []
    for vg in list(mesh_ob.vertex_groups):
        if vg.name == "root" or (valid_bone_names is not None and vg.name not in valid_bone_names):
            removed_groups.append(vg.name)
            mesh_ob.vertex_groups.remove(vg)

    me = mesh_ob.data
    n_verts = len(me.vertices)
    if n_verts == 0:
        return {"verts": 0, "unweighted": 0, "root_weights": 0, "max_influences": 0}

    # Build map from valid group index -> VertexGroup
    vgroups_by_idx = {vg.index: vg for vg in mesh_ob.vertex_groups}

    # Read raw weights per vertex
    per_vert_weights: List[List[Tuple[int, float]]] = []
    weighted_indices: List[int] = []
    unweighted_indices: List[int] = []

    for v in me.vertices:
        raw = [(g.group, float(g.weight)) for g in v.groups if g.group in vgroups_by_idx and g.weight > 0.0]
        if not raw:
            per_vert_weights.append([])
            unweighted_indices.append(v.index)
            continue

        raw.sort(key=lambda pair: pair[1], reverse=True)
        kept = [(gi, w) for gi, w in raw if w >= min_w]
        if not kept:
            kept = [raw[0]]  # keep strongest weight so vertex never becomes unweighted
        kept = kept[:limit]
        s = sum(w for _, w in kept)
        normed = [(gi, w / s) for gi, w in kept]
        per_vert_weights.append(normed)
        weighted_indices.append(v.index)

    repaired_unweighted = 0
    if unweighted_indices:
        if not repair_unweighted:
            raise RuntimeError(
                f"{mesh_ob.name} has {len(unweighted_indices)} unweighted vertices (repair_unweighted=False)"
            )
        if not weighted_indices:
            raise RuntimeError(
                f"{mesh_ob.name} has 0 weighted vertices across the entire mesh — cannot normalize!"
            )
        kd = KDTree(len(weighted_indices))
        for k_i, v_idx in enumerate(weighted_indices):
            kd.insert(me.vertices[v_idx].co, k_i)
        kd.balance()
        for v_idx in unweighted_indices:
            _, k_i, _ = kd.find(me.vertices[v_idx].co)
            src_v = weighted_indices[k_i]
            per_vert_weights[v_idx] = list(per_vert_weights[src_v])
            repaired_unweighted += 1

    # Clear all vertex weights and write back cleanly via pure data API
    all_idx = list(range(n_verts))
    for vg in mesh_ob.vertex_groups:
        vg.remove(all_idx)

    # Batch by group index
    group_assignments: Dict[int, List[Tuple[int, float]]] = {}
    for v_idx, pairs in enumerate(per_vert_weights):
        for gi, w in pairs:
            group_assignments.setdefault(gi, []).append((v_idx, w))

    for gi, items in group_assignments.items():
        vg = vgroups_by_idx[gi]
        for v_idx, w in items:
            vg.add((v_idx,), w, "REPLACE")

    me.update()

    # Final strict verification pass directly from mesh.vertices
    verify_unweighted = 0
    verify_max_inf = 0
    verify_max_sum_err = 0.0
    verify_root_w = 0
    root_idx = mesh_ob.vertex_groups["root"].index if "root" in mesh_ob.vertex_groups else -1

    for v in me.vertices:
        gs = [(g.group, g.weight) for g in v.groups if g.weight > 1e-7]
        if not gs:
            verify_unweighted += 1
            continue
        if len(gs) > verify_max_inf:
            verify_max_inf = len(gs)
        if any(gi == root_idx for gi, _ in gs):
            verify_root_w += 1
        err = abs(sum(w for _, w in gs) - 1.0)
        if err > verify_max_sum_err:
            verify_max_sum_err = err

    orphan_after = 0
    if valid_bone_names is not None:
        orphan_after = sum(1 for vg in mesh_ob.vertex_groups if vg.name not in valid_bone_names)

    if verify_unweighted != 0 or verify_max_inf > limit or verify_root_w != 0 or verify_max_sum_err > 1e-3 or orphan_after != 0:
        raise RuntimeError(
            f"Weight verification failed on {mesh_ob.name}: unw={verify_unweighted}, "
            f"max_inf={verify_max_inf}, root_w={verify_root_w}, sum_err={verify_max_sum_err:.5f}, orphan={orphan_after}"
        )

    return {
        "verts": n_verts,
        "vgroups": len(mesh_ob.vertex_groups),
        "removed_groups": removed_groups,
        "repaired_unweighted": repaired_unweighted,
        "unweighted": verify_unweighted,
        "max_influences": verify_max_inf,
        "root_weights": verify_root_w,
        "max_sum_err": round(verify_max_sum_err, 6),
        "orphan_groups": orphan_after,
    }


# ---------------------------------------------------------------------------
# 4. UE5 Root Bone Origin Snap & Skeleton Verification
# ---------------------------------------------------------------------------

def snap_root_bone_to_origin(
    arm_ob: bpy.types.Object,
    tail: Tuple[float, float, float] = (0.0, 0.25, 0.0),
) -> Dict:
    """Snap `root` bone head strictly to (0,0,0) and clean zero-roll tail WITHOUT moving child bones or skinned verts.

    Default tail=(0.0, 0.25, 0.0) with roll=0.0 gives an exact Identity(4) rest pose matrix in Blender
    (bone +Y along world +Y, +Z along world +Z, +X along world +X).
    """
    _ensure_object_mode()
    if arm_ob.type != "ARMATURE":
        raise TypeError(f"Expected ARMATURE object, got {arm_ob.type}")
    if "root" not in arm_ob.data.bones:
        raise KeyError(f"Armature {arm_ob.name} has no 'root' bone")

    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")

    ebones = arm_ob.data.edit_bones
    root_eb = ebones["root"]
    head_before = [round(float(x), 6) for x in root_eb.head]
    tail_before = [round(float(x), 6) for x in root_eb.tail]

    # Cache direct children exact rest geometry and detach temporarily
    saved_children = []
    for child in list(root_eb.children):
        saved_children.append((
            child.name,
            child.head.copy(),
            child.tail.copy(),
            float(child.roll),
        ))
        child.use_connect = False
        child.parent = None

    # Snap root cleanly to world origin with zero roll
    root_eb.head = Vector((0.0, 0.0, 0.0))
    root_eb.tail = Vector(tail)
    root_eb.roll = 0.0

    # Re-attach direct children at exact original coordinates
    for cname, chead, ctail, croll in saved_children:
        c = ebones[cname]
        c.parent = root_eb
        c.use_connect = False
        c.head = chead
        c.tail = ctail
        c.roll = croll

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    # Verify zero drift on children and exact origin on root
    rb = arm_ob.data.bones["root"]
    if rb.head_local.length > 1e-6:
        raise RuntimeError(f"root.head_local failed to snap to origin: {rb.head_local}")

    max_child_drift = 0.0
    for cname, chead, ctail, _ in saved_children:
        cb = arm_ob.data.bones[cname]
        d_h = (cb.head_local - chead).length
        d_t = (cb.tail_local - ctail).length
        max_child_drift = max(max_child_drift, d_h, d_t)
    if max_child_drift > 1e-5:
        raise RuntimeError(f"Child bone drifted by {max_child_drift:.6f} during snap_root_bone_to_origin!")

    return {
        "root_head_before": head_before,
        "root_tail_before": tail_before,
        "root_head_after": [round(float(x), 6) for x in rb.head_local],
        "root_tail_after": [round(float(x), 6) for x in rb.tail_local],
        "children_preserved": [c[0] for c in saved_children],
        "max_child_drift": round(float(max_child_drift), 7),
    }


def ground_and_center(
    mesh_ob: bpy.types.Object,
    arm_ob: Optional[bpy.types.Object] = None,
) -> Dict:
    """Apply transforms cleanly, center X/Y at 0, ground strictly at Z=0, keep scale=(1,1,1) rot=(0,0,0).

    Works for both static meshes (e.g. 90-deg X imported Tripo FBXs) and rigged UE5 characters
    (shifts mesh + non-root bones together if needed, then snaps root to (0,0,0)).
    """
    _ensure_object_mode()
    if arm_ob is None:
        # Static mesh: apply rotation & scale first, then center X/Y and ground Z=0 in mesh data
        bpy.ops.object.select_all(action="DESELECT")
        mesh_ob.select_set(True)
        bpy.context.view_layer.objects.active = mesh_ob
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.context.view_layer.update()

        lo, hi = _world_bbox([mesh_ob])
        offset = Vector((-0.5 * (lo.x + hi.x), -0.5 * (lo.y + hi.y), -lo.z))
        if offset.length > 1e-6:
            me = mesh_ob.data
            for v in me.vertices:
                v.co += offset
            me.update()
        mesh_ob.location = (0.0, 0.0, 0.0)
        mesh_ob.rotation_euler = (0.0, 0.0, 0.0)
        mesh_ob.scale = (1.0, 1.0, 1.0)
        bpy.context.view_layer.update()
        lo2, hi2 = _world_bbox([mesh_ob])
        return {
            "offset_applied": [round(float(x), 6) for x in offset],
            "bbox_min": [round(float(x), 5) for x in lo2],
            "bbox_max": [round(float(x), 5) for x in hi2],
        }

    # Rigged character: ensure identity object transforms and shift mesh + non-root bones together
    arm_ob.location = (0.0, 0.0, 0.0)
    arm_ob.rotation_euler = (0.0, 0.0, 0.0)
    arm_ob.scale = (1.0, 1.0, 1.0)
    mesh_ob.location = (0.0, 0.0, 0.0)
    mesh_ob.rotation_euler = (0.0, 0.0, 0.0)
    mesh_ob.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()

    lo, hi = _world_bbox([mesh_ob])
    offset = Vector((-0.5 * (lo.x + hi.x), -0.5 * (lo.y + hi.y), -lo.z))
    max_bone_drift = 0.0

    bpy.ops.object.select_all(action="DESELECT")
    arm_ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    ebones = arm_ob.data.edit_bones

    if offset.length > 1e-6:
        # Shift mesh vertices cleanly in mesh data
        me = mesh_ob.data
        for v in me.vertices:
            v.co += offset
        me.update()

        # 3-pass use_connect-safe bone shift (prevents double-shifting connected child heads!)
        saved_bones = []
        for eb in ebones:
            eb.use_deform = True
            if eb.name == "root":
                continue
            saved_bones.append((
                eb.name,
                eb.head.copy(),
                eb.tail.copy(),
                float(eb.roll),
                bool(eb.use_connect),
            ))
            eb.use_connect = False

        for bname, h0, t0, r0, _ in saved_bones:
            eb = ebones[bname]
            eb.head = h0 + offset
            eb.tail = t0 + offset
            eb.roll = r0

        for bname, _, _, _, conn0 in saved_bones:
            ebones[bname].use_connect = conn0

        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.context.view_layer.update()

        # Verify zero drift on every shifted bone
        for bname, h0, t0, _, _ in saved_bones:
            b = arm_ob.data.bones[bname]
            dh = (b.head_local - (h0 + offset)).length
            dt = (b.tail_local - (t0 + offset)).length
            max_bone_drift = max(max_bone_drift, dh, dt)
        if max_bone_drift > 1e-5:
            raise RuntimeError(f"Bone shift drift {max_bone_drift:.6f} > 1e-5 in ground_and_center!")
    else:
        for eb in ebones:
            eb.use_deform = True
        bpy.ops.object.mode_set(mode="OBJECT")

    if "root" in arm_ob.data.bones:
        snap_root_bone_to_origin(arm_ob)

    bpy.context.view_layer.update()
    lo2, hi2 = _world_bbox([mesh_ob])
    return {
        "offset_applied": [round(float(x), 6) for x in offset],
        "max_bone_drift": round(float(max_bone_drift), 7),
        "bbox_min": [round(float(x), 5) for x in lo2],
        "bbox_max": [round(float(x), 5) for x in hi2],
    }


def verify_ue5_skeleton(
    arm_ob: bpy.types.Object,
    canonical_json: str = CANONICAL_SKELETON_JSON,
) -> Dict:
    """Verify exact 80-bone UE5 parity against _ue5_canonical_skeleton.json."""
    _ensure_object_mode()
    with open(canonical_json, "r", encoding="utf-8") as f:
        canon = json.load(f)

    canon_parents: Dict[str, Optional[str]] = canon["parent_map"]
    bones = arm_ob.data.bones
    cur_parents = {b.name: (b.parent.name if b.parent else None) for b in bones}

    missing = sorted(set(canon_parents) - set(cur_parents))
    extra = sorted(set(cur_parents) - set(canon_parents))
    parent_diffs = {
        k: {"expected": canon_parents[k], "actual": cur_parents[k]}
        for k in sorted(set(canon_parents) & set(cur_parents))
        if canon_parents[k] != cur_parents[k]
    }
    zero_len = [b.name for b in bones if b.length < 1e-5]
    non_deform = [b.name for b in bones if not b.use_deform]
    root_head = list(bones["root"].head_local) if "root" in bones else None
    root_err = float(bones["root"].head_local.length) if "root" in bones else 999.0

    ok = (
        len(bones) == canon["bone_count"]
        and not missing
        and not extra
        and not parent_diffs
        and not zero_len
        and root_err < 1e-4
    )
    return {
        "ok": ok,
        "bone_count": len(bones),
        "expected_count": canon["bone_count"],
        "missing": missing,
        "extra": extra,
        "parent_diffs": parent_diffs,
        "zero_length_bones": zero_len,
        "non_deform_bones": non_deform,
        "root_head": [round(float(x), 6) for x in root_head] if root_head else None,
        "root_origin_err": round(root_err, 6),
    }


def finalize_character_scene(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    cid: str,
    out_blend_path: str,
    copy: bool = True,
) -> str:
    """Organize into clean standalone collection `<cid>` with `<cid>_Armature` (STICK) + `<cid>` mesh, purge orphans, save."""
    _ensure_object_mode()
    scene = bpy.context.scene

    # Clean names
    arm_ob.name = f"{cid}_Armature"
    arm_ob.data.name = f"{cid}_Armature"
    arm_ob.data.display_type = "STICK"
    arm_ob.show_in_front = True

    mesh_ob.name = cid
    mesh_ob.data.name = cid

    # Ensure clean parenting + single Armature modifier
    mesh_ob.parent = arm_ob
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
    arm_mods = [m for m in mesh_ob.modifiers if m.type == "ARMATURE"]
    if not arm_mods:
        mod = mesh_ob.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_ob
    else:
        arm_mods[0].object = arm_ob
        for extra_mod in arm_mods[1:]:
            mesh_ob.modifiers.remove(extra_mod)

    # Remove all other objects in scene
    keep = {arm_ob, mesh_ob}
    for ob in list(bpy.data.objects):
        if ob not in keep:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Create single clean collection `<cid>`
    col = bpy.data.collections.get(cid)
    if col is None:
        col = bpy.data.collections.new(cid)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)

    for ob in (arm_ob, mesh_ob):
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)

    # Remove unused collections
    for c in list(bpy.data.collections):
        if c != col:
            bpy.data.collections.remove(c)

    # Purge orphan datablocks (pure Data API, live-safe)
    _purge_orphans()

    out_abs = os.path.abspath(out_blend_path)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs, copy=copy)
    return out_abs


# ---------------------------------------------------------------------------
# 5. Uniform 2K PNG PBR Textures + Material Wiring
# ---------------------------------------------------------------------------

def _detect_basecolor_path(mesh_ob: bpy.types.Object) -> Optional[str]:
    """Find source Base Color image file path from mesh's existing material(s)."""
    candidates: List[str] = []
    for sl in mesh_ob.material_slots:
        mat = sl.material
        if not mat or not mat.node_tree:
            continue
        nt = mat.node_tree
        # Priority 1: image linked directly/indirectly into Principled Base Color
        for n in nt.nodes:
            if n.type == "BSDF_PRINCIPLED":
                bc_in = n.inputs.get("Base Color")
                if bc_in and bc_in.is_linked:
                    src = bc_in.links[0].from_node
                    if src.type == "TEX_IMAGE" and src.image and src.image.filepath:
                        p = bpy.path.abspath(src.image.filepath)
                        if os.path.isfile(p):
                            return p
        # Priority 2: any TEX_IMAGE not named normal/rough/metal
        for n in nt.nodes:
            if n.type == "TEX_IMAGE" and n.image and n.image.filepath:
                p = bpy.path.abspath(n.image.filepath)
                low = os.path.basename(p).lower()
                if os.path.isfile(p) and "normal" not in low and "_n." not in low:
                    candidates.append(p)
    return candidates[0] if candidates else None


def _save_noncolor_array_png(arr_rgba: np.ndarray, out_path: str, name: str) -> None:
    """Write float32 [H, W, 4] linear data into a lossless 8-bit Non-Color PNG without sRGB corruption."""
    h, w, c = arr_rgba.shape
    assert c == 4, f"Expected RGBA array, got {arr_rgba.shape}"
    im = bpy.data.images.new(name, width=w, height=h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.ascontiguousarray(arr_rgba, dtype=np.float32).ravel())
    im.file_format = "PNG"
    im.filepath_raw = out_path
    im.save()
    bpy.data.images.remove(im)


def _bilinear_upscale_rgba(arr: np.ndarray, target_h: int, target_w: int) -> np.ndarray:
    """Fast pure-numpy bilinear upscale for [H, W, 4] float32 arrays (avoids any Blender scale colorspace quirks)."""
    src_h, src_w, _ = arr.shape
    if src_h == target_h and src_w == target_w:
        return arr.astype(np.float32, copy=False)
    y = np.linspace(0.0, src_h - 1.0, target_h, dtype=np.float32)
    x = np.linspace(0.0, src_w - 1.0, target_w, dtype=np.float32)
    y0 = np.floor(y).astype(np.int32)
    x0 = np.floor(x).astype(np.int32)
    y1 = np.minimum(y0 + 1, src_h - 1)
    x1 = np.minimum(x0 + 1, src_w - 1)
    wy = (y - y0)[:, None, None]
    wx = (x - x0)[None, :, None]
    top = arr[y0][:, x0] * (1.0 - wx) + arr[y0][:, x1] * wx
    bot = arr[y1][:, x0] * (1.0 - wx) + arr[y1][:, x1] * wx
    return (top * (1.0 - wy) + bot * wy).astype(np.float32)


def build_uniform_2k_textures(
    mesh_ob: bpy.types.Object,
    cid: str,
    out_tex_dir: str = TEX_DIR,
    src_normal_path: Optional[str] = None,
    src_bc_path: Optional[str] = None,
    src_normal_is_opengl: bool = True,
) -> Dict:
    """Build uniform 2048x2048 lossless PNG textures (BC, N, ORM) and wire uniform UE5 material M_<cid>.

    Outputs:
      - T_<cid>_BC.png  (2048x2048 sRGB PNG cleanly scaled from original basecolor)
      - T_<cid>_N.png   (2048x2048 Non-Color DirectX Y- PNG: neutral (0.5,0.5,1.0) or converted src_normal_path)
      - T_<cid>_ORM.png (2048x2048 Non-Color PNG: R=AO, G=Roughness 0.85..0.92, B=Metallic=0.0)
      - Wires M_<cid> cleanly on mesh_ob as single material slot.
    """
    _ensure_object_mode()
    out_dir_abs = os.path.abspath(out_tex_dir)
    os.makedirs(out_dir_abs, exist_ok=True)

    bc_out = os.path.join(out_dir_abs, f"T_{cid}_BC.png")
    n_out = os.path.join(out_dir_abs, f"T_{cid}_N.png")
    orm_out = os.path.join(out_dir_abs, f"T_{cid}_ORM.png")

    # ---- 1. BaseColor: T_<cid>_BC.png (2048x2048 sRGB PNG) ----
    bc_src = os.path.abspath(src_bc_path) if src_bc_path else _detect_basecolor_path(mesh_ob)
    if not bc_src or not os.path.isfile(bc_src):
        raise FileNotFoundError(f"Could not locate source BaseColor image for {cid} (got {bc_src!r})")

    # Blender 5.3 rule: NEVER change colorspace_settings after scale() before save()!
    im_bc = bpy.data.images.load(bc_src, check_existing=False)
    im_bc.colorspace_settings.name = "sRGB"
    _ = float(im_bc.pixels[0])  # force load buffer before scaling
    src_bc_size = list(im_bc.size)
    if tuple(im_bc.size) != (2048, 2048):
        im_bc.scale(2048, 2048)
    bc_check = np.empty(2048 * 2048 * 4, dtype=np.float32)
    im_bc.pixels.foreach_get(bc_check)
    if float(bc_check.max()) < 0.05 or float(bc_check.std()) < 0.005:
        bpy.data.images.remove(im_bc)
        raise RuntimeError(f"T_{cid}_BC buffer appears blank/corrupt after scaling!")
    im_bc.file_format = "PNG"
    im_bc.filepath_raw = bc_out
    im_bc.save()
    bpy.data.images.remove(im_bc)

    # ---- 2. Normal Map: T_<cid>_N.png (2048x2048 Non-Color DirectX Y- PNG) ----
    if src_normal_path is None:
        n_arr = np.empty((2048, 2048, 4), dtype=np.float32)
        n_arr[:, :, 0] = 0.5
        n_arr[:, :, 1] = 0.5
        n_arr[:, :, 2] = 1.0
        n_arr[:, :, 3] = 1.0
        _save_noncolor_array_png(n_arr, n_out, f"_TMP_{cid}_N")
        normal_mode = "neutral_dx"
    else:
        n_src_abs = os.path.abspath(src_normal_path)
        if not os.path.isfile(n_src_abs):
            raise FileNotFoundError(f"src_normal_path not found: {n_src_abs}")
        im_n_src = bpy.data.images.load(n_src_abs, check_existing=False)
        im_n_src.colorspace_settings.name = "Non-Color"
        _ = float(im_n_src.pixels[0])
        if tuple(im_n_src.size) != (2048, 2048):
            im_n_src.scale(2048, 2048)
        npx = np.empty(2048 * 2048 * 4, dtype=np.float32)
        im_n_src.pixels.foreach_get(npx)
        bpy.data.images.remove(im_n_src)
        npx = npx.reshape(2048, 2048, 4)

        # Convert OpenGL Y+ -> DirectX Y- (UE5 native tangent-space normal polarity)
        if src_normal_is_opengl:
            npx[:, :, 1] = 1.0 - npx[:, :, 1]

        # Re-normalize tangent normals safely after JPEG decode + resize
        nx = npx[:, :, 0] * 2.0 - 1.0
        ny = npx[:, :, 1] * 2.0 - 1.0
        nz = np.maximum(npx[:, :, 2] * 2.0 - 1.0, 0.05)
        inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
        npx[:, :, 0] = np.clip((nx * inv_len) * 0.5 + 0.5, 0.0, 1.0)
        npx[:, :, 1] = np.clip((ny * inv_len) * 0.5 + 0.5, 0.0, 1.0)
        npx[:, :, 2] = np.clip((nz * inv_len) * 0.5 + 0.5, 0.0, 1.0)
        npx[:, :, 3] = 1.0
        _save_noncolor_array_png(npx, n_out, f"_TMP_{cid}_N")
        normal_mode = "converted_gl_to_dx" if src_normal_is_opengl else "converted_dx"

    # ---- 3. ORM Map: T_<cid>_ORM.png via Native Cycles AO Bake (CUDA, fallback CPU) ----
    sc = bpy.context.scene
    saved_engine = sc.render.engine
    saved_device = sc.cycles.device
    saved_samples = sc.cycles.samples
    saved_denoise = sc.cycles.use_denoising
    saved_adaptive = sc.cycles.use_adaptive_sampling
    saved_margin = sc.render.bake.margin
    saved_margin_type = sc.render.bake.margin_type
    saved_s2a = sc.render.bake.use_selected_to_active
    saved_clear = sc.render.bake.use_clear
    saved_target = sc.render.bake.target
    saved_hide = {o: o.hide_render for o in bpy.data.objects}
    saved_mats = [sl.material for sl in mesh_ob.material_slots]

    ao_img = None
    tmp_mat = None
    bake_device = "UNKNOWN"
    t0 = time.time()
    try:
        # Hide all other objects during AO bake so only self-occlusion is baked
        for o in bpy.data.objects:
            o.hide_render = (o != mesh_ob)
        mesh_ob.hide_viewport = False
        mesh_ob.hide_render = False

        bake_device = _configure_cycles_cuda(sc)
        sc.cycles.samples = 16
        sc.cycles.use_denoising = False
        sc.cycles.use_adaptive_sampling = False
        sc.render.bake.margin = 12
        sc.render.bake.margin_type = "EXTEND"
        sc.render.bake.use_selected_to_active = False
        sc.render.bake.use_clear = True
        sc.render.bake.target = "IMAGE_TEXTURES"

        ao_img = bpy.data.images.new(f"_TMP_AO_{cid}", 1024, 1024, alpha=True, float_buffer=True)
        ao_img.colorspace_settings.name = "Non-Color"

        tmp_mat = bpy.data.materials.new(f"_TMP_AO_MAT_{cid}")
        nt = tmp_mat.node_tree
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = ao_img
        nt.nodes.active = tex_node
        tex_node.select = True

        mesh_ob.data.materials.clear()
        mesh_ob.data.materials.append(tmp_mat)

        bpy.ops.object.select_all(action="DESELECT")
        mesh_ob.select_set(True)
        bpy.context.view_layer.objects.active = mesh_ob

        try:
            res = bpy.ops.object.bake(type="AO")
        except Exception:
            if bake_device != "CPU":
                sc.cycles.device = "CPU"
                bake_device = "CPU_FALLBACK"
                res = bpy.ops.object.bake(type="AO")
            else:
                raise
        if res != {"FINISHED"}:
            raise RuntimeError(f"Cycles native AO bake failed ({res}) on {cid}")

        ao_px = np.empty(1024 * 1024 * 4, dtype=np.float32)
        ao_img.pixels.foreach_get(ao_px)
        ao_px = ao_px.reshape(1024, 1024, 4)
        ao_raw = ao_px[:, :, 0]
        ao_alpha = ao_px[:, :, 3]
    finally:
        # Restore scene & clean temp AO assets
        mesh_ob.data.materials.clear()
        for m in saved_mats:
            mesh_ob.data.materials.append(m)
        if tmp_mat is not None:
            bpy.data.materials.remove(tmp_mat)
        if ao_img is not None:
            bpy.data.images.remove(ao_img)
        for o, h in saved_hide.items():
            if o.name in bpy.data.objects:
                o.hide_render = h
        sc.render.engine = saved_engine
        sc.cycles.device = saved_device
        sc.cycles.samples = saved_samples
        sc.cycles.use_denoising = saved_denoise
        sc.cycles.use_adaptive_sampling = saved_adaptive
        sc.render.bake.margin = saved_margin
        sc.render.bake.margin_type = saved_margin_type
        sc.render.bake.use_selected_to_active = saved_s2a
        sc.render.bake.use_clear = saved_clear
        sc.render.bake.target = saved_target

    bake_sec = time.time() - t0

    # Validate baked AO on UV pixels (alpha > 0.5) AND full map
    uv_mask = ao_alpha > 0.5
    if int(uv_mask.sum()) < 1000:
        raise RuntimeError(f"AO bake produced <1000 UV pixels on {cid} — check UVs!")
    ao_uv = ao_raw[uv_mask]
    ao_uv_mean = float(ao_uv.mean())
    ao_uv_std = float(ao_uv.std())

    # Fill ONLY unbaked empty gutter (outside 12px margin) with surface AO mean to avoid dark mip bleeding
    ao = ao_raw.copy()
    ao[~uv_mask] = ao_uv_mean

    ao_mean = float(ao.mean())
    ao_std = float(ao.std())
    if not (0.40 <= ao_mean <= 0.98) or ao_std <= 0.01:
        raise RuntimeError(
            f"Baked AO validation FAILED for {cid}: mean={ao_mean:.4f} (expected 0.40..0.98), "
            f"std={ao_std:.4f} (expected >0.01), uv_mean={ao_uv_mean:.4f}, uv_std={ao_uv_std:.4f}"
        )

    # Pack ORM: R=AO (lifted stylized), G=Roughness (uniform matte 0.85..0.92), B=Metallic (0.0)
    r_ch = np.clip(ao * 0.75 + 0.25, 0.0, 1.0)
    g_ch = np.clip(0.86 + (1.0 - ao) * 0.06, 0.85, 0.92)
    b_ch = np.zeros_like(ao)
    a_ch = np.ones_like(ao)
    orm_1k = np.stack([r_ch, g_ch, b_ch, a_ch], axis=-1).astype(np.float32)
    orm_2k = _bilinear_upscale_rgba(orm_1k, 2048, 2048)
    _save_noncolor_array_png(orm_2k, orm_out, f"_TMP_{cid}_ORM")

    # ---- 4. Verify all 3 PNG files on disk ----
    disk_stats = {}
    for key, path, cs in (("BC", bc_out, "sRGB"), ("N", n_out, "Non-Color"), ("ORM", orm_out, "Non-Color")):
        if not os.path.isfile(path) or os.path.getsize(path) < 1024:
            raise RuntimeError(f"Output texture {path} missing or corrupt!")
        chk = bpy.data.images.load(path, check_existing=False)
        chk.colorspace_settings.name = cs
        sz = list(chk.size)
        if sz != [2048, 2048]:
            bpy.data.images.remove(chk)
            raise RuntimeError(f"Output texture {path} has wrong size {sz}, expected [2048, 2048]")
        buf = np.empty(2048 * 2048 * 4, dtype=np.float32)
        chk.pixels.foreach_get(buf)
        buf = buf.reshape(2048, 2048, 4)
        disk_stats[key] = {
            "path": path,
            "bytes": os.path.getsize(path),
            "size": sz,
            "colorspace": cs,
            "rgb_mean": [round(float(buf[:, :, i].mean()), 4) for i in range(3)],
            "rgb_min": [round(float(buf[:, :, i].min()), 4) for i in range(3)],
            "rgb_max": [round(float(buf[:, :, i].max()), 4) for i in range(3)],
        }
        bpy.data.images.remove(chk)

    # Extra strict ORM channel assertions matching QA gate
    orm_rmean, orm_gmean, orm_bmean = disk_stats["ORM"]["rgb_mean"]
    if not (0.45 <= orm_rmean <= 0.98):
        raise RuntimeError(f"T_{cid}_ORM R-channel mean {orm_rmean} outside [0.45, 0.98]!")
    if not (0.84 <= orm_gmean <= 0.94):
        raise RuntimeError(f"T_{cid}_ORM G-channel mean {orm_gmean} outside [0.84, 0.94]!")
    if orm_bmean > 0.001:
        raise RuntimeError(f"T_{cid}_ORM B-channel mean {orm_bmean} != 0!")

    # ---- 5. Wire uniform UE5-compatible material M_<cid> ----
    mat_name = f"M_{cid}"
    old_mat = bpy.data.materials.get(mat_name)
    if old_mat is not None:
        bpy.data.materials.remove(old_mat, do_unlink=True)
    mat = bpy.data.materials.new(mat_name)
    nt = mat.node_tree
    nt.nodes.clear()

    out_node = nt.nodes.new("ShaderNodeOutputMaterial")
    out_node.location = (450, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (150, 0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.5
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    # Load clean 2K PNG images for material wiring
    img_bc = bpy.data.images.load(bc_out, check_existing=False)
    img_bc.name = f"T_{cid}_BC.png"
    img_bc.colorspace_settings.name = "sRGB"

    img_orm = bpy.data.images.load(orm_out, check_existing=False)
    img_orm.name = f"T_{cid}_ORM.png"
    img_orm.colorspace_settings.name = "Non-Color"

    img_n = bpy.data.images.load(n_out, check_existing=False)
    img_n.name = f"T_{cid}_N.png"
    img_n.colorspace_settings.name = "Non-Color"

    n_bc = nt.nodes.new("ShaderNodeTexImage")
    n_bc.name = "Tex_BC"
    n_bc.image = img_bc
    n_bc.location = (-450, 300)
    nt.links.new(n_bc.outputs["Color"], bsdf.inputs["Base Color"])

    n_orm = nt.nodes.new("ShaderNodeTexImage")
    n_orm.name = "Tex_ORM"
    n_orm.image = img_orm
    n_orm.location = (-450, 0)

    sep = nt.nodes.new("ShaderNodeSeparateColor")
    sep.name = "Split_ORM"
    sep.mode = "RGB"
    sep.location = (-140, 0)
    nt.links.new(n_orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    n_norm_tex = nt.nodes.new("ShaderNodeTexImage")
    n_norm_tex.name = "Tex_N"
    n_norm_tex.image = img_n
    n_norm_tex.location = (-450, -300)

    n_norm_map = nt.nodes.new("ShaderNodeNormalMap")
    n_norm_map.name = "Normal_Map"
    n_norm_map.space = "TANGENT"
    n_norm_map.location = (-140, -300)
    nt.links.new(n_norm_tex.outputs["Color"], n_norm_map.inputs["Color"])
    nt.links.new(n_norm_map.outputs["Normal"], bsdf.inputs["Normal"])

    mesh_ob.data.materials.clear()
    mesh_ob.data.materials.append(mat)

    return {
        "material": mat_name,
        "src_bc_path": bc_src,
        "src_bc_size": src_bc_size,
        "normal_mode": normal_mode,
        "bake_device": bake_device,
        "bake_seconds": round(bake_sec, 2),
        "ao_raw_uv_mean": round(ao_uv_mean, 4),
        "ao_raw_uv_std": round(ao_uv_std, 4),
        "ao_mean": round(ao_mean, 4),
        "ao_std": round(ao_std, 4),
        "textures": disk_stats,
    }


# ---------------------------------------------------------------------------
# 6. Crisp Headless Visual QA & Stress-Pose Contact Sheet Renderers
# ---------------------------------------------------------------------------

# Minimal 5x7 uppercase bitmap font for clean panel banners (pure numpy, zero external deps!)
_FONT_5X7: Dict[str, List[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    ".": [".....", ".....", ".....", ".....", ".....", "..#..", "..#.."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def _stamp_label(tile: np.ndarray, text: str, scale: int = 2) -> np.ndarray:
    """Draw a dark translucent top banner with crisp white label onto a bottom-up [H, W, 4] float32 tile."""
    out = tile.copy()
    h, w, _ = out.shape
    banner_h = 7 * scale + 12
    # Bottom-up array: top of image is rows [h - banner_h : h]
    out[h - banner_h : h, :, :3] *= 0.25
    out[h - banner_h : h, :, 3] = 1.0
    # Thin 1px border around tile
    out[:1, :, :3] = 0.2
    out[-1:, :, :3] = 0.2
    out[:, :1, :3] = 0.2
    out[:, -1:, :3] = 0.2

    cursor_x = 10
    top_y = h - 6  # top pixel row of text (decreases downward)
    for ch in text.upper():
        glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
        if cursor_x + 5 * scale >= w - 6:
            break
        for r, row_str in enumerate(glyph):
            for c, px in enumerate(row_str):
                if px == "#":
                    y_hi = top_y - r * scale
                    y_lo = y_hi - scale
                    x_lo = cursor_x + c * scale
                    x_hi = x_lo + scale
                    out[y_lo:y_hi, x_lo:x_hi, :3] = 0.96
        cursor_x += 6 * scale
    return out


def _setup_studio_render(scene: bpy.types.Scene, res: int) -> List[bpy.types.Object]:
    """Configure bright, neutral studio 3-point EEVEE lighting + Khronos PBR Neutral view transform."""
    created: List[bpy.types.Object] = []
    try:
        scene.render.engine = "BLENDER_EEVEE"
        if hasattr(scene, "eevee"):
            scene.eevee.taa_render_samples = 16
    except Exception:
        scene.render.engine = "BLENDER_WORKBENCH"

    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    _set_png_output(scene)

    # Color management: Khronos PBR Neutral for faithful albedo/material inspection
    try:
        scene.view_settings.view_transform = "Khronos PBR Neutral"
        scene.view_settings.look = "None"
    except Exception:
        try:
            scene.view_settings.view_transform = "Standard"
        except Exception:
            pass
    scene.view_settings.exposure = 0.0

    # Neutral mid-dark grey world background with soft ambient fill
    w = bpy.data.worlds.new("_QA_World")
    nt = w.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.15, 0.17, 1.0)
        bg.inputs["Strength"].default_value = 0.75
    scene.world = w

    # 3-point soft area lights around origin character (~1m tall)
    lights_spec = [
        ("_QA_Key", "AREA", (1.4, -2.0, 1.8), (0.0, 0.0, 0.55), 85.0, 1.6, (1.0, 0.98, 0.96)),
        ("_QA_Fill", "AREA", (-1.8, -1.5, 1.1), (0.0, 0.0, 0.50), 40.0, 2.0, (0.90, 0.95, 1.0)),
        ("_QA_Rim", "AREA", (0.2, 2.0, 1.6), (0.0, 0.0, 0.55), 55.0, 1.6, (1.0, 1.0, 1.0)),
        ("_QA_BackFill", "AREA", (-0.8, 1.8, 0.8), (0.0, 0.0, 0.45), 25.0, 1.8, (0.95, 0.96, 1.0)),
    ]
    for name, ltype, loc, target, energy, size, col in lights_spec:
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        if hasattr(ld, "size"):
            ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        d = Vector(target) - Vector(loc)
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)
        created.append(lo)

    cam_d = bpy.data.cameras.new("_QA_Cam")
    cam_d.lens = 55.0
    cam = bpy.data.objects.new("_QA_Cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    created.append(cam)
    return created


def _render_views_in_current_scene(
    target_obs: List[bpy.types.Object],
    views: List[Tuple[str, Tuple[float, float, float]]],
    res: int,
    tmp_dir: str,
    prefix: str,
    framing_margin: float = 1.12,
) -> List[Tuple[str, np.ndarray]]:
    """Render labeled views of target_obs in the active scene and return [(label, [H,W,4] float32)]."""
    scene = bpy.context.scene
    cam = scene.camera
    cam_d = cam.data
    lo, hi = _world_bbox(target_obs)
    center = 0.5 * (lo + hi)
    size = hi - lo
    radius = max(size.z * 0.52, max(size.x, size.y) * 0.55, 0.15)
    fov = 2.0 * math.atan(cam_d.sensor_width / (2.0 * cam_d.lens))
    dist = (radius / math.sin(fov * 0.5)) * framing_margin
    cam_d.clip_start = max(dist * 0.01, 0.01)
    cam_d.clip_end = dist * 8.0

    results: List[Tuple[str, np.ndarray]] = []
    for i, (label, direction) in enumerate(views):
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
        tile = _stamp_label(arr.reshape(res, res, 4), label)
        results.append((label, tile))
    return results


def _save_contact_sheet(tiles: List[np.ndarray], cols: int, rows: int, out_png: str) -> str:
    """Stitch [H, W, 4] sRGB float32 tiles into a single PNG contact sheet."""
    res_h, res_w, _ = tiles[0].shape
    sheet = np.zeros((rows * res_h, cols * res_w, 4), dtype=np.float32)
    sheet[:, :, :3] = 0.12
    sheet[:, :, 3] = 1.0
    for idx, tile in enumerate(tiles):
        r = rows - 1 - (idx // cols)  # bottom-up pixel rows
        c = idx % cols
        sheet[r * res_h : (r + 1) * res_h, c * res_w : (c + 1) * res_w] = tile

    out_abs = os.path.abspath(out_png)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    im = bpy.data.images.new("_QA_Sheet", cols * res_w, rows * res_h, alpha=True)
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(np.ascontiguousarray(sheet, dtype=np.float32).ravel())
    im.file_format = "PNG"
    im.filepath_raw = out_abs
    im.save()
    bpy.data.images.remove(im)
    return out_abs


def _build_xray_bone_proxies(arm_ob: bpy.types.Object) -> List[bpy.types.Object]:
    """Build visible color-coded 3D bone sticks + joint spheres for headless X-ray QA rendering."""
    bpy.context.view_layer.update()
    scene = bpy.context.scene

    def make_emissive_mat(name: str, rgba: Tuple[float, float, float, float]) -> bpy.types.Material:
        mat = bpy.data.materials.new(name)
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = rgba
        em.inputs["Strength"].default_value = 1.35
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    mat_center = make_emissive_mat("_XR_Center", (0.15, 0.72, 1.0, 1.0))  # cyan-blue
    mat_left = make_emissive_mat("_XR_Left", (0.18, 0.95, 0.35, 1.0))     # bright green (_l)
    mat_right = make_emissive_mat("_XR_Right", (1.0, 0.32, 0.22, 1.0))    # bright red-orange (_r)
    mat_root = make_emissive_mat("_XR_Root", (1.0, 0.90, 0.12, 1.0))      # bright yellow (root)

    groups = {"center": [], "left": [], "right": [], "root": []}
    for pb in arm_ob.pose.bones:
        head_w = arm_ob.matrix_world @ pb.head
        tail_w = arm_ob.matrix_world @ pb.tail
        bname = pb.name.lower()
        if bname == "root":
            key = "root"
        elif bname.endswith("_l"):
            key = "left"
        elif bname.endswith("_r"):
            key = "right"
        else:
            key = "center"
        groups[key].append((head_w, tail_w, bname))

    mats = {"center": mat_center, "left": mat_left, "right": mat_right, "root": mat_root}
    created: List[bpy.types.Object] = []

    for key, segs in groups.items():
        if not segs:
            continue
        bm = bmesh.new()
        for h_w, t_w, bname in segs:
            vec = t_w - h_w
            length = vec.length
            if length < 1e-5:
                continue
            is_finger = any(k in bname for k in ("thumb", "index", "middle", "ring", "pinky"))
            is_twist = "twist" in bname
            r_joint = 0.0045 if is_finger else (0.005 if is_twist else 0.011)
            r_stick = 0.0022 if is_finger else (0.0025 if is_twist else 0.0052)
            if key == "root":
                r_joint = 0.016
                r_stick = 0.006

            # Joint sphere at bone head
            bmesh.ops.create_icosphere(
                bm, subdivisions=1, radius=r_joint, matrix=Matrix.Translation(h_w)
            )
            # Tapered bone stick from head to tail
            q = Vector((0.0, 0.0, 1.0)).rotation_difference(vec.normalized())
            mid = 0.5 * (h_w + t_w)
            xform = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
            bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                cap_tris=False,
                segments=6,
                radius1=r_stick,
                radius2=r_stick * 0.35,
                depth=length,
                matrix=xform,
            )

        me = bpy.data.meshes.new(f"_XR_Bones_{key}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(f"_XR_Bones_{key}", me)
        ob.data.materials.append(mats[key])
        ob.visible_shadow = False
        scene.collection.objects.link(ob)
        created.append(ob)
    return created


def _make_xray_ghost_material() -> bpy.types.Material:
    """Create a crisp semi-transparent ghost shader for X-ray skeleton inspection."""
    mat = bpy.data.materials.new("_XR_Ghost")
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.72, 0.75, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.75
    bsdf.inputs["Alpha"].default_value = 0.30
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _rotate_pose_bone_world(
    arm_ob: bpy.types.Object,
    bone_name: str,
    world_axis: Tuple[float, float, float],
    angle_deg: float,
) -> None:
    """Apply a clean world-axis rotation delta to a pose bone regardless of its rest roll."""
    pb = arm_ob.pose.bones.get(bone_name)
    if pb is None:
        return
    bpy.context.view_layer.update()
    pb.rotation_mode = "QUATERNION"
    m_cur = pb.matrix.to_3x3()
    r_world = Matrix.Rotation(math.radians(angle_deg), 3, Vector(world_axis).normalized())
    r_delta = m_cur.inverted() @ r_world @ m_cur
    pb.rotation_quaternion = (pb.rotation_quaternion.to_matrix() @ r_delta).to_quaternion()
    bpy.context.view_layer.update()


def reset_pose(arm_ob: bpy.types.Object) -> None:
    """Reset all pose bones on `arm_ob` back to rest pose."""
    for pb in arm_ob.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()


_reset_pose = reset_pose


def apply_stress_pose(arm_ob: bpy.types.Object, pose_name: str) -> None:
    """Apply standardized UE5 deformation stress poses using roll-independent world-axis deltas.

    Supported `pose_name` values: 'rest', 'arms_overhead', 'elbows_knees_110', 'squat'.
    """
    reset_pose(arm_ob)
    if pose_name == "rest":
        return

    if pose_name == "arms_overhead":
        # Raise both arms high overhead (tests shoulders, armpits, cape/bag bleed!)
        _rotate_pose_bone_world(arm_ob, "clavicle_l", (0, 1, 0), -18)
        _rotate_pose_bone_world(arm_ob, "clavicle_r", (0, 1, 0), +18)
        _rotate_pose_bone_world(arm_ob, "upperarm_l", (0, 1, 0), -122)
        _rotate_pose_bone_world(arm_ob, "upperarm_r", (0, 1, 0), +122)
        _rotate_pose_bone_world(arm_ob, "lowerarm_l", (0, 1, 0), -15)
        _rotate_pose_bone_world(arm_ob, "lowerarm_r", (0, 1, 0), +15)
        _rotate_pose_bone_world(arm_ob, "head", (1, 0, 0), -12)

    elif pose_name == "elbows_knees_110":
        # Elbows bent 110 deg cleanly forward/up, knees bent 110 deg (classic limb fold stress test)
        _rotate_pose_bone_world(arm_ob, "upperarm_l", (0, 1, 0), -42)
        _rotate_pose_bone_world(arm_ob, "upperarm_r", (0, 1, 0), +42)
        _rotate_pose_bone_world(arm_ob, "lowerarm_l", (0, 0, 1), -110)
        _rotate_pose_bone_world(arm_ob, "lowerarm_r", (0, 0, 1), +110)
        _rotate_pose_bone_world(arm_ob, "lowerarm_l", (1, 0, 0), -20)
        _rotate_pose_bone_world(arm_ob, "lowerarm_r", (1, 0, 0), -20)
        # Left leg raised + knee bent 110 deg; right leg slightly braced + bent
        _rotate_pose_bone_world(arm_ob, "thigh_l", (1, 0, 0), -70)
        _rotate_pose_bone_world(arm_ob, "calf_l", (1, 0, 0), +110)
        _rotate_pose_bone_world(arm_ob, "thigh_r", (1, 0, 0), -20)
        _rotate_pose_bone_world(arm_ob, "calf_r", (1, 0, 0), +45)
        _rotate_pose_bone_world(arm_ob, "spine_02", (0, 0, 1), +12)
        _rotate_pose_bone_world(arm_ob, "head", (0, 0, 1), -12)

    elif pose_name == "squat":
        # Deep athletic squat (tests pelvis/skirt/shorts/knees/ankles + arms forward)
        pelvis = arm_ob.pose.bones.get("pelvis")
        if pelvis is not None:
            # Drop pelvis along world -Z converted into pelvis local bone space
            m_rest = pelvis.bone.matrix_local.to_3x3()
            drop_local = m_rest.inverted() @ Vector((0.0, 0.0, -0.18))
            pelvis.location = drop_local
            bpy.context.view_layer.update()
        # +X rotation tilts +Z forward toward -Y (natural athletic squat lean)
        _rotate_pose_bone_world(arm_ob, "spine_01", (1, 0, 0), +14)
        _rotate_pose_bone_world(arm_ob, "spine_03", (1, 0, 0), +10)
        _rotate_pose_bone_world(arm_ob, "head", (1, 0, 0), -20)
        # Both legs in deep squat
        _rotate_pose_bone_world(arm_ob, "thigh_l", (1, 0, 0), -80)
        _rotate_pose_bone_world(arm_ob, "thigh_r", (1, 0, 0), -80)
        _rotate_pose_bone_world(arm_ob, "thigh_l", (0, 0, 1), +12)
        _rotate_pose_bone_world(arm_ob, "thigh_r", (0, 0, 1), -12)
        _rotate_pose_bone_world(arm_ob, "calf_l", (1, 0, 0), +110)
        _rotate_pose_bone_world(arm_ob, "calf_r", (1, 0, 0), +110)
        _rotate_pose_bone_world(arm_ob, "foot_l", (1, 0, 0), -30)
        _rotate_pose_bone_world(arm_ob, "foot_r", (1, 0, 0), -30)
        # Arms forward for balance
        _rotate_pose_bone_world(arm_ob, "upperarm_l", (0, 1, 0), -20)
        _rotate_pose_bone_world(arm_ob, "upperarm_r", (0, 1, 0), +20)
        _rotate_pose_bone_world(arm_ob, "upperarm_l", (1, 0, 0), -75)
        _rotate_pose_bone_world(arm_ob, "upperarm_r", (1, 0, 0), -75)
        _rotate_pose_bone_world(arm_ob, "lowerarm_l", (0, 0, 1), -35)
        _rotate_pose_bone_world(arm_ob, "lowerarm_r", (0, 0, 1), +35)
    else:
        raise ValueError(f"Unknown pose_name {pose_name!r}; expected rest|arms_overhead|elbows_knees_110|squat")


_apply_stress_pose = apply_stress_pose


def frame_live_viewport(
    obs: Optional[List[bpy.types.Object]] = None,
    shading: str = "MATERIAL",
    show_xray: bool = False,
) -> None:
    """Frame open 3D Viewports on `obs` (or all scene meshes/armatures) with clean shading in live Blender."""
    try:
        targets = obs or [o for o in bpy.data.objects if o.type in ("MESH", "ARMATURE")]
        lo, hi = _world_bbox(targets) if targets else (Vector((-0.3, -0.3, 0.0)), Vector((0.3, 0.3, 1.0)))
        center = 0.5 * (lo + hi)
        radius = max((hi - lo).length * 0.5, 0.35)
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type != "VIEW_3D":
                    continue
                for space in area.spaces:
                    if space.type != "VIEW_3D":
                        continue
                    space.shading.type = shading
                    space.shading.show_xray = show_xray
                    if show_xray:
                        space.shading.xray_alpha = 0.35
                    if space.region_3d:
                        space.region_3d.view_location = center
                        space.region_3d.view_distance = radius * 2.8
                        space.region_3d.view_rotation = Vector((0.35, -0.94, 0.18)).normalized().to_track_quat("Z", "Y")
    except Exception:
        pass


def set_viewport_xray(
    arm_ob: bpy.types.Object,
    mesh_ob: Optional[bpy.types.Object] = None,
    enabled: bool = True,
) -> None:
    """Toggle clean X-ray skeleton visibility in live Blender 3D Viewport."""
    arm_ob.data.display_type = "STICK"
    arm_ob.show_in_front = enabled
    arm_ob.hide_viewport = False
    frame_live_viewport(
        obs=[o for o in (mesh_ob, arm_ob) if o is not None],
        shading="SOLID" if enabled else "MATERIAL",
        show_xray=enabled,
    )


def render_xray_sheet(blend_path: str, out_png: str, res: int = 512) -> Dict:
    """Render a 2x2 X-ray skeleton inspection sheet (Front, Side, 3/4, Back) from a character .blend."""
    t0 = time.time()
    clear_scene_live()
    _append_blend_objects(blend_path)
    scene = bpy.context.scene
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if not meshes or not arms:
        raise RuntimeError(f"Expected MESH + ARMATURE in {blend_path}, got {len(meshes)} meshes, {len(arms)} arms")

    arm_ob = arms[0]
    _setup_studio_render(scene, res)

    ghost_mat = _make_xray_ghost_material()
    for m in meshes:
        m.data.materials.clear()
        m.data.materials.append(ghost_mat)
        m.visible_shadow = False

    bone_proxies = _build_xray_bone_proxies(arm_ob)
    render_targets = meshes + bone_proxies

    views = [
        ("XRAY FRONT", (0.0, -1.0, 0.04)),
        ("XRAY SIDE", (1.0, 0.0, 0.04)),
        ("XRAY 3/4", (0.68, -0.73, 0.14)),
        ("XRAY BACK", (0.0, 1.0, 0.04)),
    ]
    with tempfile.TemporaryDirectory() as tmp_dir:
        rendered = _render_views_in_current_scene(render_targets, views, res, tmp_dir, "xr")
    tiles = [t for _, t in rendered]
    saved = _save_contact_sheet(tiles, cols=2, rows=2, out_png=out_png)
    return {"ok": True, "out_png": saved, "layout": "2x2", "seconds": round(time.time() - t0, 2)}


def render_qa_sheet(
    before_fbx: str,
    after_blend: str,
    out_png: str,
    mode: str = "compare",
    res: int = 512,
) -> Dict:
    """Render visual QA sheet (live-safe: never calls read_factory_settings or open_mainfile).

    mode='compare' (default): 2x3 sheet — Top row: BEFORE (untouched FBX Front, 3/4, Back),
                              Bottom row: AFTER (cleaned .blend Front, 3/4, Back).
    mode='xray': 2x2 X-ray skeleton sheet of `after_blend`.
    """
    if mode == "xray":
        return render_xray_sheet(after_blend, out_png, res=res)

    t0 = time.time()
    abs_fbx = os.path.abspath(before_fbx)
    abs_blend = os.path.abspath(after_blend)
    if not os.path.isfile(abs_fbx):
        raise FileNotFoundError(f"before_fbx not found: {abs_fbx}")
    if not os.path.isfile(abs_blend):
        raise FileNotFoundError(f"after_blend not found: {abs_blend}")

    views_before = [
        ("BEFORE FRONT", (0.0, -1.0, 0.05)),
        ("BEFORE 3/4", (0.65, -0.76, 0.14)),
        ("BEFORE BACK", (0.0, 1.0, 0.05)),
    ]
    views_after = [
        ("AFTER FRONT", (0.0, -1.0, 0.05)),
        ("AFTER 3/4", (0.65, -0.76, 0.14)),
        ("AFTER BACK", (0.0, 1.0, 0.05)),
    ]

    with tempfile.TemporaryDirectory() as tmp_dir:
        # Top row: BEFORE untouched FBX
        mesh_b, _ = import_fresh_fbx(abs_fbx, clear_scene=True)
        _setup_studio_render(bpy.context.scene, res)
        bef_tiles = [
            t for _, t in _render_views_in_current_scene([mesh_b], views_before, res, tmp_dir, "bef")
        ]

        # Bottom row: AFTER cleaned .blend (live-safe append)
        clear_scene_live()
        _append_blend_objects(abs_blend)
        after_meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        if not after_meshes:
            raise RuntimeError(f"No MESH object found in {abs_blend}")
        _setup_studio_render(bpy.context.scene, res)
        aft_tiles = [
            t for _, t in _render_views_in_current_scene(after_meshes, views_after, res, tmp_dir, "aft")
        ]

    saved = _save_contact_sheet(bef_tiles + aft_tiles, cols=3, rows=2, out_png=out_png)
    return {
        "ok": True,
        "mode": mode,
        "out_png": saved,
        "layout": "3x2",
        "seconds": round(time.time() - t0, 2),
    }


def render_pose_sheet(blend_path: str, out_png: str, res: int = 512) -> Dict:
    """Render a 2x3 (6-panel) skeleton X-ray + 4-pose stress test sheet from a cleaned character .blend."""
    t0 = time.time()
    clear_scene_live()
    _append_blend_objects(blend_path)
    scene = bpy.context.scene
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if not meshes or not arms:
        raise RuntimeError(f"Expected MESH + ARMATURE in {blend_path}")

    arm_ob = arms[0]
    _setup_studio_render(scene, res)

    # Save real materials for posed renders
    saved_mats = {m: [sl.material for sl in m.material_slots] for m in meshes}

    with tempfile.TemporaryDirectory() as tmp_dir:
        # ---- Panels 1 & 2: X-Ray Front + Side ----
        ghost_mat = _make_xray_ghost_material()
        for m in meshes:
            m.data.materials.clear()
            m.data.materials.append(ghost_mat)
            m.visible_shadow = False
        bone_proxies = _build_xray_bone_proxies(arm_ob)

        xr_views = [
            ("XRAY FRONT", (0.0, -1.0, 0.04)),
            ("XRAY SIDE", (1.0, 0.0, 0.04)),
        ]
        xr_tiles = [
            t for _, t in _render_views_in_current_scene(meshes + bone_proxies, xr_views, res, tmp_dir, "pxr")
        ]

        # Remove X-ray bone proxies and restore textured PBR materials
        for bp in bone_proxies:
            me = bp.data
            bpy.data.objects.remove(bp, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        for m in meshes:
            m.data.materials.clear()
            for mat in saved_mats[m]:
                m.data.materials.append(mat)
            m.visible_shadow = True

        # ---- Panels 3-6: 4 Stress Poses ----
        pose_specs = [
            ("rest", "POSE 1: REST", (0.45, -0.89, 0.12), 1.12),
            ("arms_overhead", "POSE 2: ARMS UP", (0.45, -0.89, 0.12), 1.24),
            ("elbows_knees_110", "POSE 3: BEND 110", (0.72, -0.69, 0.14), 1.18),
            ("squat", "POSE 4: SQUAT", (0.68, -0.73, 0.14), 1.18),
        ]
        pose_tiles: List[np.ndarray] = []
        for idx, (pname, label, view_dir, margin) in enumerate(pose_specs):
            _apply_stress_pose(arm_ob, pname)
            # Frame using evaluated (deformed!) mesh bounds so raised arms/squat stay neatly inside frame
            deps = bpy.context.evaluated_depsgraph_get()
            lo_pts, hi_pts = [], []
            for m in meshes:
                eval_ob = m.evaluated_get(deps)
                tmp_me = eval_ob.to_mesh()
                co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
                tmp_me.vertices.foreach_get("co", co)
                co = co.reshape(-1, 3)
                mw = np.array(eval_ob.matrix_world, dtype=np.float64)
                w_co = co @ mw[:3, :3].T + mw[:3, 3]
                lo_pts.append(Vector(w_co.min(axis=0).tolist()))
                hi_pts.append(Vector(w_co.max(axis=0).tolist()))
                eval_ob.to_mesh_clear()
            lo = Vector((min(p.x for p in lo_pts), min(p.y for p in lo_pts), min(p.z for p in lo_pts)))
            hi = Vector((max(p.x for p in hi_pts), max(p.y for p in hi_pts), max(p.z for p in hi_pts)))
            center = 0.5 * (lo + hi)
            sz = hi - lo
            radius = max(sz.z * 0.52, max(sz.x, sz.y) * 0.52, 0.15)

            cam = scene.camera
            cam_d = cam.data
            fov = 2.0 * math.atan(cam_d.sensor_width / (2.0 * cam_d.lens))
            dist = (radius / math.sin(fov * 0.5)) * margin
            d = Vector(view_dir).normalized()
            cam.location = center + d * dist
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            out_p = os.path.join(tmp_dir, f"pose_{idx}.png")
            scene.render.filepath = out_p
            bpy.ops.render.render(write_still=True)

            im = bpy.data.images.load(out_p, check_existing=False)
            im.colorspace_settings.name = "sRGB"
            arr = np.empty(res * res * 4, dtype=np.float32)
            im.pixels.foreach_get(arr)
            bpy.data.images.remove(im)
            pose_tiles.append(_stamp_label(arr.reshape(res, res, 4), label))

        _reset_pose(arm_ob)

    saved = _save_contact_sheet(xr_tiles + pose_tiles, cols=3, rows=2, out_png=out_png)
    return {
        "ok": True,
        "out_png": saved,
        "layout": "3x2",
        "poses": ["xray_front", "xray_side", "rest", "arms_overhead", "elbows_knees_110", "squat"],
        "seconds": round(time.time() - t0, 2),
    }
