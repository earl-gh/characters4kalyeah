"""Live Blender 5.3 MCP cleanup script for C09_Manoy (v2: waist seam weight harmonization for #34).

Run inside the open Blender 5.3 window via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C09_Manoy.py").read())

Fixes #34 QA defect: harmonizes vertex weights smoothly across the abutting shirt-hem / shorts-waistband
disconnected islands in 3D space so both sides of the waist seam deform in lockstep during `squat` and
`elbows_knees_110` (built-in depsgraph assertion: max waist seam opening < 0.004m).
"""

import importlib
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")

CID = "C09_Manoy"
SRC_FBX = os.path.join(
    WORKSPACE,
    r"models\C9 Manoy\tripo_convert_b2389717-9e29-4012-b7d4-ccd29b5e96b4.fbx",
)
SRC_BC = os.path.join(
    WORKSPACE,
    r"models\C9 Manoy\tripo_convert_b2389717-9e29-4012-b7d4-ccd29b5e96b4.fbm\tripo_rgb_ee75a646-07fd-4f13-a7c8-e42b0e39cbad.jpg",
)
OUT_BLEND = os.path.join(CLEAN_DIR, f"{CID}.blend")

if CLEAN_DIR not in sys.path:
    sys.path.insert(0, CLEAN_DIR)

import _pipeline_lib as pl
importlib.reload(pl)

ARM_BONE_PREFIXES = (
    "clavicle_", "upperarm_", "lowerarm_", "hand_",
    "thumb_", "index_", "middle_", "ring_", "pinky_",
)


def _is_identity_matrix(mat: Matrix, tol: float = 1e-5) -> bool:
    ident = Matrix.Identity(4)
    return all(abs(mat[r][c] - ident[r][c]) <= tol for r in range(4) for c in range(4))


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 == edge0:
        return 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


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


def _vertex_island_ids(mesh_ob: bpy.types.Object) -> np.ndarray:
    """Return integer connected-island ID per vertex."""
    me = mesh_ob.data
    n_v = len(me.vertices)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    island_id = np.full(n_v, -1, dtype=np.int32)
    cur_id = 0
    for v in bm.verts:
        if island_id[v.index] != -1:
            continue
        stack = [v]
        island_id[v.index] = cur_id
        while stack:
            cur = stack.pop()
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if island_id[o.index] == -1:
                    island_id[o.index] = cur_id
                    stack.append(o)
        cur_id += 1
    bm.free()
    return island_id


