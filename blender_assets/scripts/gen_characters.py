import os
import sys
import math
import bpy
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio as st


def make_hero_materials():
    return {
        "dark_iron": st.make_pbr_mat("M_DarkIron", (0.14, 0.14, 0.18), metallic=0.88, roughness=0.34, bump_strength=0.14),
        "silver_steel": st.make_pbr_mat("M_SilverSteel", (0.62, 0.65, 0.72), metallic=0.92, roughness=0.22, bump_strength=0.06),
        "gold_trim": st.make_pbr_mat("M_GoldTrim", (0.85, 0.64, 0.22), metallic=0.92, roughness=0.26, bump_strength=0.05),
        "crimson_cloth": st.make_pbr_mat("M_CrimsonCloth", (0.42, 0.05, 0.08), metallic=0.0, roughness=0.78, bump_strength=0.16),
        "indigo_cloth": st.make_pbr_mat("M_IndigoCloth", (0.12, 0.08, 0.28), metallic=0.0, roughness=0.75, bump_strength=0.14),
        "shadow_cloth": st.make_pbr_mat("M_ShadowCloth", (0.07, 0.08, 0.11), metallic=0.05, roughness=0.82, bump_strength=0.18),
        "leather": st.make_pbr_mat("M_Leather", (0.16, 0.10, 0.08), metallic=0.0, roughness=0.62, bump_strength=0.15),
        "pale_skin": st.make_pbr_mat("M_PaleSkin", (0.76, 0.66, 0.62), metallic=0.0, roughness=0.52, bump_strength=0.03),
        "wood_dark": st.make_pbr_mat("M_WoodDark", (0.18, 0.11, 0.07), metallic=0.0, roughness=0.70, bump_strength=0.20),
        "glow_crimson": st.make_pbr_mat("M_GlowCrimson", (1.0, 0.12, 0.22), roughness=0.2, emission_color=(1.0, 0.10, 0.20), emission_strength=9.0, bump_strength=0.0),
        "glow_violet": st.make_pbr_mat("M_GlowViolet", (0.72, 0.28, 1.0), roughness=0.2, emission_color=(0.68, 0.24, 1.0), emission_strength=9.0, bump_strength=0.0),
        "glow_cyan": st.make_pbr_mat("M_GlowCyan", (0.15, 0.92, 1.0), roughness=0.2, emission_color=(0.15, 0.90, 1.0), emission_strength=9.0, bump_strength=0.0),
        "glow_gold": st.make_pbr_mat("M_GlowGold", (1.0, 0.78, 0.25), roughness=0.2, emission_color=(1.0, 0.74, 0.22), emission_strength=8.0, bump_strength=0.0),
        "shell_crimson": st.make_glow_shell_mat("M_ShellCrimson", (1.0, 0.12, 0.20), strength=6.5, alpha=0.35),
        "shell_violet": st.make_glow_shell_mat("M_ShellViolet", (0.68, 0.25, 1.0), strength=6.5, alpha=0.35),
        "shell_cyan": st.make_glow_shell_mat("M_ShellCyan", (0.15, 0.90, 1.0), strength=6.5, alpha=0.35),
    }


