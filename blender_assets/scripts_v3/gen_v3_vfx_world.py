import os
import sys
import math
import random
import bpy
import numpy as np
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts_v3"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio_v3 as st
import gen_v3_heroes as gh


def render_16_skill_vfx():
    """16 Blender 3D Multi-Frame Skill VFX (6 frames x 96x96 -> atlas_vfx.png 576x1536)."""
    vfx_specs = [
        ("BloodCleave", (1.0, 0.14, 0.16), (1.0, 0.45, 0.10), "slash"),
        ("VoodooTotem", (0.28, 1.0, 0.25), (1.0, 0.18, 0.22), "ring"),
        ("ArcaneNova", (0.72, 0.28, 1.0), (1.0, 0.80, 0.28), "nova"),
        ("ChronoWell", (0.18, 0.92, 1.0), (1.0, 0.78, 0.24), "vortex"),
        ("PhantomSlash", (0.14, 0.95, 1.0), (0.70, 0.26, 1.0), "cross"),
        ("VenomSplash", (0.30, 1.0, 0.20), (0.75, 1.0, 0.22), "nova"),
        ("QuakeSlam", (1.0, 0.62, 0.16), (1.0, 0.22, 0.12), "ring"),
        ("GaleCyclone", (0.55, 0.96, 1.0), (0.85, 0.98, 1.0), "vortex"),
        ("BloodLance", (1.0, 0.10, 0.18), (0.65, 0.04, 0.12), "beam"),
        ("SoulScythe", (0.24, 0.92, 1.0), (0.68, 0.25, 1.0), "slash"),
        ("ChainLightning", (0.28, 0.92, 1.0), (0.76, 0.42, 1.0), "bolt"),
        ("HellfireMeteor", (1.0, 0.36, 0.08), (1.0, 0.82, 0.20), "meteor"),
        ("FrostNova", (0.30, 0.90, 1.0), (0.82, 0.96, 1.0), "ring"),
        ("VoidBlackhole", (0.62, 0.16, 1.0), (0.12, 0.04, 0.22), "vortex"),
        ("AwakeningBurst", (1.0, 0.78, 0.22), (1.0, 0.14, 0.22), "awaken"),
        ("ImpactSpark", (1.0, 0.92, 0.45), (1.0, 0.24, 0.18), "cross"),
    ]
    cells = []
    for idx, (name, c1, c2, kind) in enumerate(vfx_specs):
        for f in range(6):
            st.clear_scene()
            t = f / 5.0  # 0.0 .. 1.0
            m1 = st.make_stylized_mat(f"V1_{idx}", c1, emission_color=c1, emission_strength=11.0, bump_strength=0.0)
            m2 = st.make_stylized_mat(f"V2_{idx}", c2, emission_color=c2, emission_strength=9.0, bump_strength=0.0)
            ms = st.make_glow_shell_mat(f"VS_{idx}", c1, strength=7.5, alpha=0.45 * (1.0 - 0.5 * t))
            st.setup_world((0, 0, 0, 1), 0.0)
            st.setup_render(96, 96, transparent=True, samples=8)
            st.setup_ortho_camera(ortho_scale=2.8, target_z=0.5, elev_deg=35.0, azimuth_deg=0.0)

            s_grow = 0.35 + 1.15 * math.sin(t * math.pi * 0.85)
            if kind == "slash":
                pts = []
                rads = []
                for k in range(9):
                    u = k / 8.0
                    ang = -1.4 + u * (1.8 + 1.4 * t)
                    rad = 0.75 + 0.35 * t
                    pts.append((rad * math.cos(ang), rad * math.sin(ang), 0.5 + 0.15 * math.sin(u * math.pi)))
                    rads.append(0.16 * math.sin(u * math.pi) * (1.15 - 0.5 * t) + 0.02)
                st.add_bezier_tube("SlashArc", pts, rads, m1, outline=False)
                st.add_part("SlashGlow", "torus", (0, 0, 0.5), (s_grow * 1.4, s_grow * 1.4, 0.25), mat=ms, outline=False)
            elif kind == "cross":
                for ang in (0.78, -0.78):
                    st.add_blade(f"Cross_{ang}", 1.8 * s_grow, 0.28 * (1.1 - 0.5 * t), 0.05, (-0.9 * s_grow * math.cos(ang), -0.9 * s_grow * math.sin(ang), 0.5), (math.radians(90), 0, ang - math.radians(90)), m1, outline=False)
                st.add_part("Core", "octa", (0, 0, 0.5), (0.65 * s_grow, 0.65 * s_grow, 0.65 * s_grow), mat=m2, outline=False)
            elif kind == "ring":
                st.add_part("Ring1", "torus", (0, 0, 0.5), (s_grow * 1.9, s_grow * 1.9, 0.35), mat=m1, outline=False)
                st.add_part("Ring2", "torus", (0, 0, 0.5), (s_grow * 1.35, s_grow * 1.35, 0.25), mat=m2, outline=False)
                for k in range(8):
                    a = 2 * math.pi * k / 8 + t * 1.2
                    r = 0.85 * s_grow
                    st.add_part(f"Spk{k}", "cone", (r * math.cos(a), r * math.sin(a), 0.62), (0.16, 0.16, 0.45 * (1.1 - 0.4 * t)), mat=m2, outline=False)
            elif kind == "nova":
                st.add_part("NCore", "icosphere", (0, 0, 0.5), (s_grow * 1.2, s_grow * 1.2, s_grow * 1.2), mat=ms, outline=False)
                st.add_part("NRing", "torus", (0, 0, 0.5), (s_grow * 1.8, s_grow * 1.8, 0.30), mat=m1, outline=False)
                for k in range(6):
                    a = 2 * math.pi * k / 6 + t * 2.0
                    r = 0.90 * s_grow
                    st.add_part(f"Star{k}", "octa", (r * math.cos(a), r * math.sin(a), 0.55), (0.24, 0.24, 0.34), mat=m2, outline=False)
            elif kind == "vortex":
                for k in range(3):
                    a0 = t * 4.0 + k * 2.09
                    pts = [((0.15 + 0.16 * j) * math.cos(a0 + j * 0.65), (0.15 + 0.16 * j) * math.sin(a0 + j * 0.65), 0.35 + 0.08 * j) for j in range(6)]
                    rads = [0.04 + 0.02 * (5 - j) for j in range(6)]
                    st.add_bezier_tube(f"Vort{k}", pts, rads, m1 if k % 2 == 0 else m2, outline=False)
                st.add_part("VCore", "sphere", (0, 0, 0.5), (0.55, 0.55, 0.55), mat=m2, outline=False)
            elif kind == "bolt":
                pts = [(0.25 * math.sin(j * 2.1 + f), 0.15 * math.cos(j * 1.7), 1.65 - j * 0.30) for j in range(6)]
                rads = [0.11 - 0.012 * j for j in range(6)]
                st.add_bezier_tube("Bolt", pts, rads, m1, outline=False)
                st.add_part("Impact", "torus", (0, 0, 0.20), (s_grow * 1.6, s_grow * 1.6, 0.25), mat=m2, outline=False)
            elif kind == "meteor":
                z = max(0.35, 1.55 - t * 1.5)
                st.add_part("Rock", "icosphere", (0, 0, z), (0.65, 0.65, 0.65), mat=m1, outline=False)
                st.add_part("Trail", "cone", (0, 0, z + 0.55), (0.55, 0.55, 1.10), mat=ms, outline=False)
                if t > 0.4:
                    st.add_part("Crater", "torus", (0, 0, 0.28), (s_grow * 1.9, s_grow * 1.9, 0.32), mat=m2, outline=False)
            elif kind == "beam":
                st.add_limb("BeamCore", (0, -1.2, 0.5), (0, 1.2, 0.5), 0.14 * s_grow, 0.14 * s_grow, m1, outline=False)
                st.add_part("BeamRing", "torus", (0, -0.6 + 1.2 * t, 0.5), (0.75, 0.75, 0.30), rot=(math.radians(90), 0, 0), mat=m2, outline=False)
            else:  # awaken
                st.add_part("Pillar", "cylinder", (0, 0, 0.75), (0.75 * s_grow, 0.75 * s_grow, 2.2), mat=ms, outline=False)
                st.add_part("ARing1", "torus", (0, 0, 0.30), (s_grow * 2.0, s_grow * 2.0, 0.30), mat=m1, outline=False)
                st.add_part("ARing2", "torus", (0, 0, 0.90), (s_grow * 1.4, s_grow * 1.4, 0.25), mat=m2, outline=False)

            fp = f"{st.TMP_DIR}/vfx_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            cells.append(st.load_rgba(fp))
        print(f"Rendered VFX {idx + 1}/16: {name}")

    st.pack_grid_atlas(cells, 6, 16, 96, 96, f"{st.ATLAS_DIR}/atlas_vfx.png", rgba=True)
    print("Packed atlas_vfx.png (576x1536)")


