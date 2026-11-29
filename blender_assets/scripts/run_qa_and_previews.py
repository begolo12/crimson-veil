import os
import sys
import json
import shutil
import numpy as np

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio as st

ARTIFACT_DIR = "C:/Users/User/.gemini/antigravity/brain/397a4db7-c17a-4432-9c23-45a561222e42"

EXPECTED_ASSETS = [
    # Heroes (6 sprites + 6 portraits)
    ("hero_vaelor.png", 384, 96, 4, True, "hero_sprite"),
    ("hero_vaelor_awakened.png", 384, 96, 4, True, "hero_sprite_awakened"),
    ("hero_seraphina.png", 384, 96, 4, True, "hero_sprite"),
    ("hero_seraphina_awakened.png", 384, 96, 4, True, "hero_sprite_awakened"),
    ("hero_kael.png", 384, 96, 4, True, "hero_sprite"),
    ("hero_kael_awakened.png", 384, 96, 4, True, "hero_sprite_awakened"),
    ("portrait_vaelor.png", 256, 256, 1, False, "hero_portrait"),
    ("portrait_vaelor_awakened.png", 256, 256, 1, False, "hero_portrait_awakened"),
    ("portrait_seraphina.png", 256, 256, 1, False, "hero_portrait"),
    ("portrait_seraphina_awakened.png", 256, 256, 1, False, "hero_portrait_awakened"),
    ("portrait_kael.png", 256, 256, 1, False, "hero_portrait"),
    ("portrait_kael_awakened.png", 256, 256, 1, False, "hero_portrait_awakened"),
    # Horde Enemies (6)
    ("enemy_skeleton.png", 256, 64, 4, True, "enemy_sprite"),
    ("enemy_bat.png", 256, 64, 4, True, "enemy_sprite"),
    ("enemy_cultist.png", 256, 64, 4, True, "enemy_sprite"),
    ("enemy_bone_archer.png", 256, 64, 4, True, "enemy_sprite"),
    ("enemy_plague_ghoul.png", 320, 80, 4, True, "enemy_sprite"),
    ("enemy_abyssal_knight.png", 384, 96, 4, True, "enemy_sprite"),
    # Bosses (4)
    ("boss_bone_warden.png", 640, 160, 4, True, "boss_sprite"),
    ("boss_crimson_countess.png", 640, 160, 4, True, "boss_sprite"),
    ("boss_plague_archbishop.png", 640, 160, 4, True, "boss_sprite"),
    ("boss_hollow_sovereign.png", 640, 160, 4, True, "boss_sprite"),
    # Seamless Ground Tiles (4)
    ("tile_ashen_crypt.png", 256, 256, 1, False, "ground_tile"),
    ("tile_bloodmoon_courtyard.png", 256, 256, 1, False, "ground_tile"),
    ("tile_blighted_cathedral.png", 256, 256, 1, False, "ground_tile"),
    ("tile_abyssal_sanctum.png", 256, 256, 1, False, "ground_tile"),
    # Arena Props (3)
    ("prop_blood_shrine.png", 96, 96, 1, True, "arena_prop"),
    ("prop_candelabra.png", 96, 96, 1, True, "arena_prop"),
    ("prop_cursed_chest.png", 96, 96, 1, True, "arena_prop"),
    # Spinning Currencies & Pickups (10)
    ("item_exp_small.png", 288, 48, 6, True, "pickup_spin"),
    ("item_exp_medium.png", 288, 48, 6, True, "pickup_spin"),
    ("item_exp_large.png", 288, 48, 6, True, "pickup_spin"),
    ("curr_gold.png", 288, 48, 6, True, "currency_spin"),
    ("curr_soul_shard.png", 288, 48, 6, True, "currency_spin"),
    ("curr_crimson_core.png", 288, 48, 6, True, "currency_spin"),
    ("curr_astral_essence.png", 288, 48, 6, True, "currency_spin"),
    ("item_heal.png", 288, 48, 6, True, "pickup_spin"),
    ("item_magnet.png", 288, 48, 6, True, "pickup_spin"),
    ("item_bomb.png", 288, 48, 6, True, "pickup_spin"),
    # Title Diorama (1)
    ("ui_title_diorama.png", 1280, 720, 1, False, "title_diorama"),
]


