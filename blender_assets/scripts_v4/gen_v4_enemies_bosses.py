import os
import sys
import math
import bpy
import numpy as np
from mathutils import Vector, Euler

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts_v4"
V3_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts_v3"
for d in (SCRIPT_DIR, V3_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import studio_v4 as st
from gen_v3_enemies import MONSTER_SPECS
from gen_v3_bosses import BOSS_SPECS


def build_monster_v4(idx, spec):
    name, ch, c1, c2, cg, wep, head = spec
    m1 = st.make_gothic_mat(f"E4M1_{idx}", c1, metallic=0.55 if ch in (4, 9) else 0.08, roughness=0.50)
    m2 = st.make_gothic_mat(f"E4M2_{idx}", c2, metallic=0.45 if ch in (4, 9) else 0.10, roughness=0.55)
    mg = st.make_gothic_mat(f"E4MG_{idx}", cg, emission_color=cg, emission_strength=2.5, bump_strength=0.0)

    root = st.create_empty(f"E4_{idx}_Root")
    body = st.create_empty(f"E4_{idx}_Body", parent=root)
    limbs, wings, orbs = [], [], []

    if ch == 0:
        st.add_part(f"E{idx}_B", "sphere", (0, 0, 0.56), (0.48, 0.92, 0.44), mat=m1, parent=body)
        st.add_part(f"E{idx}_H", "sphere", (0, -0.52, 0.72), (0.38, 0.44, 0.36), mat=m1, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.09, -0.72, 0.76), (0.07, 0.05, 0.06), mat=mg, parent=body)
            for sy in (-0.30, 0.30):
                l = st.create_empty(f"E{idx}_L{sx}_{sy}", loc=(sx * 0.20, sy, 0.48), parent=body)
                st.add_limb(f"E{idx}_LM{sx}_{sy}", (0, 0, 0), (0, 0, -0.46), 0.08, 0.05, m2, l)
                limbs.append(l)
        st.add_bezier_tube(f"E{idx}_Tail", [(0, 0.42, 0.58), (0, 0.72, 0.76), (0, 0.86, 0.96)], [0.07, 0.05, 0.015], m2, body)
    elif ch == 2:
        body.location.z = 0.65
        st.add_part(f"E{idx}_B", "sphere", (0, 0, 0.35), (0.40, 0.48, 0.46), mat=m1, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.09, -0.22, 0.40), (0.07, 0.05, 0.07), mat=mg, parent=body)
        wings.append(st.add_wing(f"E{idx}_WL", -1, 1.08, 0.74, (-0.14, 0.06, 0.40), m1, m2, body))
        wings.append(st.add_wing(f"E{idx}_WR", 1, 1.08, 0.74, (0.14, 0.06, 0.40), m1, m2, body))
    elif ch == 6:
        st.add_part(f"E{idx}_Abd", "sphere", (0, 0.28, 0.48), (0.58, 0.66, 0.46), mat=m1, parent=body)
        st.add_part(f"E{idx}_Ceph", "sphere", (0, -0.26, 0.42), (0.42, 0.42, 0.36), mat=m2, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.09, -0.45, 0.46), (0.07, 0.05, 0.06), mat=mg, parent=body)
            for i in range(3):
                y = -0.18 + i * 0.22
                l = st.create_empty(f"E{idx}_SpL{sx}_{i}", loc=(sx * 0.20, y, 0.42), parent=body)
                st.add_bezier_tube(f"E{idx}_SpLM{sx}_{i}", [(0, 0, 0), (sx * 0.36, 0, 0.20), (sx * 0.56, 0, -0.40)], [0.05, 0.038, 0.015], m2, l)
                limbs.append(l)
    elif ch == 7:
        body.location.z = 0.28
        st.add_lofted_body(f"E{idx}_W", [(0.05, 0.14, 0.14, 0, 0.15), (0.45, 0.38, 0.32, 0, 0.04), (0.95, 0.44, 0.36, 0, 0), (1.28, 0.26, 0.26, 0, 0)], m1, body)
        st.add_part(f"E{idx}_H", "sphere", (0, -0.04, 1.38), (0.36, 0.38, 0.40), mat=m2, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.08, -0.22, 1.40), (0.07, 0.04, 0.06), mat=mg, parent=body)
    elif ch == 8:
        st.add_part(f"E{idx}_B", "sphere", (0, 0, 0.68), (0.64, 0.64, 0.72), mat=m1, parent=body)
        st.add_part(f"E{idx}_BigEye", "sphere", (0, -0.30, 0.74), (0.24, 0.14, 0.24), mat=mg, parent=body)
        for i in range(5):
            a = 2 * math.pi * i / 5
            st.add_bezier_tube(f"E{idx}_T{i}", [(0.22 * math.cos(a), 0.22 * math.sin(a), 0.42), (0.52 * math.cos(a), 0.52 * math.sin(a), 0.22), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.04)], [0.09, 0.06, 0.02], m2, body)
    elif ch == 10:
        st.add_lofted_body(f"E{idx}_Ooze", [(0.02, 0.64, 0.60, 0, 0), (0.35, 0.54, 0.50, 0, 0), (0.75, 0.40, 0.38, 0, 0), (0.98, 0.16, 0.16, 0, 0)], m1, body)
        st.add_part(f"E{idx}_Core", "sphere", (0, -0.18, 0.52), (0.32, 0.22, 0.32), mat=mg, parent=body)
    elif ch == 11:
        st.add_lofted_body(f"E{idx}_R", [(0.04, 0.46, 0.40, 0, 0), (0.95, 0.38, 0.32, 0, 0), (1.22, 0.42, 0.34, 0, 0)], m1, body)
        st.add_part(f"E{idx}_H", "sphere", (0, 0, 1.38), (0.36, 0.36, 0.38), mat=m2, parent=body)
        st.add_limb(f"E{idx}_Pole", (0.36, 0, 0.0), (0.36, 0, 1.95), 0.045, 0.04, m2, body)
        st.add_part(f"E{idx}_Flag", "cube", (0.36, 0.0, 1.56), (0.58, 0.06, 0.68), mat=mg, parent=body)
    else:
        bulk = 1.24 if ch in (5, 9) else (1.10 if ch == 4 else 0.95)
        for sx in (-1, 1):
            hl, _ = st.add_articulated_leg(f"E{idx}_L{sx}", (sx * 0.16 * bulk, 0, 0.48), 0.09 * bulk, 0.07 * bulk, m2, m2, body)
            limbs.append(hl)
        if ch == 3:
            st.add_lofted_body(f"E{idx}_Robe", [(0.04, 0.52, 0.46, 0, 0), (0.65, 0.38, 0.34, 0, 0), (1.14, 0.36, 0.30, 0, 0)], m1, body)
        else:
            st.add_lofted_body(f"E{idx}_Torso", [(0.46, 0.28 * bulk, 0.22 * bulk, 0, 0), (0.98, 0.42 * bulk, 0.32 * bulk, 0, 0), (1.18, 0.34 * bulk, 0.26 * bulk, 0, 0)], m1, body)
        st.add_part(f"E{idx}_Head", "sphere", (0, -0.04, 1.32), (0.34 * bulk, 0.36 * bulk, 0.36 * bulk), mat=m1 if ch != 4 else m2, parent=body)
        for sx in (-1, 1):
            st.add_part(f"E{idx}_Eye{sx}", "sphere", (sx * 0.08 * bulk, -0.18 * bulk, 1.34), (0.065, 0.04, 0.06), mat=mg, parent=body)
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


