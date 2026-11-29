import os
import sys
import json
import shutil

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts_v3"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio_v3 as st

EXPECTED = [
    ("atlas_heroes.png", 384, 1920, True, "10 Heroes (5 Races x 2 Jobs) Normal+Awakened x 4 frames"),
    ("atlas_portraits.png", 640, 512, False, "20 Hero Portraits (Normal + Awakened)"),
    ("atlas_enemies.png", 1600, 800, True, "50 Unique Horde Monsters x 4 frames"),
    ("atlas_bosses.png", 1728, 720, True, "15 Unique Stage Bosses x 4 frames"),
    ("atlas_vfx.png", 576, 1536, True, "16 Skill & Weapon VFX Animations x 6 frames"),
    ("atlas_props.png", 480, 288, True, "15 Biome 3D Props & Shrines"),
    ("atlas_items.png", 288, 576, True, "12 Spinning 3D Currencies & Pickups x 6 frames"),
    ("tile_0_crypt.png", 256, 256, False, "Seamless 3D Ground Tile: Ashen Crypt"),
    ("tile_1_bloodmoon.png", 256, 256, False, "Seamless 3D Ground Tile: Bloodmoon Courtyard"),
    ("tile_2_cathedral.png", 256, 256, False, "Seamless 3D Ground Tile: Blighted Cathedral"),
    ("tile_3_frostspire.png", 256, 256, False, "Seamless 3D Ground Tile: Frostspire Ruin"),
    ("tile_4_abyss.png", 256, 256, False, "Seamless 3D Ground Tile: Abyssal Sanctum"),
    ("ui_title_diorama.png", 1280, 720, False, "Title Screen 3D Diorama (5 Awakened Races)"),
]


def main():
    manifest = {
        "project": "Crimson Veil 2.5D",
        "source": "100% Blender 5.3 Procedural Stylized 3D + Ink Outline + AO Cavity",
        "atlases": [],
    }
    fails = []
    for fn, ew, eh, ra, desc in EXPECTED:
        p = f"{st.ATLAS_DIR}/{fn}"
        ok, info = st.qa_check_png(p, ew, eh, require_alpha=ra)
        manifest["atlases"].append({
            "file": fn, "description": desc, "width": ew, "height": eh,
            "qa": info, "technical_checks_passed": ok,
        })
        if not ok:
            fails.append((fn, info))
    with open(f"{st.ATLAS_DIR}/manifest_v3.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"V3 Blender Atlas QA: {len(EXPECTED)} files -> {len(fails)} failures")
    for fn, inf in fails:
        print(f"  FAIL: {fn} -> {inf}")
    # Copy key showcase images to Artifact dir
    for fn in ("ui_title_diorama.png", "atlas_portraits.png", "atlas_bosses.png", "atlas_vfx.png"):
        src = f"{st.ATLAS_DIR}/{fn}"
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(st.ARTIFACT_DIR, f"v3_{fn}"))
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