def render_5_seamless_tiles():
    specs = [
        ("tile_0_crypt", (0.14, 0.14, 0.16), (0.05, 0.08, 0.05), (0.11, 0.18, 0.10), None),
        ("tile_1_bloodmoon", (0.15, 0.11, 0.14), (0.18, 0.04, 0.06), (0.21, 0.14, 0.18), (0.60, 0.06, 0.10)),
        ("tile_2_cathedral", (0.13, 0.15, 0.13), (0.04, 0.08, 0.05), (0.16, 0.22, 0.14), (0.18, 0.50, 0.16)),
        ("tile_3_frostspire", (0.16, 0.22, 0.28), (0.06, 0.12, 0.20), (0.22, 0.32, 0.42), (0.18, 0.55, 0.85)),
        ("tile_4_abyss", (0.08, 0.07, 0.12), (0.04, 0.02, 0.08), (0.13, 0.09, 0.18), (0.48, 0.14, 0.78)),
    ]
    for slug, c_stone, c_mort, c_acc, c_glow in specs:
        st.clear_scene()
        st.setup_render(256, 256, transparent=False, samples=12)
        st.setup_world((0.05, 0.05, 0.07, 1.0), 0.7)
        st.add_area_light("TK", (-2.5, -2.5, 6.0), (0, 0, 0), (0.85, 0.88, 1.0), 680.0, 5.0)
        st.add_area_light("TF", (3.0, 2.5, 5.0), (0, 0, 0), (0.95, 0.74, 0.56), 340.0, 5.0)
        st.setup_topdown_camera(ortho_scale=4.0)
        mm = st.make_stylized_mat(f"TM_{slug}", c_mort, roughness=0.85, emission_color=c_glow, emission_strength=1.3 if c_glow else 0.0, bump_strength=0.18)
        ms1 = st.make_stylized_mat(f"TS1_{slug}", c_stone, roughness=0.66, noise_scale=6.0, bump_strength=0.22)
        ms2 = st.make_stylized_mat(f"TS2_{slug}", c_acc, roughness=0.70, noise_scale=8.0, bump_strength=0.24)
        st.add_part("Mortar", "cube", (0, 0, -0.06), (12.0, 12.0, 0.12), mat=mm, outline=False)
        rng = random.Random(hash(slug) & 0xFFFFFFFF)
        slabs = []
        for gy in range(4):
            for gx in range(4):
                cx = -1.5 + gx + (0.25 if gy % 2 == 1 else -0.25)
                cy = -1.5 + gy
                slabs.append((cx, cy, rng.uniform(0.84, 0.92), rng.uniform(0.84, 0.92), rng.uniform(0.09, 0.14), rng.uniform(-0.04, 0.04), ms2 if rng.random() < 0.3 else ms1))
        for ox in (-4.0, 0.0, 4.0):
            for oy in (-4.0, 0.0, 4.0):
                for idx, (cx, cy, sx, sy, sz, rz, mat) in enumerate(slabs):
                    if abs(cx + ox) <= 2.8 and abs(cy + oy) <= 2.8:
                        st.add_part(f"S_{ox}_{oy}_{idx}", "cube", (cx + ox, cy + oy, 0.02), (sx, sy, sz), rot=(0, 0, rz), mat=mat, outline=False)
        bpy.context.scene.render.filepath = f"{st.ATLAS_DIR}/{slug}.png"
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {slug}.png (256x256 seamless)")


