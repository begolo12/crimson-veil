import os
import sys
import math
import bpy
import numpy as np
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts_v3"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio_v3 as st


def make_mats():
    return {
        "troll_skin": st.make_stylized_mat("H_TrollSkin", (0.28, 0.36, 0.26), roughness=0.62, bump_strength=0.18),
        "troll_awk": st.make_stylized_mat("H_TrollAwk", (0.16, 0.10, 0.10), roughness=0.48, emission_color=(1.0, 0.18, 0.08), emission_strength=1.8, bump_strength=0.22),
        "bone": st.make_stylized_mat("H_Bone", (0.82, 0.76, 0.64), roughness=0.52, bump_strength=0.12),
        "owl_feather": st.make_stylized_mat("H_OwlFeather", (0.16, 0.14, 0.28), roughness=0.72, bump_strength=0.20),
        "owl_awk": st.make_stylized_mat("H_OwlAwk", (0.24, 0.14, 0.42), roughness=0.55, emission_color=(0.75, 0.45, 1.0), emission_strength=1.4, bump_strength=0.16),
        "mantis_chitin": st.make_stylized_mat("H_MantisChitin", (0.08, 0.14, 0.16), metallic=0.45, roughness=0.28, bump_strength=0.10),
        "venom_chitin": st.make_stylized_mat("H_VenomChitin", (0.10, 0.24, 0.12), metallic=0.35, roughness=0.30, bump_strength=0.12),
        "garg_stone": st.make_stylized_mat("H_GargStone", (0.24, 0.24, 0.28), metallic=0.18, roughness=0.68, bump_strength=0.24),
        "garg_awk": st.make_stylized_mat("H_GargAwk", (0.15, 0.11, 0.12), metallic=0.35, roughness=0.52, emission_color=(1.0, 0.32, 0.08), emission_strength=2.0, bump_strength=0.25),
        "rev_cloth": st.make_stylized_mat("H_RevCloth", (0.34, 0.04, 0.08), roughness=0.74, bump_strength=0.16),
        "lich_cloth": st.make_stylized_mat("H_LichCloth", (0.08, 0.07, 0.14), roughness=0.78, bump_strength=0.18),
        "dark_iron": st.make_stylized_mat("H_DarkIron", (0.15, 0.15, 0.20), metallic=0.88, roughness=0.32, bump_strength=0.14),
        "steel": st.make_stylized_mat("H_Steel", (0.66, 0.70, 0.78), metallic=0.92, roughness=0.20, bump_strength=0.06),
        "gold": st.make_stylized_mat("H_Gold", (0.90, 0.68, 0.22), metallic=0.92, roughness=0.24, bump_strength=0.06),
        "wood": st.make_stylized_mat("H_Wood", (0.22, 0.13, 0.08), roughness=0.70, bump_strength=0.20),
        "pale_skin": st.make_stylized_mat("H_PaleSkin", (0.78, 0.72, 0.74), roughness=0.48, bump_strength=0.04),
        "glow_crimson": st.make_stylized_mat("H_GlowCrim", (1.0, 0.12, 0.20), emission_color=(1.0, 0.12, 0.20), emission_strength=9.0, bump_strength=0.0),
        "glow_gold": st.make_stylized_mat("H_GlowGold", (1.0, 0.78, 0.22), emission_color=(1.0, 0.75, 0.20), emission_strength=8.5, bump_strength=0.0),
        "glow_violet": st.make_stylized_mat("H_GlowVio", (0.72, 0.28, 1.0), emission_color=(0.70, 0.25, 1.0), emission_strength=9.0, bump_strength=0.0),
        "glow_cyan": st.make_stylized_mat("H_GlowCyan", (0.14, 0.92, 1.0), emission_color=(0.14, 0.90, 1.0), emission_strength=9.0, bump_strength=0.0),
        "glow_toxic": st.make_stylized_mat("H_GlowTox", (0.30, 1.0, 0.22), emission_color=(0.28, 1.0, 0.20), emission_strength=9.0, bump_strength=0.0),
        "shell_crim": st.make_glow_shell_mat("H_ShellCrim", (1.0, 0.14, 0.22), strength=6.0, alpha=0.32),
        "shell_vio": st.make_glow_shell_mat("H_ShellVio", (0.70, 0.28, 1.0), strength=6.0, alpha=0.32),
        "shell_cyan": st.make_glow_shell_mat("H_ShellCyan", (0.15, 0.92, 1.0), strength=6.0, alpha=0.32),
        "shell_tox": st.make_glow_shell_mat("H_ShellTox", (0.30, 1.0, 0.22), strength=6.0, alpha=0.32),
    }