def build_vaelor(mats, awakened=False, name_prefix="Vaelor"):
    root = st.create_empty(f"{name_prefix}_Root")
    body = st.create_empty(f"{name_prefix}_Body", loc=(0, 0, 0), parent=root)

    armor = mats["dark_iron"]
    trim = mats["glow_crimson"] if awakened else mats["gold_trim"]
    cloth = mats["crimson_cloth"]
    blade_mat = mats["glow_crimson"] if awakened else mats["silver_steel"]

    # Legs (pivoted at hips for walk anim)
    leg_l = st.create_empty(f"{name_prefix}_LegL", loc=(-0.18, 0, 0.52), parent=body)
    leg_r = st.create_empty(f"{name_prefix}_LegR", loc=(0.18, 0, 0.52), parent=body)
    st.add_limb(f"{name_prefix}_ThighL", (0, 0, 0), (0, 0, -0.48), 0.13, 0.10, armor, leg_l)
    st.add_part(f"{name_prefix}_BootL", "cube", (0, -0.05, -0.48), (0.20, 0.30, 0.14), mat=armor, parent=leg_l)
    st.add_limb(f"{name_prefix}_ThighR", (0, 0, 0), (0, 0, -0.48), 0.13, 0.10, armor, leg_r)
    st.add_part(f"{name_prefix}_BootR", "cube", (0, -0.05, -0.48), (0.20, 0.30, 0.14), mat=armor, parent=leg_r)

    # Torso & Gothic Chestplate
    st.add_part(f"{name_prefix}_Torso", "frustum", (0, 0, 0.88), (0.56, 0.42, 0.62), rot=(math.pi, 0, 0), mat=armor, parent=body)
    st.add_part(f"{name_prefix}_ChestCore", "octa", (0, -0.21, 0.96), (0.16, 0.09, 0.22), mat=trim, parent=body)
    st.add_part(f"{name_prefix}_Belt", "cylinder", (0, 0, 0.58), (0.50, 0.40, 0.12), mat=mats["leather"], parent=body)
    st.add_part(f"{name_prefix}_Buckle", "cube", (0, -0.21, 0.58), (0.14, 0.06, 0.12), mat=mats["gold_trim"], parent=body)
    st.add_part(f"{name_prefix}_Tabard", "cube", (0, -0.18, 0.36), (0.26, 0.06, 0.36), mat=cloth, parent=body)

    # Broad Gothic Pauldrons
    for side, sx in (("L", -1), ("R", 1)):
        st.add_part(f"{name_prefix}_Pauldron{side}", "sphere", (sx * 0.40, 0, 1.12), (0.36, 0.34, 0.30), mat=armor, parent=body)
        st.add_part(f"{name_prefix}_Spike{side}", "cone", (sx * 0.52, 0, 1.24), (0.10, 0.10, 0.24), rot=(0, sx * 0.65, 0), mat=trim, parent=body)

    # Horned Gothic Visor Helm
    head = st.create_empty(f"{name_prefix}_Head", loc=(0, 0, 1.38), parent=body)
    st.add_part(f"{name_prefix}_Helm", "sphere", (0, 0, 0), (0.38, 0.42, 0.42), mat=armor, parent=head)
    st.add_part(f"{name_prefix}_Visor", "cube", (0, -0.18, -0.02), (0.28, 0.14, 0.10), mat=mats["glow_crimson"], parent=head)
    st.add_part(f"{name_prefix}_Crest", "cube", (0, 0.02, 0.22), (0.06, 0.38, 0.16), mat=cloth, parent=head)
    for side, sx in (("L", -1), ("R", 1)):
        st.add_part(f"{name_prefix}_Horn{side}", "cone", (sx * 0.24, 0.0, 0.16), (0.10, 0.10, 0.36), rot=(-0.2, sx * 0.55, 0), mat=trim, parent=head)

    # Cape
    cape = st.add_cape(f"{name_prefix}_Cape", top_w=0.46, bot_w=0.86, length=1.08, loc=(0, 0.20, 1.16), mat=cloth, parent=body)

    # Right Arm + Oversized Crimson Greatsword
    arm_r = st.create_empty(f"{name_prefix}_ArmR", loc=(0.40, 0, 1.06), parent=body)
    st.add_limb(f"{name_prefix}_ArmRMesh", (0, 0, 0), (0.14, -0.28, -0.26), 0.10, 0.08, armor, arm_r)
    sword = st.create_empty(f"{name_prefix}_Sword", loc=(0.16, -0.32, -0.28), parent=arm_r)
    sword.rotation_euler = Euler((math.radians(28), math.radians(-26), math.radians(15)), "XYZ")
    st.add_limb(f"{name_prefix}_Hilt", (0, 0, -0.28), (0, 0, 0.04), 0.035, 0.035, mats["leather"], sword)
    st.add_part(f"{name_prefix}_Guard", "cube", (0, 0, 0.04), (0.48, 0.10, 0.09), mat=mats["gold_trim"], parent=sword)
    st.add_blade(f"{name_prefix}_Blade", length=1.55, width=0.26, thick=0.06, loc=(0, 0, 0.08), mat=blade_mat, parent=sword)
    if awakened:
        st.add_blade(f"{name_prefix}_BladeGlow", length=1.65, width=0.38, thick=0.11, loc=(0, 0, 0.05), mat=mats["shell_crimson"], parent=sword)

    # Left Arm
    arm_l = st.create_empty(f"{name_prefix}_ArmL", loc=(-0.40, 0, 1.06), parent=body)
    st.add_limb(f"{name_prefix}_ArmLMesh", (0, 0, 0), (-0.12, -0.18, -0.32), 0.10, 0.08, armor, arm_l)

    wings = []
    if awakened:
        w_l = st.add_wing(f"{name_prefix}_WingL", side=-1, span=1.15, height=0.95, loc=(-0.12, 0.24, 1.08), mat_frame=armor, mat_mem=mats["glow_crimson"], parent=body)
        w_r = st.add_wing(f"{name_prefix}_WingR", side=1, span=1.15, height=0.95, loc=(0.12, 0.24, 1.08), mat_frame=armor, mat_mem=mats["glow_crimson"], parent=body)
        wings = [w_l, w_r]
        st.add_part(f"{name_prefix}_Halo", "torus", (0, 0.20, 1.56), (0.78, 0.78, 0.78), rot=(math.radians(78), 0, 0), mat=mats["glow_crimson"], parent=body)
        st.add_part(f"{name_prefix}_AuraShell", "sphere", (0, 0, 0.92), (1.35, 1.15, 1.65), mat=mats["shell_crimson"], parent=body)

    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_r": arm_r, "arm_l": arm_l, "cape": cape, "wings": wings, "orbs": []}