def render_15_props_and_12_items():
    # 15 Props -> atlas_props.png (5x3 of 96x96 = 480x288)
    prop_specs = [
        ("BloodShrine", (0.20, 0.18, 0.22), (1.0, 0.12, 0.22), "shrine"),
        ("CursedChest", (0.24, 0.14, 0.08), (1.0, 0.16, 0.20), "chest"),
        ("Candelabra", (0.14, 0.14, 0.18), (1.0, 0.78, 0.22), "cand"),
        ("StonePillar", (0.22, 0.21, 0.24), (0.45, 0.55, 0.65), "pillar"),
        ("Gravestone", (0.24, 0.24, 0.26), (0.35, 0.85, 0.75), "grave"),
        ("IronBrazier", (0.16, 0.14, 0.16), (1.0, 0.48, 0.12), "brazier"),
        ("BloodFountain", (0.22, 0.16, 0.20), (1.0, 0.10, 0.18), "shrine"),
        ("PlagueBell", (0.36, 0.34, 0.18), (0.32, 1.0, 0.22), "pillar"),
        ("FrozenObelisk", (0.28, 0.52, 0.74), (0.24, 0.94, 1.0), "obelisk"),
        ("CrystalSpire", (0.32, 0.64, 0.88), (0.30, 0.95, 1.0), "obelisk"),
        ("VoidMonolith", (0.12, 0.08, 0.20), (0.72, 0.25, 1.0), "obelisk"),
        ("HangingCage", (0.16, 0.16, 0.18), (1.0, 0.32, 0.16), "cand"),
        ("BonePile", (0.78, 0.74, 0.64), (0.65, 0.25, 1.0), "grave"),
        ("ArcaneRunestone", (0.18, 0.16, 0.26), (0.68, 0.32, 1.0), "shrine"),
        ("PortalGate", (0.16, 0.14, 0.22), (0.78, 0.24, 1.0), "portal"),
    ]
    p_cells = []
    for idx, (name, c1, cg, kind) in enumerate(prop_specs):
        st.clear_scene()
        m1 = st.make_stylized_mat(f"P1_{idx}", c1, metallic=0.35, roughness=0.58)
        mg = st.make_stylized_mat(f"PG_{idx}", cg, emission_color=cg, emission_strength=8.5, bump_strength=0.0)
        if kind == "shrine":
            st.add_part("B", "cylinder", (0, 0, 0.14), (1.1, 1.1, 0.28), mat=m1, segs=8)
            st.add_part("P", "frustum", (0, 0, 0.62), (0.64, 0.64, 0.80), mat=m1, segs=8)
            st.add_part("C", "octa", (0, 0, 1.35), (0.38, 0.38, 0.62), mat=mg)
            st.add_part("R", "torus", (0, 0, 1.35), (0.85, 0.85, 0.85), rot=(math.radians(78), 0, 0), mat=mg)
        elif kind == "chest":
            st.add_part("B", "cube", (0, 0, 0.35), (1.05, 0.72, 0.58), mat=m1)
            st.add_part("L", "cylinder", (0, 0, 0.64), (0.72, 0.72, 1.06), rot=(0, math.radians(90), 0), mat=m1)
            st.add_part("S", "cube", (0, -0.38, 0.58), (0.96, 0.06, 0.08), mat=mg)
        elif kind == "cand":
            st.add_part("B", "cone", (0, 0, 0.15), (0.62, 0.62, 0.30), mat=m1)
            st.add_limb("St", (0, 0, 0.20), (0, 0, 1.35), 0.06, 0.05, m1)
            st.add_part("Bar", "cube", (0, 0, 1.15), (0.86, 0.08, 0.08), mat=m1)
            for x in (-0.38, 0.0, 0.38):
                st.add_part(f"F{x}", "cone", (x, 0, 1.48), (0.14, 0.14, 0.28), mat=mg)
        elif kind == "pillar":
            st.add_part("B", "cube", (0, 0, 0.14), (0.92, 0.92, 0.28), mat=m1)
            st.add_part("Col", "cylinder", (0, 0, 0.92), (0.62, 0.62, 1.45), mat=m1, segs=8)
            st.add_part("Top", "cube", (0, 0, 1.68), (0.88, 0.88, 0.22), mat=m1)
        elif kind == "grave":
            st.add_part("Gr", "cube", (0, 0, 0.58), (0.76, 0.26, 1.12), mat=m1)
            st.add_part("Rune", "octa", (0, -0.14, 0.68), (0.22, 0.08, 0.32), mat=mg)
        elif kind == "brazier":
            st.add_part("Bowl", "frustum", (0, 0, 0.65), (0.92, 0.92, 0.52), rot=(math.pi, 0, 0), mat=m1)
            st.add_part("Fire", "cone", (0, 0, 1.12), (0.58, 0.58, 0.72), mat=mg)
        elif kind == "obelisk":
            st.add_part("Ob", "cone", (0, 0, 0.95), (0.72, 0.72, 1.85), mat=m1, segs=4)
            st.add_part("Ring", "torus", (0, 0, 1.25), (0.88, 0.88, 0.88), mat=mg)
        else:  # portal
            st.add_part("Arch", "torus", (0, 0, 0.95), (1.35, 1.35, 0.45), rot=(math.radians(90), 0, 0), mat=m1)
            st.add_part("Vort", "cylinder", (0, 0, 0.95), (1.05, 1.05, 0.08), rot=(math.radians(90), 0, 0), mat=mg, outline=False)
        st.setup_gothic_lighting(target=(0, 0, 0.85), rim_color=cg, awakened=True)
        st.setup_render(96, 96, transparent=True, samples=8)
        st.setup_ortho_camera(ortho_scale=2.45, target_z=0.85, elev_deg=35.0, azimuth_deg=18.0)
        fp = f"{st.TMP_DIR}/prop_{idx}.png"
        bpy.context.scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        p_cells.append(st.load_rgba(fp))
    st.pack_grid_atlas(p_cells, 5, 3, 96, 96, f"{st.ATLAS_DIR}/atlas_props.png", rgba=True)
    print("Packed atlas_props.png (480x288)")

    # 12 Spinning Items & Currencies (6 frames x 48x48 -> atlas_items.png 288x576)
    item_specs = [
        ("ExpSmall", (0.22, 0.62, 1.0), "gem"),
        ("ExpMed", (0.18, 0.95, 0.55), "gem"),
        ("ExpLarge", (0.74, 0.28, 1.0), "gem"),
        ("Gold", (1.0, 0.78, 0.22), "coin"),
        ("SoulShard", (0.16, 0.92, 1.0), "shard"),
        ("CrimsonCore", (1.0, 0.12, 0.20), "core"),
        ("AstralEssence", (1.0, 0.82, 0.28), "astral"),
        ("HealVial", (1.0, 0.14, 0.22), "vial"),
        ("Magnet", (0.18, 0.92, 1.0), "magnet"),
        ("VoidBomb", (0.72, 0.24, 1.0), "bomb"),
        ("RelicChest", (0.95, 0.72, 0.20), "coin"),
        ("AwakenOrb", (1.0, 0.22, 0.35), "astral"),
    ]
    i_cells = []
    for idx, (name, cg, kind) in enumerate(item_specs):
        st.clear_scene()
        mg = st.make_stylized_mat(f"IG_{idx}", cg, emission_color=cg, emission_strength=8.0, bump_strength=0.0)
        mi = st.make_stylized_mat(f"II_{idx}", (0.16, 0.16, 0.20), metallic=0.88, roughness=0.30)
        root = st.create_empty("Item")
        if kind == "gem":
            st.add_part("G", "octa", (0, 0, 0.55), (0.58, 0.58, 0.88), mat=mg, parent=root)
        elif kind == "shard":
            st.add_part("G", "octa", (0, 0, 0.55), (0.44, 0.44, 1.05), mat=mg, parent=root)
        elif kind == "coin":
            st.add_part("C", "cylinder", (0, 0, 0.55), (0.80, 0.80, 0.16), rot=(math.radians(90), 0, 0), mat=mg, parent=root)
        elif kind == "core":
            st.add_part("C", "octa", (0, 0, 0.55), (0.62, 0.62, 0.82), mat=mg, parent=root)
            st.add_part("R", "torus", (0, 0, 0.55), (0.86, 0.86, 0.86), rot=(0.5, 0.3, 0), mat=mi, parent=root)
        elif kind == "astral":
            st.add_part("C", "octa", (0, 0, 0.55), (0.56, 0.56, 0.86), mat=mg, parent=root)
            st.add_part("R", "torus", (0, 0, 0.55), (0.96, 0.96, 0.96), rot=(math.radians(65), 0.3, 0), mat=mg, parent=root)
        elif kind == "vial":
            st.add_part("F", "sphere", (0, 0, 0.45), (0.68, 0.68, 0.68), mat=mg, parent=root)
            st.add_part("N", "cylinder", (0, 0, 0.84), (0.24, 0.24, 0.26), mat=mi, parent=root)
        elif kind == "magnet":
            st.add_part("M", "torus", (0, 0, 0.55), (0.85, 0.85, 0.85), rot=(math.radians(90), 0, 0), mat=mi, parent=root)
            st.add_part("T", "cube", (-0.34, 0, 0.28), (0.22, 0.22, 0.34), mat=mg, parent=root)
        else:
            st.add_part("B", "sphere", (0, 0, 0.48), (0.76, 0.76, 0.76), mat=mi, parent=root)
            st.add_part("S", "octa", (0, 0, 0.95), (0.28, 0.28, 0.28), mat=mg, parent=root)
        st.setup_gothic_lighting(target=(0, 0, 0.55), rim_color=cg, awakened=True)
        st.setup_render(48, 48, transparent=True, samples=8)
        st.setup_ortho_camera(ortho_scale=1.55, target_z=0.55, elev_deg=26.0, azimuth_deg=0.0)
        for f in range(6):
            root.rotation_euler.z = 2.0 * math.pi * (f / 6.0)
            fp = f"{st.TMP_DIR}/item_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            i_cells.append(st.load_rgba(fp))
    st.pack_grid_atlas(i_cells, 6, 12, 48, 48, f"{st.ATLAS_DIR}/atlas_items.png", rgba=True)
    print("Packed atlas_items.png (288x576)")
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/v3_vfx_world.blend")