def build_hero(hero_idx, awakened, m, prefix):
    """Builds 1 of 10 unique heroes (5 Races x 2 Jobs) with Normal & Awakened forms."""
    race = hero_idx // 2   # 0:Troll, 1:Owl-Kin, 2:Mantis, 3:Gargoyle, 4:Revenant
    job = hero_idx % 2     # 0 or 1
    root = st.create_empty(f"{prefix}_Root")
    body = st.create_empty(f"{prefix}_Body", parent=root)
    leg_l = st.create_empty(f"{prefix}_LL", loc=(-0.19, 0, 0.50), parent=body)
    leg_r = st.create_empty(f"{prefix}_LR", loc=(0.19, 0, 0.50), parent=body)
    arm_l = st.create_empty(f"{prefix}_AL", loc=(-0.42, 0, 1.08), parent=body)
    arm_r = st.create_empty(f"{prefix}_AR", loc=(0.42, 0, 1.08), parent=body)
    wings, orbs = [], []

    if race == 0:
        # RACE 1: BLOOD-TUSK TROLL (Hunched muscular giant with curved tusks!)
        skin = m["troll_awk"] if awakened else m["troll_skin"]
        accent = m["glow_crimson"] if (job == 0 or awakened) else m["glow_toxic"]
        shell = m["shell_crim"] if job == 0 else m["shell_tox"]
        st.add_limb(f"{prefix}_l1", (0, 0, 0), (-0.04, 0, -0.48), 0.16, 0.13, skin, leg_l)
        st.add_limb(f"{prefix}_l2", (0, 0, 0), (0.04, 0, -0.48), 0.16, 0.13, skin, leg_r)
        st.add_lofted_body(f"{prefix}_Torso", [
            (0.46, 0.34, 0.26, 0, 0), (0.72, 0.44, 0.34, 0, -0.04),
            (1.06, 0.56, 0.42, 0, -0.08), (1.30, 0.46, 0.36, 0, -0.04),
        ], skin, body)
        st.add_part(f"{prefix}_Loin", "frustum", (0, -0.02, 0.44), (0.64, 0.50, 0.36), mat=m["rev_cloth"], parent=body)
        # Hunched troll head + huge curved ivory tusks
        st.add_part(f"{prefix}_Head", "sphere", (0, -0.22, 1.38), (0.44, 0.46, 0.44), mat=skin, parent=body)
        for sx in (-1, 1):
            st.add_bezier_tube(f"{prefix}_Tusk{sx}", [
                (sx * 0.14, -0.36, 1.24), (sx * 0.24, -0.50, 1.34), (sx * 0.20, -0.48, 1.56)
            ], [0.055, 0.042, 0.012], m["glow_crimson"] if awakened else m["bone"], body)
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.09, -0.42, 1.44), (0.07, 0.05, 0.06), mat=accent, parent=body)
        # Skull pauldron
        st.add_part(f"{prefix}_SkullPad", "sphere", (-0.50, -0.04, 1.24), (0.38, 0.38, 0.36), mat=m["bone"], parent=body)
        st.add_limb(f"{prefix}_al", (0, 0, 0), (-0.16, -0.20, -0.38), 0.14, 0.11, skin, arm_l)
        st.add_limb(f"{prefix}_ar", (0, 0, 0), (0.18, -0.26, -0.34), 0.14, 0.11, skin, arm_r)
        if job == 0:
            # Grul: Skullbreaker Berserker -> Jagged Bone-Cleaver Greataxe
            st.add_limb(f"{prefix}_AxeH", (0.20, -0.28, -0.68), (0.20, -0.28, 0.96), 0.05, 0.05, m["wood"], arm_r)
            st.add_blade(f"{prefix}_AxeB", length=0.95, width=0.58, thick=0.07, loc=(0.20, -0.28, 0.30), rot=(0, 0.35, 0), mat=m["glow_crimson"] if awakened else m["bone"], parent=arm_r)
        else:
            # Vorka: Totem Witchdoctor -> Tiki Mask + Voodoo Totem Staff + Spirit Skulls
            st.add_part(f"{prefix}_Mask", "cube", (0, -0.42, 1.44), (0.40, 0.12, 0.48), mat=m["wood"], parent=body)
            st.add_limb(f"{prefix}_TotemH", (0.20, -0.28, -0.60), (0.20, -0.28, 1.05), 0.05, 0.04, m["wood"], arm_r)
            st.add_part(f"{prefix}_TotemTop", "sphere", (0.20, -0.28, 1.12), (0.34, 0.34, 0.36), mat=m["bone"], parent=arm_r)
            for i in range(3):
                a = 2 * math.pi * i / 3
                orbs.append(st.add_part(f"{prefix}_Sp{i}", "sphere", (0.82 * math.cos(a), 0.82 * math.sin(a), 1.15), (0.20, 0.20, 0.22), mat=accent, parent=body))
        if awakened:
            for sx in (-1, 1):
                st.add_bezier_tube(f"{prefix}_FlameH{sx}", [(sx * 0.18, -0.18, 1.56), (sx * 0.36, -0.10, 1.82), (sx * 0.24, 0.0, 2.08)], [0.06, 0.045, 0.015], accent, body)
            st.add_part(f"{prefix}_AwkAura", "sphere", (0, 0, 1.0), (1.45, 1.25, 1.75), mat=shell, parent=body, outline=False)

    elif race == 1:
        # RACE 2: NOCTURNAL OWL-KIN (Feathered gothic owl mage!)
        feath = m["owl_awk"] if awakened else m["owl_feather"]
        accent = m["glow_gold"] if awakened else (m["glow_violet"] if job == 0 else m["glow_cyan"])
        shell = m["shell_vio"] if job == 0 else m["shell_cyan"]
        st.add_lofted_body(f"{prefix}_Robe", [
            (0.02, 0.56, 0.48, 0, 0), (0.45, 0.42, 0.36, 0, 0),
            (0.95, 0.34, 0.28, 0, 0), (1.18, 0.44, 0.36, 0, 0),
        ], feath, body)
        st.add_cape(f"{prefix}_Cloak", top_w=0.46, bot_w=0.88, length=1.08, loc=(0, 0.16, 1.18), mat=feath, parent=body)
        # Owl Head + Horned Ear Tufts + Beak + Glowing Owl Eyes
        st.add_part(f"{prefix}_Head", "sphere", (0, -0.02, 1.44), (0.44, 0.42, 0.44), mat=feath, parent=body)
        st.add_part(f"{prefix}_Beak", "cone", (0, -0.24, 1.40), (0.14, 0.14, 0.22), rot=(math.radians(95), 0, 0), mat=m["gold"], parent=body)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.11, -0.19, 1.48), (0.11, 0.06, 0.11), mat=accent, parent=body)
            st.add_bezier_tube(f"{prefix}_Tuft{sx}", [(sx * 0.14, 0, 1.62), (sx * 0.30, 0.04, 1.82), (sx * 0.40, 0.08, 1.94)], [0.06, 0.04, 0.01], feath, body)
        st.add_limb(f"{prefix}_al", (0, 0, 0), (-0.18, -0.22, -0.14), 0.09, 0.07, feath, arm_l)
        st.add_limb(f"{prefix}_ar", (0, 0, 0), (0.18, -0.24, -0.18), 0.09, 0.07, feath, arm_r)
        if job == 0:
            # Nyx: Eclipse Arcanist -> Lantern Staff + Floating Grimoire
            st.add_bezier_tube(f"{prefix}_Staff", [(0.20, -0.26, -0.60), (0.22, -0.26, 0.40), (0.28, -0.28, 0.92), (0.16, -0.28, 1.12)], [0.045, 0.04, 0.035, 0.025], m["wood"], arm_r)
            st.add_part(f"{prefix}_Lantern", "octa", (0.16, -0.28, 0.92), (0.24, 0.24, 0.32), mat=accent, parent=arm_r)
            orbs.append(st.add_part(f"{prefix}_Book", "cube", (-0.65, -0.22, 1.05), (0.28, 0.12, 0.34), rot=(0.2, 0.3, 0.4), mat=m["glow_violet"], parent=body))
        else:
            # Orin: Chrono Astromancer -> Astrolabe Halo + Hourglass Staff
            st.add_part(f"{prefix}_Astro", "torus", (0, 0.18, 1.56), (0.92, 0.92, 0.92), rot=(math.radians(78), 0, 0), mat=m["gold"], parent=body)
            st.add_limb(f"{prefix}_HStaff", (0.20, -0.26, -0.60), (0.20, -0.26, 0.98), 0.04, 0.04, m["gold"], arm_r)
            st.add_part(f"{prefix}_Hourglass", "octa", (0.20, -0.26, 1.08), (0.24, 0.24, 0.36), mat=accent, parent=arm_r)
            for i in range(3):
                a = 2 * math.pi * i / 3
                orbs.append(st.add_part(f"{prefix}_Ch{i}", "torus", (0.78 * math.cos(a), 0.78 * math.sin(a), 1.05), (0.26, 0.26, 0.26), mat=accent, parent=body))
        if awakened:
            w_l = st.add_wing(f"{prefix}_WL", -1, 1.25, 0.98, (-0.12, 0.22, 1.14), m["gold"], accent, body)
            w_r = st.add_wing(f"{prefix}_WR", 1, 1.25, 0.98, (0.12, 0.22, 1.14), m["gold"], accent, body)
            wings = [w_l, w_r]
            st.add_part(f"{prefix}_Halo", "torus", (0, 0.22, 1.66), (0.98, 0.98, 0.98), rot=(math.radians(80), 0, 0), mat=m["glow_gold"], parent=body)
            st.add_part(f"{prefix}_AwkAura", "sphere", (0, 0, 1.0), (1.40, 1.20, 1.70), mat=shell, parent=body, outline=False)

    elif race == 2:
        # RACE 3: ABYSSAL MANTIS (Sleek insectoid predator with scythe-arms!)
        chitin = m["mantis_chitin"] if job == 0 else m["venom_chitin"]
        accent = m["glow_cyan"] if job == 0 else m["glow_toxic"]
        shell = m["shell_cyan"] if job == 0 else m["shell_tox"]
        st.add_limb(f"{prefix}_l1", (0, 0, 0), (-0.08, 0, -0.48), 0.09, 0.06, chitin, leg_l)
        st.add_limb(f"{prefix}_l2", (0, 0, 0), (0.08, 0, -0.48), 0.09, 0.06, chitin, leg_r)
        st.add_lofted_body(f"{prefix}_Torso", [
            (0.48, 0.22, 0.20, 0, 0), (0.78, 0.18, 0.18, 0, 0),
            (1.10, 0.36, 0.28, 0, -0.04), (1.26, 0.26, 0.22, 0, -0.04),
        ], chitin, body)
        st.add_part(f"{prefix}_Abdomen", "sphere", (0, 0.34, 0.62), (0.34, 0.64, 0.34), rot=(0.35, 0, 0), mat=chitin, parent=body)
        # Angular Mantis Head + Antennae + Glowing Compound Eyes
        st.add_part(f"{prefix}_Head", "octa", (0, -0.10, 1.44), (0.42, 0.38, 0.36), mat=chitin, parent=body)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.15, -0.22, 1.46), (0.10, 0.08, 0.12), mat=accent, parent=body)
            st.add_bezier_tube(f"{prefix}_Ant{sx}", [(sx * 0.10, -0.08, 1.58), (sx * 0.28, 0.05, 1.84), (sx * 0.44, 0.24, 1.98)], [0.035, 0.022, 0.008], accent if awakened else chitin, body)
        # Twin Curved Mantis Scythe-Arms
        for side, sx, arm in (("L", -1, arm_l), ("R", 1, arm_r)):
            st.add_limb(f"{prefix}_A{side}", (0, 0, 0), (sx * 0.18, -0.26, -0.18), 0.08, 0.06, chitin, arm)
            st.add_bezier_tube(f"{prefix}_Scy{side}", [
                (sx * 0.18, -0.26, -0.18), (sx * 0.32, -0.58, -0.04), (sx * 0.14, -0.92, -0.26)
            ], [0.075, 0.055, 0.012], accent if awakened else m["steel"], arm)
        if awakened:
            w_l = st.add_wing(f"{prefix}_WL", -1, 1.20, 0.90, (-0.10, 0.20, 1.12), chitin, accent, body)
            w_r = st.add_wing(f"{prefix}_WR", 1, 1.20, 0.90, (0.10, 0.20, 1.12), chitin, accent, body)
            wings = [w_l, w_r]
            st.add_part(f"{prefix}_AwkAura", "sphere", (0, 0, 1.0), (1.35, 1.20, 1.65), mat=shell, parent=body, outline=False)

    elif race == 3:
        # RACE 4: OBSIDIAN GARGOYLE (Winged stone titan!)
        stone = m["garg_awk"] if awakened else m["garg_stone"]
        accent = m["glow_gold"] if job == 0 else m["glow_cyan"]
        if awakened:
            accent = m["glow_crimson"] if job == 0 else m["glow_cyan"]
        shell = m["shell_crim"] if job == 0 else m["shell_cyan"]
        st.add_limb(f"{prefix}_l1", (0, 0, 0), (-0.04, 0, -0.48), 0.16, 0.14, stone, leg_l)
        st.add_limb(f"{prefix}_l2", (0, 0, 0), (0.04, 0, -0.48), 0.16, 0.14, stone, leg_r)
        st.add_lofted_body(f"{prefix}_Torso", [
            (0.46, 0.32, 0.26, 0, 0), (0.80, 0.44, 0.34, 0, 0),
            (1.16, 0.54, 0.40, 0, 0), (1.32, 0.42, 0.34, 0, 0),
        ], stone, body)
        st.add_part(f"{prefix}_Head", "cube", (0, -0.06, 1.48), (0.40, 0.44, 0.42), mat=stone, parent=body)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.10, -0.26, 1.50), (0.07, 0.04, 0.06), mat=accent, parent=body)
            st.add_bezier_tube(f"{prefix}_Horn{sx}", [(sx * 0.16, 0, 1.64), (sx * 0.36, 0.12, 1.88), (sx * 0.26, 0.24, 2.08)], [0.065, 0.045, 0.014], accent if awakened else stone, body)
        # Permanent Gargoyle Stone Wings (glowing when awakened!)
        w_l = st.add_wing(f"{prefix}_WL", -1, 1.25 if awakened else 0.96, 0.95 if awakened else 0.74, (-0.16, 0.22, 1.16), stone, accent if awakened else m["dark_iron"], body)
        w_r = st.add_wing(f"{prefix}_WR", 1, 1.25 if awakened else 0.96, 0.95 if awakened else 0.74, (0.16, 0.22, 1.16), stone, accent if awakened else m["dark_iron"], body)
        wings = [w_l, w_r]
        st.add_limb(f"{prefix}_al", (0, 0, 0), (-0.16, -0.22, -0.30), 0.13, 0.11, stone, arm_l)
        st.add_limb(f"{prefix}_ar", (0, 0, 0), (0.18, -0.24, -0.28), 0.13, 0.11, stone, arm_r)
        if job == 0:
            # Malakor: Stone Bastion -> Greathammer + Tower Shield
            st.add_limb(f"{prefix}_HamH", (0.20, -0.26, -0.62), (0.20, -0.26, 0.88), 0.055, 0.055, m["dark_iron"], arm_r)
            st.add_part(f"{prefix}_HamHead", "cube", (0.20, -0.26, 0.92), (0.58, 0.34, 0.36), mat=accent if awakened else stone, parent=arm_r)
            st.add_part(f"{prefix}_Shield", "cube", (-0.22, -0.34, -0.20), (0.48, 0.12, 0.78), mat=m["dark_iron"], parent=arm_l)
        else:
            # Vespera: Gale Lancer -> Long Storm Halberd/Lance
            st.add_limb(f"{prefix}_LanH", (0.20, -0.26, -0.78), (0.20, -0.26, 1.25), 0.04, 0.035, m["steel"], arm_r)
            st.add_blade(f"{prefix}_LanTip", length=0.72, width=0.22, thick=0.05, loc=(0.20, -0.26, 1.22), mat=accent if awakened else m["steel"], parent=arm_r)
        if awakened:
            st.add_part(f"{prefix}_AwkAura", "sphere", (0, 0, 1.0), (1.45, 1.25, 1.75), mat=shell, parent=body, outline=False)

    else:
        # RACE 5: HOLLOW REVENANT (Vampire Bloodmancer / Dread Lich!)
        cloth = m["rev_cloth"] if job == 0 else m["lich_cloth"]
        accent = m["glow_crimson"] if job == 0 else m["glow_violet"]
        shell = m["shell_crim"] if job == 0 else m["shell_vio"]
        st.add_lofted_body(f"{prefix}_Coat", [
            (0.04, 0.54, 0.44, 0, 0), (0.50, 0.38, 0.32, 0, 0),
            (0.98, 0.42, 0.32, 0, 0), (1.22, 0.48, 0.36, 0, 0),
        ], cloth, body)
        st.add_cape(f"{prefix}_Cape", top_w=0.50, bot_w=0.92, length=1.12, loc=(0, 0.18, 1.22), mat=cloth, parent=body)
        # High gothic vampire collar / lich crown
        st.add_part(f"{prefix}_Collar", "cone", (0, 0.14, 1.40), (0.64, 0.36, 0.48), rot=(-0.22, 0, 0), mat=cloth, parent=body)
        st.add_part(f"{prefix}_Head", "sphere", (0, -0.02, 1.44), (0.36, 0.38, 0.42), mat=m["pale_skin"] if job == 0 else m["bone"], parent=body)
        for sx in (-1, 1):
            st.add_part(f"{prefix}_Eye{sx}", "sphere", (sx * 0.08, -0.18, 1.46), (0.065, 0.04, 0.06), mat=accent, parent=body)
        if job == 1 or awakened:
            st.add_part(f"{prefix}_Crown", "torus", (0, 0, 1.66), (0.46, 0.46, 0.22), mat=m["gold"], parent=body)
        st.add_limb(f"{prefix}_al", (0, 0, 0), (-0.18, -0.24, -0.16), 0.09, 0.07, cloth, arm_l)
        st.add_limb(f"{prefix}_ar", (0, 0, 0), (0.18, -0.24, -0.18), 0.09, 0.07, cloth, arm_r)
        if job == 0:
            # Kaelith: Crimson Bloodmancer -> Blood Lance + Floating Blood Chalice
            st.add_blade(f"{prefix}_BLance", length=1.55, width=0.22, thick=0.06, loc=(0.20, -0.26, -0.15), rot=(0.28, -0.22, 0), mat=accent, parent=arm_r)
            orbs.append(st.add_part(f"{prefix}_Chalice", "octa", (-0.64, -0.24, 1.15), (0.24, 0.24, 0.34), mat=accent, parent=body))
        else:
            # Morthos: Soul Necrolord -> Giant Death Scythe + Orbiting Spectral Skulls
            st.add_limb(f"{prefix}_ScyH", (0.20, -0.26, -0.70), (0.20, -0.26, 1.15), 0.045, 0.04, m["dark_iron"], arm_r)
            st.add_bezier_tube(f"{prefix}_ScyB", [(0.20, -0.26, 1.12), (-0.28, -0.26, 1.24), (-0.72, -0.26, 0.88)], [0.09, 0.075, 0.015], accent if awakened else m["steel"], arm_r)
            for i in range(3):
                a = 2 * math.pi * i / 3
                orbs.append(st.add_part(f"{prefix}_Skull{i}", "sphere", (0.82 * math.cos(a), 0.82 * math.sin(a), 1.15), (0.22, 0.22, 0.24), mat=accent, parent=body))
        if awakened:
            w_l = st.add_wing(f"{prefix}_WL", -1, 1.30, 1.02, (-0.12, 0.22, 1.18), m["dark_iron"], accent, body)
            w_r = st.add_wing(f"{prefix}_WR", 1, 1.30, 1.02, (0.12, 0.22, 1.18), m["dark_iron"], accent, body)
            wings = [w_l, w_r]
            st.add_part(f"{prefix}_AwkAura", "sphere", (0, 0, 1.0), (1.45, 1.25, 1.75), mat=shell, parent=body, outline=False)

    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_l": arm_l, "arm_r": arm_r, "wings": wings, "orbs": orbs}


