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

# 50 Unique Horde Monsters: (name, chassis_type, primary_rgb, secondary_rgb, glow_rgb, weapon_kind, headgear)
# 12 distinct 3D chassis:
# 0=QuadrupedBeast, 1=SkeletonHumanoid, 2=WingedFlyer, 3=HoodedCaster, 4=ArmoredKnight,
# 5=HulkingBrute, 6=SpiderInsect, 7=FloatingWraith, 8=TentacleHorror, 9=StoneGolem, 10=OozeSlime, 11=TotemBanner
MONSTER_SPECS = [
    # Realm 1: Ashen Crypt (0..9)
    ("BoneHound", 0, (0.78, 0.72, 0.60), (0.20, 0.16, 0.14), (1.0, 0.18, 0.20), 0, 1),
    ("RustedSkeleton", 1, (0.76, 0.72, 0.62), (0.30, 0.20, 0.14), (1.0, 0.25, 0.18), 1, 0),
    ("CryptBat", 2, (0.14, 0.10, 0.16), (0.32, 0.10, 0.16), (1.0, 0.15, 0.22), 0, 1),
    ("GraveRobber", 3, (0.18, 0.16, 0.14), (0.28, 0.20, 0.14), (0.95, 0.72, 0.22), 2, 2),
    ("TombArcher", 1, (0.72, 0.68, 0.58), (0.18, 0.22, 0.18), (0.60, 0.92, 1.0), 3, 2),
    ("OssuaryShield", 4, (0.22, 0.22, 0.26), (0.76, 0.72, 0.62), (1.0, 0.30, 0.18), 4, 3),
    ("CrawlingGhoul", 5, (0.32, 0.36, 0.28), (0.18, 0.14, 0.12), (0.45, 1.0, 0.28), 0, 0),
    ("LanternWisp", 7, (0.18, 0.24, 0.32), (0.26, 0.20, 0.16), (0.25, 0.95, 0.85), 5, 0),
    ("SarcophagusBrute", 9, (0.28, 0.26, 0.24), (0.55, 0.44, 0.24), (1.0, 0.48, 0.18), 2, 3),
    ("BarrowNecro", 3, (0.12, 0.10, 0.18), (0.76, 0.72, 0.62), (0.68, 0.25, 1.0), 5, 4),
    # Realm 2: Bloodmoon Courtyard (10..19)
    ("BloodThrall", 1, (0.42, 0.10, 0.12), (0.18, 0.08, 0.10), (1.0, 0.12, 0.20), 1, 0),
    ("CrimsonImp", 2, (0.58, 0.08, 0.12), (0.20, 0.04, 0.08), (1.0, 0.35, 0.12), 0, 1),
    ("GargFledgling", 2, (0.24, 0.22, 0.28), (0.45, 0.08, 0.14), (1.0, 0.18, 0.25), 0, 1),
    ("SanguineCult", 3, (0.42, 0.05, 0.09), (0.14, 0.04, 0.06), (1.0, 0.12, 0.18), 5, 2),
    ("BloodhoundFiend", 0, (0.46, 0.08, 0.10), (0.14, 0.05, 0.06), (1.0, 0.22, 0.12), 0, 1),
    ("VampDuelist", 4, (0.14, 0.06, 0.10), (0.56, 0.06, 0.10), (1.0, 0.14, 0.24), 1, 4),
    ("ChaliceWeaver", 7, (0.36, 0.06, 0.12), (0.85, 0.65, 0.22), (1.0, 0.12, 0.22), 5, 4),
    ("FlayedCharger", 5, (0.54, 0.12, 0.14), (0.78, 0.70, 0.60), (1.0, 0.28, 0.14), 2, 1),
    ("ScarletKnight", 4, (0.48, 0.06, 0.10), (0.18, 0.16, 0.20), (1.0, 0.18, 0.22), 4, 3),
    ("BloodHerald", 11, (0.38, 0.05, 0.08), (0.85, 0.65, 0.22), (1.0, 0.15, 0.20), 5, 4),
    # Realm 3: Blighted Cathedral (20..29)
    ("PlagueRatCult", 3, (0.22, 0.24, 0.16), (0.34, 0.26, 0.18), (0.32, 1.0, 0.22), 5, 2),
    ("BlightMite", 6, (0.18, 0.30, 0.14), (0.10, 0.14, 0.08), (0.38, 1.0, 0.20), 0, 1),
    ("ToxicSpitter", 8, (0.20, 0.34, 0.18), (0.14, 0.20, 0.12), (0.30, 1.0, 0.24), 0, 0),
    ("BellRaven", 2, (0.12, 0.14, 0.16), (0.24, 0.36, 0.18), (0.36, 1.0, 0.25), 0, 0),
    ("BileBrute", 5, (0.24, 0.34, 0.20), (0.16, 0.20, 0.12), (0.34, 1.0, 0.22), 2, 0),
    ("PestilentMonk", 3, (0.18, 0.22, 0.14), (0.48, 0.40, 0.20), (0.42, 1.0, 0.24), 5, 2),
    ("FungalStalker", 6, (0.28, 0.20, 0.26), (0.22, 0.36, 0.20), (0.35, 1.0, 0.45), 0, 4),
    ("LeperFlail", 1, (0.38, 0.36, 0.26), (0.22, 0.26, 0.18), (0.40, 1.0, 0.22), 2, 2),
    ("AcidOozeGolem", 10, (0.16, 0.42, 0.20), (0.10, 0.24, 0.12), (0.35, 1.0, 0.28), 0, 0),
    ("CathedralInq", 4, (0.16, 0.18, 0.14), (0.78, 0.62, 0.22), (0.35, 1.0, 0.22), 1, 4),
    # Realm 4: Frostspire Ruin (30..39)
    ("RimeSkeleton", 1, (0.64, 0.80, 0.90), (0.18, 0.28, 0.38), (0.22, 0.88, 1.0), 1, 3),
    ("IceWraith", 7, (0.34, 0.64, 0.85), (0.16, 0.28, 0.45), (0.30, 0.94, 1.0), 5, 2),
    ("FrostWolf", 0, (0.56, 0.72, 0.86), (0.22, 0.34, 0.48), (0.25, 0.92, 1.0), 0, 1),
    ("GlacialArcher", 1, (0.52, 0.72, 0.86), (0.16, 0.26, 0.38), (0.25, 0.95, 1.0), 3, 2),
    ("ShatterGolem", 9, (0.32, 0.56, 0.76), (0.18, 0.30, 0.44), (0.22, 0.92, 1.0), 2, 1),
    ("FrozenBanshee", 7, (0.48, 0.70, 0.92), (0.24, 0.32, 0.54), (0.55, 0.92, 1.0), 0, 4),
    ("PermafrostSpear", 4, (0.22, 0.34, 0.46), (0.54, 0.76, 0.90), (0.20, 0.90, 1.0), 1, 3),
    ("CrystalSpider", 6, (0.28, 0.52, 0.74), (0.60, 0.84, 0.96), (0.22, 0.94, 1.0), 0, 1),
    ("HailInvoker", 3, (0.16, 0.26, 0.42), (0.56, 0.78, 0.92), (0.24, 0.92, 1.0), 5, 4),
    ("ObsidianFrost", 4, (0.12, 0.16, 0.24), (0.36, 0.72, 0.92), (0.20, 0.92, 1.0), 4, 3),
    # Realm 5: Abyssal Sanctum (40..49)
    ("VoidCrawler", 6, (0.14, 0.08, 0.22), (0.28, 0.12, 0.40), (0.72, 0.25, 1.0), 0, 1),
    ("AbyssalMoth", 2, (0.16, 0.08, 0.26), (0.44, 0.14, 0.56), (0.80, 0.28, 1.0), 0, 1),
    ("RiftStalker", 0, (0.10, 0.08, 0.18), (0.32, 0.12, 0.46), (0.22, 0.92, 1.0), 0, 1),
    ("ShadowCrossbow", 7, (0.12, 0.08, 0.20), (0.24, 0.14, 0.36), (0.72, 0.28, 1.0), 3, 2),
    ("ChaosTentacle", 8, (0.24, 0.08, 0.26), (0.42, 0.12, 0.34), (1.0, 0.20, 0.65), 0, 0),
    ("HellfireImp", 2, (0.24, 0.06, 0.08), (0.64, 0.18, 0.06), (1.0, 0.42, 0.12), 0, 1),
    ("ObsidianExec", 4, (0.10, 0.09, 0.14), (0.36, 0.10, 0.18), (1.0, 0.16, 0.24), 1, 3),
    ("AstralSentinel", 9, (0.14, 0.12, 0.24), (0.85, 0.66, 0.22), (0.72, 0.30, 1.0), 4, 4),
    ("VoidMimicEye", 10, (0.16, 0.08, 0.24), (0.85, 0.78, 0.72), (0.82, 0.22, 1.0), 0, 0),
    ("AbyssBanner", 11, (0.14, 0.08, 0.22), (0.75, 0.22, 1.0), (0.80, 0.24, 1.0), 5, 4),
]


