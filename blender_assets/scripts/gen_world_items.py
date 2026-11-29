import os
import sys
import math
import random
import bpy
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio as st
import gen_characters as gc


def render_seamless_tiles():
    tile_specs = [
        ("tile_ashen_crypt", (0.14, 0.14, 0.16), (0.06, 0.08, 0.06), (0.10, 0.18, 0.09), None),
        ("tile_bloodmoon_courtyard", (0.14, 0.12, 0.15), (0.16, 0.04, 0.06), (0.20, 0.15, 0.18), (0.55, 0.06, 0.10)),
        ("tile_blighted_cathedral", (0.13, 0.15, 0.14), (0.05, 0.07, 0.06), (0.15, 0.22, 0.14), (0.18, 0.45, 0.15)),
        ("tile_abyssal_sanctum", (0.08, 0.07, 0.11), (0.04, 0.02, 0.07), (0.12, 0.09, 0.16), (0.45, 0.12, 0.72)),
    ]

    for slug, stone_col, mortar_col, accent_col, glow_col in tile_specs:
        st.clear_scene()
        st.setup_render(256, 256, transparent=False, samples=16)
        st.setup_world((0.05, 0.05, 0.07, 1.0), 0.7)
        st.add_area_light("TileKey", (-2.5, -2.5, 6.0), (0, 0, 0), (0.85, 0.88, 1.0), 650.0, 5.0)
        st.add_area_light("TileFill", (3.0, 2.5, 5.0), (0, 0, 0), (0.95, 0.72, 0.55), 320.0, 5.0)
        st.setup_topdown_camera(ortho_scale=4.0)

        m_mortar = st.make_pbr_mat(
            f"M_Mortar_{slug}",
            mortar_col,
            roughness=0.85,
            emission_color=glow_col,
            emission_strength=1.2 if glow_col else 0.0,
            bump_strength=0.18,
        )
        m_stone1 = st.make_pbr_mat(f"M_Stone1_{slug}", stone_col, roughness=0.68, noise_scale=6.0, bump_strength=0.22)
        m_stone2 = st.make_pbr_mat(f"M_Stone2_{slug}", accent_col, roughness=0.72, noise_scale=8.0, bump_strength=0.24)

        # Base mortar slab
        st.add_part("Mortar", "cube", (0, 0, -0.06), (12.0, 12.0, 0.12), mat=m_mortar)

        # Periodic 4x4 stone pattern wrapped across 3x3 periodic offsets (-4, 0, +4) so edges are 100% seamless
        rng = random.Random(hash(slug) & 0xFFFFFFFF)
        cells = []
        for gy in range(4):
            for gx in range(4):
                cx = -1.5 + gx * 1.0 + (0.25 if gy % 2 == 1 else -0.25)
                cy = -1.5 + gy * 1.0
                sx = rng.uniform(0.84, 0.92)
                sy = rng.uniform(0.84, 0.92)
                sz = rng.uniform(0.09, 0.14)
                rz = rng.uniform(-0.04, 0.04)
                mat = m_stone2 if rng.random() < 0.28 else m_stone1
                cells.append((cx, cy, sx, sy, sz, rz, mat))

        for ox in (-4.0, 0.0, 4.0):
            for oy in (-4.0, 0.0, 4.0):
                for idx, (cx, cy, sx, sy, sz, rz, mat) in enumerate(cells):
                    px, py = cx + ox, cy + oy
                    if abs(px) <= 2.8 and abs(py) <= 2.8:
                        st.add_part(f"Slab_{ox}_{oy}_{idx}", "cube", (px, py, 0.02), (sx, sy, sz), rot=(0, 0, rz), mat=mat)

        bpy.context.scene.render.filepath = f"{st.RENDER_DIR}/{slug}.png"
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {slug}.png (256x256 seamless)")


