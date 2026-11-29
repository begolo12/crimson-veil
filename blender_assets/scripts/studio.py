import os
import math
import json
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler, Matrix

PROJECT_ROOT = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil"
RENDER_DIR = f"{PROJECT_ROOT}/assets/rendered"
PREVIEW_DIR = f"{PROJECT_ROOT}/assets/previews"
BLEND_DIR = f"{PROJECT_ROOT}/blender_assets/blends"
TMP_DIR = f"{PROJECT_ROOT}/blender_assets/tmp"

for d in (RENDER_DIR, PREVIEW_DIR, BLEND_DIR, TMP_DIR):
    os.makedirs(d, exist_ok=True)


def clear_scene():
    # Safe clear that does NOT reset Blender preferences/addons (keeps live MCP server alive!)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)
    for c in list(bpy.data.cameras):
        bpy.data.cameras.remove(c)
    for img in list(bpy.data.images):
        if img.name != "Render Result":
            bpy.data.images.remove(img)


def detect_eevee_engine(scene):
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = candidate
            return candidate
        except TypeError as e:
            last_err = str(e)
    # Fallback: parse enum items
    items = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for it in items:
        if "EEVEE" in it:
            scene.render.engine = it
            return it
    scene.render.engine = items[0]
    return items[0]


def setup_render(width, height, transparent=True, samples=16):
    scene = bpy.context.scene
    engine = detect_eevee_engine(scene)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 15

    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = samples
        if hasattr(scene.eevee, "use_gtao"):
            scene.eevee.use_gtao = True

    try:
        scene.view_settings.view_transform = "AgX"
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except TypeError:
            scene.view_settings.look = "None"
    except TypeError:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.15
    return engine


def setup_world(bg_color=(0.03, 0.025, 0.05, 1.0), strength=0.45):
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("GothicWorld")
    world = scene.world
    world.use_nodes = True
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = bg_color
        bg.inputs[1].default_value = strength


def add_area_light(name, loc, target, color, energy, size=2.5):
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.color = color
    ldata.energy = energy
    ldata.size = size
    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.scene.collection.objects.link(lobj)
    lobj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lobj


def setup_gothic_lighting(target=(0.0, 0.0, 0.85), rim_color=(0.95, 0.22, 0.35), awakened=False):
    setup_world((0.04, 0.03, 0.07, 1.0), 0.55 if not awakened else 0.65)
    # 1. Cool moonlight key
    add_area_light("KeyLight", (-3.2, -3.6, 5.2), target, (0.78, 0.87, 1.0), 380.0, 3.0)
    # 2. Warm torch fill
    add_area_light("FillLight", (3.6, -2.5, 2.3), target, (1.0, 0.58, 0.30), 210.0, 2.8)
    # 3. Dramatic rim backlight
    add_area_light("RimLight", (0.2, 4.2, 3.8), target, rim_color, 560.0 if awakened else 420.0, 2.4)
    # 4. Subtle front bounce so dark armor reads cleanly at 64-96px
    add_area_light("FrontBounce", (0.0, -4.0, 2.2), target, (0.85, 0.88, 0.96), 110.0, 3.5)


def setup_ortho_camera(ortho_scale=2.7, target_z=0.85, elev_deg=36.0, azimuth_deg=12.0):
    cdata = bpy.data.cameras.new("OrthoCam")
    cdata.type = "ORTHO"
    cdata.ortho_scale = ortho_scale
    cdata.clip_start = 0.1
    cdata.clip_end = 100.0
    cobj = bpy.data.objects.new("OrthoCam", cdata)
    bpy.context.scene.collection.objects.link(cobj)
    dist = 10.0
    elev = math.radians(elev_deg)
    azim = math.radians(azimuth_deg)
    x = dist * math.cos(elev) * math.sin(azim)
    y = -dist * math.cos(elev) * math.cos(azim)
    z = target_z + dist * math.sin(elev)
    cobj.location = Vector((x, y, z))
    direction = Vector((0.0, 0.0, target_z)) - cobj.location
    cobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cobj
    return cobj


def setup_portrait_camera(target_z=1.32, dist=2.25, lens=62.0):
    cdata = bpy.data.cameras.new("PortraitCam")
    cdata.type = "PERSP"
    cdata.lens = lens
    cobj = bpy.data.objects.new("PortraitCam", cdata)
    bpy.context.scene.collection.objects.link(cobj)
    cobj.location = Vector((0.48, -dist, target_z + 0.12))
    direction = Vector((0.0, 0.0, target_z)) - cobj.location
    cobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cobj
    return cobj


