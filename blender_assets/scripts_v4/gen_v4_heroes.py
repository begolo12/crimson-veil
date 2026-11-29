import os
import sys
import math
import bpy
import numpy as np
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts_v4"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio_v4 as st


def make_hero_mats():
    return {
        "troll_skin": st.make_gothic_mat("V4_TrollSkin", (0.18, 0.25, 0.16), roughness=0.62, bump_strength=0.20),
        "troll_awk": st.make_veined_awakened_mat("V4_TrollAwk", (0.10, 0.06, 0.06), (0.95, 0.14, 0.04), vein_strength=2.8, metallic=0.25),
        "bone": st.make_gothic_mat("V4_Bone", (0.74, 0.67, 0.54), roughness=0.50, bump_strength=0.14),
        "owl_feather": st.make_gothic_mat("V4_OwlFeath", (0.12, 0.10, 0.22), roughness=0.70, bump_strength=0.22),
        "owl_awk": st.make_veined_awakened_mat("V4_OwlAwk", (0.10, 0.06, 0.22), (0.62, 0.18, 1.0), vein_strength=2.6, metallic=0.20),
        "mantis": st.make_gothic_mat("V4_Mantis", (0.06, 0.11, 0.14), metallic=0.55, roughness=0.26, bump_strength=0.10),
        "venom": st.make_gothic_mat("V4_Venom", (0.07, 0.18, 0.09), metallic=0.45, roughness=0.28, bump_strength=0.12),
        "mantis_awk": st.make_veined_awakened_mat("V4_MantisAwk", (0.04, 0.07, 0.10), (0.06, 0.88, 1.0), vein_strength=2.8, metallic=0.60),
        "garg_stone": st.make_gothic_mat("V4_GargStone", (0.18, 0.18, 0.22), metallic=0.22, roughness=0.66, bump_strength=0.26),
        "garg_awk": st.make_veined_awakened_mat("V4_GargAwk", (0.09, 0.07, 0.09), (1.0, 0.28, 0.05), vein_strength=2.8, metallic=0.35),
        "rev_cloth": st.make_gothic_mat("V4_RevCloth", (0.30, 0.03, 0.06), roughness=0.72, bump_strength=0.16),
        "lich_cloth": st.make_gothic_mat("V4_LichCloth", (0.06, 0.05, 0.12), roughness=0.76, bump_strength=0.18),
        "dark_iron": st.make_gothic_mat("V4_DarkIron", (0.12, 0.12, 0.16), metallic=0.88, roughness=0.30, bump_strength=0.14),
        "steel": st.make_gothic_mat("V4_Steel", (0.58, 0.62, 0.70), metallic=0.92, roughness=0.20, bump_strength=0.06),
        "gold": st.make_gothic_mat("V4_Gold", (0.82, 0.60, 0.16), metallic=0.92, roughness=0.24, bump_strength=0.06),
        "wood": st.make_gothic_mat("V4_Wood", (0.18, 0.10, 0.06), roughness=0.72, bump_strength=0.22),
        "pale_skin": st.make_gothic_mat("V4_PaleSkin", (0.68, 0.62, 0.64), roughness=0.48, bump_strength=0.04),
        # Disciplined saturated glows (strength 2.2..2.8 under Standard -> deep vivid neon, ZERO pastel washout!)
        "glow_crimson": st.make_gothic_mat("V4_GlowCrim", (0.95, 0.06, 0.10), emission_color=(0.95, 0.05, 0.10), emission_strength=2.5, bump_strength=0.0),
        "glow_gold": st.make_gothic_mat("V4_GlowGold", (0.98, 0.68, 0.08), emission_color=(0.98, 0.64, 0.06), emission_strength=2.4, bump_strength=0.0),
        "glow_violet": st.make_gothic_mat("V4_GlowVio", (0.56, 0.12, 0.98), emission_color=(0.54, 0.10, 0.98), emission_strength=2.5, bump_strength=0.0),
        "glow_cyan": st.make_gothic_mat("V4_GlowCyan", (0.06, 0.85, 0.98), emission_color=(0.05, 0.82, 0.98), emission_strength=2.5, bump_strength=0.0),
        "glow_toxic": st.make_gothic_mat("V4_GlowTox", (0.18, 0.95, 0.12), emission_color=(0.16, 0.92, 0.10), emission_strength=2.5, bump_strength=0.0),
    }


