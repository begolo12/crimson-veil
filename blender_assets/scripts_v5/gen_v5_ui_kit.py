import os
import math
import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_UI = os.path.join(ROOT, "assets", "ui")
os.makedirs(OUT_UI, exist_ok=True)
PREVIEW_PATH = r"C:\Users\User\.gemini\antigravity\brain\397a4db7-c17a-4432-9c23-45a561222e42\v5_ui_kit_preview.png"


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)
    for c in list(bpy.data.cameras):
        bpy.data.cameras.remove(c)


def setup_render(w, h, ortho_scale):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.05

    if scene.world is None:
        scene.world = bpy.data.worlds.new("UIWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.04, 0.03, 0.06, 1.0)
        bg.inputs[1].default_value = 0.35

    cam_data = bpy.data.cameras.new("UICam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam = bpy.data.objects.new("UICam", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (0.0, 0.0, 10.0)
    cam.rotation_euler = (0.0, 0.0, 0.0)
    scene.camera = cam

    # Chiaroscuro Key + Warm Gold Rim + Cool Fill
    lights = [
        ("Key", "AREA", (3.5, 4.5, 8.0), (0.35, -0.35, 0.0), (1.0, 0.90, 0.78), 320.0, 4.0),
        ("Rim", "AREA", (-4.5, -3.5, 5.5), (-0.45, 0.45, 0.0), (1.0, 0.68, 0.32), 180.0, 3.0),
        ("Fill", "AREA", (-3.0, 3.0, 7.0), (0.2, 0.2, 0.0), (0.55, 0.65, 1.0), 95.0, 5.0),
    ]
    for name, ltype, loc, rot, col, energy, sz in lights:
        ld = bpy.data.lights.new(name, ltype)
        ld.color = col
        ld.energy = energy
        ld.size = sz
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = rot


def make_mat(name, base, metal=0.2, rough=0.45, emit=None, emit_s=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if emit and emit_s > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s
    return mat


def add_box(name, loc, scale, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0.0:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
    o.data.materials.append(mat)
    return o


def add_cyl(name, loc, r, d, mat, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def add_gem(name, loc, r, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (1.0, 1.0, 0.55)
    o.data.materials.append(mat)
    return o


def render_to(filename):
    path = os.path.join(OUT_UI, filename)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def build_panel_frame():
    clear_scene()
    setup_render(512, 512, 4.2)
    m_stone = make_mat("Obsidian", (0.045, 0.038, 0.068), 0.12, 0.55)
    m_iron = make_mat("WroughtIron", (0.14, 0.13, 0.18), 0.88, 0.34)
    m_gold = make_mat("AntiqueGold", (0.88, 0.66, 0.22), 0.94, 0.22)
    m_ruby = make_mat("Ruby", (0.90, 0.06, 0.14), 0.1, 0.12, (0.95, 0.10, 0.18), 2.4)

    # Recessed dark obsidian stone backing
    add_box("Back", (0, 0, 0.0), (3.82, 3.82, 0.18), m_stone, 0.04)
    # 4 outer forged iron frame bars
    add_box("Top", (0, 1.88, 0.14), (4.0, 0.24, 0.22), m_iron, 0.03)
    add_box("Bot", (0, -1.88, 0.14), (4.0, 0.24, 0.22), m_iron, 0.03)
    add_box("Left", (-1.88, 0, 0.14), (0.24, 4.0, 0.22), m_iron, 0.03)
    add_box("Right", (1.88, 0, 0.14), (0.24, 4.0, 0.22), m_iron, 0.03)
    # 4 inner antique gold trim strips
    add_box("GTop", (0, 1.72, 0.18), (3.56, 0.07, 0.14), m_gold, 0.015)
    add_box("GBot", (0, -1.72, 0.18), (3.56, 0.07, 0.14), m_gold, 0.015)
    add_box("GLef", (-1.72, 0, 0.18), (0.07, 3.56, 0.14), m_gold, 0.015)
    add_box("GRig", (1.72, 0, 0.18), (0.07, 3.56, 0.14), m_gold, 0.015)
    # 4 sculpted corner medallions + crimson rubies
    for sx in (-1.84, 1.84):
        for sy in (-1.84, 1.84):
            add_cyl("CornerBase", (sx, sy, 0.22), 0.24, 0.18, m_gold, 8)
            add_gem("CornerRuby", (sx, sy, 0.34), 0.12, m_ruby)
    return render_to("ui_panel_frame.png")


def build_button(active: bool):
    clear_scene()
    setup_render(512, 128, 4.2)
    m_bg = make_mat("BtnBg", (0.30, 0.05, 0.10) if active else (0.08, 0.065, 0.115), 0.18, 0.42)
    m_rim = make_mat("BtnRim", (0.94, 0.72, 0.24) if active else (0.26, 0.22, 0.30), 0.92, 0.24)
    m_gem = make_mat("BtnGem", (1.0, 0.14, 0.22), 0.1, 0.12, (1.0, 0.18, 0.24), 2.8 if active else 0.8)

    add_box("Slab", (0, 0, 0.0), (3.92, 0.86, 0.18), m_bg, 0.04)
    add_box("RimT", (0, 0.43, 0.12), (4.02, 0.10, 0.18), m_rim, 0.02)
    add_box("RimB", (0, -0.43, 0.12), (4.02, 0.10, 0.18), m_rim, 0.02)
    add_box("RimL", (-1.96, 0, 0.12), (0.12, 0.96, 0.18), m_rim, 0.02)
    add_box("RimR", (1.96, 0, 0.12), (0.12, 0.96, 0.18), m_rim, 0.02)
    for sx in (-1.86, 1.86):
        add_cyl("Cap", (sx, 0.0, 0.16), 0.18, 0.14, m_rim, 6)
        add_gem("Stud", (sx, 0.0, 0.26), 0.09, m_gem)
    return render_to("ui_btn_active.png" if active else "ui_btn_normal.png")


def build_portrait_frame():
    clear_scene()
    setup_render(256, 256, 3.2)
    m_iron = make_mat("Iron", (0.16, 0.15, 0.22), 0.90, 0.32)
    m_gold = make_mat("Gold", (0.92, 0.70, 0.24), 0.95, 0.20)
    m_ruby = make_mat("Ruby", (0.95, 0.08, 0.16), 0.1, 0.12, (1.0, 0.12, 0.20), 2.5)

    # Outer hollow square-octagonal frame (transparent center window!)
    add_box("T", (0, 1.42, 0.12), (3.04, 0.22, 0.22), m_iron, 0.03)
    add_box("B", (0, -1.42, 0.12), (3.04, 0.22, 0.22), m_iron, 0.03)
    add_box("L", (-1.42, 0, 0.12), (0.22, 3.04, 0.22), m_iron, 0.03)
    add_box("R", (1.42, 0, 0.12), (0.22, 3.04, 0.22), m_iron, 0.03)
    # Inner gold bevel ring
    add_box("GT", (0, 1.28, 0.18), (2.76, 0.09, 0.14), m_gold, 0.015)
    add_box("GB", (0, -1.28, 0.18), (2.76, 0.09, 0.14), m_gold, 0.015)
    add_box("GL", (-1.28, 0, 0.18), (0.09, 2.76, 0.14), m_gold, 0.015)
    add_box("GR", (1.28, 0, 0.18), (0.09, 2.76, 0.14), m_gold, 0.015)
    # Top crown crest + 4 corner studs
    add_cyl("Crown", (0, 1.44, 0.24), 0.22, 0.16, m_gold, 6)
    add_gem("CrownRuby", (0, 1.44, 0.35), 0.11, m_ruby)
    for sx in (-1.38, 1.38):
        for sy in (-1.38, 1.38):
            add_cyl("Riv", (sx, sy, 0.22), 0.15, 0.16, m_gold, 8)
    return render_to("ui_portrait_frame.png")


def build_bar_frame():
    clear_scene()
    setup_render(512, 64, 4.2)
    m_iron = make_mat("Iron", (0.15, 0.14, 0.20), 0.90, 0.32)
    m_gold = make_mat("Gold", (0.90, 0.68, 0.22), 0.94, 0.22)
    m_ruby = make_mat("Ruby", (0.95, 0.08, 0.16), 0.1, 0.12, (1.0, 0.12, 0.20), 2.2)

    add_box("T", (0, 0.22, 0.10), (4.06, 0.08, 0.14), m_iron, 0.015)
    add_box("B", (0, -0.22, 0.10), (4.06, 0.08, 0.14), m_iron, 0.015)
    add_box("L", (-2.00, 0, 0.12), (0.14, 0.50, 0.16), m_gold, 0.02)
    add_box("R", (2.00, 0, 0.12), (0.14, 0.50, 0.16), m_gold, 0.02)
    add_gem("GL", (-2.00, 0, 0.22), 0.07, m_ruby)
    add_gem("GR", (2.00, 0, 0.22), 0.07, m_ruby)
    return render_to("ui_bar_frame.png")


def build_title_emblem():
    clear_scene()
    setup_render(1024, 256, 6.4)
    m_obs = make_mat("Obs", (0.05, 0.03, 0.07), 0.25, 0.45)
    m_gold = make_mat("Gold", (0.95, 0.72, 0.24), 0.95, 0.20)
    m_ruby = make_mat("Ruby", (0.92, 0.06, 0.14), 0.1, 0.10, (1.0, 0.12, 0.20), 2.8)

    add_box("Banner", (0, 0, 0.0), (5.4, 1.15, 0.18), m_obs, 0.05)
    add_box("RimT", (0, 0.58, 0.12), (5.7, 0.12, 0.18), m_gold, 0.025)
    add_box("RimB", (0, -0.58, 0.12), (5.7, 0.12, 0.18), m_gold, 0.025)
    for sx in (-2.85, 2.85):
        add_cyl("Wing", (sx, 0, 0.14), 0.46, 0.18, m_gold, 6)
        add_gem("WingGem", (sx, 0, 0.28), 0.18, m_ruby)
    add_cyl("TopCrest", (0, 0.66, 0.18), 0.30, 0.18, m_gold, 6)
    add_gem("TopGem", (0, 0.66, 0.32), 0.14, m_ruby)
    return render_to("ui_title_emblem.png")


def build_skill_socket():
    clear_scene()
    setup_render(128, 128, 2.4)
    m_obs = make_mat("Obs", (0.07, 0.06, 0.11), 0.20, 0.50)
    m_gold = make_mat("Gold", (0.92, 0.70, 0.24), 0.94, 0.22)
    add_cyl("Outer", (0, 0, 0.0), 1.05, 0.22, m_gold, 12)
    add_cyl("Inner", (0, 0, 0.08), 0.84, 0.20, m_obs, 12)
    return render_to("ui_skill_socket.png")


if __name__ == "__main__":
    files = [
        build_panel_frame(),
        build_button(False),
        build_button(True),
        build_portrait_frame(),
        build_bar_frame(),
        build_title_emblem(),
        build_skill_socket(),
    ]
    print("V5_BLENDER_UI_KIT_GENERATED:", len(files))