def render_props_and_items():
    def build_shrine(m):
        root = st.create_empty("Shrine")
        st.add_part("ShrineBase", "cylinder", (0, 0, 0.12), (1.15, 1.15, 0.24), mat=m["stone"], parent=root, segs=8)
        st.add_part("ShrinePillar", "frustum", (0, 0, 0.62), (0.68, 0.68, 0.85), mat=m["stone"], parent=root, segs=8)
        st.add_part("ShrineRing", "torus", (0, 0, 1.38), (0.88, 0.88, 0.88), rot=(math.radians(78), 0, 0), mat=m["glow_red"], parent=root)
        st.add_part("ShrineCrystal", "octa", (0, 0, 1.38), (0.36, 0.36, 0.62), mat=m["glow_red"], parent=root)
        st.add_part("ShrineGlow", "sphere", (0, 0, 1.38), (0.72, 0.72, 0.78), mat=m["shell_red"], parent=root)
        return root

    def build_candelabra(m):
        root = st.create_empty("Candelabra")
        st.add_part("CandBase", "cone", (0, 0, 0.14), (0.62, 0.62, 0.28), mat=m["iron"], parent=root)
        st.add_limb("CandStem", (0, 0, 0.22), (0, 0, 1.35), 0.06, 0.05, m["iron"], root)
        st.add_part("CandBar", "cube", (0, 0, 1.15), (0.86, 0.08, 0.08), mat=m["iron"], parent=root)
        for x, z in ((-0.40, 1.32), (0.0, 1.48), (0.40, 1.32)):
            st.add_part(f"Candle_{x}", "cylinder", (x, 0, z), (0.11, 0.11, 0.28), mat=m["wax"], parent=root)
            st.add_part(f"Flame_{x}", "cone", (x, 0, z + 0.24), (0.10, 0.10, 0.22), mat=m["glow_gold"], parent=root)
        return root

    def build_chest(m):
        root = st.create_empty("Chest")
        st.add_part("ChestBody", "cube", (0, 0, 0.32), (1.05, 0.72, 0.56), mat=m["wood"], parent=root)
        st.add_part("ChestLid", "cylinder", (0, 0, 0.60), (0.72, 0.72, 1.06), rot=(0, math.radians(90), 0), mat=m["wood"], parent=root)
        for x in (-0.38, 0.38):
            st.add_part(f"Band_{x}", "cube", (x, 0, 0.44), (0.10, 0.78, 0.76), mat=m["iron"], parent=root)
        st.add_part("ChestSeam", "cube", (0, -0.37, 0.56), (0.96, 0.06, 0.07), mat=m["glow_red"], parent=root)
        st.add_part("ChestLock", "cube", (0, -0.39, 0.54), (0.18, 0.10, 0.20), mat=m["gold"], parent=root)
        return root

    def make_item_mats():
        return {
            "stone": st.make_pbr_mat("I_Stone", (0.18, 0.17, 0.20), roughness=0.75, bump_strength=0.22),
            "iron": st.make_pbr_mat("I_Iron", (0.14, 0.14, 0.18), metallic=0.88, roughness=0.34, bump_strength=0.14),
            "wood": st.make_pbr_mat("I_Wood", (0.24, 0.13, 0.08), roughness=0.70, bump_strength=0.20),
            "wax": st.make_pbr_mat("I_Wax", (0.85, 0.80, 0.68), roughness=0.45, bump_strength=0.04),
            "gold": st.make_pbr_mat("I_Gold", (0.95, 0.74, 0.20), metallic=0.95, roughness=0.20, emission_color=(0.95, 0.70, 0.15), emission_strength=0.6, bump_strength=0.05),
            "glow_blue": st.make_pbr_mat("I_GlowBlue", (0.22, 0.62, 1.0), emission_color=(0.20, 0.58, 1.0), emission_strength=7.5, bump_strength=0.0),
            "glow_green": st.make_pbr_mat("I_GlowGreen", (0.18, 0.95, 0.55), emission_color=(0.15, 0.95, 0.50), emission_strength=7.5, bump_strength=0.0),
            "glow_violet": st.make_pbr_mat("I_GlowViolet", (0.72, 0.28, 1.0), emission_color=(0.70, 0.25, 1.0), emission_strength=8.5, bump_strength=0.0),
            "glow_cyan": st.make_pbr_mat("I_GlowCyan", (0.15, 0.92, 1.0), emission_color=(0.15, 0.90, 1.0), emission_strength=8.5, bump_strength=0.0),
            "glow_red": st.make_pbr_mat("I_GlowRed", (1.0, 0.12, 0.22), emission_color=(1.0, 0.10, 0.20), emission_strength=8.5, bump_strength=0.0),
            "glow_gold": st.make_pbr_mat("I_GlowGold", (1.0, 0.78, 0.24), emission_color=(1.0, 0.75, 0.20), emission_strength=8.0, bump_strength=0.0),
            "shell_red": st.make_glow_shell_mat("I_ShellRed", (1.0, 0.12, 0.22), strength=5.5, alpha=0.30),
        }

    # Render 3 Props (96x96)
    for slug, builder in (("prop_blood_shrine", build_shrine), ("prop_candelabra", build_candelabra), ("prop_cursed_chest", build_chest)):
        st.clear_scene()
        m = make_item_mats()
        builder(m)
        st.setup_gothic_lighting(target=(0, 0, 0.8), rim_color=(0.95, 0.25, 0.30), awakened=True)
        st.setup_render(96, 96, transparent=True, samples=16)
        st.setup_ortho_camera(ortho_scale=2.35, target_z=0.80, elev_deg=35.0, azimuth_deg=18.0)
        bpy.context.scene.render.filepath = f"{st.RENDER_DIR}/{slug}.png"
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {slug}.png (96x96)")

    # Render 10 Spinning Pickups & Currencies (6-frame 360° spin, 48x48 -> 288x48)
    def build_gem(m, col_key, scale=(0.55, 0.55, 0.85)):
        root = st.create_empty("Gem")
        st.add_part("GemCore", "octa", (0, 0, 0.55), scale, mat=m[col_key], parent=root)
        return root

    def build_gold_coin(m):
        root = st.create_empty("Coin")
        st.add_part("CoinDisc", "cylinder", (0, 0, 0.55), (0.78, 0.78, 0.14), rot=(math.radians(90), 0, 0), mat=m["gold"], parent=root)
        st.add_part("CoinRim", "torus", (0, 0, 0.55), (0.82, 0.82, 0.45), rot=(math.radians(90), 0, 0), mat=m["glow_gold"], parent=root)
        return root

    def build_crimson_core(m):
        root = st.create_empty("CrimsonCore")
        st.add_part("CoreGem", "octa", (0, 0, 0.55), (0.62, 0.62, 0.82), mat=m["glow_red"], parent=root)
        st.add_part("CoreCage1", "torus", (0, 0, 0.55), (0.82, 0.82, 0.82), rot=(0.5, 0.3, 0), mat=m["iron"], parent=root)
        st.add_part("CoreCage2", "torus", (0, 0, 0.55), (0.82, 0.82, 0.82), rot=(-0.5, 1.2, 0), mat=m["iron"], parent=root)
        return root

    def build_astral_essence(m):
        root = st.create_empty("AstralEssence")
        st.add_part("AstCore", "octa", (0, 0, 0.55), (0.58, 0.58, 0.88), mat=m["glow_gold"], parent=root)
        st.add_part("AstRing", "torus", (0, 0, 0.55), (0.95, 0.95, 0.95), rot=(math.radians(65), 0.3, 0), mat=m["glow_cyan"], parent=root)
        return root

    def build_heal(m):
        root = st.create_empty("Heal")
        st.add_part("Flask", "sphere", (0, 0, 0.44), (0.68, 0.68, 0.68), mat=m["glow_red"], parent=root)
        st.add_part("Neck", "cylinder", (0, 0, 0.82), (0.24, 0.24, 0.24), mat=m["iron"], parent=root)
        st.add_part("Cork", "cylinder", (0, 0, 0.98), (0.20, 0.20, 0.16), mat=m["wood"], parent=root)
        return root

    def build_magnet(m):
        root = st.create_empty("Magnet")
        st.add_part("MagArc", "torus", (0, 0, 0.55), (0.84, 0.84, 0.84), rot=(math.radians(90), 0, 0), mat=m["iron"], parent=root)
        st.add_part("MagTipL", "cube", (-0.34, 0, 0.28), (0.22, 0.22, 0.34), mat=m["glow_cyan"], parent=root)
        st.add_part("MagTipR", "cube", (0.34, 0, 0.28), (0.22, 0.22, 0.34), mat=m["glow_red"], parent=root)
        return root

    def build_bomb(m):
        root = st.create_empty("Bomb")
        st.add_part("BombSphere", "sphere", (0, 0, 0.48), (0.76, 0.76, 0.76), mat=m["iron"], parent=root)
        st.add_part("BombBand", "torus", (0, 0, 0.48), (0.82, 0.82, 0.82), rot=(0.4, 0.2, 0), mat=m["glow_violet"], parent=root)
        st.add_part("BombSpark", "octa", (0, 0, 0.96), (0.26, 0.26, 0.26), mat=m["glow_violet"], parent=root)
        return root

    item_specs = [
        ("item_exp_small", lambda m: build_gem(m, "glow_blue", (0.48, 0.48, 0.74))),
        ("item_exp_medium", lambda m: build_gem(m, "glow_green", (0.56, 0.56, 0.86))),
        ("item_exp_large", lambda m: build_gem(m, "glow_violet", (0.64, 0.64, 0.96))),
        ("curr_gold", build_gold_coin),
        ("curr_soul_shard", lambda m: build_gem(m, "glow_cyan", (0.46, 0.46, 1.02))),
        ("curr_crimson_core", build_crimson_core),
        ("curr_astral_essence", build_astral_essence),
        ("item_heal", build_heal),
        ("item_magnet", build_magnet),
        ("item_bomb", build_bomb),
    ]

    for slug, builder in item_specs:
        st.clear_scene()
        m = make_item_mats()
        root = builder(m)
        st.setup_gothic_lighting(target=(0, 0, 0.55), rim_color=(0.85, 0.75, 1.0), awakened=True)
        st.setup_render(48, 48, transparent=True, samples=12)
        st.setup_ortho_camera(ortho_scale=1.55, target_z=0.55, elev_deg=26.0, azimuth_deg=0.0)
        fps = []
        for f in range(6):
            root.rotation_euler.z = 2.0 * math.pi * (f / 6.0)
            fp = f"{st.TMP_DIR}/{slug}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            fps.append(fp)
        st.stitch_horizontal(fps, f"{st.RENDER_DIR}/{slug}.png")
        print(f"Rendered {slug}.png (288x48)")

    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/world_items.blend")
    print("Saved world_items.blend")


