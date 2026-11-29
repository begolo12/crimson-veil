import os
import sys
import math
import random
import bpy
import numpy as np
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts_v4"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio_v4 as st


def render_16_skill_vfx_v4():
    """16 Deep-Saturated Blender 3D Multi-Frame Skill VFX (8 frames x 96x96 -> atlas_vfx.png 768x1536)."""
    vfx_specs = [
        ("BloodCleave", (0.95, 0.05, 0.08), (1.0, 0.35, 0.02), "slash"),
        ("VoodooTotem", (0.14, 0.92, 0.12), (0.95, 0.08, 0.14), "ring"),
        ("ArcaneNova", (0.58, 0.10, 1.0), (1.0, 0.72, 0.10), "nova"),
        ("ChronoWell", (0.06, 0.85, 1.0), (1.0, 0.68, 0.10), "vortex"),
        ("PhantomSlash", (0.05, 0.90, 1.0), (0.58, 0.12, 1.0), "cross"),
        ("VenomSplash", (0.16, 0.95, 0.08), (0.62, 0.95, 0.08), "nova"),
        ("QuakeSlam", (1.0, 0.45, 0.04), (0.92, 0.10, 0.04), "ring"),
        ("GaleCyclone", (0.35, 0.92, 1.0), (0.85, 0.96, 1.0), "vortex"),
        ("BloodLance", (0.95, 0.04, 0.10), (0.55, 0.02, 0.08), "beam"),
        ("SoulScythe", (0.10, 0.88, 1.0), (0.56, 0.10, 1.0), "slash"),
        ("ChainLightning", (0.15, 0.88, 1.0), (0.62, 0.20, 1.0), "bolt"),
        ("HellfireMeteor", (1.0, 0.24, 0.02), (1.0, 0.72, 0.06), "meteor"),
        ("FrostNova", (0.14, 0.82, 1.0), (0.72, 0.94, 1.0), "ring"),
        ("VoidBlackhole", (0.52, 0.06, 0.98), (0.08, 0.01, 0.18), "vortex"),
        ("AwakeningBurst", (1.0, 0.68, 0.08), (0.95, 0.06, 0.12), "awaken"),
        ("ImpactSpark", (1.0, 0.82, 0.16), (0.95, 0.14, 0.08), "cross"),
    ]
    cells = []
    for idx, (name, c1, c2, kind) in enumerate(vfx_specs):
        for f in range(8):
            st.clear_scene()
            t = f / 7.0
            # Disciplined strength (2.2..2.6 under Standard) -> deep vivid neon, ZERO pastel washout!
            m1 = st.make_gothic_mat(f"V4V1_{idx}", c1, emission_color=c1, emission_strength=2.4, bump_strength=0.0)
            m2 = st.make_gothic_mat(f"V4V2_{idx}", c2, emission_color=c2, emission_strength=2.2, bump_strength=0.0)
            m_dark = st.make_gothic_mat(f"V4VD_{idx}", (c1[0] * 0.25, c1[1] * 0.25, c1[2] * 0.25), emission_color=(c1[0] * 0.4, c1[1] * 0.4, c1[2] * 0.4), emission_strength=0.9, bump_strength=0.0)
            st.setup_world((0, 0, 0, 1), 0.0)
            st.setup_render(96, 96, transparent=True, samples=8)
            st.setup_ortho_camera(ortho_scale=2.8, target_z=0.5, elev_deg=34.0, azimuth_deg=0.0)

            s_grow = 0.32 + 1.18 * math.sin(t * math.pi * 0.88)
            if kind == "slash":
                pts, rads = [], []
                for k in range(11):
                    u = k / 10.0
                    ang = -1.6 + u * (1.8 + 1.6 * t)
                    rad = 0.72 + 0.38 * t
                    pts.append((rad * math.cos(ang), rad * math.sin(ang), 0.5 + 0.18 * math.sin(u * math.pi)))
                    rads.append(0.18 * math.sin(u * math.pi) * (1.15 - 0.45 * t) + 0.02)
                st.add_bezier_tube("SlashArc", pts, rads, m1, outline=False)
                st.add_part("OuterArc", "torus", (0, 0, 0.5), (s_grow * 1.45, s_grow * 1.45, 0.22), mat=m2, outline=False)
            elif kind == "cross":
                for ang in (0.78, -0.78):
                    st.add_blade(f"Cross_{ang}", 1.9 * s_grow, 0.30 * (1.1 - 0.45 * t), 0.05, (-0.95 * s_grow * math.cos(ang), -0.95 * s_grow * math.sin(ang), 0.5), (math.radians(90), 0, ang - math.radians(90)), m1, outline=False)
                st.add_part("Core", "octa", (0, 0, 0.5), (0.62 * s_grow, 0.62 * s_grow, 0.62 * s_grow), mat=m2, outline=False)
            elif kind == "ring":
                st.add_part("Ring1", "torus", (0, 0, 0.5), (s_grow * 1.9, s_grow * 1.9, 0.32), mat=m1, outline=False)
                st.add_part("Ring2", "torus", (0, 0, 0.5), (s_grow * 1.32, s_grow * 1.32, 0.22), mat=m2, outline=False)
                for k in range(8):
                    a = 2 * math.pi * k / 8 + t * 1.4
                    r = 0.85 * s_grow
                    st.add_part(f"Spk{k}", "cone", (r * math.cos(a), r * math.sin(a), 0.62), (0.18, 0.18, 0.48 * (1.1 - 0.4 * t)), mat=m2, outline=False)
            elif kind == "nova":
                st.add_part("NCore", "icosphere", (0, 0, 0.5), (s_grow * 0.95, s_grow * 0.95, s_grow * 0.95), mat=m_dark, outline=False)
                st.add_part("NRing", "torus", (0, 0, 0.5), (s_grow * 1.85, s_grow * 1.85, 0.28), mat=m1, outline=False)
                for k in range(6):
                    a = 2 * math.pi * k / 6 + t * 2.2
                    r = 0.92 * s_grow
                    st.add_part(f"Star{k}", "octa", (r * math.cos(a), r * math.sin(a), 0.55), (0.24, 0.24, 0.36), mat=m2, outline=False)
            elif kind == "vortex":
                for k in range(3):
                    a0 = t * 4.5 + k * 2.09
                    pts = [((0.14 + 0.16 * j) * math.cos(a0 + j * 0.68), (0.14 + 0.16 * j) * math.sin(a0 + j * 0.68), 0.32 + 0.09 * j) for j in range(6)]
                    rads = [0.05 + 0.02 * (5 - j) for j in range(6)]
                    st.add_bezier_tube(f"Vort{k}", pts, rads, m1 if k % 2 == 0 else m2, outline=False)
                st.add_part("VCore", "sphere", (0, 0, 0.5), (0.50, 0.50, 0.50), mat=m_dark, outline=False)
            elif kind == "bolt":
                pts = [(0.26 * math.sin(j * 2.1 + f), 0.15 * math.cos(j * 1.7), 1.65 - j * 0.30) for j in range(6)]
                rads = [0.12 - 0.012 * j for j in range(6)]
                st.add_bezier_tube("Bolt", pts, rads, m1, outline=False)
                st.add_part("Impact", "torus", (0, 0, 0.20), (s_grow * 1.65, s_grow * 1.65, 0.26), mat=m2, outline=False)
            elif kind == "meteor":
                z = max(0.32, 1.55 - t * 1.55)
                st.add_part("Rock", "icosphere", (0, 0, z), (0.64, 0.64, 0.64), mat=m1, outline=False)
                st.add_part("Trail", "cone", (0, 0, z + 0.52), (0.52, 0.52, 1.05), mat=m2, outline=False)
                if t > 0.35:
                    st.add_part("Crater", "torus", (0, 0, 0.28), (s_grow * 1.9, s_grow * 1.9, 0.30), mat=m2, outline=False)
            elif kind == "beam":
                st.add_limb("BeamCore", (0, -1.2, 0.5), (0, 1.2, 0.5), 0.14 * s_grow, 0.14 * s_grow, m1, outline=False)
                st.add_part("BeamRing", "torus", (0, -0.6 + 1.2 * t, 0.5), (0.76, 0.76, 0.28), rot=(math.radians(90), 0, 0), mat=m2, outline=False)
            else:  # awaken
                st.add_part("Pillar", "cylinder", (0, 0, 0.75), (0.62 * s_grow, 0.62 * s_grow, 2.2), mat=m2, outline=False)
                st.add_part("ARing1", "torus", (0, 0, 0.30), (s_grow * 2.0, s_grow * 2.0, 0.30), mat=m1, outline=False)
                st.add_part("ARing2", "torus", (0, 0, 0.90), (s_grow * 1.4, s_grow * 1.4, 0.26), mat=m2, outline=False)

            fp = f"{st.TMP_DIR}/vfx4_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            cells.append(st.load_rgba(fp))
        print(f"V4 VFX {idx + 1}/16: {name} (8 frames)")

    st.pack_grid_atlas(cells, 8, 16, 96, 96, f"{st.ATLAS_DIR}/atlas_vfx.png", rgba=True)
    # Build dark-background preview of atlas_vfx for easy visual QA
    arr = st.load_rgba(f"{st.ATLAS_DIR}/atlas_vfx.png")
    bg = np.zeros_like(arr)
    bg[:, :, :3] = (0.04, 0.035, 0.06)
    bg[:, :, 3] = 1.0
    a = arr[:, :, 3:4]
    comp = np.concatenate([arr[:, :, :3] * a + bg[:, :, :3] * (1.0 - a), np.ones_like(a)], axis=2)
    st.save_rgba(comp, f"{st.ARTIFACT_DIR}/v4_preview_vfx.png", rgba=False)
    print("Packed V4 atlas_vfx.png (768x1536) + v4_preview_vfx.png")


