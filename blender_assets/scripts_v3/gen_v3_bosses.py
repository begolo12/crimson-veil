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

# 15 Unique Colossal Stage Bosses (3 per Realm):
# (name, archetype, c1, c2, glow, wings_flag, orb_count)
BOSS_SPECS = [
    # Realm 1: Ashen Crypt
    ("OssuaryBehemoth", 0, (0.78, 0.74, 0.64), (0.16, 0.14, 0.18), (1.0, 0.20, 0.18), False, 4),
    ("GravekeeperMorvath", 1, (0.16, 0.18, 0.14), (0.34, 0.24, 0.16), (0.35, 1.0, 0.65), False, 3),
    ("CryptSovereignMalrik", 2, (0.18, 0.16, 0.22), (0.85, 0.66, 0.22), (0.72, 0.28, 1.0), True, 4),
    # Realm 2: Bloodmoon Courtyard
    ("BloodhoundFenrir", 3, (0.44, 0.08, 0.10), (0.14, 0.06, 0.08), (1.0, 0.22, 0.14), False, 3),
    ("LadyCarmilla", 2, (0.46, 0.04, 0.09), (0.12, 0.04, 0.08), (1.0, 0.12, 0.22), True, 4),
    ("LordVladislav", 0, (0.14, 0.05, 0.08), (0.62, 0.06, 0.10), (1.0, 0.14, 0.20), True, 3),
    # Realm 3: Blighted Cathedral
    ("RatKingGnawbone", 3, (0.28, 0.24, 0.18), (0.18, 0.28, 0.14), (0.35, 1.0, 0.22), False, 4),
    ("ArchBlightPestilence", 1, (0.16, 0.22, 0.14), (0.82, 0.64, 0.20), (0.30, 1.0, 0.24), False, 3),
    ("BlightedBellColossus", 4, (0.24, 0.28, 0.20), (0.58, 0.48, 0.22), (0.36, 1.0, 0.25), False, 4),
    # Realm 4: Frostspire Ruin
    ("FrostfangMatriarch", 3, (0.44, 0.68, 0.86), (0.18, 0.30, 0.46), (0.22, 0.92, 1.0), True, 3),
    ("GlacialWardenBoreas", 4, (0.24, 0.46, 0.68), (0.64, 0.86, 0.96), (0.24, 0.94, 1.0), False, 4),
    ("ShatteredIceLich", 2, (0.16, 0.28, 0.46), (0.56, 0.82, 0.96), (0.28, 0.95, 1.0), True, 5),
    # Realm 5: Abyssal Sanctum
    ("AbyssalHydraMaw", 3, (0.20, 0.08, 0.28), (0.44, 0.12, 0.38), (1.0, 0.20, 0.68), True, 4),
    ("AstralWeaverNyarlath", 1, (0.12, 0.08, 0.24), (0.88, 0.68, 0.22), (0.72, 0.26, 1.0), True, 5),
    ("HollowEclipseKing", 2, (0.08, 0.06, 0.14), (0.86, 0.66, 0.24), (0.76, 0.24, 1.0), True, 6),
]