def setup_topdown_camera(ortho_scale=4.0):
    cdata = bpy.data.cameras.new("TopDownCam")
    cdata.type = "ORTHO"
    cdata.ortho_scale = ortho_scale
    cobj = bpy.data.objects.new("TopDownCam", cdata)
    bpy.context.scene.collection.objects.link(cobj)
    cobj.location = Vector((0.0, 0.0, 10.0))
    cobj.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    bpy.context.scene.camera = cobj
    return cobj


def set_input_safe(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


def make_pbr_mat(
    name,
    base_color,
    metallic=0.0,
    roughness=0.5,
    emission_color=None,
    emission_strength=0.0,
    noise_scale=10.0,
    bump_strength=0.10,
    coat=0.0,
    alpha=1.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rgba = base_color if len(base_color) == 4 else (*base_color, 1.0)
    set_input_safe(bsdf, ["Base Color"], rgba)
    set_input_safe(bsdf, ["Metallic"], metallic)
    set_input_safe(bsdf, ["Roughness"], roughness)
    set_input_safe(bsdf, ["Coat Weight", "Clearcoat"], coat)
    if alpha < 1.0:
        set_input_safe(bsdf, ["Alpha"], alpha)
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"

    if emission_color and emission_strength > 0.0:
        ergba = emission_color if len(emission_color) == 4 else (*emission_color, 1.0)
        set_input_safe(bsdf, ["Emission Color", "Emission"], ergba)
        set_input_safe(bsdf, ["Emission Strength"], emission_strength)

    if bump_strength > 0.0:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 4.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.04
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_glow_shell_mat(name, color, strength=5.5, alpha=0.28):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    emis = nt.nodes.new("ShaderNodeEmission")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    math_mul = nt.nodes.new("ShaderNodeMath")
    math_mul.operation = "MULTIPLY"
    lw.inputs["Blend"].default_value = 0.35
    math_mul.inputs[1].default_value = alpha
    rgba = color if len(color) == 4 else (*color, 1.0)
    emis.inputs["Color"].default_value = rgba
    emis.inputs["Strength"].default_value = strength
    nt.links.new(lw.outputs["Facing"], math_mul.inputs[0])
    nt.links.new(math_mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    return mat


def create_empty(name, loc=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    if parent:
        obj.parent = parent
    return obj


def _finish_mesh(name, bm, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), subdiv=0, smooth=True):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, "XYZ")
    obj.scale = Vector(scale)
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    if subdiv > 0:
        mod = obj.modifiers.new("Subsurf", "SUBSURF")
        mod.levels = subdiv
        mod.render_levels = subdiv
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_part(name, kind, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), mat=None, parent=None, subdiv=0, smooth=True, segs=16):
    bm = bmesh.new()
    if kind == "cube":
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.08, segments=2, affect="EDGES")
    elif kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=0.5)
    elif kind == "icosphere":
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
    elif kind == "cylinder":
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=0.5, radius2=0.5, depth=1.0)
    elif kind == "cone":
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=0.5, radius2=0.02, depth=1.0)
    elif kind == "frustum":
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=0.5, radius2=0.28, depth=1.0)
    elif kind == "octa":
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5)
        smooth = False
    elif kind == "torus":
        # Create torus via rotated ring
        r_maj, r_min = 0.42, 0.10
        u_seg, v_seg = 24, 10
        verts_grid = []
        for i in range(u_seg):
            a = 2 * math.pi * i / u_seg
            ring = []
            for j in range(v_seg):
                b = 2 * math.pi * j / v_seg
                r = r_maj + r_min * math.cos(b)
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), r_min * math.sin(b))))
            verts_grid.append(ring)
        for i in range(u_seg):
            ni = (i + 1) % u_seg
            for j in range(v_seg):
                nj = (j + 1) % v_seg
                bm.faces.new((verts_grid[i][j], verts_grid[ni][j], verts_grid[ni][nj], verts_grid[i][nj]))
    else:
        bmesh.ops.create_cube(bm, size=1.0)
    return _finish_mesh(name, bm, mat=mat, parent=parent, loc=loc, rot=rot, scale=scale, subdiv=subdiv, smooth=smooth)