def build_seraphina(mats, awakened=False, name_prefix="Seraphina"):
    root = st.create_empty(f"{name_prefix}_Root")
    body = st.create_empty(f"{name_prefix}_Body", loc=(0, 0, 0), parent=root)

    robe = mats["indigo_cloth"]
    trim = mats["glow_cyan"] if awakened else mats["gold_trim"]
    gem = mats["glow_cyan"] if awakened else mats["glow_violet"]

    # Flowing Robe Skirt (legs subtle underneath)
    leg_l = st.create_empty(f"{name_prefix}_LegL", loc=(-0.14, 0, 0.35), parent=body)
    leg_r = st.create_empty(f"{name_prefix}_LegR", loc=(0.14, 0, 0.35), parent=body)
    st.add_part(f"{name_prefix}_Skirt", "frustum", (0, 0, 0.44), (0.72, 0.64, 0.88), mat=robe, parent=body)
    st.add_part(f"{name_prefix}_SkirtTrim", "torus", (0, 0, 0.06), (0.82, 0.74, 0.24), mat=trim, parent=body)

    # Torso & Corset
    st.add_part(f"{name_prefix}_Torso", "frustum", (0, 0, 0.98), (0.42, 0.34, 0.44), rot=(math.pi, 0, 0), mat=robe, parent=body)
    st.add_part(f"{name_prefix}_Collar", "torus", (0, 0, 1.18), (0.48, 0.42, 0.30), mat=trim, parent=body)

    # Head + Pointed Gothic Witch Hat
    head = st.create_empty(f"{name_prefix}_Head", loc=(0, 0, 1.36), parent=body)
    st.add_part(f"{name_prefix}_Face", "sphere", (0, 0, 0), (0.32, 0.34, 0.36), mat=mats["pale_skin"], parent=head)
    for sx in (-1, 1):
        st.add_part(f"{name_prefix}_Eye{sx}", "sphere", (sx * 0.075, -0.14, 0.02), (0.06, 0.04, 0.045), mat=gem, parent=head)
    st.add_part(f"{name_prefix}_HatBrim", "cylinder", (0, 0.02, 0.14), (0.92, 0.88, 0.05), rot=(0.12, 0, 0), mat=robe, parent=head)
    st.add_part(f"{name_prefix}_HatBand", "cylinder", (0, 0.02, 0.19), (0.42, 0.42, 0.09), mat=gem, parent=head)
    st.add_part(f"{name_prefix}_HatCone", "cone", (0, 0.06, 0.54), (0.42, 0.42, 0.72), rot=(-0.22, 0.08, 0), mat=robe, parent=head)

    cape = st.add_cape(f"{name_prefix}_Cape", top_w=0.38, bot_w=0.76, length=1.02, loc=(0, 0.16, 1.16), mat=robe, parent=body)

    # Right Arm + Arcane Staff
    arm_r = st.create_empty(f"{name_prefix}_ArmR", loc=(0.30, 0, 1.06), parent=body)
    st.add_limb(f"{name_prefix}_ArmRMesh", (0, 0, 0), (0.16, -0.22, -0.20), 0.075, 0.06, robe, arm_r)
    staff = st.create_empty(f"{name_prefix}_Staff", loc=(0.18, -0.25, -0.20), parent=arm_r)
    staff.rotation_euler = Euler((math.radians(10), math.radians(-12), 0), "XYZ")
    st.add_limb(f"{name_prefix}_Shaft", (0, 0, -0.65), (0, 0, 0.85), 0.045, 0.035, mats["wood_dark"], staff)
    st.add_part(f"{name_prefix}_StaffRing", "torus", (0, 0, 0.98), (0.36, 0.36, 0.36), rot=(math.radians(90), 0, 0), mat=trim, parent=staff)
    st.add_part(f"{name_prefix}_StaffGem", "octa", (0, 0, 0.98), (0.20, 0.20, 0.30), mat=gem, parent=staff)
    if awakened:
        st.add_part(f"{name_prefix}_StaffGlow", "sphere", (0, 0, 0.98), (0.44, 0.44, 0.44), mat=mats["shell_violet"], parent=staff)

    arm_l = st.create_empty(f"{name_prefix}_ArmL", loc=(-0.30, 0, 1.06), parent=body)
    st.add_limb(f"{name_prefix}_ArmLMesh", (0, 0, 0), (-0.18, -0.24, -0.05), 0.075, 0.06, robe, arm_l)
    st.add_part(f"{name_prefix}_HandOrb", "octa", (-0.20, -0.28, 0.02), (0.16, 0.16, 0.16), mat=gem, parent=arm_l)

    # Orbiting Arcane Runes
    orbs = []
    n_orbs = 4 if awakened else 2
    for i in range(n_orbs):
        ang = 2.0 * math.pi * i / n_orbs
        o = st.add_part(f"{name_prefix}_Orb{i}", "octa", (0.72 * math.cos(ang), 0.72 * math.sin(ang), 1.05), (0.14, 0.14, 0.22), mat=gem, parent=body)
        orbs.append(o)

    wings = []
    if awakened:
        w_l = st.add_wing(f"{name_prefix}_WingL", side=-1, span=1.05, height=0.85, loc=(-0.10, 0.22, 1.06), mat_frame=trim, mat_mem=mats["glow_violet"], parent=body)
        w_r = st.add_wing(f"{name_prefix}_WingR", side=1, span=1.05, height=0.85, loc=(0.10, 0.22, 1.06), mat_frame=trim, mat_mem=mats["glow_violet"], parent=body)
        wings = [w_l, w_r]
        st.add_part(f"{name_prefix}_Halo", "torus", (0, 0.24, 1.48), (0.95, 0.95, 0.95), rot=(math.radians(80), 0, 0), mat=mats["glow_violet"], parent=body)
        st.add_part(f"{name_prefix}_AuraShell", "sphere", (0, 0, 0.96), (1.30, 1.10, 1.65), mat=mats["shell_violet"], parent=body)

    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_r": arm_r, "arm_l": arm_l, "cape": cape, "wings": wings, "orbs": orbs}