def build_hero_v4(hero_idx, awakened, m, prefix):
    race = hero_idx // 2
    job = hero_idx % 2
    root = st.create_empty(f"{prefix}_Root")
    body = st.create_empty(f"{prefix}_Body", parent=root)
    wings, orbs = [], []

    if race == 0:
        # RACE 1: BLOOD-TUSK TROLL — sculpted muscular torso, brow ridge, protruding jaw & curved tusks!
        skin = m["troll_awk"] if awakened else m["troll_skin"]
        accent = m["glow_crimson"] if (job == 0 or awakened) else m["glow_toxic"]
        hl, kl = st.add_articulated_leg(f"{prefix}_LL", (-0.21, 0, 0.50), 0.16, 0.13, skin, m["dark_iron"], body)
        hr, kr = st.add_articulated_leg(f"{prefix}_LR", (0.21, 0, 0.50), 0.16, 0.13, skin, m["dark_iron"], body)
        st.add_lofted_body(f"{prefix}_Torso", [
            (0.46, 0.30, 0.24, 0, 0), (0.62, 0.34, 0.27, 0, -0.02),
            (0.84, 0.44, 0.34, 0, -0.05), (1.06, 0.54, 0.40, 0, -0.08),
            (1.22, 0.48, 0.36, 0, -0.06), (1.32, 0.34, 0.28, 0, -0.04),
        ], skin, body)
        st.add_part(f"{prefix}_Belt", "cylinder", (0, -0.01, 0.52), (0.64, 0.50, 0.14), mat=m["dark_iron"], parent=body)
        st.add_part(f"{prefix}_Loin", "frustum", (0, -0.04, 0.36), (0.58, 0.44, 0.32), mat=m["rev_cloth"], parent=body)
        # Sculpted Troll Head (cranium + brow ridge + protruding jaw + tusks)
        head = st.create_empty(f"{prefix}_Head", loc=(0, -0.18, 1.40), parent=body)
        st.add_part(f"{prefix}_Cranium", "sphere", (0, 0.02, 0.04), (0.40, 0.44, 0.38), mat=skin, parent=head)
        st.add_part(f"{prefix}_Brow", "cube", (0, -0.16, 0.09), (0.36, 0.16, 0.10), mat=skin, parent=head)
        st.add_part(f"{prefix}_Jaw", "sphere", (0, -0.14, -0.10), (0.34, 0.30, 0.20), mat=skin, parent=head)
        for sx in (-1, 1):
            st.add_bezier_tube(f"{prefix}_Tusk{sx}", [(sx * 0.12, -0.22, -0.10), (sx * 0.24, -0.34, 0.02), (sx * 0.19, -0.32, 0.22)], [0.052, 0.038, 0.010], m["glow_crimson"] if awakened else m["bone"], head)
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.09, -0.20, 0.04), (0.065, 0.04, 0.05), mat=accent, parent=head)
        st.add_part(f"{prefix}_SkullPad", "sphere", (-0.52, -0.04, 1.20), (0.36, 0.36, 0.34), mat=m["bone"], parent=body)
        al, el, hand_l = st.add_articulated_arm(f"{prefix}_AL", (-0.48, -0.04, 1.12), -1, 0.14, 0.12, skin, skin, body)
        ar, er, hand_r = st.add_articulated_arm(f"{prefix}_AR", (0.48, -0.04, 1.12), 1, 0.14, 0.12, skin, skin, body)
        if job == 0:
            st.add_limb(f"{prefix}_AxeH", (0, 0, -0.45), (0, 0, 1.05), 0.048, 0.045, m["wood"], hand_r)
            st.add_blade(f"{prefix}_AxeB", 0.92, 0.56, 0.07, (0, 0, 0.35), (0, 0.30, 0), m["glow_crimson"] if awakened else m["steel"], hand_r)
        else:
            # Vorka: sculpted tribal skull crest & bone totem staff
            st.add_part(f"{prefix}_Crest", "cone", (0, -0.04, 0.26), (0.38, 0.26, 0.32), mat=m["bone"], parent=head)
            st.add_limb(f"{prefix}_TotH", (0, 0, -0.45), (0, 0, 1.12), 0.045, 0.038, m["wood"], hand_r)
            st.add_part(f"{prefix}_TotSkull", "sphere", (0, 0, 1.18), (0.30, 0.32, 0.32), mat=m["bone"], parent=hand_r)
            for i in range(3):
                a = 2 * math.pi * i / 3
                orbs.append(st.add_part(f"{prefix}_Sp{i}", "octa", (0.82 * math.cos(a), 0.82 * math.sin(a), 1.15), (0.18, 0.18, 0.24), mat=accent, parent=body))
        if awakened:
            for sx in (-1, 1):
                st.add_bezier_tube(f"{prefix}_AwkH{sx}", [(sx * 0.16, -0.02, 0.18), (sx * 0.36, 0.06, 0.44), (sx * 0.22, 0.14, 0.68)], [0.055, 0.040, 0.012], accent, head)
            st.add_part(f"{prefix}_AwkHalo", "torus", (0, 0.22, 1.68), (0.85, 0.85, 0.85), rot=(math.radians(80), 0, 0), mat=accent, parent=body)

    elif race == 1:
        # RACE 2: NOCTURNAL OWL-KIN — feathered oval owl head, facial disc, hooked golden beak & tufted ears!
        feath = m["owl_awk"] if awakened else m["owl_feather"]
        accent = m["glow_gold"] if awakened else (m["glow_violet"] if job == 0 else m["glow_cyan"])
        hl, kl = st.add_articulated_leg(f"{prefix}_LL", (-0.15, 0, 0.44), 0.10, 0.08, feath, m["dark_iron"], body)
        hr, kr = st.add_articulated_leg(f"{prefix}_LR", (0.15, 0, 0.44), 0.10, 0.08, feath, m["dark_iron"], body)
        st.add_lofted_body(f"{prefix}_Robe", [
            (0.04, 0.54, 0.46, 0, 0), (0.35, 0.44, 0.38, 0, 0),
            (0.72, 0.34, 0.28, 0, 0), (1.02, 0.38, 0.30, 0, 0),
            (1.20, 0.44, 0.34, 0, 0), (1.28, 0.28, 0.24, 0, 0),
        ], feath, body)
        st.add_cape(f"{prefix}_Cloak", 0.46, 0.88, 1.08, loc=(0, 0.16, 1.20), mat=feath, parent=body)
        head = st.create_empty(f"{prefix}_Head", loc=(0, -0.02, 1.46), parent=body)
        st.add_part(f"{prefix}_OwlHead", "sphere", (0, 0, 0), (0.44, 0.42, 0.44), mat=feath, parent=head)
        st.add_part(f"{prefix}_Disc", "cylinder", (0, -0.17, 0.01), (0.36, 0.32, 0.08), rot=(math.radians(90), 0, 0), mat=m["dark_iron"], parent=head)
        st.add_part(f"{prefix}_Beak", "cone", (0, -0.24, -0.04), (0.12, 0.12, 0.22), rot=(math.radians(105), 0, 0), mat=m["gold"], parent=head)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.10, -0.20, 0.04), (0.10, 0.05, 0.10), mat=accent, parent=head)
            st.add_bezier_tube(f"{prefix}_Tuft{sx}", [(sx * 0.13, 0, 0.16), (sx * 0.28, 0.04, 0.36), (sx * 0.40, 0.08, 0.48)], [0.055, 0.036, 0.008], feath, head)
        al, el, hand_l = st.add_articulated_arm(f"{prefix}_AL", (-0.38, 0, 1.10), -1, 0.09, 0.075, feath, feath, body)
        ar, er, hand_r = st.add_articulated_arm(f"{prefix}_AR", (0.38, 0, 1.10), 1, 0.09, 0.075, feath, feath, body)
        if job == 0:
            st.add_bezier_tube(f"{prefix}_Staff", [(0, 0, -0.50), (0, 0, 0.55), (0.08, 0, 0.98), (-0.06, 0, 1.16)], [0.042, 0.038, 0.032, 0.022], m["wood"], hand_r)
            st.add_part(f"{prefix}_Lant", "octa", (-0.06, 0, 0.96), (0.22, 0.22, 0.30), mat=accent, parent=hand_r)
            orbs.append(st.add_part(f"{prefix}_Grim", "cube", (-0.65, -0.20, 1.05), (0.26, 0.10, 0.32), rot=(0.2, 0.3, 0.4), mat=m["glow_violet"], parent=body))
        else:
            st.add_part(f"{prefix}_Astro", "torus", (0, 0.18, 1.58), (0.88, 0.88, 0.88), rot=(math.radians(78), 0, 0), mat=m["gold"], parent=body)
            st.add_limb(f"{prefix}_HSt", (0, 0, -0.50), (0, 0, 1.05), 0.038, 0.035, m["gold"], hand_r)
            st.add_part(f"{prefix}_HGl", "octa", (0, 0, 1.14), (0.22, 0.22, 0.34), mat=accent, parent=hand_r)
            for i in range(3):
                a = 2 * math.pi * i / 3
                orbs.append(st.add_part(f"{prefix}_Ch{i}", "torus", (0.78 * math.cos(a), 0.78 * math.sin(a), 1.05), (0.24, 0.24, 0.24), mat=accent, parent=body))
        if awakened:
            wings.append(st.add_wing(f"{prefix}_WL", -1, 1.28, 0.98, (-0.12, 0.22, 1.16), m["gold"], accent, body))
            wings.append(st.add_wing(f"{prefix}_WR", 1, 1.28, 0.98, (0.12, 0.22, 1.16), m["gold"], accent, body))
            st.add_part(f"{prefix}_AwkHalo", "torus", (0, 0.22, 1.72), (0.95, 0.95, 0.95), rot=(math.radians(80), 0, 0), mat=m["glow_gold"], parent=body)

    elif race == 2:
        # RACE 3: ABYSSAL MANTIS — sleek chitin predator with curved mandibles & twin scythe-arms!
        chitin = m["mantis_awk"] if awakened else (m["mantis"] if job == 0 else m["venom"])
        accent = m["glow_cyan"] if job == 0 else m["glow_toxic"]
        hl, kl = st.add_articulated_leg(f"{prefix}_LL", (-0.16, 0, 0.50), 0.095, 0.07, chitin, chitin, body)
        hr, kr = st.add_articulated_leg(f"{prefix}_LR", (0.16, 0, 0.50), 0.095, 0.07, chitin, chitin, body)
        st.add_lofted_body(f"{prefix}_Torso", [
            (0.48, 0.20, 0.18, 0, 0), (0.76, 0.16, 0.16, 0, 0),
            (1.06, 0.34, 0.26, 0, -0.04), (1.26, 0.24, 0.20, 0, -0.04),
        ], chitin, body)
        st.add_part(f"{prefix}_Abd", "sphere", (0, 0.34, 0.62), (0.32, 0.62, 0.32), rot=(0.35, 0, 0), mat=chitin, parent=body)
        head = st.create_empty(f"{prefix}_Head", loc=(0, -0.10, 1.44), parent=body)
        st.add_part(f"{prefix}_MHead", "octa", (0, 0, 0), (0.42, 0.36, 0.34), mat=chitin, parent=head)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.15, -0.12, 0.02), (0.10, 0.08, 0.12), mat=accent, parent=head)
            st.add_bezier_tube(f"{prefix}_Mand{sx}", [(sx * 0.08, -0.14, -0.08), (sx * 0.14, -0.24, -0.14), (sx * 0.04, -0.26, -0.18)], [0.03, 0.02, 0.008], accent, head)
            st.add_bezier_tube(f"{prefix}_Ant{sx}", [(sx * 0.09, -0.02, 0.14), (sx * 0.26, 0.08, 0.38), (sx * 0.42, 0.24, 0.50)], [0.032, 0.020, 0.008], accent if awakened else chitin, head)
        al, el, hand_l = st.add_articulated_arm(f"{prefix}_AL", (-0.34, -0.04, 1.08), -1, 0.085, 0.07, chitin, chitin, body)
        ar, er, hand_r = st.add_articulated_arm(f"{prefix}_AR", (0.34, -0.04, 1.08), 1, 0.085, 0.07, chitin, chitin, body)
        for sx, hand in ((-1, hand_l), (1, hand_r)):
            st.add_bezier_tube(f"{prefix}_Scy{sx}", [(0, 0, 0), (sx * 0.16, -0.34, 0.10), (sx * -0.04, -0.72, -0.14)], [0.07, 0.05, 0.012], accent if awakened else m["steel"], hand)
        if awakened:
            wings.append(st.add_wing(f"{prefix}_WL", -1, 1.24, 0.92, (-0.10, 0.20, 1.14), chitin, accent, body))
            wings.append(st.add_wing(f"{prefix}_WR", 1, 1.24, 0.92, (0.10, 0.20, 1.14), chitin, accent, body))

    elif race == 3:
        # RACE 4: OBSIDIAN GARGOYLE — chiseled beast skull with snout, fangs & sweeping horns (ZERO cube heads!)
        stone = m["garg_awk"] if awakened else m["garg_stone"]
        accent = m["glow_crimson"] if (job == 0 and awakened) else (m["glow_gold"] if job == 0 else m["glow_cyan"])
        hl, kl = st.add_articulated_leg(f"{prefix}_LL", (-0.21, 0, 0.50), 0.16, 0.14, stone, m["dark_iron"], body)
        hr, kr = st.add_articulated_leg(f"{prefix}_LR", (0.21, 0, 0.50), 0.16, 0.14, stone, m["dark_iron"], body)
        st.add_lofted_body(f"{prefix}_Torso", [
            (0.46, 0.30, 0.24, 0, 0), (0.76, 0.42, 0.32, 0, 0),
            (1.08, 0.52, 0.38, 0, 0), (1.28, 0.40, 0.32, 0, 0),
        ], stone, body)
        head = st.create_empty(f"{prefix}_Head", loc=(0, -0.08, 1.48), parent=body)
        st.add_part(f"{prefix}_Skull", "sphere", (0, 0.02, 0.02), (0.38, 0.42, 0.38), mat=stone, parent=head)
        st.add_part(f"{prefix}_Snout", "frustum", (0, -0.22, -0.04), (0.28, 0.22, 0.26), rot=(math.radians(90), 0, 0), mat=stone, parent=head)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.10, -0.18, 0.05), (0.07, 0.04, 0.06), mat=accent, parent=head)
            st.add_bezier_tube(f"{prefix}_Horn{sx}", [(sx * 0.14, 0.02, 0.14), (sx * 0.36, 0.14, 0.38), (sx * 0.24, 0.26, 0.58)], [0.062, 0.042, 0.012], accent if awakened else stone, head)
        wings.append(st.add_wing(f"{prefix}_WL", -1, 1.28 if awakened else 0.98, 0.96 if awakened else 0.74, (-0.16, 0.22, 1.18), stone, accent if awakened else m["dark_iron"], body))
        wings.append(st.add_wing(f"{prefix}_WR", 1, 1.28 if awakened else 0.98, 0.96 if awakened else 0.74, (0.16, 0.22, 1.18), stone, accent if awakened else m["dark_iron"], body))
        al, el, hand_l = st.add_articulated_arm(f"{prefix}_AL", (-0.46, 0, 1.14), -1, 0.13, 0.11, stone, stone, body)
        ar, er, hand_r = st.add_articulated_arm(f"{prefix}_AR", (0.46, 0, 1.14), 1, 0.13, 0.11, stone, stone, body)
        if job == 0:
            st.add_limb(f"{prefix}_HamH", (0, 0, -0.45), (0, 0, 0.98), 0.052, 0.050, m["dark_iron"], hand_r)
            st.add_part(f"{prefix}_HamHead", "cube", (0, 0, 1.02), (0.54, 0.32, 0.34), mat=accent if awakened else stone, parent=hand_r)
            st.add_part(f"{prefix}_Shield", "cube", (0, -0.12, 0.10), (0.46, 0.12, 0.74), mat=m["dark_iron"], parent=hand_l)
        else:
            st.add_limb(f"{prefix}_LanH", (0, 0, -0.58), (0, 0, 1.25), 0.038, 0.034, m["steel"], hand_r)
            st.add_blade(f"{prefix}_LanTip", 0.72, 0.22, 0.05, (0, 0, 1.22), (0, 0, 0), accent if awakened else m["steel"], hand_r)

    else:
        # RACE 5: HOLLOW REVENANT — aristocratic vampire / dread lich with sculpted cheekbones & crown!
        cloth = m["rev_cloth"] if job == 0 else m["lich_cloth"]
        accent = m["glow_crimson"] if job == 0 else m["glow_violet"]
        hl, kl = st.add_articulated_leg(f"{prefix}_LL", (-0.16, 0, 0.46), 0.11, 0.09, cloth, m["dark_iron"], body)
        hr, kr = st.add_articulated_leg(f"{prefix}_LR", (0.16, 0, 0.46), 0.11, 0.09, cloth, m["dark_iron"], body)
        st.add_lofted_body(f"{prefix}_Coat", [
            (0.04, 0.54, 0.44, 0, 0), (0.46, 0.38, 0.32, 0, 0),
            (0.94, 0.42, 0.32, 0, 0), (1.20, 0.48, 0.36, 0, 0),
        ], cloth, body)
        st.add_cape(f"{prefix}_Cape", 0.50, 0.94, 1.12, loc=(0, 0.18, 1.22), mat=cloth, parent=body)
        st.add_part(f"{prefix}_Collar", "cone", (0, 0.14, 1.42), (0.64, 0.36, 0.48), rot=(-0.22, 0, 0), mat=cloth, parent=body)
        head = st.create_empty(f"{prefix}_Head", loc=(0, -0.02, 1.46), parent=body)
        st.add_part(f"{prefix}_Face", "sphere", (0, 0, 0), (0.34, 0.38, 0.42), mat=m["pale_skin"] if job == 0 else m["bone"], parent=head)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.08, -0.17, 0.03), (0.065, 0.04, 0.055), mat=accent, parent=head)
        if job == 1 or awakened:
            st.add_part(f"{prefix}_Crown", "torus", (0, 0, 0.22), (0.44, 0.44, 0.20), mat=m["gold"], parent=head)
            for k in range(5):
                a = math.radians(-60 + k * 30)
                st.add_part(f"{prefix}_Spk{k}", "cone", (0.18 * math.sin(a), -0.18 * math.cos(a), 0.32), (0.06, 0.06, 0.18), mat=m["gold"], parent=head)
        al, el, hand_l = st.add_articulated_arm(f"{prefix}_AL", (-0.40, 0, 1.12), -1, 0.095, 0.075, cloth, m["dark_iron"], body)
        ar, er, hand_r = st.add_articulated_arm(f"{prefix}_AR", (0.40, 0, 1.12), 1, 0.095, 0.075, cloth, m["dark_iron"], body)
        if job == 0:
            st.add_blade(f"{prefix}_BLance", 1.55, 0.22, 0.06, (0, 0, -0.10), (0.28, -0.22, 0), accent, hand_r)
            orbs.append(st.add_part(f"{prefix}_Chalice", "octa", (-0.64, -0.24, 1.15), (0.22, 0.22, 0.32), mat=accent, parent=body))
        else:
            st.add_limb(f"{prefix}_ScyH", (0, 0, -0.55), (0, 0, 1.18), 0.042, 0.038, m["dark_iron"], hand_r)
            st.add_bezier_tube(f"{prefix}_ScyB", [(0, 0, 1.15), (-0.42, 0, 1.26), (-0.82, 0, 0.90)], [0.085, 0.070, 0.014], accent if awakened else m["steel"], hand_r)
            for i in range(3):
                a = 2 * math.pi * i / 3
                orbs.append(st.add_part(f"{prefix}_Sk{i}", "sphere", (0.82 * math.cos(a), 0.82 * math.sin(a), 1.15), (0.20, 0.20, 0.22), mat=accent, parent=body))
        if awakened:
            wings.append(st.add_wing(f"{prefix}_WL", -1, 1.32, 1.02, (-0.12, 0.22, 1.18), m["dark_iron"], accent, body))
            wings.append(st.add_wing(f"{prefix}_WR", 1, 1.32, 1.02, (0.12, 0.22, 1.18), m["dark_iron"], accent, body))

    return {
        "root": root, "body": body,
        "hl": hl, "kl": kl, "hr": hr, "kr": kr,
        "al": al, "el": el, "ar": ar, "er": er,
        "wings": wings, "orbs": orbs,
    }