def pose_hero(rig, f, total=4):
    ph = 2.0 * math.pi * (f / total)
    s = math.sin(ph)
    rig["body"].location.z = 0.05 * abs(s)
    rig["leg_l"].rotation_euler.x = 0.42 * s
    rig["leg_r"].rotation_euler.x = -0.42 * s
    rig["arm_r"].rotation_euler.x = -0.26 * s
    rig["arm_l"].rotation_euler.x = 0.26 * s
    for i, w in enumerate(rig["wings"]):
        side = -1 if i == 0 else 1
        w.rotation_euler.z = side * (0.10 + 0.20 * s)
    for i, o in enumerate(rig["orbs"]):
        ang = ph + 2.0 * math.pi * i / max(1, len(rig["orbs"]))
        o.location.x = 0.78 * math.cos(ang)
        o.location.y = 0.78 * math.sin(ang)
        o.location.z = 1.12 + 0.08 * math.sin(ang * 2.0)


def main():
    rims = [
        (1.0, 0.22, 0.18), (0.35, 1.0, 0.28),   # Troll
        (0.70, 0.30, 1.0), (0.20, 0.90, 1.0),   # Owl-Kin
        (0.18, 0.95, 1.0), (0.32, 1.0, 0.24),   # Mantis
        (1.0, 0.45, 0.18), (0.28, 0.85, 1.0),   # Gargoyle
        (1.0, 0.14, 0.24), (0.68, 0.26, 1.0),   # Revenant
    ]
    hero_cells = []
    portrait_cells = []

    for h_idx in range(10):
        for awk in (False, True):
            st.clear_scene()
            m = make_mats()
            rig = build_hero(h_idx, awk, m, f"H{h_idx}_{int(awk)}")
            st.setup_gothic_lighting(target=(0, 0, 0.98), rim_color=rims[h_idx], awakened=awk)
            # 4-frame 96x96 sprite
            st.setup_render(96, 96, transparent=True, samples=10)
            st.setup_ortho_camera(ortho_scale=3.20 if awk else 2.75, target_z=0.98, elev_deg=34.0, azimuth_deg=14.0)
            for f in range(4):
                pose_hero(rig, f, 4)
                fp = f"{st.TMP_DIR}/h_{h_idx}_{int(awk)}_f{f}.png"
                bpy.context.scene.render.filepath = fp
                bpy.ops.render.render(write_still=True)
                hero_cells.append(st.load_rgba(fp))
            # 128x128 portrait
            pose_hero(rig, 0, 4)
            bg_m = st.make_stylized_mat(
                f"BG_{h_idx}_{int(awk)}", (0.04, 0.03, 0.06),
                emission_color=(rims[h_idx][0] * 0.16, rims[h_idx][1] * 0.16, rims[h_idx][2] * 0.16),
                emission_strength=1.2 if awk else 0.7, bump_strength=0.0,
            )
            st.add_part("PBG", "cube", (0, 2.2, 1.35), (6.0, 0.1, 6.0), mat=bg_m, outline=False)
            st.setup_render(128, 128, transparent=False, samples=12)
            st.setup_portrait_camera(target_z=1.38, dist=2.15, lens=58.0)
            pp = f"{st.TMP_DIR}/p_{h_idx}_{int(awk)}.png"
            bpy.context.scene.render.filepath = pp
            bpy.ops.render.render(write_still=True)
            portrait_cells.append(st.load_rgba(pp))
            print(f"Hero {h_idx} awk={awk} done")

    st.pack_grid_atlas(hero_cells, 4, 20, 96, 96, f"{st.ATLAS_DIR}/atlas_heroes.png", rgba=True)
    st.pack_grid_atlas(portrait_cells, 5, 4, 128, 128, f"{st.ATLAS_DIR}/atlas_portraits.png", rgba=False)
    print("Packed atlas_heroes.png (384x1920) & atlas_portraits.png (640x512)")

    # Save v3_heroes.blend with all 20 heroes
    st.clear_scene()
    m = make_mats()
    st.setup_gothic_lighting(target=(0, 0, 1.0), rim_color=(1.0, 0.2, 0.25), awakened=True)
    for h_idx in range(10):
        for awk_i, awk in enumerate((False, True)):
            rig = build_hero(h_idx, awk, m, f"Hero{h_idx}_{awk_i}")
            rig["root"].location = Vector(((h_idx - 4.5) * 2.6, awk_i * 3.0, 0.0))
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/v3_heroes.blend")
    print("Saved v3_heroes.blend")


if __name__ == "__main__":
    main()
