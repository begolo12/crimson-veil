import os
import math
import json
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler

PROJECT_ROOT = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil"
ATLAS_DIR = f"{PROJECT_ROOT}/assets/atlases"
PREVIEW_DIR = f"{PROJECT_ROOT}/assets/previews"
BLEND_DIR = f"{PROJECT_ROOT}/blender_assets/blends"
TMP_DIR = f"{PROJECT_ROOT}/blender_assets/tmp_v4"
ARTIFACT_DIR = "C:/Users/User/.gemini/antigravity/brain/397a4db7-c17a-4432-9c23-45a561222e42"

for d in (ATLAS_DIR, PREVIEW_DIR, BLEND_DIR, TMP_DIR):
    os.makedirs(d, exist_ok=True)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for cu in list(bpy.data.curves):
        bpy.data.curves.remove(cu)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)
    for c in list(bpy.data.cameras):
        bpy.data.cameras.remove(c)
    for img in list(bpy.data.images):
        if img.name != "Render Result":
            bpy.data.images.remove(img)


def detect_eevee(scene):
    for cand in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = cand
            return cand
        except TypeError:
            pass
    items = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for it in items:
        if "EEVEE" in it:
            scene.render.engine = it
            return it
    scene.render.engine = items[0]
    return items[0]


def setup_render(width, height, transparent=True, samples=12):
    scene = bpy.context.scene
    detect_eevee(scene)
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
    # Standard view transform keeps deep saturated dark gothic colors & neon glows (NO AgX pastel washout!)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.10
    scene.view_settings.gamma = 1.0


def setup_world(bg_color=(0.015, 0.012, 0.025, 1.0), strength=0.22):
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("GothicWorldV4")
    w = scene.world
    w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = bg_color
        bg.inputs[1].default_value = strength


def add_area_light(name, loc, target, color, energy, size=2.2):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.color = color
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo


def add_point_light(name, loc, color, energy, radius=0.35):
    ld = bpy.data.lights.new(name=name, type="POINT")
    ld.color = color
    ld.energy = energy
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = Vector(loc)
    return lo


def setup_chiaroscuro_lighting(target=(0.0, 0.0, 0.95), rim_color=(0.95, 0.14, 0.22), awakened=False):
    setup_world((0.018, 0.014, 0.032, 1.0), 0.22)
    # Crisp directional cool moonlight key from top-left
    add_area_light("KeyMoon", (-3.4, -3.2, 5.0), target, (0.72, 0.82, 1.0), 260.0, 2.0)
    # Subtle warm torch rim-fill from right-front
    add_area_light("FillTorch", (3.6, -2.2, 1.9), target, (1.0, 0.48, 0.18), 120.0, 2.2)
    # Strong colored gothic rim backlight so dark silhouettes pop cleanly!
    add_area_light("RimBack", (0.2, 4.0, 3.6), target, rim_color, 440.0 if awakened else 320.0, 2.0)