def build_kael(mats, awakened=False, name_prefix="Kael"):
    root = st.create_empty(f"{name_prefix}_Root")
    body = st.create_empty(f"{name_prefix}_Body", loc=(0, 0, 0), parent=root)

    cloth = mats["shadow_cloth"]
    armor = mats["dark_iron"]
    glow = mats["glow_cyan"]

    leg_l = st.create_empty(f"{name_prefix}_LegL", loc=(-0.16, 0, 0.52), parent=body)
    leg_r = st.create_empty(f"{name_prefix}_LegR", loc=(0.16, 0, 0.52), parent=body)
    st.add_limb(f"{name_prefix}_LegLM", (0, 0, 0), (-0.04, 0, -0.48), 0.11, 0.08, cloth, leg_l)
    st.add_limb(f"{name_prefix}_LegRM", (0, 0, 0), (0.04, 0, -0.48), 0.11, 0.08, cloth, leg_r)

    # Agile lean torso + asymmetric shoulder mantle
    st.add_part(f"{name_prefix}_Torso", "frustum", (0, 0, 0.86), (0.46, 0.34, 0.58), rot=(math.pi, 0, 0), mat=cloth, parent=body)
    st.add_part(f"{name_prefix}_Strap", "cube", (0, -0.16, 0.90), (0.46, 0.08, 0.10), rot=(0, 0.55, 0), mat=mats["leather"], parent=body)
    st.add_part(f"{name_prefix}_MantleL", "sphere", (-0.34, 0, 1.12), (0.32, 0.28, 0.24), mat=armor, parent=body)

    # Deep Assassin Hood + Glowing Slit Eyes
    head = st.create_empty(f"{name_prefix}_Head", loc=(0, 0, 1.34), parent=body)
    st.add_part(f"{name_prefix}_Hood", "sphere", (0, 0.02, 0.02), (0.40, 0.46, 0.44), mat=cloth, parent=head)
    st.add_part(f"{name_prefix}_HoodTip", "cone", (0, 0.24, 0.12), (0.24, 0.24, 0.36), rot=(-1.1, 0, 0), mat=cloth, parent=head)
    st.add_part(f"{name_prefix}_FaceVoid", "sphere", (0, -0.06, -0.02), (0.28, 0.26, 0.28), mat=mats["shadow_cloth"], parent=head)
    for sx in (-1, 1):
        st.add_part(f"{name_prefix}_Eye{sx}", "cube", (sx * 0.075, -0.18, 0.01), (0.075, 0.03, 0.028), rot=(0, sx * -0.25, 0), mat=glow, parent=head)

    cape = st.add_cape(f"{name_prefix}_Scarf", top_w=0.36, bot_w=0.68, length=1.12, curve=0.30, loc=(0, 0.18, 1.14), mat=cloth, parent=body)

    # Dual Phantom Kunai / Reaper Daggers
    arm_l = st.create_empty(f"{name_prefix}_ArmL", loc=(-0.34, 0, 1.04), parent=body)
    arm_r = st.create_empty(f"{name_prefix}_ArmR", loc=(0.34, 0, 1.04), parent=body)
    for side, sx, arm in (("L", -1, arm_l), ("R", 1, arm_r)):
        st.add_limb(f"{name_prefix}_Arm{side}", (0, 0, 0), (sx * 0.16, -0.24, -0.22), 0.085, 0.065, cloth, arm)
        dag = st.create_empty(f"{name_prefix}_Dag{side}", loc=(sx * 0.18, -0.28, -0.24), parent=arm)
        dag.rotation_euler = Euler((math.radians(70), math.radians(sx * -22), math.radians(sx * 20)), "XYZ")
        st.add_blade(f"{name_prefix}_Blade{side}", length=0.95 if awakened else 0.72, width=0.16, thick=0.04, loc=(0, 0, 0), mat=glow if awakened else mats["silver_steel"], parent=dag)
        if awakened:
            st.add_blade(f"{name_prefix}_BladeGlow{side}", length=1.05, width=0.26, thick=0.08, loc=(0, 0, -0.02), mat=mats["shell_cyan"], parent=dag)

    wings = []
    if awakened:
        w_l = st.add_wing(f"{name_prefix}_WingL", side=-1, span=1.10, height=0.88, loc=(-0.10, 0.22, 1.08), mat_frame=armor, mat_mem=mats["glow_cyan"], parent=body)
        w_r = st.add_wing(f"{name_prefix}_WingR", side=1, span=1.10, height=0.88, loc=(0.10, 0.22, 1.08), mat_frame=armor, mat_mem=mats["glow_cyan"], parent=body)
        wings = [w_l, w_r]
        st.add_part(f"{name_prefix}_Crown", "torus", (0, 0.0, 1.62), (0.56, 0.56, 0.56), rot=(math.radians(18), 0, 0), mat=mats["glow_cyan"], parent=body)
        st.add_part(f"{name_prefix}_AuraShell", "sphere", (0, 0, 0.92), (1.30, 1.10, 1.60), mat=mats["shell_cyan"], parent=body)

    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_r": arm_r, "arm_l": arm_l, "cape": cape, "wings": wings, "orbs": []}