def add_limb(name, p0, p1, r0, r1, mat=None, parent=None, segs=12):
    v0 = Vector(p0)
    v1 = Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=length)
    mid = (v0 + v1) * 0.5
    rot = diff.to_track_quat("Z", "Y").to_euler()
    return _finish_mesh(name, bm, mat=mat, parent=parent, loc=mid, rot=rot, smooth=True)


def add_blade(name, length=1.2, width=0.18, thick=0.05, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    bm = bmesh.new()
    # Diamond cross-section sword blade tapering to sharp tip
    b0 = bm.verts.new((0.0, -thick, 0.0))
    b1 = bm.verts.new((width * 0.5, 0.0, 0.0))
    b2 = bm.verts.new((0.0, thick, 0.0))
    b3 = bm.verts.new((-width * 0.5, 0.0, 0.0))

    m0 = bm.verts.new((0.0, -thick * 0.8, length * 0.72))
    m1 = bm.verts.new((width * 0.42, 0.0, length * 0.72))
    m2 = bm.verts.new((0.0, thick * 0.8, length * 0.72))
    m3 = bm.verts.new((-width * 0.42, 0.0, length * 0.72))

    tip = bm.verts.new((0.0, 0.0, length))
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((b0, b1, m1, m0))
    bm.faces.new((b1, b2, m2, m1))
    bm.faces.new((b2, b3, m3, m2))
    bm.faces.new((b3, b0, m0, m3))
    bm.faces.new((m0, m1, tip))
    bm.faces.new((m1, m2, tip))
    bm.faces.new((m2, m3, tip))
    bm.faces.new((m3, m0, tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish_mesh(name, bm, mat=mat, parent=parent, loc=loc, rot=rot, smooth=False)


def add_cape(name, top_w=0.42, bot_w=0.78, length=1.05, curve=0.22, loc=(0, 0.18, 1.15), mat=None, parent=None):
    bm = bmesh.new()
    rows, cols = 6, 5
    grid = []
    for r in range(rows):
        t = r / (rows - 1)
        w = top_w + (bot_w - top_w) * t
        y = curve * (t ** 1.4) + 0.04 * math.sin(t * math.pi)
        z = -length * t
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) * 2.0 - 1.0
            x = u * w * 0.5
            wave_y = 0.04 * math.cos(u * math.pi) * t
            row_v.append(bm.verts.new((x, y + wave_y, z)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _finish_mesh(name, bm, mat=mat, parent=parent, loc=loc, subdiv=1, smooth=True)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.035
    return obj


def add_wing(name, side=1, span=1.1, height=0.85, loc=(0, 0.22, 1.05), mat_frame=None, mat_mem=None, parent=None):
    root = create_empty(name, loc=loc, parent=parent)
    s = float(side)
    # Wing bone struts
    p_base = Vector((0, 0, 0))
    p_mid = Vector((s * span * 0.48, 0.14, height * 0.42))
    p_tip = Vector((s * span, 0.25, height * 0.58))
    p_low1 = Vector((s * span * 0.82, 0.20, -height * 0.18))
    p_low2 = Vector((s * span * 0.42, 0.12, -height * 0.30))
    add_limb(f"{name}_b1", p_base, p_mid, 0.045, 0.035, mat_frame, root)
    add_limb(f"{name}_b2", p_mid, p_tip, 0.035, 0.015, mat_frame, root)
    add_limb(f"{name}_b3", p_mid, p_low1, 0.028, 0.012, mat_frame, root)
    add_limb(f"{name}_b4", p_mid, p_low2, 0.028, 0.012, mat_frame, root)
    # Membrane
    bm = bmesh.new()
    v0 = bm.verts.new(p_base)
    v1 = bm.verts.new(p_mid)
    v2 = bm.verts.new(p_tip)
    v3 = bm.verts.new(p_low1)
    v4 = bm.verts.new(p_low2)
    bm.faces.new((v0, v1, v4))
    bm.faces.new((v1, v3, v4))
    bm.faces.new((v1, v2, v3))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mem = _finish_mesh(f"{name}_mem", bm, mat=mat_mem, parent=root, smooth=True)
    sol = mem.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.018
    return root


def load_rgba(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size[0], img.size[1]
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    bpy.data.images.remove(img)
    arr = buf.reshape((h, w, 4))
    # Flip vertically so row 0 is top
    return arr[::-1, :, :].copy()


def save_rgba(arr_topdown, out_path, rgba=True):
    h, w, c = arr_topdown.shape
    flipped = np.ascontiguousarray(arr_topdown[::-1, :, :], dtype=np.float32)
    img = bpy.data.images.new("TmpSave", width=w, height=h, alpha=rgba)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(flipped.ravel())
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def stitch_horizontal(frame_paths, out_path):
    frames = [load_rgba(p) for p in frame_paths]
    sheet = np.concatenate(frames, axis=1)
    save_rgba(sheet, out_path, rgba=True)
    return sheet.shape[1], sheet.shape[0]


def qa_check_png(path, expected_w, expected_h, require_alpha=True):
    if not os.path.exists(path):
        return False, {"error": "missing"}
    arr = load_rgba(path)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    rgb = arr[:, :, :3]
    trans_ratio = float(np.mean(alpha < 0.05))
    opaque_ratio = float(np.mean(alpha > 0.5))
    rgb_std = float(np.std(rgb))
    ok = (w == expected_w and h == expected_h and rgb_std > 0.01)
    if require_alpha:
        ok = ok and (trans_ratio > 0.08) and (opaque_ratio > 0.02)
    return ok, {
        "width": w,
        "height": h,
        "trans_ratio": round(trans_ratio, 3),
        "opaque_ratio": round(opaque_ratio, 3),
        "rgb_std": round(rgb_std, 4),
    }


def nearest_resize(arr, new_w, new_h):
    h, w, c = arr.shape
    if w == new_w and h == new_h:
        return arr
    ys = (np.linspace(0, h - 1, new_h)).astype(np.int32)
    xs = (np.linspace(0, w - 1, new_w)).astype(np.int32)
    return arr[np.ix_(ys, xs)]


def alpha_composite(bg, fg):
    a = fg[:, :, 3:4]
    out_rgb = fg[:, :, :3] * a + bg[:, :, :3] * (1.0 - a)
    out_a = np.ones_like(a)
    return np.concatenate([out_rgb, out_a], axis=2)


def make_checkerboard(w, h, tile=12, c1=(0.11, 0.11, 0.15), c2=(0.16, 0.16, 0.21)):
    yy, xx = np.indices((h, w))
    mask = ((xx // tile) + (yy // tile)) % 2 == 0
    bg = np.zeros((h, w, 4), dtype=np.float32)
    bg[mask, :3] = c1
    bg[~mask, :3] = c2
    bg[:, :, 3] = 1.0
    return bg


def build_contact_sheet(image_paths, out_path, cols=4, cell_w=220, cell_h=220, pad=14, crop_first_frame_cols=None):
    n = len(image_paths)
    rows = math.ceil(n / cols)
    total_w = cols * cell_w + (cols + 1) * pad
    total_h = rows * cell_h + (rows + 1) * pad
    canvas = np.zeros((total_h, total_w, 4), dtype=np.float32)
    canvas[:, :, :3] = (0.06, 0.055, 0.085)
    canvas[:, :, 3] = 1.0

    for idx, p in enumerate(image_paths):
        r = idx // cols
        c = idx % cols
        y0 = pad + r * (cell_h + pad)
        x0 = pad + c * (cell_w + pad)
        cell_bg = make_checkerboard(cell_w, cell_h)
        # Subtle border
        cell_bg[:2, :, :3] = (0.35, 0.18, 0.24)
        cell_bg[-2:, :, :3] = (0.35, 0.18, 0.24)
        cell_bg[:, :2, :3] = (0.35, 0.18, 0.24)
        cell_bg[:, -2:, :3] = (0.35, 0.18, 0.24)

        arr = load_rgba(p)
        if crop_first_frame_cols and idx < len(crop_first_frame_cols) and crop_first_frame_cols[idx] > 1:
            fw = arr.shape[1] // crop_first_frame_cols[idx]
            arr = arr[:, :fw, :]

        # Aspect-fit inside cell with 8px margin
        ih, iw = arr.shape[0], arr.shape[1]
        max_w, max_h = cell_w - 16, cell_h - 16
        scale = min(max_w / iw, max_h / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
        resized = nearest_resize(arr, nw, nh)
        ox = (cell_w - nw) // 2
        oy = (cell_h - nh) // 2
        cell_bg[oy:oy + nh, ox:ox + nw, :] = alpha_composite(cell_bg[oy:oy + nh, ox:ox + nw, :], resized)
        canvas[y0:y0 + cell_h, x0:x0 + cell_w, :] = cell_bg

    save_rgba(canvas, out_path, rgba=False)
    return total_w, total_h