def build_monster(idx, spec):
    name, ch, c1, c2, cg, wep, head = spec
    m1 = st.make_stylized_mat(f"M1_{idx}", c1, metallic=0.55 if ch in (4, 9) else 0.08, roughness=0.48)
    m2 = st.make_stylized_mat(f"M2_{idx}", c2, metallic=0.45 if ch in (4, 9) else 0.10, roughness=0.55)
    mg = st.make_stylized_mat(f"MG_{idx}", cg, emission_color=cg, emission_strength=8.5, bump_strength=0.0)

    root = st.create_empty(f"E{idx}_Root")
    body = st.create_empty(f"E{idx}_Body", parent=root)
    limbs, wings, orbs = [], [], []

    if ch == 0:  # Quadruped Beast
        st.add_part(f"E{idx}_B", "sphere", (0, 0, 0.56), (0.48, 0.92, 0.44), mat=m1, parent=body)
        st.add_part(f"E{idx}_H", "sphere", (0, -0.52, 0.72), (0.38, 0.44, 0.36), mat=m1, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.09, -0.72, 0.76), (0.07, 0.05, 0.06), mat=mg, parent=body)
            for sy in (-0.30, 0.30):
                l = st.create_empty(f"E{idx}_L{sx}_{sy}", loc=(sx * 0.20, sy, 0.48), parent=body)
                st.add_limb(f"E{idx}_LM{sx}_{sy}", (0, 0, 0), (0, 0, -0.46), 0.08, 0.05, m2, l)
                limbs.append(l)
        st.add_bezier_tube(f"E{idx}_Tail", [(0, 0.42, 0.58), (0, 0.72, 0.76), (0, 0.86, 0.96)], [0.07, 0.05, 0.015], m2, body)
    elif ch == 2:  # Winged Flyer
        body.location.z = 0.65
        st.add_part(f"E{idx}_B", "sphere", (0, 0, 0.35), (0.40, 0.48, 0.46), mat=m1, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.09, -0.22, 0.40), (0.07, 0.05, 0.07), mat=mg, parent=body)
        wings.append(st.add_wing(f"E{idx}_WL", -1, 1.08, 0.74, (-0.14, 0.06, 0.40), m1, m2, body))
        wings.append(st.add_wing(f"E{idx}_WR", 1, 1.08, 0.74, (0.14, 0.06, 0.40), m1, m2, body))
    elif ch == 6:  # Spider / Insectoid
        st.add_part(f"E{idx}_Abd", "sphere", (0, 0.28, 0.48), (0.58, 0.66, 0.46), mat=m1, parent=body)
        st.add_part(f"E{idx}_Ceph", "sphere", (0, -0.26, 0.42), (0.42, 0.42, 0.36), mat=m2, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.09, -0.45, 0.46), (0.07, 0.05, 0.06), mat=mg, parent=body)
            for i in range(3):
                y = -0.18 + i * 0.22
                l = st.create_empty(f"E{idx}_SpL{sx}_{i}", loc=(sx * 0.20, y, 0.42), parent=body)
                st.add_bezier_tube(f"E{idx}_SpLM{sx}_{i}", [(0, 0, 0), (sx * 0.36, 0, 0.20), (sx * 0.56, 0, -0.40)], [0.05, 0.038, 0.015], m2, l)
                limbs.append(l)
    elif ch == 7:  # Floating Wraith
        body.location.z = 0.28
        st.add_lofted_body(f"E{idx}_W", [(0.05, 0.14, 0.14, 0, 0.15), (0.45, 0.38, 0.32, 0, 0.04), (0.95, 0.44, 0.36, 0, 0), (1.28, 0.26, 0.26, 0, 0)], m1, body)
        st.add_part(f"E{idx}_H", "sphere", (0, -0.04, 1.38), (0.36, 0.38, 0.40), mat=m2, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.08, -0.22, 1.40), (0.07, 0.04, 0.06), mat=mg, parent=body)
    elif ch == 8:  # Tentacle Horror
        st.add_part(f"E{idx}_B", "sphere", (0, 0, 0.68), (0.64, 0.64, 0.72), mat=m1, parent=body)
        st.add_part(f"E{idx}_BigEye", "sphere", (0, -0.30, 0.74), (0.24, 0.14, 0.24), mat=mg, parent=body)
        for i in range(5):
            a = 2 * math.pi * i / 5
            st.add_bezier_tube(f"E{idx}_T{i}", [(0.22 * math.cos(a), 0.22 * math.sin(a), 0.42), (0.52 * math.cos(a), 0.52 * math.sin(a), 0.22), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.04)], [0.09, 0.06, 0.02], m2, body)
    elif ch == 10:  # Ooze / Mimic-Eye
        st.add_lofted_body(f"E{idx}_Ooze", [(0.02, 0.64, 0.60, 0, 0), (0.35, 0.54, 0.50, 0, 0), (0.75, 0.40, 0.38, 0, 0), (0.98, 0.16, 0.16, 0, 0)], m1, body)
        st.add_part(f"E{idx}_Core", "sphere", (0, -0.18, 0.52), (0.32, 0.22, 0.32), mat=mg, parent=body)
    elif ch == 11:  # Banner Herald
        st.add_lofted_body(f"E{idx}_R", [(0.04, 0.46, 0.40, 0, 0), (0.95, 0.38, 0.32, 0, 0), (1.22, 0.42, 0.34, 0, 0)], m1, body)
        st.add_part(f"E{idx}_H", "sphere", (0, 0, 1.38), (0.36, 0.36, 0.38), mat=m2, parent=body)
        st.add_limb(f"E{idx}_Pole", (0.36, 0, 0.0), (0.36, 0, 1.95), 0.045, 0.04, m2, body)
        st.add_part(f"E{idx}_Flag", "cube", (0.36, 0.0, 1.56), (0.58, 0.06, 0.68), mat=mg, parent=body)
    else:
        # Humanoid variants: 1=Skeleton, 3=Caster, 4=ArmoredKnight, 5=HulkingBrute, 9=StoneGolem
        bulk = 1.28 if ch in (5, 9) else (1.12 if ch == 4 else 0.95)
        for sx in (-1, 1):
            l = st.create_empty(f"E{idx}_L{sx}", loc=(sx * 0.16 * bulk, 0, 0.48), parent=body)
            st.add_limb(f"E{idx}_LM{sx}", (0, 0, 0), (0, 0, -0.46), 0.09 * bulk, 0.07 * bulk, m2, l)
            limbs.append(l)
        if ch == 3:
            st.add_lofted_body(f"E{idx}_Robe", [(0.04, 0.52, 0.46, 0, 0), (0.65, 0.38, 0.34, 0, 0), (1.14, 0.36, 0.30, 0, 0)], m1, body)
        else:
            st.add_lofted_body(f"E{idx}_Torso", [(0.46, 0.28 * bulk, 0.22 * bulk, 0, 0), (0.98, 0.42 * bulk, 0.32 * bulk, 0, 0), (1.18, 0.34 * bulk, 0.26 * bulk, 0, 0)], m1, body)
        st.add_part(f"E{idx}_Head", "sphere", (0, -0.04, 1.32), (0.34 * bulk, 0.36 * bulk, 0.36 * bulk), mat=m1 if ch != 4 else m2, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.08 * bulk, -0.18 * bulk, 1.34), (0.065, 0.04, 0.06), mat=mg, parent=body)
        # Weapon
        if wep == 1:
            st.add_blade(f"E{idx}_Sw", 1.1, 0.18, 0.05, (0.42 * bulk, -0.22, 0.62), (0.4, -0.2, 0), m2, body)
        elif wep == 2:
            st.add_limb(f"E{idx}_MaceH", (0.42 * bulk, -0.22, 0.35), (0.42 * bulk, -0.22, 1.25), 0.04, 0.04, m2, body)
            st.add_part(f"E{idx}_Mace", "icosphere", (0.42 * bulk, -0.22, 1.32), (0.34, 0.34, 0.34), mat=mg, parent=body)
        elif wep == 3:
            st.add_part(f"E{idx}_Bow", "torus", (-0.34, -0.34, 0.96), (0.56, 0.20, 0.86), rot=(0, math.radians(90), 0.2), mat=m2, parent=body)
        elif wep == 4:
            st.add_part(f"E{idx}_Sh", "cube", (-0.42 * bulk, -0.24, 0.86), (0.44, 0.12, 0.72), mat=m2, parent=body)
            st.add_blade(f"E{idx}_Sp", 1.2, 0.16, 0.05, (0.44 * bulk, -0.20, 0.55), (0.3, -0.15, 0), mg, body)
        elif wep == 5:
            orbs.append(st.add_part(f"E{idx}_Orb", "octa", (0.44, -0.28, 1.16), (0.26, 0.26, 0.26), mat=mg, parent=body))

    # Headgear accents
    if head == 1:
        for sx in (-1, 1):
            st.add_bezier_tube(f"E{idx}_Hn{sx}", [(sx * 0.14, 0, 1.44 if ch not in (0, 2, 6) else 0.76), (sx * 0.28, 0.04, 1.66 if ch not in (0, 2, 6) else 0.96)], [0.05, 0.015], mg, body)
    elif head == 2 and ch not in (0, 2, 6):
        st.add_part(f"E{idx}_Hood", "cone", (0, 0.04, 1.54), (0.46, 0.48, 0.48), rot=(-0.2, 0, 0), mat=m1, parent=body)
    elif head == 3 and ch not in (0, 2, 6):
        st.add_part(f"E{idx}_Crest", "cube", (0, 0, 1.60), (0.10, 0.44, 0.24), mat=mg, parent=body)
    elif head == 4 and ch not in (0, 2, 6):
        st.add_part(f"E{idx}_Crown", "torus", (0, 0, 1.58), (0.42, 0.42, 0.20), mat=mg, parent=body)

    return {"root": root, "body": body, "limbs": limbs, "wings": wings, "orbs": orbs}