def build_boss_v4(idx, spec):
    name, arch, c1, c2, cg, has_wings, n_orbs = spec
    m1 = st.make_veined_awakened_mat(f"B41_{idx}", c1, cg, vein_strength=2.2, metallic=0.60 if arch in (0, 4) else 0.20)
    m2 = st.make_gothic_mat(f"B42_{idx}", c2, metallic=0.75, roughness=0.32)
    mg = st.make_gothic_mat(f"B4G_{idx}", cg, emission_color=cg, emission_strength=2.6, bump_strength=0.0)

    root = st.create_empty(f"Boss4_{idx}_Root")
    body = st.create_empty(f"Boss4_{idx}_Body", parent=root)
    wings, orbs = [], []

    if arch == 3:
        st.add_part(f"B{idx}_B", "sphere", (0, 0, 0.92), (1.15, 1.65, 0.95), mat=m1, parent=body)
        st.add_part(f"B{idx}_H", "sphere", (0, -0.92, 1.25), (0.72, 0.78, 0.68), mat=m1, parent=body)
        for sx in (-1, 1):
            st.add_part(f"B{idx}_E{sx}", "sphere", (sx * 0.18, -1.26, 1.32), (0.12, 0.08, 0.12), mat=mg, parent=body)
            st.add_bezier_tube(f"B{idx}_Hn{sx}", [(sx * 0.24, -0.82, 1.48), (sx * 0.56, -0.65, 1.92), (sx * 0.42, -0.45, 2.22)], [0.09, 0.06, 0.02], mg, body)
            for sy in (-0.45, 0.45):
                st.add_limb(f"B{idx}_L{sx}_{sy}", (sx * 0.45, sy, 0.78), (sx * 0.52, sy, 0.0), 0.16, 0.12, m2, body)
    elif arch == 4:
        st.add_lofted_body(f"B{idx}_Col", [(0.05, 0.88, 0.78, 0, 0), (0.85, 0.74, 0.66, 0, 0), (1.55, 0.96, 0.80, 0, 0), (2.05, 0.58, 0.54, 0, 0)], m1, body)
        st.add_part(f"B{idx}_Core", "octa", (0, -0.46, 1.38), (0.42, 0.24, 0.58), mat=mg, parent=body)
        st.add_part(f"B{idx}_H", "sphere", (0, -0.05, 2.18), (0.62, 0.64, 0.62), mat=m2, parent=body)
        st.add_part(f"B{idx}_Vis", "cube", (0, -0.35, 2.18), (0.42, 0.08, 0.12), mat=mg, parent=body)
        st.add_blade(f"B{idx}_Wep", 2.1, 0.48, 0.09, (0.95, -0.32, 0.45), (0.25, -0.18, 0), mg, body)
    else:
        if arch == 2:
            body.location.z = 0.25
        st.add_lofted_body(f"B{idx}_Tor", [(0.05, 0.82, 0.70, 0, 0), (0.88, 0.54, 0.46, 0, 0), (1.48, 0.72, 0.54, 0, 0), (1.82, 0.52, 0.44, 0, 0)], m1, body)
        st.add_cape(f"B{idx}_Cape", 0.78, 1.42, 1.65, loc=(0, 0.34, 1.72), mat=m2, parent=body)
        st.add_part(f"B{idx}_H", "sphere", (0, -0.04, 2.02), (0.50, 0.52, 0.54), mat=m1, parent=body)
        for sx in (-1, 1):
            st.add_part(f"B{idx}_E{sx}", "sphere", (sx * 0.11, -0.26, 2.04), (0.09, 0.06, 0.09), mat=mg, parent=body)
            st.add_part(f"B{idx}_Pauld{sx}", "sphere", (sx * 0.68, 0, 1.66), (0.52, 0.48, 0.44), mat=m2, parent=body)
        st.add_part(f"B{idx}_Crown", "torus", (0, 0, 2.34), (0.66, 0.66, 0.28), mat=mg, parent=body)
        st.add_part(f"B{idx}_Halo", "torus", (0, 0.30, 2.18), (1.35, 1.35, 1.35), rot=(math.radians(82), 0, 0), mat=mg, parent=body)
        st.add_blade(f"B{idx}_Wep", 2.25, 0.42, 0.08, (0.82, -0.35, 0.50), (0.28, -0.20, 0), mg, body)

    if has_wings:
        wings.append(st.add_wing(f"B{idx}_WL", -1, 1.75, 1.38, (-0.18, 0.28, 1.56), m2, mg, body))
        wings.append(st.add_wing(f"B{idx}_WR", 1, 1.75, 1.38, (0.18, 0.28, 1.56), m2, mg, body))

    for i in range(n_orbs):
        a = 2 * math.pi * i / n_orbs
        orbs.append(st.add_blade(f"B{idx}_Orb{i}", 1.1, 0.22, 0.05, (1.35 * math.cos(a), 1.35 * math.sin(a), 1.05), (0, 0, a), mg, body))
    return {"root": root, "body": body, "wings": wings, "orbs": orbs}


