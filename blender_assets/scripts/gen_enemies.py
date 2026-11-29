import os
import sys
import math
import bpy
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio as st


def make_enemy_mats():
    return {
        "bone": st.make_pbr_mat("E_Bone", (0.78, 0.73, 0.62), roughness=0.58, bump_strength=0.14),
        "rust_iron": st.make_pbr_mat("E_RustIron", (0.28, 0.20, 0.16), metallic=0.78, roughness=0.52, bump_strength=0.18),
        "black_iron": st.make_pbr_mat("E_BlackIron", (0.10, 0.10, 0.13), metallic=0.88, roughness=0.35, bump_strength=0.14),
        "dark_wood": st.make_pbr_mat("E_DarkWood", (0.22, 0.13, 0.08), roughness=0.72, bump_strength=0.18),
        "bat_skin": st.make_pbr_mat("E_BatSkin", (0.14, 0.08, 0.12), roughness=0.65, bump_strength=0.12),
        "bat_wing": st.make_pbr_mat("E_BatWing", (0.26, 0.07, 0.12), roughness=0.55, bump_strength=0.10),
        "cult_robe": st.make_pbr_mat("E_CultRobe", (0.12, 0.05, 0.08), roughness=0.80, bump_strength=0.16),
        "crimson_robe": st.make_pbr_mat("E_CrimsonRobe", (0.45, 0.04, 0.08), roughness=0.70, bump_strength=0.14),
        "ghoul_skin": st.make_pbr_mat("E_GhoulSkin", (0.24, 0.30, 0.22), roughness=0.62, bump_strength=0.22),
        "void_cloth": st.make_pbr_mat("E_VoidCloth", (0.06, 0.05, 0.10), roughness=0.82, bump_strength=0.18),
        "gold": st.make_pbr_mat("E_Gold", (0.85, 0.65, 0.22), metallic=0.92, roughness=0.25, bump_strength=0.06),
        "pale_skin": st.make_pbr_mat("E_PaleSkin", (0.82, 0.76, 0.78), roughness=0.45, bump_strength=0.03),
        "glow_red": st.make_pbr_mat("E_GlowRed", (1.0, 0.10, 0.18), emission_color=(1.0, 0.10, 0.18), emission_strength=9.0, bump_strength=0.0),
        "glow_toxic": st.make_pbr_mat("E_GlowToxic", (0.35, 1.0, 0.20), emission_color=(0.30, 1.0, 0.18), emission_strength=8.5, bump_strength=0.0),
        "glow_void": st.make_pbr_mat("E_GlowVoid", (0.62, 0.22, 1.0), emission_color=(0.60, 0.20, 1.0), emission_strength=9.5, bump_strength=0.0),
        "glow_pale": st.make_pbr_mat("E_GlowPale", (0.75, 0.95, 1.0), emission_color=(0.70, 0.92, 1.0), emission_strength=7.0, bump_strength=0.0),
        "shell_red": st.make_glow_shell_mat("E_ShellRed", (1.0, 0.12, 0.20), strength=5.5, alpha=0.30),
        "shell_toxic": st.make_glow_shell_mat("E_ShellToxic", (0.30, 1.0, 0.20), strength=5.5, alpha=0.28),
        "shell_void": st.make_glow_shell_mat("E_ShellVoid", (0.62, 0.22, 1.0), strength=6.0, alpha=0.32),
    }