def pose_monster(rig, f):
    ph = 2.0 * math.pi * (f / 4.0)
    s = math.sin(ph)
    rig["body"].location.z += 0.05 * s if f == 0 else 0.0
    for i, l in enumerate(rig["limbs"]):
        l.rotation_euler.x = (0.40 if i % 2 == 0 else -0.40) * s
    for i, w in enumerate(rig["wings"]):
        w.rotation_euler.z = (-1 if i == 0 else 1) * (0.10 + 0.35 * s)
    for o in rig["orbs"]:
        o.location.z = 1.16 + 0.10 * s


def main():
    # Pack 50 monsters x 4 frames = 200 cells into 20 cols x 10 rows (1600x800, 80x80 per cell)
    all_cells = []
    for idx, spec in enumerate(MONSTER_SPECS):
        st.clear_scene()
        rig = build_monster(idx, spec)
        st.setup_gothic_lighting(target=(0, 0, 0.85), rim_color=spec[4], awakened=False)
        st.setup_render(80, 80, transparent=True, samples=8)
        st.setup_ortho_camera(ortho_scale=2.55, target_z=0.85, elev_deg=35.0, azimuth_deg=14.0)
        for f in range(4):
            pose_monster(rig, f)
            fp = f"{st.TMP_DIR}/e_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            all_cells.append(st.load_rgba(fp))
        if (idx + 1) % 10 == 0:
            print(f"Rendered {idx + 1}/50 unique monsters")

    st.pack_grid_atlas(all_cells, 20, 10, 80, 80, f"{st.ATLAS_DIR}/atlas_enemies.png", rgba=True)
    print("Packed atlas_enemies.png (1600x800)")

    # Save v3_enemies.blend with all 50 monsters in a 10x5 showcase grid
    st.clear_scene()
    st.setup_gothic_lighting(target=(0, 0, 1.0), rim_color=(0.95, 0.2, 0.25))
    for idx, spec in enumerate(MONSTER_SPECS):
        rig = build_monster(idx, spec)
        rig["root"].location = Vector(((idx % 10 - 4.5) * 2.4, (idx // 10 - 2.0) * 2.8, 0.0))
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/v3_enemies.blend")
    print("Saved v3_enemies.blend")


if __name__ == "__main__":
    main()