def pose_hero_8frame(rig, f, total=8):
    ph = 2.0 * math.pi * (f / total)
    s = math.sin(ph)
    c = math.cos(ph)
    # Fluid combat run: torso forward lean + vertical bounce + twist + knee bend + elbow swing!
    rig["body"].location.z = 0.06 * abs(s)
    rig["body"].rotation_euler.x = 0.10 + 0.05 * abs(s)
    rig["body"].rotation_euler.z = 0.14 * s
    rig["hl"].rotation_euler.x = 0.55 * s
    rig["kl"].rotation_euler.x = max(0.0, -0.65 * s)
    rig["hr"].rotation_euler.x = -0.55 * s
    rig["kr"].rotation_euler.x = max(0.0, 0.65 * s)
    rig["al"].rotation_euler.x = -0.35 * s
    rig["el"].rotation_euler.x = -0.30 - 0.25 * c
    rig["ar"].rotation_euler.x = 0.38 * s
    rig["er"].rotation_euler.x = -0.35 + 0.25 * c
    for i, w in enumerate(rig["wings"]):
        side = -1 if i == 0 else 1
        w.rotation_euler.z = side * (0.08 + 0.26 * s)
    for i, o in enumerate(rig["orbs"]):
        a = ph + 2.0 * math.pi * i / max(1, len(rig["orbs"]))
        o.location.x = 0.78 * math.cos(a)
        o.location.y = 0.78 * math.sin(a)
        o.location.z = 1.12 + 0.09 * math.sin(a * 2.0)