def pose_hero_frame(rig, frame_idx, total_frames=4):
    phase = 2.0 * math.pi * (frame_idx / total_frames)
    s = math.sin(phase)
    c = math.cos(phase)
    rig["body"].location.z = 0.04 * abs(s)
    rig["leg_l"].rotation_euler.x = 0.45 * s
    rig["leg_r"].rotation_euler.x = -0.45 * s
    rig["arm_r"].rotation_euler.x = -0.22 * s
    rig["arm_l"].rotation_euler.x = 0.22 * s
    rig["cape"].rotation_euler.x = 0.14 + 0.10 * c
    for i, w in enumerate(rig["wings"]):
        side = -1 if i == 0 else 1
        w.rotation_euler.z = side * (0.12 + 0.16 * s)
    for i, o in enumerate(rig["orbs"]):
        ang = phase + 2.0 * math.pi * i / max(1, len(rig["orbs"]))
        o.location.x = 0.72 * math.cos(ang)
        o.location.y = 0.72 * math.sin(ang)
        o.location.z = 1.05 + 0.10 * math.sin(ang * 2.0)


def render_all_heroes():
    specs = [
        ("vaelor", False, build_vaelor, (0.95, 0.20, 0.25)),
        ("vaelor_awakened", True, build_vaelor, (1.0, 0.15, 0.22)),
        ("seraphina", False, build_seraphina, (0.65, 0.30, 1.0)),
        ("seraphina_awakened", True, build_seraphina, (0.40, 0.80, 1.0)),
        ("kael", False, build_kael, (0.20, 0.85, 0.95)),
        ("kael_awakened", True, build_kael, (0.15, 0.95, 1.0)),
    ]

    for slug, awakened, builder, rim in specs:
        st.clear_scene()
        mats = make_hero_materials()
        rig = builder(mats, awakened=awakened, name_prefix=slug)
        st.setup_gothic_lighting(target=(0, 0, 0.95), rim_color=rim, awakened=awakened)

        # 1) Render 4-frame 96x96 orthographic sprite sheet
        st.setup_render(96, 96, transparent=True, samples=16)
        st.setup_ortho_camera(ortho_scale=3.05 if awakened else 2.55, target_z=0.95, elev_deg=35.0, azimuth_deg=14.0)
        frame_paths = []
        for f in range(4):
            pose_hero_frame(rig, f, 4)
            fp = f"{st.TMP_DIR}/hero_{slug}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            frame_paths.append(fp)
        out_sheet = f"{st.RENDER_DIR}/hero_{slug}.png"
        st.stitch_horizontal(frame_paths, out_sheet)

        # 2) Render 256x256 dramatic UI portrait with gothic backdrop
        pose_hero_frame(rig, 0, 4)
        bg_mat = st.make_pbr_mat(
            f"M_PortraitBG_{slug}",
            (0.04, 0.03, 0.06),
            roughness=0.9,
            emission_color=(rim[0] * 0.14, rim[1] * 0.14, rim[2] * 0.14),
            emission_strength=1.0,
            bump_strength=0.0,
        )
        st.add_part("PortraitBackdrop", "cube", (0, 2.2, 1.3), (6.0, 0.1, 6.0), mat=bg_mat)
        st.setup_render(256, 256, transparent=False, samples=24)
        st.setup_portrait_camera(target_z=1.34, dist=2.15, lens=60.0)
        out_port = f"{st.RENDER_DIR}/portrait_{slug}.png"
        bpy.context.scene.render.filepath = out_port
        bpy.ops.render.render(write_still=True)
        print(f"Rendered hero_{slug}.png + portrait_{slug}.png")

    # Build combined showcase characters.blend with all 6 heroes in a neat row
    st.clear_scene()
    mats = make_hero_materials()
    st.setup_gothic_lighting(target=(0, 0, 1.0), rim_color=(0.95, 0.22, 0.35), awakened=True)
    xs = [-5.0, -3.0, -1.0, 1.0, 3.0, 5.0]
    for idx, (slug, awakened, builder, _) in enumerate(specs):
        rig = builder(mats, awakened=awakened, name_prefix=slug)
        rig["root"].location.x = xs[idx]
    st.setup_ortho_camera(ortho_scale=12.5, target_z=1.0, elev_deg=24.0, azimuth_deg=0.0)
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/characters.blend")
    print("Saved characters.blend")


if __name__ == "__main__":
    render_all_heroes()