def render_title_diorama():
    st.clear_scene()
    m = gh.make_mats()
    m_stone = st.make_stylized_mat("TD_Stone", (0.11, 0.10, 0.14), roughness=0.78, bump_strength=0.25)
    m_moon = st.make_stylized_mat("TD_Moon", (1.0, 0.10, 0.16), emission_color=(1.0, 0.08, 0.14), emission_strength=6.5, bump_strength=0.10)
    st.add_part("Dais1", "cylinder", (0, 0, -0.15), (9.5, 9.5, 0.30), mat=m_stone, segs=12, outline=False)
    st.add_part("Dais2", "cylinder", (0, 0, 0.08), (6.4, 6.4, 0.18), mat=m_stone, segs=12, outline=False)
    for x, y, h in ((-4.2, 2.5, 4.6), (4.2, 2.5, 4.2), (-5.4, 0.4, 3.2), (5.4, 0.4, 3.5)):
        st.add_part(f"Pil_{x}", "cylinder", (x, y, h * 0.5), (0.72, 0.72, h), mat=m_stone, segs=8)
    st.add_part("BloodMoon", "sphere", (0, 14.0, 4.8), (6.0, 6.0, 6.0), mat=m_moon, outline=False)

    # 5 Awakened Champions (1 from each Race!) on the altar
    positions = [(0.0, -0.5, 0.0), (-1.9, 0.2, -14.0), (1.9, 0.2, 14.0), (-3.5, 1.0, -24.0), (3.5, 1.0, 24.0)]
    for race_i, (px, py, rotz) in enumerate(positions):
        rig = gh.build_hero(race_i * 2, True, m, f"TD_R{race_i}")
        rig["root"].location = Vector((px, py, 0.16))
        rig["root"].rotation_euler.z = math.radians(rotz)

    st.setup_world((0.03, 0.015, 0.045, 1.0), 0.48)
    st.add_area_light("TD_Key", (-5.0, -5.5, 5.5), (0, 0, 1.2), (0.76, 0.86, 1.0), 750.0, 4.5)
    st.add_area_light("TD_Rim", (0.0, 7.0, 3.8), (0, 0, 1.2), (1.0, 0.12, 0.20), 1400.0, 5.5)
    st.add_area_light("TD_Fill", (4.5, -3.5, 2.2), (0, 0, 1.0), (1.0, 0.54, 0.25), 360.0, 3.2)

    cd = bpy.data.cameras.new("TitleCam")
    cd.type = "PERSP"
    cd.lens = 38.0
    co = bpy.data.objects.new("TitleCam", cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = Vector((0.0, -7.2, 1.85))
    co.rotation_euler = (Vector((0.0, 0.5, 1.35)) - co.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co

    st.setup_render(1280, 720, transparent=False, samples=18)
    bpy.context.scene.render.filepath = f"{st.ATLAS_DIR}/ui_title_diorama.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/v3_title_diorama.blend")
    print("Rendered ui_title_diorama.png (1280x720) & saved v3_title_diorama.blend")


if __name__ == "__main__":
    render_16_skill_vfx()
    render_5_seamless_tiles()
    render_15_props_and_12_items()
    render_title_diorama()