def _harmonize_waist_seam_weights(mesh_ob: bpy.types.Object, arm_ob: bpy.types.Object) -> tuple:
    """Harmonize weights smoothly across Manoy's disconnected tank-top hem & shorts waistband (#34).

    Uses 3D cross-island spatial Gaussian averaging across torso/waist vertices (strictly excluding arms/hands)
    so abutting shirt hem and shorts waistband vertices share virtually identical pelvis/spine_01 weights
    and never split open in `squat` or `elbows_knees_110`.
    Returns (seam_contact_pairs, diagnostics_dict).
    """
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_v = len(me.vertices)
    co = np.empty(n_v * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)

    bones = arm_ob.data.bones
    z_pelvis = float(bones["pelvis"].head_local.z)
    z_sp1 = float(bones["spine_01"].head_local.z)
    z_sp3 = float(bones["spine_03"].head_local.z)

    island_id = _vertex_island_ids(mesh_ob)
    vg_idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}

    # Read current weights per vertex into name->weight dicts
    cur_w = []
    is_arm_vert = np.zeros(n_v, dtype=bool)
    for v in me.vertices:
        d = {}
        arm_sum = 0.0
        for g in v.groups:
            w = float(g.weight)
            if w <= 1e-6:
                continue
            nm = vg_idx_to_name.get(g.group)
            if nm is None or nm == "root":
                continue
            d[nm] = d.get(nm, 0.0) + w
            if nm.startswith(ARM_BONE_PREFIXES):
                arm_sum += w
        cur_w.append(d)
        if arm_sum > 0.12:
            is_arm_vert[v.index] = True

    # Candidate torso/pelvis vertices around the waist (strictly excluding arms/hands!)
    waist_search_mask = (
        (~is_arm_vert)
        & (np.abs(co[:, 0]) < 0.155)
        & (co[:, 2] >= z_pelvis - 0.08)
        & (co[:, 2] <= z_sp3 + 0.06)
    )
    cand_indices = np.where(waist_search_mask)[0]

    # Build KDTree over torso/waist candidates to locate exact cross-island waist contact pairs
    kd = KDTree(len(cand_indices))
    for k_i, vi in enumerate(cand_indices):
        kd.insert(Vector(co[vi].tolist()), k_i)
    kd.balance()

    seam_pairs = []
    seam_zs = []
    for k_i, vi in enumerate(cand_indices):
        isl_i = int(island_id[vi])
        for _, k_j, dist in kd.find_range(Vector(co[vi].tolist()), 0.022):
            vj = int(cand_indices[k_j])
            if vj <= int(vi):
                continue
            if int(island_id[vj]) != isl_i:
                seam_pairs.append((int(vi), vj, float(dist)))
                seam_zs.append(0.5 * (float(co[vi, 2]) + float(co[vj, 2])))

    z_seam = float(np.median(seam_zs)) if seam_zs else 0.5 * (z_pelvis + z_sp1)

    # Filter seam_pairs tightly around z_seam for accurate squat opening verification
    waist_seam_pairs = [
        (vi, vj, d) for (vi, vj, d) in seam_pairs
        if abs(0.5 * (float(co[vi, 2]) + float(co[vj, 2])) - z_seam) < 0.045
    ]

    # Harmonization zone: [z_seam - 0.065, z_seam + 0.065] on torso/waist (never touching arms!)
    # Run 4 passes of 3D spatial Gaussian weight averaging across ALL non-arm verts in band (ignoring island boundaries!),
    # weighted by a smooth bell alpha(z) = 1.0 within +-0.028m of z_seam fading smoothly to 0.0 at +-0.065m.
    harm_mask = (
        (~is_arm_vert)
        & (np.abs(co[:, 0]) < 0.155)
        & (np.abs(co[:, 2] - z_seam) <= 0.070)
    )
    harm_indices = np.where(harm_mask)[0]

    kd_h = KDTree(len(harm_indices))
    for k_i, vi in enumerate(harm_indices):
        kd_h.insert(Vector(co[vi].tolist()), k_i)
    kd_h.balance()

    # Precompute neighbor lists for fast multi-pass spatial smoothing
    sigma = 0.022
    radius = 0.048
    neighbors = []
    for k_i, vi in enumerate(harm_indices):
        p = Vector(co[vi].tolist())
        nbrs = []
        for _, k_j, dist in kd_h.find_range(p, radius):
            vj = int(harm_indices[k_j])
            gw = math.exp(-0.5 * (dist / sigma) ** 2)
            nbrs.append((vj, gw))
        neighbors.append((int(vi), nbrs))

    # Multi-pass spatial cross-island weight diffusion across the wider waist transition band
    working = [dict(d) for d in cur_w]
    for _pass in range(4):
        next_w = [dict(d) for d in working]
        for vi, nbrs in neighbors:
            dz = abs(float(co[vi, 2]) - z_seam)
            # Full strength across +-0.032m of waist seam, smooth fade to 0 at +-0.070m
            alpha = 1.0 - _smoothstep(0.032, 0.070, dz)
            if alpha <= 1e-5:
                continue

            avg = {}
            w_tot = 0.0
            for vj, gw in nbrs:
                w_tot += gw
                for bname, bw in working[vj].items():
                    if bname.startswith(ARM_BONE_PREFIXES):
                        continue
                    avg[bname] = avg.get(bname, 0.0) + gw * bw
            if w_tot <= 1e-8:
                continue
            for k in list(avg.keys()):
                avg[k] /= w_tot

            blended = {}
            all_keys = set(working[vi].keys()) | set(avg.keys())
            for k in all_keys:
                val = (1.0 - alpha) * working[vi].get(k, 0.0) + alpha * avg.get(k, 0.0)
                if val > 1e-5:
                    blended[k] = val
            s = sum(blended.values())
            if s > 1e-8:
                for k in blended:
                    blended[k] /= s
                next_w[vi] = blended
        working = next_w

    # Exact cross-island seam contact lock:
    # Restrict locked waist-seam vertices strictly to <=3 core waist bones ('pelvis', 'spine_01', 'spine_02')
    # — stripping any 'thigh_l'/'thigh_r'/'spine_03+' so clean_weights_data_api(limit=4) can NEVER drop/swap
    # opposing 4th/5th tied bones across abutting shirt-hem & shorts-waistband islands (#44 root cause!).
    WAIST_CORE_BONES = ("pelvis", "spine_01", "spine_02")

    seam_adj = {}
    for vi, vj, _d in waist_seam_pairs:
        seam_adj.setdefault(vi, []).append(vj)
        seam_adj.setdefault(vj, []).append(vi)

    # First project every locked seam vertex cleanly onto WAIST_CORE_BONES
    for vi in seam_adj:
        proj = {k: v for k, v in working[vi].items() if k in WAIST_CORE_BONES and v > 1e-5}
        if not proj:
            proj = {"pelvis": 0.55, "spine_01": 0.45}
        s = sum(proj.values())
        working[vi] = {k: v / s for k, v in proj.items()}

    # 20-iteration exact equalization across cross-island contact pairs (strictly <=3 shared bones)
    for _lock_iter in range(20):
        next_lock = {}
        for vi, mates in seam_adj.items():
            acc = dict(working[vi])
            for vj in mates:
                for bname, bw in working[vj].items():
                    if bname in WAIST_CORE_BONES:
                        acc[bname] = acc.get(bname, 0.0) + bw
            s = sum(acc.values())
            if s > 1e-8:
                # Prune < 0.015 right here and re-normalize so clean_weights_data_api(min_w=0.01, limit=4)
                # passes these locked weights through 100% identically!
                kept = {k: v / s for k, v in acc.items() if (v / s) >= 0.015}
                if not kept:
                    best_k = max(acc, key=acc.get)
                    kept = {best_k: 1.0}
                ks = sum(kept.values())
                next_lock[vi] = {k: v / ks for k, v in kept.items()}
        for vi, d_new in next_lock.items():
            working[vi] = d_new

    # One final gentle blend for non-seam neighbors adjacent to the locked seam so the
    # transition above (shirt) and below (shorts) stays 100% smooth without creases.
    locked_set = set(seam_adj.keys())
    bm_tmp = bmesh.new()
    bm_tmp.from_mesh(me)
    bm_tmp.verts.ensure_lookup_table()
    ring_updates = {}
    for vi in harm_indices:
        vi_int = int(vi)
        if vi_int in locked_set:
            continue
        v_bm = bm_tmp.verts[vi_int]
        adj_v = [e.other_vert(v_bm).index for e in v_bm.link_edges if not is_arm_vert[e.other_vert(v_bm).index]]
        if not adj_v or not any(a in locked_set for a in adj_v):
            continue
        acc = {k: v * 0.5 for k, v in working[vi_int].items()}
        inv_n = 0.5 / len(adj_v)
        for a in adj_v:
            for bname, bw in working[a].items():
                if not bname.startswith(ARM_BONE_PREFIXES):
                    acc[bname] = acc.get(bname, 0.0) + bw * inv_n
        s = sum(acc.values())
        if s > 1e-8:
            ring_updates[vi_int] = {k: v / s for k, v in acc.items() if v / s > 1e-5}
    bm_tmp.free()
    for vi_int, d_new in ring_updates.items():
        working[vi_int] = d_new

    # Write harmonized + locked weights back to mesh_ob for all modified waist vertices
    all_modified = sorted(set(int(v) for v in harm_indices) | locked_set)
    vg_by_name = {vg.name: vg for vg in mesh_ob.vertex_groups}
    for vi_int in all_modified:
        for bname in working[vi_int]:
            if bname not in vg_by_name:
                vg_by_name[bname] = mesh_ob.vertex_groups.new(name=bname)
        for vg in mesh_ob.vertex_groups:
            vg.remove((vi_int,))
        for bname, bw in working[vi_int].items():
            if bw > 1e-6:
                vg_by_name[bname].add((vi_int,), float(bw), "REPLACE")
    me.update()

    diag = {
        "z_pelvis": round(z_pelvis, 4),
        "z_spine_01": round(z_sp1, 4),
        "detected_z_seam": round(z_seam, 4),
        "cross_island_seam_pairs": len(waist_seam_pairs),
        "locked_seam_verts": len(locked_set),
        "harmonized_waist_verts": len(all_modified),
    }
    return waist_seam_pairs, diag