def render_heroes_and_diorama():
    rims = [
        (0.95, 0.16, 0.12), (0.24, 0.95, 0.22),
        (0.62, 0.20, 1.0), (0.12, 0.85, 1.0),
        (0.10, 0.90, 1.0), (0.22, 0.95, 0.18),
        (0.98, 0.40, 0.12), (0.18, 0.82, 1.0),
        (0.98, 0.10, 0.18), (0.60, 0.18, 1.0),
    ]
    hero_cells = []
    portrait_cells = []

    for h_idx in range(10):
        for awk in (False, True):
            st.clear_scene()
            m = make_hero_mats()
            rig = build_hero_v4(h_idx, awk, m, f"H{h_idx}_{int(awk)}")
            st.setup_chiaroscuro_lighting(target=(0, 0, 0.98), rim_color=rims[h_idx], awakened=awk)
            # 8 smooth frames at 112x112
            st.setup_render(112, 112, transparent=True, samples=10)
            st.setup_ortho_camera(ortho_scale=3.25 if awk else 2.80, target_z=0.98, elev_deg=32.0, azimuth_deg=14.0)
            for f in range(8):
                pose_hero_8frame(rig, f, 8)
                fp = f"{st.TMP_DIR}/h_{h_idx}_{int(awk)}_f{f}.png"
                bpy.context.scene.render.filepath = fp
                bpy.ops.render.render(write_still=True)
                hero_cells.append(st.load_rgba(fp))
            # 160x160 chiaroscuro gothic portrait
            pose_hero_8frame(rig, 1, 8)
            bg_m = st.make_gothic_mat(
                f"PBG_{h_idx}_{int(awk)}", (0.025, 0.02, 0.04),
                emission_color=(rims[h_idx][0] * 0.10, rims[h_idx][1] * 0.10, rims[h_idx][2] * 0.10),
                emission_strength=0.9 if awk else 0.45, bump_strength=0.12,
            )
            st.add_part("PBG", "cube", (0, 2.2, 1.4), (6.0, 0.1, 6.0), mat=bg_m, outline=False)
            st.setup_render(160, 160, transparent=False, samples=12)
            st.setup_portrait_camera(target_z=1.38, dist=2.05, lens=64.0)
            pp = f"{st.TMP_DIR}/p_{h_idx}_{int(awk)}.png"
            bpy.context.scene.render.filepath = pp
            bpy.ops.render.render(write_still=True)
            portrait_cells.append(st.load_rgba(pp))
            print(f"V4 Hero {h_idx} awk={awk} (8 frames + portrait) done")

    st.pack_grid_atlas(hero_cells, 8, 20, 112, 112, f"{st.ATLAS_DIR}/atlas_heroes.png", rgba=True)
    st.pack_grid_atlas(portrait_cells, 5, 4, 160, 160, f"{st.ATLAS_DIR}/atlas_portraits.png", rgba=False)
    print("Packed V4 atlas_heroes.png (896x2240) & atlas_portraits.png (800x640)")

    # Cinematic Gothic Cathedral Ruin & Cratered Blood Moon Title Diorama (1280x720)
    st.clear_scene()
    m = make_hero_mats()
    m_stone = st.make_gothic_mat("TD_Stone", (0.09, 0.085, 0.11), roughness=0.78, bump_strength=0.28)
    m_moon = st.make_veined_awakened_mat("TD_BloodMoon", (0.42, 0.02, 0.04), (0.95, 0.06, 0.08), vein_strength=1.8, metallic=0.0, roughness=0.85)
    m_fire = st.make_gothic_mat("TD_Fire", (1.0, 0.42, 0.05), emission_color=(1.0, 0.36, 0.04), emission_strength=3.0, bump_strength=0.0)

    # Tiered gothic dais & stone stairs
    st.add_part("Dais1", "cylinder", (0, 0, -0.18), (11.0, 11.0, 0.34), mat=m_stone, segs=16, outline=False)
    st.add_part("Dais2", "cylinder", (0, 0, 0.06), (7.0, 7.0, 0.18), mat=m_stone, segs=16, outline=False)
    # Ruined gothic stone columns + braziers casting warm point light
    for x, y, h in ((-4.2, 2.2, 5.2), (4.2, 2.2, 4.8), (-5.6, 0.2, 3.6), (5.6, 0.2, 3.8)):
        st.add_part(f"Pil_{x}", "cylinder", (x, y, h * 0.5), (0.68, 0.68, h), mat=m_stone, segs=12)
        st.add_part(f"Cap_{x}", "cube", (x, y, h), (0.95, 0.95, 0.24), mat=m_stone)
    for bx, by in ((-3.0, -1.2), (3.0, -1.2)):
        st.add_part(f"Braz_{bx}", "frustum", (bx, by, 0.45), (0.52, 0.52, 0.55), rot=(math.pi, 0, 0), mat=m["dark_iron"])
        st.add_part(f"Fire_{bx}", "cone", (bx, by, 0.88), (0.34, 0.34, 0.48), mat=m_fire, outline=False)
        st.add_point_light(f"BrazL_{bx}", (bx, by, 1.25), (1.0, 0.42, 0.12), 180.0, 0.4)

    # Smooth high-segment Cratered Crimson Blood Moon
    st.add_part("BloodMoon", "sphere", (0, 15.0, 4.8), (6.2, 6.2, 6.2), mat=m_moon, segs=48, outline=False)

    # 5 Awakened Champions in dynamic heroic poses
    poses = [(0.0, -0.5, 0.0, 1), (-1.85, 0.25, -16.0, 2), (1.85, 0.25, 16.0, 6), (-3.4, 1.0, -26.0, 3), (3.4, 1.0, 26.0, 5)]
    for race_i, (px, py, rotz, fr) in enumerate(poses):
        rig = build_hero_v4(race_i * 2, True, m, f"TD_R{race_i}")
        pose_hero_8frame(rig, fr, 8)
        rig["root"].location = Vector((px, py, 0.15))
        rig["root"].rotation_euler.z = math.radians(rotz)

    st.setup_world((0.015, 0.008, 0.024, 1.0), 0.22)
    st.add_area_light("TD_Key", (-5.0, -5.5, 5.5), (0, 0, 1.2), (0.72, 0.84, 1.0), 420.0, 4.0)
    st.add_area_light("TD_CrimsonRim", (0.0, 7.5, 3.6), (0, 0, 1.2), (0.98, 0.10, 0.16), 950.0, 5.0)

    cd = bpy.data.cameras.new("TitleCam")
    cd.type = "PERSP"
    cd.lens = 40.0
    co = bpy.data.objects.new("TitleCam", cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = Vector((0.0, -7.0, 1.78))
    co.rotation_euler = (Vector((0.0, 0.5, 1.32)) - co.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co

    st.setup_render(1280, 720, transparent=False, samples=16)
    bpy.context.scene.render.filepath = f"{st.ATLAS_DIR}/ui_title_diorama.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/v4_title_diorama.blend")
    print("Rendered V4 ui_title_diorama.png (1280x720) & saved v4_title_diorama.blend")


if __name__ == "__main__":
    render_heroes_and_diorama()