def build_boss(idx, spec):
    name, arch, c1, c2, cg, has_wings, n_orbs = spec
    m1 = st.make_stylized_mat(f"B1_{idx}", c1, metallic=0.65 if arch in (0, 4) else 0.15, roughness=0.42)
    m2 = st.make_stylized_mat(f"B2_{idx}", c2, metallic=0.75, roughness=0.32)
    mg = st.make_stylized_mat(f"BG_{idx}", cg, emission_color=cg, emission_strength=9.5, bump_strength=0.0)
    ms = st.make_glow_shell_mat(f"BS_{idx}", cg, strength=6.0, alpha=0.28)

    root = st.create_empty(f"Boss{idx}_Root")
    body = st.create_empty(f"Boss{idx}_Body", parent=root)
    wings, orbs = [], []

    if arch == 3:  # Colossal Quadruped / Hydra Beast
        st.add_part(f"B{idx}_B", "sphere", (0, 0, 0.92), (1.15, 1.65, 0.95), mat=m1, parent=body)
        st.add_part(f"B{idx}_H", "sphere", (0, -0.92, 1.25), (0.72, 0.78, 0.68), mat=m1, parent=body)
        for sx in (-1, 1):
            st.add_part(f"B{idx}_E{sx}", "sphere", (sx * 0.18, -1.26, 1.32), (0.12, 0.08, 0.12), mat=mg, parent=body)
            st.add_bezier_tube(f"B{idx}_Hn{sx}", [(sx * 0.24, -0.82, 1.48), (sx * 0.56, -0.65, 1.92), (sx * 0.42, -0.45, 2.22)], [0.09, 0.06, 0.02], mg, body)
            for sy in (-0.45, 0.45):
                st.add_limb(f"B{idx}_L{sx}_{sy}", (sx * 0.45, sy, 0.78), (sx * 0.52, sy, 0.0), 0.16, 0.12, m2, body)
    elif arch == 4:  # Towering Stone/Bell Colossus
        st.add_lofted_body(f"B{idx}_Col", [(0.05, 0.88, 0.78, 0, 0), (0.85, 0.74, 0.66, 0, 0), (1.55, 0.96, 0.80, 0, 0), (2.05, 0.58, 0.54, 0, 0)], m1, body)
        st.add_part(f"B{idx}_Core", "octa", (0, -0.46, 1.38), (0.42, 0.24, 0.58), mat=mg, parent=body)
        st.add_part(f"B{idx}_H", "cube", (0, -0.05, 2.18), (0.62, 0.62, 0.62), mat=m2, parent=body)
        st.add_part(f"B{idx}_Vis", "cube", (0, -0.37, 2.18), (0.42, 0.08, 0.12), mat=mg, parent=body)
        st.add_blade(f"B{idx}_Wep", 2.1, 0.48, 0.09, (0.95, -0.32, 0.45), (0.25, -0.18, 0), mg, body)
    else:
        # 0=Titan Knight, 1=Prelate/Weaver, 2=Levitating Sovereign/Queen
        if arch == 2:
            body.location.z = 0.25
        st.add_lofted_body(f"B{idx}_Tor", [(0.05, 0.82, 0.70, 0, 0), (0.88, 0.54, 0.46, 0, 0), (1.48, 0.72, 0.54, 0, 0), (1.82, 0.52, 0.44, 0, 0)], m1, body)
        st.add_cape(f"B{idx}_Cape", top_w=0.78, bot_w=1.42, length=1.65, loc=(0, 0.34, 1.72), mat=m2, parent=body)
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

    st.add_part(f"B{idx}_Aura", "sphere", (0, 0, 1.35), (2.15, 1.80, 2.55), mat=ms, parent=body, outline=False)
    return {"root": root, "body": body, "wings": wings, "orbs": orbs}


def pose_boss(rig, f):
    ph = 2.0 * math.pi * (f / 4.0)
    s = math.sin(ph)
    for i, w in enumerate(rig["wings"]):
        w.rotation_euler.z = (-1 if i == 0 else 1) * (0.10 + 0.28 * s)
    for i, o in enumerate(rig["orbs"]):
        a = ph + 2 * math.pi * i / max(1, len(rig["orbs"]))
        o.location.x = 1.35 * math.cos(a)
        o.location.y = 1.35 * math.sin(a)
        o.location.z = 1.05 + 0.14 * math.sin(a * 2.0)


def main():
    # 15 bosses x 4 frames = 60 cells -> 12 cols x 5 rows (1728x720, 144x144 per cell)
    cells = []
    for idx, spec in enumerate(BOSS_SPECS):
        st.clear_scene()
        rig = build_boss(idx, spec)
        st.setup_gothic_lighting(target=(0, 0, 1.38), rim_color=spec[4], awakened=True)
        st.setup_render(144, 144, transparent=True, samples=10)
        st.setup_ortho_camera(ortho_scale=4.35, target_z=1.38, elev_deg=34.0, azimuth_deg=14.0)
        for f in range(4):
            pose_boss(rig, f)
            fp = f"{st.TMP_DIR}/b_{idx}_f{f}.png"
            bpy.context.scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            cells.append(st.load_rgba(fp))
        print(f"Rendered Boss {idx + 1}/15: {spec[0]}")

    st.pack_grid_atlas(cells, 12, 5, 144, 144, f"{st.ATLAS_DIR}/atlas_bosses.png", rgba=True)
    print("Packed atlas_bosses.png (1728x720)")

    st.clear_scene()
    st.setup_gothic_lighting(target=(0, 0, 1.4), rim_color=(1.0, 0.18, 0.24), awakened=True)
    for idx, spec in enumerate(BOSS_SPECS):
        rig = build_boss(idx, spec)
        rig["root"].location = Vector(((idx % 5 - 2.0) * 4.2, (idx // 5 - 1.0) * 4.5, 0.0))
    bpy.ops.wm.save_as_mainfile(filepath=f"{st.BLEND_DIR}/v3_bosses.blend")
    print("Saved v3_bosses.blend")


if __name__ == "__main__":
    main()