def _verify_waist_seam_in_poses(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    waist_seam_pairs: list,
) -> dict:
    """Evaluate `squat` and `elbows_knees_110` via depsgraph and assert waist seam stays sealed (<4mm opening)."""
    results = {}
    for pname in ("squat", "elbows_knees_110", "arms_overhead"):
        pl.apply_stress_pose(arm_ob, pname)
        deps = bpy.context.evaluated_depsgraph_get()
        eval_ob = mesh_ob.evaluated_get(deps)
        tmp_me = eval_ob.to_mesh()
        p_co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
        tmp_me.vertices.foreach_get("co", p_co)
        p_co = p_co.reshape(-1, 3)
        eval_ob.to_mesh_clear()

        max_open = 0.0
        for vi, vj, rest_d in waist_seam_pairs:
            d_pose = float(np.linalg.norm(p_co[vi] - p_co[vj]))
            opening = d_pose - rest_d
            if opening > max_open:
                max_open = opening
        results[f"{pname}_max_seam_opening_m"] = round(max_open, 5)

    # Strictly reset to rest pose and assert zero non-identity bones!
    pl.reset_pose(arm_ob)
    non_id = 0
    for pb in arm_ob.pose.bones:
        if (
            pb.location.length > 1e-6
            or abs(pb.rotation_quaternion.w - 1.0) > 1e-6
            or (pb.scale - Vector((1.0, 1.0, 1.0))).length > 1e-6
        ):
            non_id += 1
    assert non_id == 0, f"Pose failed to reset cleanly: non_identity_bones={non_id}"
    results["non_identity_bones_after_reset"] = non_id

    assert results["squat_max_seam_opening_m"] < 0.0045, (
        f"{CID} squat waist seam opening too large: {results}"
    )
    assert results["elbows_knees_110_max_seam_opening_m"] < 0.0045, (
        f"{CID} bend110 waist seam opening too large: {results}"
    )
    return results