def run_qa_and_build_previews():
    manifest = {
        "project": "Crimson Veil",
        "pipeline": "Blender 5.3 Pre-Rendered 3D Dark Gothic Top-Down",
        "license": "Original procedural 3D assets generated for Crimson Veil",
        "assets": [],
    }
    failures = []
    for fname, ew, eh, frames, req_alpha, role in EXPECTED_ASSETS:
        full_path = f"{st.RENDER_DIR}/{fname}"
        ok, info = st.qa_check_png(full_path, ew, eh, require_alpha=req_alpha)
        manifest["assets"].append({
            "file": fname,
            "role": role,
            "width": ew,
            "height": eh,
            "frames": frames,
            "require_alpha": req_alpha,
            "qa": info,
            "technical_checks_passed": ok,
        })
        if not ok:
            failures.append((fname, info))

    manifest_path = f"{st.RENDER_DIR}/asset-manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"QA checked {len(EXPECTED_ASSETS)} assets -> {len(failures)} failures")
    for fn, inf in failures:
        print(f"  FAIL: {fn} -> {inf}")

    # Build 3 Contact Sheets
    heroes_imgs = [
        f"{st.RENDER_DIR}/hero_vaelor.png",
        f"{st.RENDER_DIR}/hero_vaelor_awakened.png",
        f"{st.RENDER_DIR}/hero_seraphina.png",
        f"{st.RENDER_DIR}/hero_seraphina_awakened.png",
        f"{st.RENDER_DIR}/hero_kael.png",
        f"{st.RENDER_DIR}/hero_kael_awakened.png",
        f"{st.RENDER_DIR}/portrait_vaelor.png",
        f"{st.RENDER_DIR}/portrait_vaelor_awakened.png",
        f"{st.RENDER_DIR}/portrait_seraphina.png",
        f"{st.RENDER_DIR}/portrait_seraphina_awakened.png",
        f"{st.RENDER_DIR}/portrait_kael.png",
        f"{st.RENDER_DIR}/portrait_kael_awakened.png",
    ]
    st.build_contact_sheet(
        heroes_imgs,
        f"{st.PREVIEW_DIR}/preview_heroes_portraits.png",
        cols=6,
        cell_w=200,
        cell_h=200,
        pad=12,
        crop_first_frame_cols=[4, 4, 4, 4, 4, 4, 1, 1, 1, 1, 1, 1],
    )

    enemies_imgs = [
        f"{st.RENDER_DIR}/enemy_skeleton.png",
        f"{st.RENDER_DIR}/enemy_bat.png",
        f"{st.RENDER_DIR}/enemy_cultist.png",
        f"{st.RENDER_DIR}/enemy_bone_archer.png",
        f"{st.RENDER_DIR}/enemy_plague_ghoul.png",
        f"{st.RENDER_DIR}/enemy_abyssal_knight.png",
        f"{st.RENDER_DIR}/boss_bone_warden.png",
        f"{st.RENDER_DIR}/boss_crimson_countess.png",
        f"{st.RENDER_DIR}/boss_plague_archbishop.png",
        f"{st.RENDER_DIR}/boss_hollow_sovereign.png",
    ]
    st.build_contact_sheet(
        enemies_imgs,
        f"{st.PREVIEW_DIR}/preview_enemies_bosses.png",
        cols=5,
        cell_w=210,
        cell_h=210,
        pad=12,
        crop_first_frame_cols=[4] * 10,
    )

    # For ground tiles, create 2x2 seamless preview tiles first
    tiled_paths = []
    for tname in ("tile_ashen_crypt", "tile_bloodmoon_courtyard", "tile_blighted_cathedral", "tile_abyssal_sanctum"):
        arr = st.load_rgba(f"{st.RENDER_DIR}/{tname}.png")
        tiled = np.concatenate([np.concatenate([arr, arr], axis=1), np.concatenate([arr, arr], axis=1)], axis=0)
        tp = f"{st.TMP_DIR}/{tname}_2x2.png"
        st.save_rgba(tiled, tp, rgba=False)
        tiled_paths.append(tp)

    world_imgs = tiled_paths + [
        f"{st.RENDER_DIR}/prop_blood_shrine.png",
        f"{st.RENDER_DIR}/prop_candelabra.png",
        f"{st.RENDER_DIR}/prop_cursed_chest.png",
        f"{st.RENDER_DIR}/item_exp_small.png",
        f"{st.RENDER_DIR}/item_exp_medium.png",
        f"{st.RENDER_DIR}/item_exp_large.png",
        f"{st.RENDER_DIR}/curr_gold.png",
        f"{st.RENDER_DIR}/curr_soul_shard.png",
        f"{st.RENDER_DIR}/curr_crimson_core.png",
        f"{st.RENDER_DIR}/curr_astral_essence.png",
        f"{st.RENDER_DIR}/item_heal.png",
        f"{st.RENDER_DIR}/item_magnet.png",
        f"{st.RENDER_DIR}/item_bomb.png",
    ]
    st.build_contact_sheet(
        world_imgs,
        f"{st.PREVIEW_DIR}/preview_world_items.png",
        cols=6,
        cell_w=190,
        cell_h=190,
        pad=12,
        crop_first_frame_cols=[1, 1, 1, 1, 1, 1, 1, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6],
    )

    # Copy previews + title diorama to Artifact dir for embedding in asset_showcase.md
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    for src in (
        f"{st.PREVIEW_DIR}/preview_heroes_portraits.png",
        f"{st.PREVIEW_DIR}/preview_enemies_bosses.png",
        f"{st.PREVIEW_DIR}/preview_world_items.png",
        f"{st.RENDER_DIR}/ui_title_diorama.png",
    ):
        shutil.copy2(src, os.path.join(ARTIFACT_DIR, os.path.basename(src)))
    print("Built 3 contact sheets & copied showcase images to artifact dir.")


if __name__ == "__main__":
    run_qa_and_build_previews()