def main():
    # 50 Unique Monsters x 6 frames = 300 cells -> 30 cols x 10 rows (2400x800, 80x80)
    e_cells = []
    for idx, spec in enumerate(MONSTER_SPECS):
        st.clear_scene()
        rig = build_monster_v4(idx, spec)
        st.setup_chiaroscuro_lighting(target=(0, 0, 0.85), rim_color=spec[4], awakened=False)
        st.setup_render(80, 80, transparent=True, samples=8)
        st.setup_ortho_camera(ortho_scale=2.55, target_z=0.85, elev_deg=34.0, azimuth_deg=14.0)
        for f in range(6):
            ph = 2.0 * math.pi * (f / 6.0)
            s = math.sin(ph)
            rig["body"].rotation_euler.z = 0.10 * s
            for i, l in enumerate(rig["limbs"]):
                l.rotation_euler.x = (0.48 if i % 2 == 0 else -0.48) * s
            for i, w in enumerate(rig["wings"]):
                w.rotation_euler.z = (-1 if i == 0 else 1) * (0.10 + 0.36 * s)
            for o in rig["orbs"]:
                o.location.z = 1.16 + 0.10 * s
            fp = f"{st.TMP_DIR}/e4_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            e_cells.append(st.load_rgba(fp))
        if (idx + 1) % 10 == 0:
            print(f"V4 Monsters {idx + 1}/50 (6 frames each)")
    st.pack_grid_atlas(e_cells, 30, 10, 80, 80, f"{st.ATLAS_DIR}/atlas_enemies.png", rgba=True)
    print("Packed V4 atlas_enemies.png (2400x800)")

    # 15 Bosses x 6 frames = 90 cells -> 18 cols x 5 rows (2592x720, 144x144)
    b_cells = []
    for idx, spec in enumerate(BOSS_SPECS):
        st.clear_scene()
        rig = build_boss_v4(idx, spec)
        st.setup_chiaroscuro_lighting(target=(0, 0, 1.38), rim_color=spec[4], awakened=True)
        st.setup_render(144, 144, transparent=True, samples=10)
        st.setup_ortho_camera(ortho_scale=4.35, target_z=1.38, elev_deg=33.0, azimuth_deg=14.0)
        for f in range(6):
            ph = 2.0 * math.pi * (f / 6.0)
            s = math.sin(ph)
            rig["body"].rotation_euler.z = 0.08 * s
            for i, w in enumerate(rig["wings"]):
                w.rotation_euler.z = (-1 if i == 0 else 1) * (0.08 + 0.30 * s)
            for i, o in enumerate(rig["orbs"]):
                a = ph + 2 * math.pi * i / max(1, len(rig["orbs"]))
                o.location.x = 1.35 * math.cos(a)
                o.location.y = 1.35 * math.sin(a)
                o.location.z = 1.05 + 0.16 * math.sin(a * 2.0)
            fp = f"{st.TMP_DIR}/b4_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            b_cells.append(st.load_rgba(fp))
        print(f"V4 Boss {idx + 1}/15: {spec[0]} (6 frames)")
    st.pack_grid_atlas(b_cells, 18, 5, 144, 144, f"{st.ATLAS_DIR}/atlas_bosses.png", rgba=True)
    print("Packed V4 atlas_bosses.png (2592x720)")


if __name__ == "__main__":
    main()