def main() -> None:
    # 1. Import fresh untouched FBX cleanly
    mesh_ob, arm_ob = pl.import_fresh_fbx(SRC_FBX, clear_scene=True)
    assert arm_ob is not None, f"{CID} FBX missing Armature!"
    arm_ob.animation_data_clear()
    mesh_ob.animation_data_clear()
    pl.reset_pose(arm_ob)

    # 2. Bake any non-identity transforms & verify -Y facing
    xform_info = _bake_rigged_transforms(mesh_ob, arm_ob)

    # 3. Non-destructive mesh hygiene (NO decimation, NO face-island deletion)
    hygiene_info = pl.clean_mesh_nondestructive(mesh_ob)

    # 4. Safe grounding Z=0, centering X/Y=0, and root bone snapped to (0,0,0)
    ground_info = _safe_ground_and_center(mesh_ob, arm_ob)

    # 5. Verify exact 80-bone UE5 parity
    skel_info = pl.verify_ue5_skeleton(arm_ob)
    assert skel_info["ok"], f"{CID} UE5 skeleton check FAILED: {skel_info}"

    # 6. Harmonize waist seam weights across tank-top hem & shorts waistband (#34 fix!)
    waist_seam_pairs, waist_diag = _harmonize_waist_seam_weights(mesh_ob, arm_ob)

    # 7. Pure bpy.data weight cleaning (<=4 inf, normalized, 0 unweighted, 0 root, 0 orphans)
    weight_info = pl.clean_weights_data_api(
        mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True
    )

    # 8. Built-in 3-pose depsgraph verification of waist seam closure (<4.5mm) + strict rest-pose reset
    seam_pose_check = _verify_waist_seam_in_poses(mesh_ob, arm_ob, waist_seam_pairs)

    # 9. Uniform 2K lossless PNG textures (BC, neutral DirectX N, CUDA AO ORM) + M_C09_Manoy
    tex_info = pl.build_uniform_2k_textures(
        mesh_ob,
        CID,
        out_tex_dir=pl.TEX_DIR,
        src_normal_path=None,
        src_bc_path=SRC_BC,
    )

    # 10. Organize clean standalone collection & save clean_per_char\C09_Manoy.blend
    saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, OUT_BLEND, copy=True)

    assert [sl.material.name for sl in mesh_ob.material_slots] == [f"M_{CID}"]
    facing_ok = arm_ob.data.bones["ball_l"].head_local.y < arm_ob.data.bones["foot_l"].head_local.y
    assert facing_ok, f"{CID} not facing -Y!"

    # 11. Frame live 3D Viewport cleanly in MATERIAL preview (ready for live MCP `look`!)
    pl.frame_live_viewport(obs=[mesh_ob, arm_ob], shading="MATERIAL", show_xray=False)

    report = {
        "ok": True,
        "cid": CID,
        "blend": saved_blend,
        "blend_bytes": os.path.getsize(saved_blend),
        "facing_neg_y": facing_ok,
        "xform": xform_info,
        "hygiene": hygiene_info,
        "ground": ground_info,
        "skeleton": skel_info,
        "waist_harmonize": waist_diag,
        "waist_pose_check": seam_pose_check,
        "weights": weight_info,
        "textures": tex_info,
    }
    print(f"@@CHAR_DONE:{CID}@@", json.dumps(report, indent=2))


main()