def render_tiles_props_items_v4():
    # 5 Seamless 3D Ground Tiles (256x256)
    specs = [
        ("tile_0_crypt", (0.11, 0.11, 0.13), (0.04, 0.06, 0.04), (0.08, 0.14, 0.08), None),
        ("tile_1_bloodmoon", (0.12, 0.09, 0.11), (0.16, 0.02, 0.04), (0.17, 0.11, 0.14), (0.55, 0.04, 0.08)),
        ("tile_2_cathedral", (0.10, 0.12, 0.10), (0.03, 0.06, 0.04), (0.13, 0.18, 0.11), (0.14, 0.45, 0.12)),
        ("tile_3_frostspire", (0.12, 0.18, 0.24), (0.04, 0.10, 0.18), (0.18, 0.26, 0.36), (0.12, 0.48, 0.78)),
        ("tile_4_abyss", (0.06, 0.05, 0.10), (0.03, 0.01, 0.06), (0.10, 0.07, 0.15), (0.42, 0.08, 0.72)),
    ]
    for slug, c_stone, c_mort, c_acc, c_glow in specs:
        st.clear_scene()
        st.setup_render(256, 256, transparent=False, samples=10)
        st.setup_world((0.03, 0.03, 0.05, 1.0), 0.45)
        st.add_area_light("TK", (-2.5, -2.5, 6.0), (0, 0, 0), (0.82, 0.86, 1.0), 460.0, 5.0)
        st.add_area_light("TF", (3.0, 2.5, 5.0), (0, 0, 0), (0.95, 0.70, 0.50), 220.0, 5.0)
        st.setup_topdown_camera(ortho_scale=4.0)
        mm = st.make_gothic_mat(f"TM4_{slug}", c_mort, roughness=0.85, emission_color=c_glow, emission_strength=1.0 if c_glow else 0.0, bump_strength=0.18)
        ms1 = st.make_gothic_mat(f"TS14_{slug}", c_stone, roughness=0.66, noise_scale=6.0, bump_strength=0.22)
        ms2 = st.make_gothic_mat(f"TS24_{slug}", c_acc, roughness=0.70, noise_scale=8.0, bump_strength=0.24)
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

    # 15 Props (112x112 -> atlas_props.png 560x336)
    prop_specs = [
        ("BloodShrine", (0.16, 0.14, 0.18), (0.95, 0.06, 0.12), "shrine"),
        ("CursedChest", (0.20, 0.11, 0.06), (0.95, 0.10, 0.14), "chest"),
        ("Candelabra", (0.12, 0.12, 0.16), (1.0, 0.68, 0.10), "cand"),
        ("StonePillar", (0.18, 0.17, 0.20), (0.35, 0.45, 0.55), "pillar"),
        ("Gravestone", (0.20, 0.20, 0.22), (0.22, 0.85, 0.72), "grave"),
        ("IronBrazier", (0.14, 0.12, 0.14), (1.0, 0.38, 0.06), "brazier"),
        ("BloodFountain", (0.18, 0.12, 0.16), (0.95, 0.06, 0.12), "shrine"),
        ("PlagueBell", (0.30, 0.28, 0.14), (0.20, 0.95, 0.14), "pillar"),
        ("FrozenObelisk", (0.22, 0.46, 0.68), (0.14, 0.88, 1.0), "obelisk"),
        ("CrystalSpire", (0.26, 0.56, 0.82), (0.18, 0.90, 1.0), "obelisk"),
        ("VoidMonolith", (0.10, 0.06, 0.18), (0.60, 0.14, 1.0), "obelisk"),
        ("HangingCage", (0.14, 0.14, 0.16), (0.95, 0.24, 0.10), "cand"),
        ("BonePile", (0.72, 0.66, 0.54), (0.58, 0.16, 1.0), "grave"),
        ("ArcaneRunestone", (0.14, 0.12, 0.22), (0.58, 0.20, 1.0), "shrine"),
        ("PortalGate", (0.14, 0.12, 0.20), (0.64, 0.14, 1.0), "portal"),
    ]
    p_cells = []
    for idx, (name, c1, cg, kind) in enumerate(prop_specs):
        st.clear_scene()
        m1 = st.make_gothic_mat(f"P41_{idx}", c1, metallic=0.35, roughness=0.58)
        mg = st.make_gothic_mat(f"P4G_{idx}", cg, emission_color=cg, emission_strength=2.5, bump_strength=0.0)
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
                st.add_part(f"F{x}", "cone", (x, 0, 1.48), (0.14, 0.14, 0.28), mat=mg, outline=False)
        elif kind == "pillar":
            st.add_part("B", "cube", (0, 0, 0.14), (0.92, 0.92, 0.28), mat=m1)
            st.add_part("Col", "cylinder", (0, 0, 0.92), (0.62, 0.62, 1.45), mat=m1, segs=8)
            st.add_part("Top", "cube", (0, 0, 1.68), (0.88, 0.88, 0.22), mat=m1)
        elif kind == "grave":
            st.add_part("Gr", "cube", (0, 0, 0.58), (0.76, 0.26, 1.12), mat=m1)
            st.add_part("Rune", "octa", (0, -0.14, 0.68), (0.22, 0.08, 0.32), mat=mg)
        elif kind == "brazier":
            st.add_part("Bowl", "frustum", (0, 0, 0.65), (0.92, 0.92, 0.52), rot=(math.pi, 0, 0), mat=m1)
            st.add_part("Fire", "cone", (0, 0, 1.12), (0.58, 0.58, 0.72), mat=mg, outline=False)
        elif kind == "obelisk":
            st.add_part("Ob", "cone", (0, 0, 0.95), (0.72, 0.72, 1.85), mat=m1, segs=4)
            st.add_part("Ring", "torus", (0, 0, 1.25), (0.88, 0.88, 0.88), mat=mg)
        else:
            st.add_part("Arch", "torus", (0, 0, 0.95), (1.35, 1.35, 0.45), rot=(math.radians(90), 0, 0), mat=m1)
            st.add_part("Vort", "cylinder", (0, 0, 0.95), (1.05, 1.05, 0.08), rot=(math.radians(90), 0, 0), mat=mg, outline=False)
        st.setup_chiaroscuro_lighting(target=(0, 0, 0.85), rim_color=cg, awakened=True)
        st.setup_render(112, 112, transparent=True, samples=8)
        st.setup_ortho_camera(ortho_scale=2.45, target_z=0.85, elev_deg=34.0, azimuth_deg=18.0)
        fp = f"{st.TMP_DIR}/prop4_{idx}.png"
        bpy.context.scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        p_cells.append(st.load_rgba(fp))
    st.pack_grid_atlas(p_cells, 5, 3, 112, 112, f"{st.ATLAS_DIR}/atlas_props.png", rgba=True)

    # 12 Spinning Items (8 frames x 48x48 -> atlas_items.png 384x576)
    item_specs = [
        ("ExpSmall", (0.14, 0.52, 1.0), "gem"), ("ExpMed", (0.12, 0.92, 0.42), "gem"),
        ("ExpLarge", (0.64, 0.18, 1.0), "gem"), ("Gold", (1.0, 0.72, 0.12), "coin"),
        ("SoulShard", (0.10, 0.88, 1.0), "shard"), ("CrimsonCore", (0.95, 0.06, 0.14), "core"),
        ("AstralEssence", (1.0, 0.76, 0.16), "astral"), ("HealVial", (0.95, 0.08, 0.14), "vial"),
        ("Magnet", (0.12, 0.88, 1.0), "magnet"), ("VoidBomb", (0.62, 0.14, 1.0), "bomb"),
        ("RelicChest", (0.92, 0.66, 0.14), "coin"), ("AwakenOrb", (0.98, 0.14, 0.24), "astral"),
    ]
    i_cells = []
    for idx, (name, cg, kind) in enumerate(item_specs):
        st.clear_scene()
        mg = st.make_gothic_mat(f"I4G_{idx}", cg, emission_color=cg, emission_strength=2.3, bump_strength=0.0)
        mi = st.make_gothic_mat(f"I4I_{idx}", (0.14, 0.14, 0.18), metallic=0.88, roughness=0.30)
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
        st.setup_chiaroscuro_lighting(target=(0, 0, 0.55), rim_color=cg, awakened=True)
        st.setup_render(48, 48, transparent=True, samples=8)
        st.setup_ortho_camera(ortho_scale=1.55, target_z=0.55, elev_deg=26.0, azimuth_deg=0.0)
        for f in range(8):
            root.rotation_euler.z = 2.0 * math.pi * (f / 8.0)
            fp = f"{st.TMP_DIR}/item4_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            i_cells.append(st.load_rgba(fp))
    st.pack_grid_atlas(i_cells, 8, 12, 48, 48, f"{st.ATLAS_DIR}/atlas_items.png", rgba=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/v4_vfx_world.blend")
    print("Packed V4 tiles, atlas_props.png (560x336) & atlas_items.png (384x576)")


if __name__ == "__main__":
    render_16_skill_vfx_v4()
    render_tiles_props_items_v4()