def render_title_diorama():
    st.clear_scene()
    mats = gc.make_hero_materials()
    m_stone = st.make_pbr_mat("D_Stone", (0.11, 0.10, 0.14), roughness=0.78, bump_strength=0.25)
    m_moon = st.make_pbr_mat("D_BloodMoon", (1.0, 0.10, 0.16), emission_color=(1.0, 0.08, 0.14), emission_strength=6.5, bump_strength=0.10)

    # Gothic stone dais + ruined pillars
    st.add_part("Dais1", "cylinder", (0, 0, -0.15), (7.5, 7.5, 0.30), mat=m_stone, segs=12)
    st.add_part("Dais2", "cylinder", (0, 0, 0.08), (4.8, 4.8, 0.18), mat=m_stone, segs=12)
    for x, y, h in ((-3.4, 2.2, 4.2), (3.4, 2.2, 3.8), (-4.6, 0.4, 2.9), (4.6, 0.4, 3.2)):
        st.add_part(f"Pillar_{x}_{y}", "cylinder", (x, y, h * 0.5), (0.68, 0.68, h), mat=m_stone, segs=8)

    # Giant Blood Moon behind the heroes
    st.add_part("BloodMoon", "sphere", (0, 12.0, 4.2), (5.2, 5.2, 5.2), mat=m_moon)

    # 3 Awakened Heroes posed heroically on the dais
    v = gc.build_vaelor(mats, awakened=True, name_prefix="D_Vaelor")
    v["root"].location = Vector((0.0, -0.3, 0.16))
    s = gc.build_seraphina(mats, awakened=True, name_prefix="D_Seraphina")
    s["root"].location = Vector((-1.95, 0.55, 0.16))
    s["root"].rotation_euler.z = math.radians(-16)
    k = gc.build_kael(mats, awakened=True, name_prefix="D_Kael")
    k["root"].location = Vector((1.95, 0.55, 0.16))
    k["root"].rotation_euler.z = math.radians(16)

    st.setup_world((0.03, 0.015, 0.045, 1.0), 0.45)
    st.add_area_light("D_Key", (-4.5, -5.0, 5.5), (0, 0, 1.2), (0.75, 0.85, 1.0), 650.0, 4.0)
    st.add_area_light("D_CrimsonRim", (0.0, 6.0, 3.5), (0, 0, 1.2), (1.0, 0.12, 0.20), 1200.0, 5.0)
    st.add_area_light("D_Torch", (4.2, -3.2, 2.0), (0, 0, 1.0), (1.0, 0.52, 0.25), 320.0, 3.0)

    cdata = bpy.data.cameras.new("TitleCam")
    cdata.type = "PERSP"
    cdata.lens = 42.0
    cobj = bpy.data.objects.new("TitleCam", cdata)
    bpy.context.scene.collection.objects.link(cobj)
    cobj.location = Vector((0.0, -6.2, 1.75))
    direction = Vector((0.0, 0.5, 1.35)) - cobj.location
    cobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cobj

    st.setup_render(1280, 720, transparent=False, samples=24)
    bpy.context.scene.render.filepath = f"{st.RENDER_DIR}/ui_title_diorama.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/title_diorama.blend")
    print("Rendered ui_title_diorama.png (1280x720) & saved title_diorama.blend")


if __name__ == "__main__":
    render_seamless_tiles()
    render_props_and_items()
    render_title_diorama()
