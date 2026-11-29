import os
import sys
import glob
import json
import math
import shutil
from collections import deque
import numpy as np

SCRIPT_DIR = "C:/Users/User/.gemini/antigravity/scratch/crimson-veil/blender_assets/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import studio as st

ARTIFACT_DIR = "C:/Users/User/.gemini/antigravity/brain/397a4db7-c17a-4432-9c23-45a561222e42"
RAW_V2_DIR = f"{st.PROJECT_ROOT}/assets/raw_v2"
os.makedirs(RAW_V2_DIR, exist_ok=True)


def find_raw(prefix):
    matches = sorted(glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}*.jpg")) + glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}*.png")))
    if not matches:
        raise FileNotFoundError(f"Missing generated raw asset for prefix: {prefix}")
    return matches[-1]


def bilinear_resize(arr, new_w, new_h):
    h, w, c = arr.shape
    if w == new_w and h == new_h:
        return arr.copy()
    # Area-friendly supersample if shrinking > 2x
    if w >= new_w * 2 and h >= new_h * 2:
        fy = max(1, h // (new_h * 2))
        fx = max(1, w // (new_w * 2))
        if fy > 1 or fx > 1:
            hh = (h // fy) * fy
            ww = (w // fx) * fx
            arr = arr[:hh, :ww].reshape(hh // fy, fy, ww // fx, fx, c).mean(axis=(1, 3))
            h, w, c = arr.shape
    ys = np.linspace(0, h - 1, new_h)
    xs = np.linspace(0, w - 1, new_w)
    y0 = np.floor(ys).astype(np.int32)
    x0 = np.floor(xs).astype(np.int32)
    y1 = np.minimum(y0 + 1, h - 1)
    x1 = np.minimum(x0 + 1, w - 1)
    wy = (ys - y0)[:, None, None]
    wx = (xs - x0)[None, :, None]
    top = arr[y0[:, None], x0[None, :]] * (1.0 - wx) + arr[y0[:, None], x1[None, :]] * wx
    bot = arr[y1[:, None], x0[None, :]] * (1.0 - wx) + arr[y1[:, None], x1[None, :]] * wx
    return (top * (1.0 - wy) + bot * wy).astype(np.float32)


def remove_chroma_green(rgb_arr):
    h, w, _ = rgb_arr.shape
    r = rgb_arr[:, :, 0]
    g = rgb_arr[:, :, 1]
    b = rgb_arr[:, :, 2]
    max_rb = np.maximum(r, b)
    green_excess = g - max_rb
    # Strong green candidate mask (for BFS from border so interior green details stay opaque)
    is_green = (g > 0.36) & (green_excess > 0.12)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_green[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_green[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_green[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_green[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_green[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0.0, 1.0).astype(np.float32)
    out = rgb_arr.copy()
    out[:, :, 3] = alpha

    # Soften 1px fringe around background and suppress green spill on boundary pixels
    pad = np.pad(visited, 1, mode="constant", constant_values=True)
    near_bg = (~visited) & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
    spill = near_bg & (green_excess > 0.02)
    out[spill, 1] = np.minimum(out[spill, 1], max_rb[spill])
    soft_edge = near_bg & (green_excess > 0.07)
    out[soft_edge, 3] = np.clip(1.0 - (green_excess[soft_edge] - 0.07) * 5.0, 0.0, 1.0)
    return out


def fit_sprite_to_canvas(rgba, target_w, target_h, bottom_align=True, margin=0.06):
    mask = rgba[:, :, 3] > 0.15
    ys, xs = np.where(mask)
    if len(ys) < 16:
        return bilinear_resize(rgba, target_w, target_h)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    cropped = rgba[y0:y1, x0:x1, :]
    ch, cw = cropped.shape[0], cropped.shape[1]
    avail_w = int(target_w * (1.0 - 2 * margin))
    avail_h = int(target_h * (1.0 - 2 * margin))
    scale = min(avail_w / max(1, cw), avail_h / max(1, ch))
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = bilinear_resize(cropped, nw, nh)
    canvas = np.zeros((target_h, target_w, 4), dtype=np.float32)
    ox = (target_w - nw) // 2
    oy = (target_h - int(target_h * margin) - nh) if bottom_align else (target_h - nh) // 2
    oy = max(0, min(target_h - nh, oy))
    canvas[oy:oy + nh, ox:ox + nw, :] = resized
    return canvas


def extract_chroma_grid(raw_path, cols, rows, names, target_w, target_h, bottom_align=True):
    arr = st.load_rgba(raw_path)
    h, w, _ = arr.shape
    cw, ch = w / cols, h / rows
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= len(names):
                break
            x0, x1 = int(round(c * cw)), int(round((c + 1) * cw))
            y0, y1 = int(round(r * ch)), int(round((r + 1) * ch))
            cell = arr[y0:y1, x0:x1, :]
            clean = remove_chroma_green(cell)
            fitted = fit_sprite_to_canvas(clean, target_w, target_h, bottom_align=bottom_align)
            out_path = f"{st.RENDER_DIR}/{names[idx]}"
            st.save_rgba(fitted, out_path, rgba=True)
            print(f"Extracted {names[idx]} ({target_w}x{target_h})")
            idx += 1


def extract_portraits(raw_path):
    arr = st.load_rgba(raw_path)
    h, w, _ = arr.shape
    names = [
        "portrait_grul.png", "portrait_nyx.png", "portrait_zyrak.png",
        "portrait_grul_awakened.png", "portrait_nyx_awakened.png", "portrait_zyrak_awakened.png",
    ]
    cw, ch = w / 3.0, h / 2.0
    idx = 0
    for r in range(2):
        for c in range(3):
            x0 = int(round(c * cw + cw * 0.03))
            x1 = int(round((c + 1) * cw - cw * 0.03))
            y0 = int(round(r * ch + ch * 0.03))
            y1 = int(round((r + 1) * ch - ch * 0.03))
            cell = arr[y0:y1, x0:x1, :]
            resized = bilinear_resize(cell, 256, 256)
            resized[:, :, 3] = 1.0
            st.save_rgba(resized, f"{st.RENDER_DIR}/{names[idx]}", rgba=False)
            print(f"Extracted {names[idx]} (256x256)")
            idx += 1


def extract_vfx_strip(raw_path, out_name, frame_size=128):
    arr = st.load_rgba(raw_path)
    h, w, _ = arr.shape
    fw = w / 4.0
    frames = []
    for i in range(4):
        x0, x1 = int(round(i * fw)), int(round((i + 1) * fw))
        cell = arr[:, x0:x1, :].copy()
        rgb = cell[:, :, :3]
        lum = np.max(rgb, axis=2)
        alpha = np.clip((lum - 0.05) / 0.62, 0.0, 1.0)
        # Gentle un-premultiply so glowing colors stay vivid
        safe_a = np.maximum(alpha[:, :, None], 0.12)
        boosted = np.clip(rgb / np.power(safe_a, 0.55), 0.0, 1.0)
        rgba = np.concatenate([boosted, alpha[:, :, None]], axis=2)
        fitted = fit_sprite_to_canvas(rgba, frame_size, frame_size, bottom_align=False, margin=0.05)
        frames.append(fitted)
    sheet = np.concatenate(frames, axis=1)
    st.save_rgba(sheet, f"{st.RENDER_DIR}/{out_name}", rgba=True)
    print(f"Extracted VFX {out_name} ({frame_size*4}x{frame_size})")


def make_seamless_tile(tile_arr, blend_frac=0.10):
    h, w, c = tile_arr.shape
    out = tile_arr.copy()
    bw = max(4, int(w * blend_frac))
    bh = max(4, int(h * blend_frac))
    # Horizontal periodic edge blend
    t = np.linspace(0.0, 1.0, bw)[None, :, None]
    left = out[:, :bw, :].copy()
    right = out[:, -bw:, :].copy()
    out[:, :bw, :] = left * t + right * (1.0 - t)
    out[:, -bw:, :] = right * (1.0 - t) + left * t
    # Vertical periodic edge blend
    tv = np.linspace(0.0, 1.0, bh)[:, None, None]
    top = out[:bh, :, :].copy()
    bot = out[-bh:, :, :].copy()
    out[:bh, :, :] = top * tv + bot * (1.0 - tv)
    out[-bh:, :, :] = bot * (1.0 - tv) + top * tv
    out[:, :, 3] = 1.0
    return out


def extract_tiles(raw_path):
    arr = st.load_rgba(raw_path)
    h, w, _ = arr.shape
    names = [
        "tile_ashen_crypt.png",
        "tile_bloodmoon_courtyard.png",
        "tile_blighted_cathedral.png",
        "tile_abyssal_sanctum.png",
    ]
    cw, ch = w / 2.0, h / 2.0
    idx = 0
    for r in range(2):
        for c in range(2):
            x0 = int(round(c * cw + cw * 0.03))
            x1 = int(round((c + 1) * cw - cw * 0.03))
            y0 = int(round(r * ch + ch * 0.03))
            y1 = int(round((r + 1) * ch - ch * 0.03))
            cell = bilinear_resize(arr[y0:y1, x0:x1, :], 256, 256)
            seamless = make_seamless_tile(cell, 0.10)
            st.save_rgba(seamless, f"{st.RENDER_DIR}/{names[idx]}", rgba=False)
            print(f"Extracted seamless {names[idx]} (256x256)")
            idx += 1


def build_vfx_showcase(vfx_names, out_path):
    # Stack all 6 VFX 4-frame strips cleanly over a dark gothic dungeon slate backdrop
    rows = len(vfx_names)
    cell = 150
    pad = 12
    total_w = 4 * cell + 5 * pad
    total_h = rows * cell + (rows + 1) * pad
    canvas = np.zeros((total_h, total_w, 4), dtype=np.float32)
    canvas[:, :, :3] = (0.04, 0.038, 0.06)
    canvas[:, :, 3] = 1.0
    for r, name in enumerate(vfx_names):
        arr = st.load_rgba(f"{st.RENDER_DIR}/{name}")
        fw = arr.shape[1] // 4
        for c in range(4):
            frame = arr[:, c * fw:(c + 1) * fw, :]
            resized = bilinear_resize(frame, cell - 8, cell - 8)
            y0 = pad + r * (cell + pad)
            x0 = pad + c * (cell + pad)
            bg = np.zeros((cell, cell, 4), dtype=np.float32)
            bg[:, :, :3] = (0.08, 0.075, 0.11)
            bg[:, :, 3] = 1.0
            bg[:2, :, :3] = (0.35, 0.16, 0.24)
            bg[-2:, :, :3] = (0.35, 0.16, 0.24)
            bg[:, :2, :3] = (0.35, 0.16, 0.24)
            bg[:, -2:, :3] = (0.35, 0.16, 0.24)
            bg[4:cell - 4, 4:cell - 4, :] = st.alpha_composite(bg[4:cell - 4, 4:cell - 4, :], resized)
            canvas[y0:y0 + cell, x0:x0 + cell, :] = bg
    st.save_rgba(canvas, out_path, rgba=False)


def main():
    # 1. Heroes Normal & Awakened
    extract_chroma_grid(find_raw("raw_heroes_normal"), 3, 1, ["hero_grul.png", "hero_nyx.png", "hero_zyrak.png"], 128, 128, True)
    extract_chroma_grid(find_raw("raw_heroes_awakened"), 3, 1, ["hero_grul_awakened.png", "hero_nyx_awakened.png", "hero_zyrak_awakened.png"], 128, 128, True)
    extract_portraits(find_raw("raw_hero_portraits"))

    # 2. Title Key Art
    tk = bilinear_resize(st.load_rgba(find_raw("raw_title_keyart")), 1280, 720)
    tk[:, :, 3] = 1.0
    st.save_rgba(tk, f"{st.RENDER_DIR}/ui_title_diorama.png", rgba=False)
    print("Extracted ui_title_diorama.png (1280x720)")

    # 3. 6 Multi-Frame Skill VFX Strips
    vfx_specs = [
        ("raw_vfx_blood_cleave", "vfx_blood_cleave.png", 128),
        ("raw_vfx_arcane_nova", "vfx_arcane_nova.png", 128),
        ("raw_vfx_phantom_slash", "vfx_phantom_slash.png", 128),
        ("raw_vfx_chain_lightning", "vfx_chain_lightning.png", 128),
        ("raw_vfx_hellfire_meteor", "vfx_hellfire_meteor.png", 128),
        ("raw_vfx_awakening_burst", "vfx_awakening_burst.png", 192),
    ]
    for pref, out_n, sz in vfx_specs:
        extract_vfx_strip(find_raw(pref), out_n, sz)

    # 4. 6 Unique Monsters & 4 Bosses
    extract_chroma_grid(
        find_raw("raw_monsters_grid"), 3, 2,
        ["enemy_bone_hound.png", "enemy_blood_imp.png", "enemy_rat_cultist.png", "enemy_wraith_crossbow.png", "enemy_bile_brute.png", "enemy_executioner.png"],
        128, 128, True,
    )
    extract_chroma_grid(
        find_raw("raw_bosses_grid"), 2, 2,
        ["boss_bone_warden.png", "boss_crimson_countess.png", "boss_plague_archbishop.png", "boss_hollow_sovereign.png"],
        192, 192, True,
    )

    # 5. Seamless Ground Tiles (keep Blender 5.3 3D props & 6-frame spinning currencies/items!)
    extract_tiles(find_raw("raw_tiles_grid"))

    # 6. Automated QA & Manifest
    expected = [
        ("hero_grul.png", 128, 128, 1, True), ("hero_grul_awakened.png", 128, 128, 1, True),
        ("hero_nyx.png", 128, 128, 1, True), ("hero_nyx_awakened.png", 128, 128, 1, True),
        ("hero_zyrak.png", 128, 128, 1, True), ("hero_zyrak_awakened.png", 128, 128, 1, True),
        ("portrait_grul.png", 256, 256, 1, False), ("portrait_grul_awakened.png", 256, 256, 1, False),
        ("portrait_nyx.png", 256, 256, 1, False), ("portrait_nyx_awakened.png", 256, 256, 1, False),
        ("portrait_zyrak.png", 256, 256, 1, False), ("portrait_zyrak_awakened.png", 256, 256, 1, False),
        ("vfx_blood_cleave.png", 512, 128, 4, True), ("vfx_arcane_nova.png", 512, 128, 4, True),
        ("vfx_phantom_slash.png", 512, 128, 4, True), ("vfx_chain_lightning.png", 512, 128, 4, True),
        ("vfx_hellfire_meteor.png", 512, 128, 4, True), ("vfx_awakening_burst.png", 768, 192, 4, True),
        ("enemy_bone_hound.png", 128, 128, 1, True), ("enemy_blood_imp.png", 128, 128, 1, True),
        ("enemy_rat_cultist.png", 128, 128, 1, True), ("enemy_wraith_crossbow.png", 128, 128, 1, True),
        ("enemy_bile_brute.png", 128, 128, 1, True), ("enemy_executioner.png", 128, 128, 1, True),
        ("boss_bone_warden.png", 192, 192, 1, True), ("boss_crimson_countess.png", 192, 192, 1, True),
        ("boss_plague_archbishop.png", 192, 192, 1, True), ("boss_hollow_sovereign.png", 192, 192, 1, True),
        ("tile_ashen_crypt.png", 256, 256, 1, False), ("tile_bloodmoon_courtyard.png", 256, 256, 1, False),
        ("tile_blighted_cathedral.png", 256, 256, 1, False), ("tile_abyssal_sanctum.png", 256, 256, 1, False),
        ("prop_blood_shrine.png", 96, 96, 1, True), ("prop_candelabra.png", 96, 96, 1, True),
        ("prop_cursed_chest.png", 96, 96, 1, True), ("item_exp_small.png", 288, 48, 6, True),
        ("item_exp_medium.png", 288, 48, 6, True), ("item_exp_large.png", 288, 48, 6, True),
        ("curr_gold.png", 288, 48, 6, True), ("curr_soul_shard.png", 288, 48, 6, True),
        ("curr_crimson_core.png", 288, 48, 6, True), ("curr_astral_essence.png", 288, 48, 6, True),
        ("item_heal.png", 288, 48, 6, True), ("item_magnet.png", 288, 48, 6, True),
        ("item_bomb.png", 288, 48, 6, True),
        ("ui_title_diorama.png", 1280, 720, 1, False),
    ]
    manifest = {"project": "Crimson Veil V2", "pipeline": "Painterly Dark Gothic + Luminous VFX + Deterministic Alpha", "assets": []}
    fails = []
    for fn, ew, eh, fr, ra in expected:
        ok, info = st.qa_check_png(f"{st.RENDER_DIR}/{fn}", ew, eh, require_alpha=ra)
        manifest["assets"].append({"file": fn, "width": ew, "height": eh, "frames": fr, "qa": info, "technical_checks_passed": ok})
        if not ok:
            fails.append((fn, info))
    with open(f"{st.RENDER_DIR}/asset-manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"V2 QA checked {len(expected)} assets -> {len(fails)} failures")
    for fn, inf in fails:
        print(f"  FAIL: {fn} -> {inf}")

    # 7. Build 4 Visual Contact Sheets & copy to Artifact dir
    st.build_contact_sheet(
        [
            f"{st.RENDER_DIR}/hero_grul.png", f"{st.RENDER_DIR}/hero_grul_awakened.png",
            f"{st.RENDER_DIR}/hero_nyx.png", f"{st.RENDER_DIR}/hero_nyx_awakened.png",
            f"{st.RENDER_DIR}/hero_zyrak.png", f"{st.RENDER_DIR}/hero_zyrak_awakened.png",
            f"{st.RENDER_DIR}/portrait_grul.png", f"{st.RENDER_DIR}/portrait_grul_awakened.png",
            f"{st.RENDER_DIR}/portrait_nyx.png", f"{st.RENDER_DIR}/portrait_nyx_awakened.png",
            f"{st.RENDER_DIR}/portrait_zyrak.png", f"{st.RENDER_DIR}/portrait_zyrak_awakened.png",
        ],
        f"{st.PREVIEW_DIR}/preview_v2_heroes.png",
        cols=6, cell_w=200, cell_h=200, pad=12,
    )
    build_vfx_showcase(
        ["vfx_blood_cleave.png", "vfx_arcane_nova.png", "vfx_phantom_slash.png", "vfx_chain_lightning.png", "vfx_hellfire_meteor.png", "vfx_awakening_burst.png"],
        f"{st.PREVIEW_DIR}/preview_v2_skills_vfx.png",
    )
    st.build_contact_sheet(
        [
            f"{st.RENDER_DIR}/enemy_bone_hound.png", f"{st.RENDER_DIR}/enemy_blood_imp.png",
            f"{st.RENDER_DIR}/enemy_rat_cultist.png", f"{st.RENDER_DIR}/enemy_wraith_crossbow.png",
            f"{st.RENDER_DIR}/enemy_bile_brute.png", f"{st.RENDER_DIR}/enemy_executioner.png",
            f"{st.RENDER_DIR}/boss_bone_warden.png", f"{st.RENDER_DIR}/boss_crimson_countess.png",
            f"{st.RENDER_DIR}/boss_plague_archbishop.png", f"{st.RENDER_DIR}/boss_hollow_sovereign.png",
        ],
        f"{st.PREVIEW_DIR}/preview_v2_enemies_bosses.png",
        cols=5, cell_w=210, cell_h=210, pad=12,
    )
    tiled = []
    for tname in ("tile_ashen_crypt", "tile_bloodmoon_courtyard", "tile_blighted_cathedral", "tile_abyssal_sanctum"):
        a = st.load_rgba(f"{st.RENDER_DIR}/{tname}.png")
        t2 = np.concatenate([np.concatenate([a, a], axis=1), np.concatenate([a, a], axis=1)], axis=0)
        tp = f"{st.TMP_DIR}/{tname}_v2_2x2.png"
        st.save_rgba(t2, tp, rgba=False)
        tiled.append(tp)
    st.build_contact_sheet(
        tiled + [
            f"{st.RENDER_DIR}/prop_blood_shrine.png", f"{st.RENDER_DIR}/prop_candelabra.png",
            f"{st.RENDER_DIR}/prop_cursed_chest.png", f"{st.RENDER_DIR}/item_exp_small.png",
            f"{st.RENDER_DIR}/item_exp_medium.png", f"{st.RENDER_DIR}/item_exp_large.png",
            f"{st.RENDER_DIR}/curr_gold.png", f"{st.RENDER_DIR}/curr_soul_shard.png",
            f"{st.RENDER_DIR}/curr_crimson_core.png", f"{st.RENDER_DIR}/curr_astral_essence.png",
            f"{st.RENDER_DIR}/item_heal.png", f"{st.RENDER_DIR}/item_magnet.png",
            f"{st.RENDER_DIR}/item_bomb.png",
        ],
        f"{st.PREVIEW_DIR}/preview_v2_world_items.png",
        cols=6, cell_w=190, cell_h=190, pad=12,
        crop_first_frame_cols=[1, 1, 1, 1, 1, 1, 1, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6],
    )

    for src in (
        f"{st.PREVIEW_DIR}/preview_v2_heroes.png",
        f"{st.PREVIEW_DIR}/preview_v2_skills_vfx.png",
        f"{st.PREVIEW_DIR}/preview_v2_enemies_bosses.png",
        f"{st.PREVIEW_DIR}/preview_v2_world_items.png",
        f"{st.RENDER_DIR}/ui_title_diorama.png",
    ):
        shutil.copy2(src, os.path.join(ARTIFACT_DIR, os.path.basename(src)))
    print("Built all 4 V2 contact sheets & copied to artifact dir.")


if __name__ == "__main__":
    main()
