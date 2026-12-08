"""Live Blender MCP script: Clean C05_Oriang from untouched original FBX (non-destructive)
with surgical tiered-skirt, crossbody-pouch & torso weight isolation (fixes arms_overhead skirt bleed).

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C05_Oriang.py").read())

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
from mathutils.kdtree import KDTree

CID = "C05_Oriang"
WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
FBX_PATH = os.path.join(
    WORKSPACE,
    r"models\C5 Oriang\tripo_convert_2b1f27e9-cfd4-42f1-b7b1-bbdbb9bce23c.fbx",
)
FALLBACK_BC_PATH = os.path.join(
    WORKSPACE,
    r"models\C5 Oriang\tripo_convert_2b1f27e9-cfd4-42f1-b7b1-bbdbb9bce23c.fbm\tripo_rgb_6d6d67c0-4ed6-4167-a2bc-18c91278f2cb.jpg",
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

    snap_info = pl.snap_root_bone_to_origin(arm_ob, tail=(0.0, 0.25, 0.0))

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


def _min_dist_to_segments(pts: np.ndarray, segs: list) -> tuple:
    """Vectorized minimum distance & closest point from [N, 3] pts to list of (a3, b3) segments."""
    n = pts.shape[0]
    best_d = np.full(n, 1e9, dtype=np.float64)
    best_cp = np.zeros((n, 3), dtype=np.float64)
    for a, b in segs:
        ab = b - a
        denom = float(np.dot(ab, ab))
        if denom < 1e-12:
            cp = np.broadcast_to(a, (n, 3)).copy()
        else:
            t = np.clip(((pts - a) @ ab) / denom, 0.0, 1.0)
            cp = a[None, :] + t[:, None] * ab[None, :]
        d = np.linalg.norm(pts - cp, axis=1)
        better = d < best_d
        best_d[better] = d[better]
        best_cp[better] = cp[better]
    return best_d, best_cp


def _sample_vertex_rgb(mesh_ob: bpy.types.Object, img_path: str) -> np.ndarray:
    """Sample average BaseColor RGB per vertex from UV map and disk image (fast numpy)."""
    me = mesh_ob.data
    n_verts = len(me.vertices)
    im = bpy.data.images.load(img_path, check_existing=False)
    im.colorspace_settings.name = "sRGB"
    w, h = int(im.size[0]), int(im.size[1])
    buf = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    arr = buf.reshape(h, w, 4)[:, :, :3]

    uv_layer = me.uv_layers.active.data
    n_loops = len(me.loops)
    loop_vi = np.empty(n_loops, dtype=np.int32)
    me.loops.foreach_get("vertex_index", loop_vi)
    uvs = np.empty(n_loops * 2, dtype=np.float32)
    uv_layer.foreach_get("uv", uvs)
    uvs = uvs.reshape(-1, 2)

    ix = np.clip((np.mod(uvs[:, 0], 1.0) * (w - 1)).astype(np.int32), 0, w - 1)
    iy = np.clip((np.mod(uvs[:, 1], 1.0) * (h - 1)).astype(np.int32), 0, h - 1)
    loop_rgb = arr[iy, ix]

    vert_rgb = np.zeros((n_verts, 3), dtype=np.float64)
    vert_cnt = np.zeros(n_verts, dtype=np.int32)
    np.add.at(vert_rgb, loop_vi, loop_rgb)
    np.add.at(vert_cnt, loop_vi, 1)
    vert_rgb /= np.maximum(vert_cnt[:, None], 1)
    return vert_rgb


def _arm_x_at_z_full(
    z_arr: np.ndarray,
    sh: np.ndarray,
    el: np.ndarray,
    wr: np.ndarray,
    tip: np.ndarray,
) -> np.ndarray:
    """Piecewise-linear arm centerline X coordinate from shoulder -> elbow -> wrist -> middle fingertip."""
    out = np.empty_like(z_arr, dtype=np.float64)
    m0 = z_arr >= sh[2]
    m1 = (z_arr < sh[2]) & (z_arr >= el[2])
    m2 = (z_arr < el[2]) & (z_arr >= wr[2])
    m3 = (z_arr < wr[2]) & (z_arr >= tip[2])
    m4 = z_arr < tip[2]

    out[m0] = sh[0]
    t1 = (sh[2] - z_arr[m1]) / max(float(sh[2] - el[2]), 1e-6)
    out[m1] = sh[0] + t1 * (el[0] - sh[0])

    t2 = (el[2] - z_arr[m2]) / max(float(el[2] - wr[2]), 1e-6)
    out[m2] = el[0] + t2 * (wr[0] - el[0])

    t3 = (wr[2] - z_arr[m3]) / max(float(wr[2] - tip[2]), 1e-6)
    out[m3] = wr[0] + t3 * (tip[0] - wr[0])

    out[m4] = tip[0]
    return out


def _isolate_skirt_pouch_and_torso_weights(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    src_bc_path: str,
) -> dict:
    """Surgical weight-bleed fix for C05_Oriang:
    Strips ALL arm/hand/finger weights from the orange/green/magenta tiered skirt, black hip pouch,
    maroon pants, lower grey sling, and medial torso while strictly preserving clean arm/forearm/hand
    skinning. Reassigns stripped verts via clean-body KDTree + bounded non-arm smoothing.
    """
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_verts = len(me.vertices)
    bones = arm_ob.data.bones

    co = np.empty(n_verts * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    x = co[:, 0]
    z = co[:, 2]

    arm_keywords = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
    arm_l_names = {
        b.name for b in bones if b.name.endswith("_l") and any(k in b.name for k in arm_keywords)
    }
    arm_r_names = {
        b.name for b in bones if b.name.endswith("_r") and any(k in b.name for k in arm_keywords)
    }
    lower_l_names = {n for n in arm_l_names if not n.startswith("upperarm")}
    lower_r_names = {n for n in arm_r_names if not n.startswith("upperarm")}
    all_arm_names = arm_l_names | arm_r_names
    torso_bone_names = ["pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05"]

    def bone_segs(names):
        return [
            (np.array(bones[n].head_local, dtype=np.float64), np.array(bones[n].tail_local, dtype=np.float64))
            for n in names
            if n in bones
        ]

    d_arm_l, _ = _min_dist_to_segments(co, bone_segs(arm_l_names))
    d_arm_r, _ = _min_dist_to_segments(co, bone_segs(arm_r_names))
    d_lower_l, _ = _min_dist_to_segments(co, bone_segs(lower_l_names))
    d_lower_r, _ = _min_dist_to_segments(co, bone_segs(lower_r_names))
    d_arm_min = np.minimum(d_arm_l, d_arm_r)

    sh_l = np.array(bones["upperarm_l"].head_local, dtype=np.float64)
    el_l = np.array(bones["lowerarm_l"].head_local, dtype=np.float64)
    wr_l = np.array(bones["hand_l"].head_local, dtype=np.float64)
    tip_l = np.array(bones["middle_03_l"].tail_local, dtype=np.float64)

    sh_r = np.array(bones["upperarm_r"].head_local, dtype=np.float64)
    el_r = np.array(bones["lowerarm_r"].head_local, dtype=np.float64)
    wr_r = np.array(bones["hand_r"].head_local, dtype=np.float64)
    tip_r = np.array(bones["middle_03_r"].tail_local, dtype=np.float64)

    sh_z = 0.5 * (sh_l[2] + sh_r[2])
    el_z = 0.5 * (el_l[2] + el_r[2])
    tip_z = min(float(tip_l[2]), float(tip_r[2]))

    x_arm_l = _arm_x_at_z_full(z, sh_l, el_l, wr_l, tip_l)
    x_arm_r = _arm_x_at_z_full(z, sh_r, el_r, wr_r, tip_r)

    # Strict geometric protection for true arm/sleeve/forearm/hand/finger vertices
    arm_protect_l = (d_arm_l < 0.055) & (x >= x_arm_l - 0.038)
    arm_protect_r = (d_arm_r < 0.055) & (x <= x_arm_r + 0.038)
    arm_protect = arm_protect_l | arm_protect_r

    # Target ONLY below-waist skirt/pouch/pants/feet zone (z <= min(el_z - 0.045, 0.545))
    # so white T-shirt sleeves & maroon 3/4 sleeves keep 100% of their original clean Tripo skinning!
    z_skirt_top = min(el_z - 0.045, 0.545)
    below_hands = z < (tip_z - 0.025)
    medial_skirt_pouch = (z <= z_skirt_top) & (x < x_arm_l - 0.038) & (x > x_arm_r + 0.038)
    far_skirt_pouch = (z <= z_skirt_top) & (d_arm_l > 0.055) & (d_arm_r > 0.055)

    body_strip_mask = (below_hands | medial_skirt_pouch | far_skirt_pouch) & (~arm_protect)

    # Ensure spine/pelvis groups exist
    for bname in torso_bone_names:
        if bname not in mesh_ob.vertex_groups:
            mesh_ob.vertex_groups.new(name=bname)

    vg_idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    vg_name_to_obj = {vg.name: vg for vg in mesh_ob.vertex_groups}

    cur_weights = []
    for v in me.vertices:
        wdict = {}
        for g in v.groups:
            if g.weight > 1e-6 and g.group in vg_idx_to_name:
                wdict[vg_idx_to_name[g.group]] = float(g.weight)
        cur_weights.append(wdict)

    # Build adjacency for bounded smoothing of reassigned skirt/pouch/torso vertices
    adj = [[] for _ in range(n_verts)]
    n_edges = len(me.edges)
    ek = np.empty(n_edges * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", ek)
    ek = ek.reshape(-1, 2)
    for a_i, b_i in ek:
        adj[a_i].append(b_i)
        adj[b_i].append(a_i)

    # KDTree of ALREADY-CLEAN body/skirt/leg vertices (0 arm weight, >=0.70 body/leg weight)
    body_valid_bones = set(torso_bone_names) | {
        b.name for b in bones if any(k in b.name for k in ("thigh", "calf", "foot", "ball"))
    }
    clean_body_indices = []
    for i in range(n_verts):
        if not body_strip_mask[i]:
            continue
        wd = cur_weights[i]
        arm_w = sum(w for bn, w in wd.items() if bn in all_arm_names)
        body_w = sum(w for bn, w in wd.items() if bn in body_valid_bones)
        if arm_w < 0.01 and body_w > 0.70:
            clean_body_indices.append(i)

    body_kd = None
    if clean_body_indices:
        body_kd = KDTree(len(clean_body_indices))
        for k_i, vi in enumerate(clean_body_indices):
            body_kd.insert(Vector(co[vi].tolist()), k_i)
        body_kd.balance()

    spine_z_all = {
        bn: 0.5 * (float(bones[bn].head_local.z) + float(bones[bn].tail_local.z))
        for bn in torso_bone_names
    }

    def smooth_spine_fallback(z_val: float) -> dict:
        raw = {bn: math.exp(-0.5 * ((z_val - spine_z_all[bn]) / 0.065) ** 2) for bn in torso_bone_names}
        top = sorted(raw.items(), key=lambda kv: kv[1], reverse=True)[:3]
        s = sum(w for _, w in top)
        return {bn: w / s for bn, w in top}

    stats = {
        "z_skirt_top": round(float(z_skirt_top), 5),
        "arm_protect_verts": int(arm_protect.sum()),
        "body_strip_mask_verts": int(body_strip_mask.sum()),
        "body_verts_stripped": 0,
        "reassigned_via_kdtree": 0,
        "cross_side_stripped": 0,
    }

    modified_body = set()

    for i in range(n_verts):
        wd = cur_weights[i]
        if not wd:
            continue

        if body_strip_mask[i]:
            arm_w = sum(w for bn, w in wd.items() if bn in all_arm_names)
            if arm_w > 0.0:
                stats["body_verts_stripped"] += 1
                rem = {bn: w for bn, w in wd.items() if bn not in all_arm_names}
                rem_sum = sum(rem.values())
                if rem_sum >= 0.30:
                    cur_weights[i] = {bn: w / rem_sum for bn, w in rem.items()}
                elif body_kd is not None:
                    _, k_i, _ = body_kd.find(Vector(co[i].tolist()))
                    cur_weights[i] = dict(cur_weights[clean_body_indices[k_i]])
                    stats["reassigned_via_kdtree"] += 1
                else:
                    cur_weights[i] = smooth_spine_fallback(float(z[i]))
                modified_body.add(i)
            continue

        # Remaining verts (arms/sleeves/upper torso): ONLY strip impossible cross-side arm bleed
        changed = False
        new_wd = dict(wd)
        if x[i] < 0.02:
            for bn in list(new_wd):
                if bn in arm_l_names:
                    del new_wd[bn]
                    changed = True
                    stats["cross_side_stripped"] += 1
        if x[i] > -0.02:
            for bn in list(new_wd):
                if bn in arm_r_names:
                    del new_wd[bn]
                    changed = True
                    stats["cross_side_stripped"] += 1

        if changed:
            rem_sum = sum(new_wd.values())
            if rem_sum > 1e-4:
                cur_weights[i] = {bn: w / rem_sum for bn, w in new_wd.items()}
            elif body_kd is not None and d_arm_min[i] > 0.055:
                _, k_i, _ = body_kd.find(Vector(co[i].tolist()))
                cur_weights[i] = dict(cur_weights[clean_body_indices[k_i]])
                stats["reassigned_via_kdtree"] += 1
            else:
                cur_weights[i] = smooth_spine_fallback(float(z[i]))

    # 3 gentle Laplacian smoothing passes strictly on modified body/skirt/pouch vertices + 1-ring body border
    smooth_region = set(modified_body)
    for vi in list(modified_body):
        for nb in adj[vi]:
            if body_strip_mask[nb]:
                smooth_region.add(nb)

    for _ in range(3):
        next_w = {}
        for vi in smooth_region:
            nbs = [nb for nb in adj[vi] if body_strip_mask[nb]]
            if not nbs:
                continue
            acc = {}
            for bn, w in cur_weights[vi].items():
                if bn not in all_arm_names:
                    acc[bn] = acc.get(bn, 0.0) + 0.55 * w
            nb_scale = 0.45 / len(nbs)
            for nb in nbs:
                for bn, w in cur_weights[nb].items():
                    if bn not in all_arm_names:
                        acc[bn] = acc.get(bn, 0.0) + nb_scale * w
            s = sum(acc.values())
            if s > 1e-6:
                next_w[vi] = {bn: w / s for bn, w in acc.items()}
        for vi, wd in next_w.items():
            cur_weights[vi] = wd

    # Write cleaned weights back via pure bpy.data API
    all_idx = list(range(n_verts))
    for vg in mesh_ob.vertex_groups:
        vg.remove(all_idx)

    by_group = {}
    for vi, wd in enumerate(cur_weights):
        for bn, w in wd.items():
            if w > 1e-6 and bn in vg_name_to_obj:
                by_group.setdefault(bn, []).append((vi, w))
    for bn, pairs in by_group.items():
        vg = vg_name_to_obj[bn]
        for vi, w in pairs:
            vg.add((vi,), w, "REPLACE")
    me.update()

    stats["body_strip_mask_array"] = body_strip_mask
    stats["sh_z"] = float(sh_z)
    return stats


def _smooth_high_stretch_creases(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    body_strip_mask: np.ndarray,
    target_ratio: float = 4.2,
    max_passes: int = 10,
) -> dict:
    """Eliminate raw Tripo 1-edge armpit/ribcage weight cliffs (e.g. 0.0 -> 0.49 across 6.8mm)
    by iteratively smoothing ONLY a bounded 3-hop patch around edges with stretch > 3.5x across
    the 3 stress poses, strictly keeping `body_strip_mask` (skirt/pouch) locked at 0 arm weight.
    """
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_verts = len(me.vertices)
    rest_co = np.empty(n_verts * 3, dtype=np.float32)
    me.vertices.foreach_get("co", rest_co)
    rest_co = rest_co.reshape(-1, 3).astype(np.float64)

    n_edges = len(me.edges)
    ek = np.empty(n_edges * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", ek)
    ek = ek.reshape(-1, 2)
    rest_elen = np.linalg.norm(rest_co[ek[:, 0]] - rest_co[ek[:, 1]], axis=1)
    valid_e = rest_elen > 0.003
    valid_ek = ek[valid_e]
    valid_rlen = rest_elen[valid_e]

    adj = [[] for _ in range(n_verts)]
    for a_i, b_i in ek:
        ia, ib = int(a_i), int(b_i)
        adj[ia].append(ib)
        adj[ib].append(ia)

    vg_idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    vg_name_to_obj = {vg.name: vg for vg in mesh_ob.vertex_groups}

    history = []
    for p_idx in range(max_passes):
        hot_verts = set()
        worst_ratio = 0.0
        for pname in ("arms_overhead", "elbows_knees_110", "squat"):
            pl.apply_stress_pose(arm_ob, pname)
            deps = bpy.context.evaluated_depsgraph_get()
            eval_ob = mesh_ob.evaluated_get(deps)
            tmp_me = eval_ob.to_mesh()
            def_co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
            tmp_me.vertices.foreach_get("co", def_co)
            def_co = def_co.reshape(-1, 3).astype(np.float64)
            eval_ob.to_mesh_clear()

            def_elen = np.linalg.norm(def_co[valid_ek[:, 0]] - def_co[valid_ek[:, 1]], axis=1)
            ratios = def_elen / valid_rlen
            p_max = float(ratios.max())
            if p_max > worst_ratio:
                worst_ratio = p_max
            bad_idx = np.flatnonzero(ratios > 3.4)
            for ei in bad_idx:
                hot_verts.add(int(valid_ek[ei, 0]))
                hot_verts.add(int(valid_ek[ei, 1]))
        pl.reset_pose(arm_ob)

        if worst_ratio <= target_ratio or not hot_verts:
            history.append({"pass": p_idx, "worst_ratio": round(worst_ratio, 3), "patched": 0})
            break

        # Expand hot vertices by 4 hops, strictly excluding locked skirt/pouch mask
        patch = {vi for vi in hot_verts if not body_strip_mask[vi]}
        frontier = set(patch)
        for _ in range(4):
            nxt = set()
            for vi in frontier:
                for nb in adj[vi]:
                    if (nb not in patch) and (not body_strip_mask[nb]):
                        nxt.add(nb)
            patch |= nxt
            frontier = nxt
            if not frontier:
                break

        if not patch:
            history.append({"pass": p_idx, "worst_ratio": round(worst_ratio, 3), "patched": 0})
            break

        # Read weights for patch + 1-ring boundary neighbors
        read_set = set(patch)
        for vi in patch:
            read_set.update(adj[vi])

        w_map = {}
        for vi in read_set:
            wd = {}
            for g in me.vertices[vi].groups:
                if g.weight > 1e-6 and g.group in vg_idx_to_name:
                    wd[vg_idx_to_name[g.group]] = float(g.weight)
            w_map[vi] = wd

        # 6 gentle Laplacian iterations inside patch for wide, silky armpit ramp
        for _ in range(6):
            nxt_w = {}
            for vi in patch:
                nbs = adj[vi]
                if not nbs:
                    continue
                acc = {}
                for bn, w in w_map[vi].items():
                    acc[bn] = acc.get(bn, 0.0) + 0.45 * w
                nb_scale = 0.55 / len(nbs)
                for nb in nbs:
                    for bn, w in w_map[nb].items():
                        acc[bn] = acc.get(bn, 0.0) + nb_scale * w
                top = sorted(((bn, w) for bn, w in acc.items() if w >= 0.005), key=lambda kv: kv[1], reverse=True)[:4]
                if not top:
                    top = sorted(acc.items(), key=lambda kv: kv[1], reverse=True)[:1]
                s = sum(w for _, w in top)
                if s > 1e-6:
                    nxt_w[vi] = {bn: w / s for bn, w in top}
            for vi, wd in nxt_w.items():
                w_map[vi] = wd

        # Write back ONLY patch vertices via Data API
        patch_list = sorted(int(v) for v in patch)
        for vg in mesh_ob.vertex_groups:
            vg.remove(patch_list)
        by_group = {}
        for vi in patch_list:
            for bn, w in w_map[vi].items():
                if w > 1e-6 and bn in vg_name_to_obj:
                    by_group.setdefault(bn, []).append((vi, w))
        for bn, pairs in by_group.items():
            vg = vg_name_to_obj[bn]
            for vi, w in pairs:
                vg.add((vi,), w, "REPLACE")
        me.update()

        history.append({"pass": p_idx, "worst_ratio_before": round(worst_ratio, 3), "patched": len(patch_list)})

    return {"passes": history}


def _verify_stress_poses(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    body_strip_mask: np.ndarray,
    sh_z: float,
) -> dict:
    """Evaluate all 3 stress poses via depsgraph to prove ZERO skirt/pouch wing lift in arms_overhead,
    then strictly restore rest pose and assert 0 non-identity pose bones.
    """
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_verts = len(me.vertices)
    rest_co = np.empty(n_verts * 3, dtype=np.float32)
    me.vertices.foreach_get("co", rest_co)
    rest_co = rest_co.reshape(-1, 3).astype(np.float64)

    n_edges = len(me.edges)
    ek = np.empty(n_edges * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", ek)
    ek = ek.reshape(-1, 2)
    rest_elen = np.linalg.norm(rest_co[ek[:, 0]] - rest_co[ek[:, 1]], axis=1)
    valid_e = rest_elen > 0.003

    skirt_pouch_region = body_strip_mask & (rest_co[:, 2] >= 0.25) & (rest_co[:, 2] <= 0.56)

    results = {}
    for pname in ("arms_overhead", "elbows_knees_110", "squat"):
        pl.apply_stress_pose(arm_ob, pname)
        deps = bpy.context.evaluated_depsgraph_get()
        eval_ob = mesh_ob.evaluated_get(deps)
        tmp_me = eval_ob.to_mesh()
        def_co = np.empty(len(tmp_me.vertices) * 3, dtype=np.float32)
        tmp_me.vertices.foreach_get("co", def_co)
        def_co = def_co.reshape(-1, 3).astype(np.float64)
        eval_ob.to_mesh_clear()

        def_elen = np.linalg.norm(def_co[ek[:, 0]] - def_co[ek[:, 1]], axis=1)
        ratios = def_elen[valid_e] / rest_elen[valid_e]
        disp = np.linalg.norm(def_co - rest_co, axis=1)

        pstat = {
            "max_edge_stretch": round(float(ratios.max()), 3),
            "p999_edge_stretch": round(float(np.percentile(ratios, 99.9)), 3),
            "edges_over_3x": int((ratios > 3.0).sum()),
        }
        if pname == "arms_overhead":
            sp_max_d = float(disp[skirt_pouch_region].max()) if int(skirt_pouch_region.sum()) > 0 else 0.0
            pstat["skirt_pouch_max_disp_m"] = round(sp_max_d, 5)
            assert sp_max_d < 0.02, f"{CID} skirt/pouch still moved {sp_max_d:.4f}m in arms_overhead!"
        assert pstat["p999_edge_stretch"] < 5.0 and pstat["max_edge_stretch"] < 14.0, (
            f"{CID} {pname} stretch failed: p999={pstat['p999_edge_stretch']} (req <5.0), "
            f"max={pstat['max_edge_stretch']} (req <14.0)!"
        )
        results[pname] = pstat

    pl.reset_pose(arm_ob)
    non_id = 0
    for pb in arm_ob.pose.bones:
        if pb.location.length > 1e-6 or (pb.scale - Vector((1.0, 1.0, 1.0))).length > 1e-6:
            non_id += 1
        elif abs(pb.rotation_quaternion.w - 1.0) > 1e-5 or Vector(pb.rotation_quaternion[1:]).length > 1e-5:
            non_id += 1
    assert non_id == 0, f"{CID} failed to reset {non_id} pose bones to rest!"
    results["rest_pose_non_identity_bones"] = non_id
    return results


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

    # 7. Surgical tiered-skirt, hip-pouch & torso weight isolation BEFORE final weight normalization
    detected_bc = pl._detect_basecolor_path(mesh_ob)
    src_bc = detected_bc if (detected_bc and os.path.isfile(detected_bc)) else FALLBACK_BC_PATH
    iso = _isolate_skirt_pouch_and_torso_weights(mesh_ob, arm_ob, src_bc)
    body_strip_mask = iso.pop("body_strip_mask_array")
    sh_z = iso.pop("sh_z")

    # 8. Pure Data API weight cleanup + localized crease smoothing for raw Tripo armpit cliffs
    pl.clean_weights_data_api(
        mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True
    )
    crease_smooth = _smooth_high_stretch_creases(mesh_ob, arm_ob, body_strip_mask)
    weights = pl.clean_weights_data_api(
        mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True
    )

    # 9. Verify deformation across all 3 stress poses (proves 0 skirt/pouch wing lift & <5x stretch)
    pose_check = _verify_stress_poses(mesh_ob, arm_ob, body_strip_mask, sh_z)

    # 10. Build uniform 2K lossless PNG textures (BC, N, ORM) & wire M_<CID>
    tex = pl.build_uniform_2k_textures(
        mesh_ob,
        CID,
        out_tex_dir=pl.TEX_DIR,
        src_normal_path=None,
        src_bc_path=src_bc,
    )
    assert len(mesh_ob.material_slots) == 1 and mesh_ob.material_slots[0].material.name == f"M_{CID}"

    # 11. Finalize standalone .blend (collection <CID>, <CID>_Armature STICK, <CID> mesh, copy=True)
    saved_blend = pl.finalize_character_scene(mesh_ob, arm_ob, CID, OUT_BLEND, copy=True)
    assert os.path.isfile(saved_blend) and os.path.getsize(saved_blend) > 50_000

    for ob in (arm_ob, mesh_ob):
        assert tuple(round(float(x), 5) for x in ob.location) == (0.0, 0.0, 0.0), f"{ob.name} loc != 0"
        assert tuple(round(float(x), 5) for x in ob.rotation_euler) == (0.0, 0.0, 0.0), f"{ob.name} rot != 0"
        assert tuple(round(float(x), 5) for x in ob.scale) == (1.0, 1.0, 1.0), f"{ob.name} scale != 1"

    # 12. Frame live 3D Viewport cleanly in MATERIAL preview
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
        "weight_isolation": iso,
        "crease_smooth": crease_smooth,
        "weights": weights,
        "pose_stress_verify": pose_check,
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