def build_skeleton(m):
    root = st.create_empty("Skel_Root")
    body = st.create_empty("Skel_Body", parent=root)
    leg_l = st.create_empty("Skel_LegL", loc=(-0.14, 0, 0.48), parent=body)
    leg_r = st.create_empty("Skel_LegR", loc=(0.14, 0, 0.48), parent=body)
    st.add_limb("Skel_LL", (0, 0, 0), (0, 0, -0.46), 0.055, 0.045, m["bone"], leg_l)
    st.add_limb("Skel_LR", (0, 0, 0), (0, 0, -0.46), 0.055, 0.045, m["bone"], leg_r)
    st.add_limb("Skel_Spine", (0, 0, 0.48), (0, 0, 1.12), 0.06, 0.055, m["bone"], body)
    for z in (0.72, 0.84, 0.96):
        st.add_part(f"Skel_Rib{z}", "torus", (0, 0, z), (0.36, 0.26, 0.14), mat=m["bone"], parent=body)
    st.add_part("Skel_Tunic", "frustum", (0, 0, 0.56), (0.38, 0.30, 0.28), mat=m["cult_robe"], parent=body)
    st.add_part("Skel_Skull", "sphere", (0, 0, 1.28), (0.34, 0.36, 0.38), mat=m["bone"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"Skel_Eye{sx}", "sphere", (sx * 0.07, -0.15, 1.29), (0.06, 0.04, 0.06), mat=m["glow_red"], parent=body)
    arm_r = st.create_empty("Skel_ArmR", loc=(0.28, 0, 1.02), parent=body)
    st.add_limb("Skel_AR", (0, 0, 0), (0.12, -0.22, -0.22), 0.045, 0.04, m["bone"], arm_r)
    st.add_blade("Skel_Sword", length=0.95, width=0.14, thick=0.04, loc=(0.14, -0.24, -0.20), rot=(0.6, -0.2, 0), mat=m["rust_iron"], parent=arm_r)
    arm_l = st.create_empty("Skel_ArmL", loc=(-0.28, 0, 1.02), parent=body)
    st.add_limb("Skel_AL", (0, 0, 0), (-0.12, -0.18, -0.20), 0.045, 0.04, m["bone"], arm_l)
    st.add_part("Skel_Shield", "cylinder", (-0.16, -0.24, -0.22), (0.44, 0.44, 0.06), rot=(math.radians(80), 0, 0.4), mat=m["dark_wood"], parent=arm_l)
    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_r": arm_r, "arm_l": arm_l, "wings": [], "orbs": []}


def build_bat(m):
    root = st.create_empty("Bat_Root")
    body = st.create_empty("Bat_Body", loc=(0, 0, 0.95), parent=root)
    st.add_part("Bat_Torso", "sphere", (0, 0, 0), (0.36, 0.44, 0.42), mat=m["bat_skin"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"Bat_Ear{sx}", "cone", (sx * 0.14, -0.02, 0.24), (0.12, 0.10, 0.28), rot=(0.1, sx * 0.3, 0), mat=m["bat_skin"], parent=body)
        st.add_part(f"Bat_Eye{sx}", "sphere", (sx * 0.08, -0.19, 0.06), (0.065, 0.04, 0.065), mat=m["glow_red"], parent=body)
    w_l = st.add_wing("Bat_WL", side=-1, span=1.05, height=0.72, loc=(-0.14, 0.05, 0.05), mat_frame=m["bat_skin"], mat_mem=m["bat_wing"], parent=body)
    w_r = st.add_wing("Bat_WR", side=1, span=1.05, height=0.72, loc=(0.14, 0.05, 0.05), mat_frame=m["bat_skin"], mat_mem=m["bat_wing"], parent=body)
    return {"root": root, "body": body, "leg_l": None, "leg_r": None, "arm_r": None, "arm_l": None, "wings": [w_l, w_r], "orbs": []}


def build_cultist(m):
    root = st.create_empty("Cult_Root")
    body = st.create_empty("Cult_Body", parent=root)
    st.add_part("Cult_Robe", "frustum", (0, 0, 0.56), (0.64, 0.58, 1.12), mat=m["cult_robe"], parent=body)
    st.add_part("Cult_Trim", "torus", (0, 0, 0.08), (0.72, 0.66, 0.22), mat=m["crimson_robe"], parent=body)
    st.add_part("Cult_Hood", "cone", (0, 0.04, 1.38), (0.48, 0.52, 0.66), rot=(-0.15, 0, 0), mat=m["cult_robe"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"Cult_Eye{sx}", "sphere", (sx * 0.07, -0.18, 1.24), (0.05, 0.04, 0.05), mat=m["glow_red"], parent=body)
    arm_r = st.create_empty("Cult_ArmR", loc=(0.24, 0, 0.96), parent=body)
    st.add_limb("Cult_AR", (0, 0, 0), (0.08, -0.32, 0.14), 0.08, 0.06, m["cult_robe"], arm_r)
    orb = st.add_part("Cult_Orb", "octa", (0.0, -0.38, 1.18), (0.24, 0.24, 0.24), mat=m["glow_red"], parent=body)
    return {"root": root, "body": body, "leg_l": None, "leg_r": None, "arm_r": arm_r, "arm_l": None, "wings": [], "orbs": [orb]}


def build_bone_archer(m):
    rig = build_skeleton(m)
    body = rig["body"]
    st.add_part("Arch_Hood", "cone", (0, 0.04, 1.40), (0.44, 0.48, 0.48), rot=(-0.18, 0, 0), mat=m["cult_robe"], parent=body)
    st.add_part("Arch_Bow", "torus", (-0.28, -0.34, 0.96), (0.58, 0.22, 0.88), rot=(0, math.radians(90), 0.2), mat=m["dark_wood"], parent=body)
    st.add_limb("Arch_Arrow", (-0.10, -0.18, 0.96), (-0.28, -0.72, 0.96), 0.025, 0.015, m["glow_pale"], body)
    return rig


def build_plague_ghoul(m):
    root = st.create_empty("Ghoul_Root")
    body = st.create_empty("Ghoul_Body", parent=root)
    leg_l = st.create_empty("Ghoul_LL", loc=(-0.22, 0, 0.48), parent=body)
    leg_r = st.create_empty("Ghoul_LR", loc=(0.22, 0, 0.48), parent=body)
    st.add_limb("Ghoul_LLM", (0, 0, 0), (0, 0, -0.46), 0.13, 0.10, m["ghoul_skin"], leg_l)
    st.add_limb("Ghoul_LRM", (0, 0, 0), (0, 0, -0.46), 0.13, 0.10, m["ghoul_skin"], leg_r)
    st.add_part("Ghoul_Hunch", "sphere", (0, 0.06, 0.92), (0.78, 0.68, 0.72), mat=m["ghoul_skin"], parent=body)
    st.add_part("Ghoul_Head", "sphere", (0, -0.32, 1.02), (0.36, 0.36, 0.34), mat=m["ghoul_skin"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"Ghoul_Eye{sx}", "sphere", (sx * 0.08, -0.48, 1.06), (0.06, 0.04, 0.05), mat=m["glow_toxic"], parent=body)
    for p in ((-0.20, 0.24, 1.18), (0.22, 0.18, 1.12), (0.0, 0.32, 0.98), (-0.28, 0.0, 0.96)):
        st.add_part(f"Ghoul_Pust{p}", "sphere", p, (0.18, 0.18, 0.18), mat=m["glow_toxic"], parent=body)
    arm_l = st.create_empty("Ghoul_AL", loc=(-0.44, -0.05, 0.96), parent=body)
    arm_r = st.create_empty("Ghoul_AR", loc=(0.44, -0.05, 0.96), parent=body)
    st.add_limb("Ghoul_ALM", (0, 0, 0), (-0.12, -0.36, -0.42), 0.11, 0.09, m["ghoul_skin"], arm_l)
    st.add_limb("Ghoul_ARM", (0, 0, 0), (0.12, -0.36, -0.42), 0.11, 0.09, m["ghoul_skin"], arm_r)
    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_r": arm_r, "arm_l": arm_l, "wings": [], "orbs": []}


def build_abyssal_knight(m):
    root = st.create_empty("AK_Root")
    body = st.create_empty("AK_Body", parent=root)
    leg_l = st.create_empty("AK_LL", loc=(-0.22, 0, 0.56), parent=body)
    leg_r = st.create_empty("AK_LR", loc=(0.22, 0, 0.56), parent=body)
    st.add_limb("AK_LLM", (0, 0, 0), (0, 0, -0.52), 0.16, 0.13, m["black_iron"], leg_l)
    st.add_limb("AK_LRM", (0, 0, 0), (0, 0, -0.52), 0.16, 0.13, m["black_iron"], leg_r)
    st.add_part("AK_Torso", "frustum", (0, 0, 0.98), (0.76, 0.58, 0.78), rot=(math.pi, 0, 0), mat=m["black_iron"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"AK_Pauld{sx}", "sphere", (sx * 0.54, 0, 1.24), (0.48, 0.44, 0.40), mat=m["black_iron"], parent=body)
        st.add_part(f"AK_Spike{sx}", "cone", (sx * 0.68, 0, 1.44), (0.14, 0.14, 0.38), rot=(0, sx * 0.55, 0), mat=m["glow_red"], parent=body)
    st.add_part("AK_Helm", "cube", (0, 0, 1.54), (0.44, 0.46, 0.48), mat=m["black_iron"], parent=body)
    st.add_part("AK_Visor", "cube", (0, -0.24, 1.54), (0.30, 0.06, 0.08), mat=m["glow_red"], parent=body)
    arm_r = st.create_empty("AK_AR", loc=(0.52, 0, 1.16), parent=body)
    st.add_limb("AK_ARM", (0, 0, 0), (0.14, -0.32, -0.30), 0.12, 0.10, m["black_iron"], arm_r)
    st.add_limb("AK_MaceShaft", (0.16, -0.34, -0.58), (0.16, -0.34, 0.55), 0.05, 0.05, m["rust_iron"], arm_r)
    st.add_part("AK_MaceHead", "icosphere", (0.16, -0.34, 0.66), (0.42, 0.42, 0.42), mat=m["black_iron"], parent=arm_r)
    arm_l = st.create_empty("AK_AL", loc=(-0.52, 0, 1.16), parent=body)
    st.add_limb("AK_ALM", (0, 0, 0), (-0.12, -0.22, -0.32), 0.12, 0.10, m["black_iron"], arm_l)
    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_r": arm_r, "arm_l": arm_l, "wings": [], "orbs": []}


def build_boss_bone_warden(m):
    rig = build_abyssal_knight(m)
    body = rig["body"]
    st.add_part("BW_Skull", "sphere", (0, -0.02, 1.62), (0.52, 0.54, 0.56), mat=m["bone"], parent=body)
    st.add_part("BW_Crown", "torus", (0, 0, 1.92), (0.56, 0.56, 0.24), mat=m["gold"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"BW_Eye{sx}", "sphere", (sx * 0.11, -0.26, 1.64), (0.09, 0.06, 0.09), mat=m["glow_red"], parent=body)
    st.add_blade("BW_Halberd", length=2.2, width=0.45, thick=0.08, loc=(0.68, -0.36, 0.50), rot=(0.25, -0.2, 0), mat=m["glow_red"], parent=body)
    orbs = []
    for i in range(4):
        ang = 2 * math.pi * i / 4
        orbs.append(st.add_part(f"BW_Shard{i}", "octa", (1.05 * math.cos(ang), 1.05 * math.sin(ang), 1.25), (0.20, 0.20, 0.36), mat=m["bone"], parent=body))
    rig["orbs"] = orbs
    return rig


def build_boss_crimson_countess(m):
    root = st.create_empty("CC_Root")
    body = st.create_empty("CC_Body", loc=(0, 0, 0.25), parent=root)
    st.add_part("CC_Gown", "frustum", (0, 0, 0.65), (0.95, 0.85, 1.30), mat=m["crimson_robe"], parent=body)
    st.add_part("CC_Torso", "frustum", (0, 0, 1.38), (0.48, 0.38, 0.50), rot=(math.pi, 0, 0), mat=m["black_iron"], parent=body)
    st.add_part("CC_Collar", "cone", (0, 0.16, 1.66), (0.72, 0.42, 0.52), rot=(-0.2, 0, 0), mat=m["crimson_robe"], parent=body)
    st.add_part("CC_Head", "sphere", (0, 0, 1.78), (0.38, 0.40, 0.42), mat=m["pale_skin"], parent=body)
    st.add_part("CC_Tiara", "torus", (0, 0, 1.98), (0.44, 0.44, 0.20), mat=m["gold"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"CC_Eye{sx}", "sphere", (sx * 0.08, -0.18, 1.80), (0.06, 0.04, 0.05), mat=m["glow_red"], parent=body)
    w_l = st.add_wing("CC_WL", side=-1, span=1.55, height=1.25, loc=(-0.16, 0.24, 1.48), mat_frame=m["black_iron"], mat_mem=m["glow_red"], parent=body)
    w_r = st.add_wing("CC_WR", side=1, span=1.55, height=1.25, loc=(0.16, 0.24, 1.48), mat_frame=m["black_iron"], mat_mem=m["glow_red"], parent=body)
    st.add_part("CC_Aura", "sphere", (0, 0, 1.25), (1.75, 1.45, 2.15), mat=m["shell_red"], parent=body)
    orbs = []
    for i in range(3):
        ang = 2 * math.pi * i / 3
        orbs.append(st.add_part(f"CC_Chalice{i}", "octa", (1.15 * math.cos(ang), 1.15 * math.sin(ang), 1.35), (0.22, 0.22, 0.34), mat=m["glow_red"], parent=body))
    return {"root": root, "body": body, "leg_l": None, "leg_r": None, "arm_r": None, "arm_l": None, "wings": [w_l, w_r], "orbs": orbs}


def build_boss_plague_archbishop(m):
    root = st.create_empty("PA_Root")
    body = st.create_empty("PA_Body", parent=root)
    st.add_part("PA_Robe", "frustum", (0, 0, 0.78), (0.98, 0.88, 1.56), mat=m["cult_robe"], parent=body)
    st.add_part("PA_Shoulders", "torus", (0, 0, 1.52), (0.96, 0.76, 0.36), mat=m["ghoul_skin"], parent=body)
    st.add_part("PA_Head", "sphere", (0, 0, 1.78), (0.40, 0.42, 0.44), mat=m["bone"], parent=body)
    st.add_part("PA_Mitre", "cone", (0, 0, 2.24), (0.48, 0.44, 0.72), mat=m["gold"], parent=body)
    st.add_part("PA_Halo", "torus", (0, 0.24, 1.98), (1.15, 1.15, 1.15), rot=(math.radians(82), 0, 0), mat=m["glow_toxic"], parent=body)
    arm_r = st.create_empty("PA_AR", loc=(0.48, 0, 1.44), parent=body)
    st.add_limb("PA_Staff", (0.16, -0.32, -0.80), (0.16, -0.32, 0.90), 0.055, 0.045, m["dark_wood"], arm_r)
    st.add_part("PA_Censer", "icosphere", (0.16, -0.32, 0.98), (0.44, 0.44, 0.44), mat=m["glow_toxic"], parent=arm_r)
    st.add_part("PA_Aura", "sphere", (0, 0, 1.25), (1.65, 1.45, 2.25), mat=m["shell_toxic"], parent=body)
    return {"root": root, "body": body, "leg_l": None, "leg_r": None, "arm_r": arm_r, "arm_l": None, "wings": [], "orbs": []}


def build_boss_hollow_sovereign(m):
    root = st.create_empty("HS_Root")
    body = st.create_empty("HS_Body", loc=(0, 0, 0.30), parent=root)
    st.add_part("HS_Cloak", "frustum", (0, 0, 0.80), (1.10, 0.96, 1.60), mat=m["void_cloth"], parent=body)
    st.add_part("HS_Chest", "frustum", (0, 0, 1.48), (0.76, 0.56, 0.70), rot=(math.pi, 0, 0), mat=m["black_iron"], parent=body)
    st.add_part("HS_Core", "octa", (0, -0.28, 1.48), (0.28, 0.16, 0.40), mat=m["glow_void"], parent=body)
    st.add_part("HS_Skull", "sphere", (0, 0, 1.98), (0.46, 0.48, 0.52), mat=m["black_iron"], parent=body)
    for sx in (-1, 1):
        st.add_part(f"HS_Eye{sx}", "sphere", (sx * 0.10, -0.23, 2.00), (0.08, 0.05, 0.08), mat=m["glow_void"], parent=body)
    # Shattered floating obsidian crown shards
    for i in range(6):
        ang = 2 * math.pi * i / 6
        st.add_part(f"HS_Crown{i}", "cone", (0.42 * math.cos(ang), 0.42 * math.sin(ang), 2.38), (0.12, 0.12, 0.40), mat=m["glow_void"], parent=body)
    w_l = st.add_wing("HS_WL", side=-1, span=1.70, height=1.35, loc=(-0.18, 0.28, 1.56), mat_frame=m["black_iron"], mat_mem=m["glow_void"], parent=body)
    w_r = st.add_wing("HS_WR", side=1, span=1.70, height=1.35, loc=(0.18, 0.28, 1.56), mat_frame=m["black_iron"], mat_mem=m["glow_void"], parent=body)
    st.add_part("HS_Aura", "sphere", (0, 0, 1.38), (1.95, 1.65, 2.45), mat=m["shell_void"], parent=body)
    orbs = []
    for i in range(4):
        ang = 2 * math.pi * i / 4
        sw = st.add_blade(f"HS_OrbSword{i}", length=1.25, width=0.20, thick=0.05, loc=(1.35 * math.cos(ang), 1.35 * math.sin(ang), 1.05), mat=m["glow_void"], parent=body)
        orbs.append(sw)
    return {"root": root, "body": body, "leg_l": None, "leg_r": None, "arm_r": None, "arm_l": None, "wings": [w_l, w_r], "orbs": orbs}


def pose_enemy(rig, f, total=4):
    phase = 2.0 * math.pi * (f / total)
    s = math.sin(phase)
    rig["body"].location.z += 0.05 * s if f == 0 else 0.0
    if rig["leg_l"]:
        rig["leg_l"].rotation_euler.x = 0.42 * s
    if rig["leg_r"]:
        rig["leg_r"].rotation_euler.x = -0.42 * s
    if rig["arm_r"]:
        rig["arm_r"].rotation_euler.x = -0.30 * s
    if rig["arm_l"]:
        rig["arm_l"].rotation_euler.x = 0.30 * s
    for i, w in enumerate(rig["wings"]):
        side = -1 if i == 0 else 1
        w.rotation_euler.z = side * (0.10 + 0.35 * s)
    for i, o in enumerate(rig["orbs"]):
        ang = phase + 2.0 * math.pi * i / max(1, len(rig["orbs"]))
        r = 1.15 if len(rig["orbs"]) >= 3 else 0.38
        if len(rig["orbs"]) == 1:
            o.location.z = 1.18 + 0.08 * s
        else:
            o.location.x = r * math.cos(ang)
            o.location.y = r * math.sin(ang)


def render_all_enemies():
    specs = [
        ("enemy_skeleton", build_skeleton, 64, 2.35, 0.82, (0.85, 0.25, 0.25)),
        ("enemy_bat", build_bat, 64, 2.45, 0.95, (0.95, 0.18, 0.28)),
        ("enemy_cultist", build_cultist, 64, 2.45, 0.88, (0.95, 0.15, 0.22)),
        ("enemy_bone_archer", build_bone_archer, 64, 2.45, 0.88, (0.55, 0.85, 1.0)),
        ("enemy_plague_ghoul", build_plague_ghoul, 80, 2.45, 0.78, (0.35, 0.95, 0.25)),
        ("enemy_abyssal_knight", build_abyssal_knight, 96, 2.75, 0.96, (0.95, 0.20, 0.25)),
        ("boss_bone_warden", build_boss_bone_warden, 160, 3.65, 1.18, (1.0, 0.22, 0.20)),
        ("boss_crimson_countess", build_boss_crimson_countess, 160, 3.95, 1.35, (1.0, 0.12, 0.25)),
        ("boss_plague_archbishop", build_boss_plague_archbishop, 160, 3.85, 1.38, (0.30, 1.0, 0.22)),
        ("boss_hollow_sovereign", build_boss_hollow_sovereign, 160, 4.30, 1.48, (0.68, 0.25, 1.0)),
    ]

    for slug, builder, res, ortho_scale, tz, rim in specs:
        st.clear_scene()
        mats = make_enemy_mats()
        rig = builder(mats)
        st.setup_gothic_lighting(target=(0, 0, tz), rim_color=rim, awakened=(res >= 160))
        st.setup_render(res, res, transparent=True, samples=16)
        st.setup_ortho_camera(ortho_scale=ortho_scale, target_z=tz, elev_deg=35.0, azimuth_deg=14.0)
        fps = []
        for f in range(4):
            pose_enemy(rig, f, 4)
            fp = f"{st.TMP_DIR}/{slug}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            fps.append(fp)
        st.stitch_horizontal(fps, f"{st.RENDER_DIR}/{slug}.png")
        print(f"Rendered {slug}.png ({res*4}x{res})")

    # Save combined enemies_bosses.blend
    st.clear_scene()
    mats = make_enemy_mats()
    st.setup_gothic_lighting(target=(0, 0, 1.2), rim_color=(0.95, 0.22, 0.35), awakened=True)
    for idx, (slug, builder, res, _, _, _) in enumerate(specs):
        rig = builder(mats)
        row = 0 if idx < 6 else 1
        col = idx if idx < 6 else (idx - 6)
        rig["root"].location = Vector(((col - 2.5) * 3.0, row * 4.0, 0.0))
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/enemies_bosses.blend")
    print("Saved enemies_bosses.blend")


if __name__ == "__main__":
    render_all_enemies()
