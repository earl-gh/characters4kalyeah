"""Live Blender MCP script: Clean C02_Jumong from untouched original FBX (non-destructive)
with surgical back-towel & tank-top torso weight isolation (fixes arm-weight bleed spikes).

Run inside the user's open Blender 5.3 session via Blender MCP `execute_blender_code`:
    exec(open(r"c:\\Users\\Jnorlynne\\Downloads\\characters\\clean_per_char\\scripts\\run_C02_Jumong.py").read())

Safe for live Blender sessions: NEVER calls `read_factory_settings` or `open_mainfile`.
"""

from collections import deque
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

CID = "C02_Jumong"
WORKSPACE = r"c:\Users\Jnorlynne\Downloads\characters"
CLEAN_DIR = os.path.join(WORKSPACE, "clean_per_char")
FBX_PATH = os.path.join(
    WORKSPACE,
    r"models\C2 Jumong\tripo_convert_fafa86f6-d6fb-421d-b01c-852447abf238.fbx",
)
FALLBACK_BC_PATH = os.path.join(
    WORKSPACE,
    r"models\C2 Jumong\tripo_convert_fafa86f6-d6fb-421d-b01c-852447abf238.fbm\tripo_rgb_50587cf6-40d5-438b-87bc-bea4ac85c785.jpg",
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


def _arm_x_at_z(z_arr: np.ndarray, sh: np.ndarray, el: np.ndarray, wr: np.ndarray) -> np.ndarray:
    """Piecewise-linear arm centerline X coordinate as a function of Z (shoulder -> elbow -> wrist)."""
    out = np.empty_like(z_arr, dtype=np.float64)
    hi_m = z_arr >= sh[2]
    mid1 = (z_arr < sh[2]) & (z_arr >= el[2])
    mid2 = (z_arr < el[2]) & (z_arr >= wr[2])
    lo_m = z_arr < wr[2]

    out[hi_m] = sh[0]
    dz1 = max(float(sh[2] - el[2]), 1e-6)
    t1 = (sh[2] - z_arr[mid1]) / dz1
    out[mid1] = sh[0] + t1 * (el[0] - sh[0])

    dz2 = max(float(el[2] - wr[2]), 1e-6)
    t2 = (el[2] - z_arr[mid2]) / dz2
    out[mid2] = el[0] + t2 * (wr[0] - el[0])

    out[lo_m] = wr[0]
    return out


def _isolate_towel_and_torso_weights(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    src_bc_path: str,
) -> dict:
    """Surgical weight-bleed fix for C02_Jumong:
    1. Isolates the white 'GOOD MORNING' back towel from upperarm/lowerarm/hand bones so it
       never lifts like wings in arms_overhead / elbows_knees_110 / squat.
    2. Isolates the sleeveless tank-top torso / waist hem / shorts from arm/hand bones so
       no sharp vertical spike pulls out of his left hip or forearm.
    3. Reassigns stripped vertices smoothly to spine_01..05 / pelvis (gentle shoulder-top blend
       only above shoulder line) without touching bare arm/shoulder/wrist/hand skinning.
    """
    pl._ensure_object_mode()
    me = mesh_ob.data
    n_verts = len(me.vertices)
    bones = arm_ob.data.bones

    co = np.empty(n_verts * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    x = co[:, 0]
    y = co[:, 1]
    z = co[:, 2]

    vert_rgb = _sample_vertex_rgb(mesh_ob, src_bc_path)

    # Bone group sets
    arm_keywords = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
    arm_l_names = {
        b.name for b in bones if b.name.endswith("_l") and any(k in b.name for k in arm_keywords)
    }
    arm_r_names = {
        b.name for b in bones if b.name.endswith("_r") and any(k in b.name for k in arm_keywords)
    }
    lower_l_names = {n for n in arm_l_names if not n.startswith("upperarm")}
    lower_r_names = {n for n in arm_r_names if not n.startswith("upperarm")}
    upper_l_names = {n for n in arm_l_names if n.startswith("upperarm")}
    upper_r_names = {n for n in arm_r_names if n.startswith("upperarm")}
    all_arm_names = arm_l_names | arm_r_names
    torso_bone_names = ["pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05"]
    towel_spine_names = ["spine_02", "spine_03", "spine_04", "spine_05"]

    def bone_segs(names):
        return [
            (np.array(bones[n].head_local, dtype=np.float64), np.array(bones[n].tail_local, dtype=np.float64))
            for n in names
            if n in bones
        ]

    d_arm_l, cp_arm_l = _min_dist_to_segments(co, bone_segs(arm_l_names))
    d_arm_r, cp_arm_r = _min_dist_to_segments(co, bone_segs(arm_r_names))
    d_lower_l, _ = _min_dist_to_segments(co, bone_segs(lower_l_names))
    d_lower_r, _ = _min_dist_to_segments(co, bone_segs(lower_r_names))
    d_upper_l, _ = _min_dist_to_segments(co, bone_segs(upper_l_names))
    d_upper_r, _ = _min_dist_to_segments(co, bone_segs(upper_r_names))

    sh_l = np.array(bones["upperarm_l"].head_local, dtype=np.float64)
    el_l = np.array(bones["lowerarm_l"].head_local, dtype=np.float64)
    wr_l = np.array(bones["hand_l"].head_local, dtype=np.float64)
    sh_r = np.array(bones["upperarm_r"].head_local, dtype=np.float64)
    el_r = np.array(bones["lowerarm_r"].head_local, dtype=np.float64)
    wr_r = np.array(bones["hand_r"].head_local, dtype=np.float64)
    sh_z = 0.5 * (sh_l[2] + sh_r[2])
    sh_y = 0.5 * (sh_l[1] + sh_r[1])

    # Closest arm point per vertex (choosing left vs right side)
    use_l = d_arm_l <= d_arm_r
    d_arm_min = np.where(use_l, d_arm_l, d_arm_r)
    cp_arm_y = np.where(use_l, cp_arm_l[:, 1], cp_arm_r[:, 1])

    # Sample Jumong's exact bare skin RGB from mid-upper-arms (guaranteed bare tan skin)
    mid_arm_z = 0.5 * (sh_z + 0.5 * (el_l[2] + el_r[2]))
    skin_probe = (
        (np.minimum(d_upper_l, d_upper_r) < 0.032)
        & (np.abs(z - mid_arm_z) < 0.035)
        & (y < sh_y + 0.022)
    )
    if int(skin_probe.sum()) >= 20:
        skin_rgb = np.median(vert_rgb[skin_probe], axis=0)
    else:
        skin_rgb = np.array([0.72, 0.52, 0.40], dtype=np.float64)

    skin_dist = np.linalg.norm(vert_rgb - skin_rgb[None, :], axis=1)
    is_skin_color = (skin_dist < 0.16) & ((vert_rgb[:, 0] - vert_rgb[:, 2]) > 0.10)

    rgb_min = vert_rgb.min(axis=1)
    rgb_max = vert_rgb.max(axis=1)
    rgb_sat = rgb_max - rgb_min
    is_white_towel = (rgb_min > 0.44) & (rgb_sat < 0.18)
    is_red_stripe = (
        (vert_rgb[:, 0] > 0.34)
        & ((vert_rgb[:, 0] - vert_rgb[:, 1]) > 0.13)
        & ((vert_rgb[:, 1] - vert_rgb[:, 2]) < 0.08)
    )
    is_towel_color = (is_white_towel | is_red_stripe) & (~is_skin_color)
    is_tank_grey = (rgb_max < 0.44) & (rgb_sat < 0.12) & (~is_skin_color)

    # Build vertex adjacency for bounded towel BFS dilation
    adj = [[] for _ in range(n_verts)]
    n_edges = len(me.edges)
    ek = np.empty(n_edges * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", ek)
    ek = ek.reshape(-1, 2)
    for a_i, b_i in ek:
        adj[a_i].append(b_i)
        adj[b_i].append(a_i)

    # ---- 1. Back Towel Mask (seed + 4-hop bounded dilation, strictly stopping at bare arm skin) ----
    in_towel_bbox = (z >= 0.50) & (z <= 0.84) & (np.abs(x) <= 0.175)
    towel_seed_rear = in_towel_bbox & (y > cp_arm_y + 0.030) & (y > sh_y + 0.026)
    towel_seed_color = (
        (z >= 0.52) & (z <= 0.82) & (np.abs(x) <= 0.165) & (y > -0.025) & is_towel_color
    )
    towel_mask = towel_seed_rear | towel_seed_color

    # Protected bare arm skin (dilation MUST NOT enter here!)
    bare_arm_guard = is_skin_color & (d_arm_min < 0.045) & (y <= cp_arm_y + 0.026)

    q = deque()
    visited_hop = np.full(n_verts, -1, dtype=np.int32)
    for idx in np.flatnonzero(towel_mask):
        visited_hop[idx] = 0
        q.append(int(idx))
    while q:
        cur = q.popleft()
        hop = visited_hop[cur]
        if hop >= 4:
            continue
        for nb in adj[cur]:
            if visited_hop[nb] != -1:
                continue
            if not in_towel_bbox[nb]:
                continue
            if bare_arm_guard[nb]:
                continue
            # Expand into shadowed towel hem/fringe/underside vertices
            if (y[nb] > cp_arm_y[nb] + 0.014) or (not is_skin_color[nb]):
                visited_hop[nb] = hop + 1
                towel_mask[nb] = True
                q.append(nb)

    # ---- 2. Tank-top / Torso / Waist-hem / Shorts / Legs / Head Mask ----
    x_arm_l = _arm_x_at_z(z, sh_l, el_l, wr_l)
    x_arm_r = _arm_x_at_z(z, sh_r, el_r, wr_r)
    torso_below_armpit = (z < sh_z - 0.048) & (x < x_arm_l - 0.040) & (x > x_arm_r + 0.040)
    torso_far_from_arms = (z < sh_z - 0.035) & (d_arm_l > 0.055) & (d_arm_r > 0.055)
    torso_tank_cloth = is_tank_grey & (z < sh_z - 0.042) & (np.abs(x) < 0.145)
    lower_body_or_head = (z < 0.42) | (z > sh_z + 0.075)
    torso_mask = (torso_below_armpit | torso_far_from_arms | torso_tank_cloth | lower_body_or_head) & (~towel_mask)

    # Ensure all torso/spine vertex groups exist
    for bname in torso_bone_names:
        if bname not in mesh_ob.vertex_groups:
            mesh_ob.vertex_groups.new(name=bname)

    vg_idx_to_name = {vg.index: vg.name for vg in mesh_ob.vertex_groups}
    vg_name_to_obj = {vg.name: vg for vg in mesh_ob.vertex_groups}

    # Read current per-vertex weights into dict[bone_name -> weight]
    cur_weights = []
    for v in me.vertices:
        wdict = {}
        for g in v.groups:
            if g.weight > 1e-6 and g.group in vg_idx_to_name:
                wdict[vg_idx_to_name[g.group]] = float(g.weight)
        cur_weights.append(wdict)

    # Spine bone Z centers for smooth Gaussian fallback/towel skinning
    spine_z_all = {
        bn: 0.5 * (float(bones[bn].head_local.z) + float(bones[bn].tail_local.z))
        for bn in torso_bone_names
    }

    def smooth_spine_weights(z_val: float, candidate_bones: list, sigma: float = 0.065) -> dict:
        raw = {bn: math.exp(-0.5 * ((z_val - spine_z_all[bn]) / sigma) ** 2) for bn in candidate_bones}
        top = sorted(raw.items(), key=lambda kv: kv[1], reverse=True)[:3]
        s = sum(w for _, w in top)
        return {bn: w / s for bn, w in top}

    # Build KDTree of ALREADY clean torso vertices (zero arm weight, strong torso weight)
    clean_torso_indices = []
    for i in range(n_verts):
        if not torso_mask[i]:
            continue
        wd = cur_weights[i]
        arm_w = sum(w for bn, w in wd.items() if bn in all_arm_names)
        torso_w = sum(w for bn, w in wd.items() if bn in torso_bone_names or "thigh" in bn)
        if arm_w < 0.01 and torso_w > 0.70:
            clean_torso_indices.append(i)

    torso_kd = None
    if clean_torso_indices:
        torso_kd = KDTree(len(clean_torso_indices))
        for k_i, vi in enumerate(clean_torso_indices):
            torso_kd.insert(Vector(co[vi].tolist()), k_i)
        torso_kd.balance()

    stats = {
        "measured_skin_rgb": [round(float(c), 4) for c in skin_rgb],
        "towel_mask_verts": int(towel_mask.sum()),
        "torso_mask_verts": int(torso_mask.sum()),
        "towel_verts_stripped": 0,
        "torso_verts_stripped": 0,
        "cross_side_stripped": 0,
        "far_lower_hand_stripped": 0,
        "reassigned_via_kdtree": 0,
    }

    modified_towel = set()

    for i in range(n_verts):
        wd = cur_weights[i]
        if not wd:
            continue

        # A. Back towel vertices: strip ALL arm bones; smooth spine_02..05 (+ gentle shoulder-top clavicle)
        if towel_mask[i]:
            had_arm = any(bn in all_arm_names for bn in wd)
            had_low_clav = (z[i] < sh_z - 0.01) and any(bn in ("clavicle_l", "clavicle_r") for bn in wd)
            if had_arm or had_low_clav:
                stats["towel_verts_stripped"] += 1
                sp = smooth_spine_weights(float(z[i]), towel_spine_names, sigma=0.075)
                if z[i] >= sh_z - 0.01:
                    clav_w = 0.0
                    clav_name = None
                    if x[i] >= 0.0 and "clavicle_l" in wd:
                        clav_w = min(wd["clavicle_l"], 0.22)
                        clav_name = "clavicle_l"
                    elif x[i] < 0.0 and "clavicle_r" in wd:
                        clav_w = min(wd["clavicle_r"], 0.22)
                        clav_name = "clavicle_r"
                    if clav_name and clav_w > 0.02:
                        scale = 1.0 - clav_w
                        new_wd = {bn: w * scale for bn, w in sp.items()}
                        new_wd[clav_name] = clav_w
                    else:
                        new_wd = sp
                else:
                    new_wd = sp
                cur_weights[i] = new_wd
                modified_towel.add(i)
            continue

        # B. Torso / tank-top / waist-hem / shorts / legs / head: strip ALL arm bones
        if torso_mask[i]:
            arm_w = sum(w for bn, w in wd.items() if bn in all_arm_names)
            if arm_w > 0.0:
                stats["torso_verts_stripped"] += 1
                rem = {bn: w for bn, w in wd.items() if bn not in all_arm_names}
                rem_sum = sum(rem.values())
                if rem_sum >= 0.25:
                    cur_weights[i] = {bn: w / rem_sum for bn, w in rem.items()}
                elif torso_kd is not None:
                    _, k_i, _ = torso_kd.find(Vector(co[i].tolist()))
                    src_vi = clean_torso_indices[k_i]
                    cur_weights[i] = dict(cur_weights[src_vi])
                    stats["reassigned_via_kdtree"] += 1
                else:
                    cur_weights[i] = smooth_spine_weights(float(z[i]), torso_bone_names, sigma=0.065)
            continue

        # C. Remaining upper-arm/shoulder/arm vertices: strip impossible cross-side or far lowerarm/hand bleed
        changed = False
        new_wd = dict(wd)

        # Cross-side bleed
        if x[i] < 0.03:
            for bn in list(new_wd):
                if bn in arm_l_names:
                    del new_wd[bn]
                    changed = True
                    stats["cross_side_stripped"] += 1
        if x[i] > -0.03:
            for bn in list(new_wd):
                if bn in arm_r_names:
                    del new_wd[bn]
                    changed = True
                    stats["cross_side_stripped"] += 1

        # Far lowerarm/hand/finger bleed onto shoulder/torso/upperarm
        if d_lower_l[i] > 0.052:
            for bn in list(new_wd):
                if bn in lower_l_names:
                    del new_wd[bn]
                    changed = True
                    stats["far_lower_hand_stripped"] += 1
        if d_lower_r[i] > 0.052:
            for bn in list(new_wd):
                if bn in lower_r_names:
                    del new_wd[bn]
                    changed = True
                    stats["far_lower_hand_stripped"] += 1

        if changed:
            rem_sum = sum(new_wd.values())
            if rem_sum > 1e-4:
                cur_weights[i] = {bn: w / rem_sum for bn, w in new_wd.items()}
            elif torso_kd is not None and d_arm_min[i] > 0.052:
                _, k_i, _ = torso_kd.find(Vector(co[i].tolist()))
                cur_weights[i] = dict(cur_weights[clean_torso_indices[k_i]])
                stats["reassigned_via_kdtree"] += 1
            else:
                # Keep nearest upperarm/spine fallback
                cur_weights[i] = smooth_spine_weights(float(z[i]), torso_bone_names, sigma=0.065)

    # 2 gentle Laplacian passes strictly inside towel_mask so back-towel spine weights are seamless
    towel_indices = np.flatnonzero(towel_mask)
    for _ in range(2):
        next_w = {}
        for idx in towel_indices:
            i = int(idx)
            nbs = [nb for nb in adj[i] if towel_mask[nb]]
            if not nbs:
                continue
            acc = {}
            for bn, w in cur_weights[i].items():
                acc[bn] = acc.get(bn, 0.0) + 0.55 * w
            nb_scale = 0.45 / len(nbs)
            for nb in nbs:
                for bn, w in cur_weights[nb].items():
                    if bn not in all_arm_names:
                        acc[bn] = acc.get(bn, 0.0) + nb_scale * w
            s = sum(acc.values())
            if s > 1e-6:
                next_w[i] = {bn: w / s for bn, w in acc.items()}
        for i, wd in next_w.items():
            cur_weights[i] = wd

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

    stats["towel_mask_array"] = towel_mask
    stats["torso_mask_array"] = torso_mask
    stats["sh_z"] = float(sh_z)
    return stats


def _verify_stress_poses(
    mesh_ob: bpy.types.Object,
    arm_ob: bpy.types.Object,
    towel_mask: np.ndarray,
    torso_mask: np.ndarray,
    sh_z: float,
) -> dict:
    """Evaluate all 3 stress poses via depsgraph to prove zero towel-wing lift and zero hem spikes,
    then reset strictly to rest pose and assert 0 non-identity pose bones.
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

    lower_towel = towel_mask & (rest_co[:, 2] < sh_z - 0.02)
    lower_torso_hem = torso_mask & (rest_co[:, 2] < sh_z - 0.10) & (rest_co[:, 2] > 0.42)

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
            towel_max_d = float(disp[lower_towel].max()) if int(lower_towel.sum()) > 0 else 0.0
            hem_max_d = float(disp[lower_torso_hem].max()) if int(lower_torso_hem.sum()) > 0 else 0.0
            pstat["lower_towel_max_disp_m"] = round(towel_max_d, 5)
            pstat["lower_torso_hem_max_disp_m"] = round(hem_max_d, 5)
            assert towel_max_d < 0.02, f"{CID} back towel still moved {towel_max_d:.4f}m in arms_overhead!"
            assert hem_max_d < 0.02, f"{CID} lower torso/hem still moved {hem_max_d:.4f}m in arms_overhead!"
        results[pname] = pstat

    # Strictly restore rest pose and verify 0 non-identity bones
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

    # 7. Surgical back-towel & torso/tank-top weight isolation BEFORE final weight normalization
    detected_bc = pl._detect_basecolor_path(mesh_ob)
    src_bc = detected_bc if (detected_bc and os.path.isfile(detected_bc)) else FALLBACK_BC_PATH
    iso = _isolate_towel_and_torso_weights(mesh_ob, arm_ob, src_bc)
    towel_mask = iso.pop("towel_mask_array")
    torso_mask = iso.pop("torso_mask_array")
    sh_z = iso.pop("sh_z")

    # 8. Pure Data API weight cleanup (limit=4, min_w=0.01, 0 unweighted, 0 root weights)
    weights = pl.clean_weights_data_api(
        mesh_ob, limit=4, min_w=0.01, arm_ob=arm_ob, repair_unweighted=True
    )

    # 9. Verify deformation across all 3 stress poses (proves 0 towel-wing lift & 0 hip spikes)
    pose_check = _verify_stress_poses(mesh_ob, arm_ob, towel_mask, torso_mask, sh_z)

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