def setup_ortho_camera(ortho_scale=2.8, target_z=0.95, elev_deg=32.0, azimuth_deg=14.0):
    cd = bpy.data.cameras.new("OrthoCam")
    cd.type = "ORTHO"
    cd.ortho_scale = ortho_scale
    cd.clip_start = 0.1
    cd.clip_end = 100.0
    co = bpy.data.objects.new("OrthoCam", cd)
    bpy.context.scene.collection.objects.link(co)
    dist = 10.0
    elev = math.radians(elev_deg)
    azim = math.radians(azimuth_deg)
    co.location = Vector((
        dist * math.cos(elev) * math.sin(azim),
        -dist * math.cos(elev) * math.cos(azim),
        target_z + dist * math.sin(elev),
    ))
    co.rotation_euler = (Vector((0, 0, target_z)) - co.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co
    return co


def setup_portrait_camera(target_z=1.38, dist=2.05, lens=65.0):
    cd = bpy.data.cameras.new("PortraitCam")
    cd.type = "PERSP"
    cd.lens = lens
    co = bpy.data.objects.new("PortraitCam", cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = Vector((0.42, -dist, target_z + 0.08))
    co.rotation_euler = (Vector((0, 0, target_z)) - co.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co
    return co


def setup_topdown_camera(ortho_scale=4.0):
    cd = bpy.data.cameras.new("TopDownCam")
    cd.type = "ORTHO"
    cd.ortho_scale = ortho_scale
    co = bpy.data.objects.new("TopDownCam", cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = Vector((0.0, 0.0, 10.0))
    co.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    bpy.context.scene.camera = co
    return co


def set_input_safe(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


def get_ink_mat():
    if "M_InkV4" in bpy.data.materials:
        return bpy.data.materials["M_InkV4"]
    mat = bpy.data.materials.new("M_InkV4")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = (0.008, 0.005, 0.012, 1.0)
    emis.inputs["Strength"].default_value = 1.0
    nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])
    mat.use_backface_culling = True
    return mat


def make_gothic_mat(
    name,
    base_color,
    metallic=0.0,
    roughness=0.52,
    emission_color=None,
    emission_strength=0.0,
    noise_scale=9.0,
    bump_strength=0.14,
    ao_dark=0.38,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rgba = base_color if len(base_color) == 4 else (*base_color, 1.0)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45
    ao.inputs["Color"].default_value = rgba

    dark_col = (rgba[0] * ao_dark, rgba[1] * ao_dark, rgba[2] * ao_dark, 1.0)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.inputs["A"].default_value = dark_col
    mix_ao.inputs["B"].default_value = rgba
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    set_input_safe(bsdf, ["Metallic"], metallic)
    set_input_safe(bsdf, ["Roughness"], roughness)

    if emission_color and emission_strength > 0.0:
        ergba = emission_color if len(emission_color) == 4 else (*emission_color, 1.0)
        set_input_safe(bsdf, ["Emission Color", "Emission"], ergba)
        set_input_safe(bsdf, ["Emission Strength"], emission_strength)

    if bump_strength > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 5.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.04
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_veined_awakened_mat(name, base_color, vein_color, vein_strength=2.6, metallic=0.35, roughness=0.42):
    """Dark obsidian/skin material with crisp glowing Voronoi magma/void veins (NO bubble spheres!)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rgba = base_color if len(base_color) == 4 else (*base_color, 1.0)
    vrgba = vein_color if len(vein_color) == 4 else (*vein_color, 1.0)
    set_input_safe(bsdf, ["Base Color"], rgba)
    set_input_safe(bsdf, ["Metallic"], metallic)
    set_input_safe(bsdf, ["Roughness"], roughness)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 5.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.08
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = vein_strength

    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    set_input_safe(bsdf, ["Emission Color", "Emission"], vrgba)
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Emission Strength"])
    return mat


def add_ink_outline(obj, thickness=0.015):
    if obj.type != "MESH" or not obj.data.materials:
        return
    obj.data.materials.append(get_ink_mat())
    mod = obj.modifiers.new("InkOutline", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = 1


def create_empty(name, loc=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    if parent:
        obj.parent = parent
    return obj


def _finish(name, bm, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=True, outline=True, out_thick=0.015):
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
    if mat:
        obj.data.materials.append(mat)
    if outline and mat:
        add_ink_outline(obj, out_thick)
    if parent:
        obj.parent = parent
    return obj


def add_part(name, kind, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), mat=None, parent=None, smooth=True, segs=18, outline=True):
    bm = bmesh.new()
    if kind == "cube":
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.10, segments=2, affect="EDGES")
    elif kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(10, segs // 2), radius=0.5)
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
        r_maj, r_min = 0.42, 0.09
        u_seg, v_seg = 28, 12
        grid = []
        for i in range(u_seg):
            a = 2 * math.pi * i / u_seg
            ring = []
            for j in range(v_seg):
                b = 2 * math.pi * j / v_seg
                r = r_maj + r_min * math.cos(b)
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), r_min * math.sin(b))))
            grid.append(ring)
        for i in range(u_seg):
            ni = (i + 1) % u_seg
            for j in range(v_seg):
                nj = (j + 1) % v_seg
                bm.faces.new((grid[i][j], grid[ni][j], grid[ni][nj], grid[i][nj]))
    return _finish(name, bm, mat=mat, parent=parent, loc=loc, rot=rot, scale=scale, smooth=smooth, outline=outline)


def add_bezier_tube(name, points, radii, mat=None, parent=None, segs=10, outline=True):
    bm = bmesh.new()
    rings = []
    n = len(points)
    for i, (pt, rad) in enumerate(zip(points, radii)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(points[1]) - p).normalized()
        elif i == n - 1:
            tang = (p - Vector(points[i - 1])).normalized()
        else:
            tang = (Vector(points[i + 1]) - Vector(points[i - 1])).normalized()
        up = Vector((0, 0, 1)) if abs(tang.z) < 0.92 else Vector((1, 0, 0))
        side1 = tang.cross(up).normalized()
        side2 = tang.cross(side1).normalized()
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new(p + (side1 * math.cos(a) + side2 * math.sin(a)) * rad))
        rings.append(ring)
    for i in range(n - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][ns], rings[i + 1][ns], rings[i + 1][s]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, mat=mat, parent=parent, smooth=True, outline=outline)


def add_lofted_body(name, profile, mat=None, parent=None, segs=16, outline=True):
    bm = bmesh.new()
    rings = []
    for z, rx, ry, xo, yo in profile:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new((xo + rx * math.cos(a), yo + ry * math.sin(a), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][ns], rings[i + 1][ns], rings[i + 1][s]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, mat=mat, parent=parent, smooth=True, outline=outline)


def add_limb(name, p0, p1, r0, r1, mat=None, parent=None, segs=12, outline=True):
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    if diff.length < 1e-4:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=diff.length)
    return _finish(name, bm, mat=mat, parent=parent, loc=(v0 + v1) * 0.5, rot=diff.to_track_quat("Z", "Y").to_euler(), smooth=True, outline=outline)


def add_articulated_leg(name, hip_loc, r_thigh, r_shin, mat_t, mat_b, parent):
    hip = create_empty(f"{name}_Hip", loc=hip_loc, parent=parent)
    add_limb(f"{name}_Thigh", (0, 0, 0), (0, -0.04, -0.26), r_thigh, r_thigh * 0.82, mat_t, hip)
    knee = create_empty(f"{name}_Knee", loc=(0, -0.04, -0.26), parent=hip)
    add_limb(f"{name}_Shin", (0, 0, 0), (0, 0.04, -0.24), r_shin, r_shin * 0.85, mat_b, knee)
    add_part(f"{name}_Boot", "cube", (0, -0.04, -0.24), (r_shin * 2.2, r_shin * 3.1, 0.13), mat=mat_b, parent=knee)
    return hip, knee


def add_articulated_arm(name, sh_loc, side, r_up, r_lo, mat_u, mat_l, parent):
    sh = create_empty(f"{name}_Sh", loc=sh_loc, parent=parent)
    add_limb(f"{name}_Up", (0, 0, 0), (side * 0.14, -0.08, -0.22), r_up, r_up * 0.82, mat_u, sh)
    elbow = create_empty(f"{name}_Elb", loc=(side * 0.14, -0.08, -0.22), parent=sh)
    add_limb(f"{name}_Lo", (0, 0, 0), (side * 0.06, -0.24, -0.10), r_lo, r_lo * 0.80, mat_l, elbow)
    hand = create_empty(f"{name}_Hand", loc=(side * 0.06, -0.24, -0.10), parent=elbow)
    add_part(f"{name}_Fist", "sphere", (0, 0, 0), (r_lo * 2.1, r_lo * 2.1, r_lo * 2.1), mat=mat_l, parent=hand)
    return sh, elbow, hand


def add_blade(name, length=1.2, width=0.20, thick=0.05, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, outline=True):
    bm = bmesh.new()
    b0, b1, b2, b3 = bm.verts.new((0, -thick, 0)), bm.verts.new((width * 0.5, 0, 0)), bm.verts.new((0, thick, 0)), bm.verts.new((-width * 0.5, 0, 0))
    m0, m1, m2, m3 = bm.verts.new((0, -thick * 0.8, length * 0.72)), bm.verts.new((width * 0.44, 0, length * 0.72)), bm.verts.new((0, thick * 0.8, length * 0.72)), bm.verts.new((-width * 0.44, 0, length * 0.72))
    tip = bm.verts.new((0, 0, length))
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((b0, b1, m1, m0)); bm.faces.new((b1, b2, m2, m1)); bm.faces.new((b2, b3, m3, m2)); bm.faces.new((b3, b0, m0, m3))
    bm.faces.new((m0, m1, tip)); bm.faces.new((m1, m2, tip)); bm.faces.new((m2, m3, tip)); bm.faces.new((m3, m0, tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, mat=mat, parent=parent, loc=loc, rot=rot, smooth=False, outline=outline)


def add_wing(name, side=1, span=1.25, height=0.92, loc=(0, 0.22, 1.12), mat_frame=None, mat_mem=None, parent=None):
    root = create_empty(name, loc=loc, parent=parent)
    s = float(side)
    p0 = Vector((0, 0, 0))
    p1 = Vector((s * span * 0.44, 0.14, height * 0.46))
    p2 = Vector((s * span, 0.26, height * 0.62))
    p3 = Vector((s * span * 0.82, 0.22, -height * 0.18))
    p4 = Vector((s * span * 0.40, 0.12, -height * 0.30))
    add_bezier_tube(f"{name}_top", [p0, p1, p2], [0.05, 0.038, 0.014], mat_frame, root)
    add_limb(f"{name}_r1", p1, p3, 0.028, 0.012, mat_frame, root)
    add_limb(f"{name}_r2", p1, p4, 0.026, 0.012, mat_frame, root)
    bm = bmesh.new()
    v0, v1, v2, v3, v4 = bm.verts.new(p0), bm.verts.new(p1), bm.verts.new(p2), bm.verts.new(p3), bm.verts.new(p4)
    bm.faces.new((v0, v1, v4)); bm.faces.new((v1, v3, v4)); bm.faces.new((v1, v2, v3))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mem = _finish(f"{name}_mem", bm, mat=mat_mem, parent=root, smooth=True, outline=False)
    sol = mem.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.018
    return root


def add_cape(name, top_w=0.44, bot_w=0.86, length=1.08, curve=0.24, loc=(0, 0.18, 1.18), mat=None, parent=None):
    bm = bmesh.new()
    rows, cols = 6, 5
    grid = []
    for r in range(rows):
        t = r / (rows - 1)
        w = top_w + (bot_w - top_w) * t
        y = curve * (t ** 1.35) + 0.04 * math.sin(t * math.pi)
        z = -length * t
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) * 2.0 - 1.0
            row_v.append(bm.verts.new((u * w * 0.5, y + 0.04 * math.cos(u * math.pi) * t, z)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _finish(name, bm, mat=mat, parent=parent, loc=loc, smooth=True, outline=False)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.030
    return obj


def load_rgba(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size[0], img.size[1]
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    bpy.data.images.remove(img)
    return buf.reshape((h, w, 4))[::-1, :, :].copy()


def save_rgba(arr_topdown, out_path, rgba=True):
    h, w, _ = arr_topdown.shape
    flipped = np.ascontiguousarray(arr_topdown[::-1, :, :], dtype=np.float32)
    img = bpy.data.images.new("TmpSave", width=w, height=h, alpha=rgba)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(flipped.ravel())
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def pack_grid_atlas(cells, cols, rows, cell_w, cell_h, out_path, rgba=True):
    canvas = np.zeros((rows * cell_h, cols * cell_w, 4), dtype=np.float32)
    if not rgba:
        canvas[:, :, 3] = 1.0
    for idx, arr in enumerate(cells):
        r = idx // cols
        c = idx % cols
        if r >= rows:
            break
        canvas[r * cell_h:(r + 1) * cell_h, c * cell_w:(c + 1) * cell_w, :] = arr
    save_rgba(canvas, out_path, rgba=rgba)
    return cols * cell_w, rows * cell_h


def qa_check_png(path, expected_w, expected_h, require_alpha=True):
    if not os.path.exists(path):
        return False, {"error": "missing"}
    arr = load_rgba(path)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    rgb_std = float(np.std(arr[:, :, :3]))
    trans_ratio = float(np.mean(alpha < 0.05))
    opaque_ratio = float(np.mean(alpha > 0.5))
    ok = (w == expected_w and h == expected_h and rgb_std > 0.01)
    if require_alpha:
        ok = ok and (trans_ratio > 0.05) and (opaque_ratio > 0.02)
    return ok, {"w": w, "h": h, "trans": round(trans_ratio, 3), "opaque": round(opaque_ratio, 3), "std": round(rgb_std, 4)}
