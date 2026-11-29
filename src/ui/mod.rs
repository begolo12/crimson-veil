use crate::assets::GameAssets;
use crate::data::characters::{awakening_upgrade_cost, HEROES};
use crate::data::enemies::{BOSSES, MONSTERS};
use crate::data::meta::{bounty_completed, BOUNTIES, RELICS};
use crate::data::skill_tree::{can_upgrade_node, node_cost, total_refund, SKILL_NODES};
use crate::data::stages::{ENDLESS_BOONS, REALMS};
use crate::data::weapons::{PASSIVES, WEAPONS};
use crate::game::{RunState, UpgradeChoice, ARENA_HALF};
use crate::render2d::world_to_screen;
use crate::save::{Currencies, SaveProfile};
use macroquad::prelude::*;

pub const BORDER_CRIMSON: Color = Color::new(0.72, 0.16, 0.24, 1.0);
pub const BORDER_GOLD: Color = Color::new(0.92, 0.72, 0.26, 1.0);
pub const TEXT_MUTED: Color = Color::new(0.76, 0.74, 0.82, 1.0);

pub fn draw_text_shadow(text: &str, x: f32, y: f32, size: f32, color: Color) {
    draw_text(text, x + 1.5, y + 1.5, size, Color::new(0.0, 0.0, 0.0, 0.85));
    draw_text(text, x, y, size, color);
}

pub fn draw_panel(assets: &GameAssets, x: f32, y: f32, w: f32, h: f32, tint: Color) {
    draw_rectangle(x + 4.0, y + 4.0, w, h, Color::new(0.0, 0.0, 0.0, 0.45));
    draw_texture_ex(
        &assets.ui_panel_frame,
        x,
        y,
        Color::new(0.92 + tint.r * 0.08, 0.92 + tint.g * 0.08, 0.92 + tint.b * 0.08, 0.96),
        DrawTextureParams { dest_size: Some(vec2(w, h)), ..Default::default() },
    );
}

pub fn draw_portrait_framed(assets: &GameAssets, hero_id: usize, awakened: bool, x: f32, y: f32, size: f32) {
    let pad = size * 0.11;
    let inner = size - pad * 2.0;
    draw_rectangle(x + pad, y + pad, inner, inner, Color::new(0.05, 0.04, 0.08, 1.0));
    let prect = assets.portrait_rect(hero_id, awakened);
    draw_texture_ex(
        &assets.portraits,
        x + pad,
        y + pad,
        WHITE,
        DrawTextureParams { dest_size: Some(vec2(inner, inner)), source: Some(prect), ..Default::default() },
    );
    draw_texture_ex(
        &assets.ui_portrait_frame,
        x,
        y,
        if awakened { Color::new(1.0, 0.94, 0.78, 1.0) } else { WHITE },
        DrawTextureParams { dest_size: Some(vec2(size, size)), ..Default::default() },
    );
}

pub fn ui_button(assets: &GameAssets, x: f32, y: f32, w: f32, h: f32, label: &str, active: bool) -> bool {
    let (mx, my) = mouse_position();
    let hover = mx >= x && mx <= x + w && my >= y && my <= y + h;
    let tex = if active || hover { &assets.ui_btn_active } else { &assets.ui_btn_normal };
    let tint = if hover && !active { Color::new(1.0, 0.95, 0.88, 1.0) } else { WHITE };
    draw_texture_ex(tex, x, y, tint, DrawTextureParams { dest_size: Some(vec2(w, h)), ..Default::default() });
    let mut fsize = 19.0f32;
    let mut tw = measure_text(label, None, fsize as u16, 1.0).width;
    if tw > w - 30.0 {
        fsize = 15.0;
        tw = measure_text(label, None, fsize as u16, 1.0).width;
    }
    draw_text_shadow(label, x + (w - tw) * 0.5, y + h * 0.5 + fsize * 0.30, fsize, if active { GOLD } else { WHITE });
    hover && is_mouse_button_pressed(MouseButton::Left)
}

pub fn draw_bar_blender(assets: &GameAssets, x: f32, y: f32, w: f32, h: f32, ratio: f32, fill_col: Color, label: &str) {
    let pad_x = 8.0;
    let pad_y = 4.0;
    let iw = (w - pad_x * 2.0).max(1.0);
    let ih = (h - pad_y * 2.0).max(1.0);
    draw_rectangle(x + pad_x, y + pad_y, iw, ih, Color::new(0.06, 0.04, 0.09, 0.95));
    draw_rectangle(x + pad_x, y + pad_y, iw * ratio.clamp(0.0, 1.0), ih, fill_col);
    draw_texture_ex(&assets.ui_bar_frame, x, y, WHITE, DrawTextureParams { dest_size: Some(vec2(w, h)), ..Default::default() });
    let tw = measure_text(label, None, 14, 1.0).width;
    draw_text_shadow(label, x + (w - tw) * 0.5, y + h * 0.5 + 5.0, 14.0, WHITE);
}

pub fn draw_currency_bar(assets: &GameAssets, c: Currencies) {
    let sw = screen_width();
    draw_panel(assets, 16.0, 10.0, sw - 32.0, 44.0, BORDER_CRIMSON);
    draw_text_shadow("CRIMSON VEIL :: GOTHIC 2D", 36.0, 38.0, 20.0, BORDER_GOLD);
    let txt = format!(
        "Gold: {}  |  Soul Shards: {}  |  Crimson Cores: {}  |  Astral: {}",
        c.gold, c.soul_shards, c.crimson_cores, c.astral_essence
    );
    let tw = measure_text(&txt, None, 18, 1.0).width;
    draw_text_shadow(&txt, sw - tw - 36.0, 38.0, 18.0, Color::new(0.96, 0.90, 0.68, 1.0));
}

pub fn fmt_cost(c: Currencies) -> String {
    let mut parts = Vec::new();
    if c.gold > 0 { parts.push(format!("{}G", c.gold)); }
    if c.soul_shards > 0 { parts.push(format!("{}S", c.soul_shards)); }
    if c.crimson_cores > 0 { parts.push(format!("{}C", c.crimson_cores)); }
    if c.astral_essence > 0 { parts.push(format!("{}A", c.astral_essence)); }
    if parts.is_empty() { "FREE".into() } else { parts.join(" ") }
}

pub fn draw_hud(run: &RunState, cam: &Camera2D, assets: &GameAssets, show_dmg: bool) {
    let sw = screen_width();
    let sh = screen_height();

    // Screen-space projected damage numbers
    if show_dmg {
        for d in &run.dmg_nums {
            let sp = world_to_screen(cam, vec2(d.pos.x, d.pos.y - d.y_height * 0.55));
            if sp.x >= 0.0 && sp.x <= sw && sp.y >= 0.0 && sp.y <= sh {
                let sz = if d.crit { 23.0 } else { 17.0 };
                draw_text_shadow(&d.text, sp.x - 10.0, sp.y, sz, d.color);
            }
        }
    }

    // Top-left Ornate Blender Hero Panel + Portrait + HP/Awakening Bars
    draw_panel(assets, 12.0, 12.0, 368.0, 126.0, if run.is_awakened_active() { BORDER_GOLD } else { BORDER_CRIMSON });
    draw_portrait_framed(assets, run.hero_id, run.is_awakened_active(), 22.0, 22.0, 104.0);
    let hdef = &HEROES[run.hero_id];
    let htitle = format!("{} (Lv {})", if run.is_awakened_active() { hdef.awakened_title } else { hdef.name }, run.level);
    draw_text_shadow(&htitle, 134.0, 40.0, 18.0, WHITE);

    let hp_r = (run.hp / run.max_hp).clamp(0.0, 1.0);
    draw_bar_blender(assets, 132.0, 48.0, 232.0, 26.0, hp_r, Color::new(0.84, 0.14, 0.22, 1.0), &format!("HP {}/{}", run.hp as i32, run.max_hp as i32));

    let aw_r = if run.is_awakened_active() { run.awaken_active_timer / run.awaken_max_dur } else { run.awaken_gauge / 100.0 };
    let aw_lbl = if run.awakening_tier == 0 {
        "AWAKEN: Unlock in Sanctuary".to_string()
    } else if run.is_awakened_active() {
        format!("OVERDRIVE {:.1}s", run.awaken_active_timer)
    } else if run.awaken_gauge >= 100.0 {
        "PRESS [SPACE] AWAKEN!".to_string()
    } else {
        format!("AWAKENING {}%", run.awaken_gauge as i32)
    };
    draw_bar_blender(assets, 132.0, 78.0, 232.0, 26.0, aw_r, if run.is_awakened_active() { GOLD } else { Color::new(0.62, 0.22, 0.90, 1.0) }, &aw_lbl);

    let dash_lbl = if run.dash_cd <= 0.0 { "[SHIFT] Dash READY".into() } else { format!("Dash {:.1}s", run.dash_cd) };
    draw_text_shadow(&dash_lbl, 136.0, 124.0, 14.0, TEXT_MUTED);

    // Top-center Timer & Kills
    let mins = (run.elapsed as u32) / 60;
    let secs = (run.elapsed as u32) % 60;
    let t_str = format!("{:02}:{:02}", mins, secs);
    let tw = measure_text(&t_str, None, 34, 1.0).width;
    draw_text_shadow(&t_str, (sw - tw) * 0.5, 42.0, 34.0, WHITE);
    let stat_s = format!("Kills: {}  |  G:{} S:{} C:{} A:{}", run.kills, run.earned.gold, run.earned.soul_shards, run.earned.crimson_cores, run.earned.astral_essence);
    let sw2 = measure_text(&stat_s, None, 16, 1.0).width;
    draw_text_shadow(&stat_s, (sw - sw2) * 0.5, 64.0, 16.0, Color::new(0.95, 0.86, 0.62, 1.0));

    // Top-right Mini-Map Radar
    let mm_sz = 128.0;
    let mm_x = sw - mm_sz - 14.0;
    let mm_y = 14.0;
    draw_panel(assets, mm_x, mm_y, mm_sz, mm_sz, BORDER_CRIMSON);
    let to_mm = |p: Vec2| -> Vec2 {
        vec2(
            mm_x + 12.0 + ((p.x / (ARENA_HALF * 2.0)) + 0.5) * (mm_sz - 24.0),
            mm_y + 12.0 + ((p.y / (ARENA_HALF * 2.0)) + 0.5) * (mm_sz - 24.0),
        )
    };
    for prop in &run.props {
        if !prop.used && (prop.kind == 2 || prop.kind == 3) {
            let mp = to_mm(prop.pos);
            draw_circle(mp.x, mp.y, 3.0, if prop.kind == 2 { RED } else { GOLD });
        }
    }
    for e in &run.enemies {
        if e.is_boss || e.is_elite {
            let mp = to_mm(e.pos);
            draw_circle(mp.x, mp.y, if e.is_boss { 4.5 } else { 2.5 }, if e.is_boss { MAGENTA } else { ORANGE });
        }
    }
    let pm = to_mm(run.player_pos);
    draw_circle(pm.x, pm.y, 3.5, SKYBLUE);

    // Boss HP Bar
    if let Some(boss) = run.enemies.iter().find(|e| e.is_boss) {
        let bd = &BOSSES[boss.kind_id];
        let bw = 480.0;
        let bx = (sw - bw) * 0.5;
        let by = 80.0;
        let btitle = format!("{} - {}{}", bd.name, bd.title, if boss.phase2 { " [PHASE 2]" } else { "" });
        let btw = measure_text(&btitle, None, 17, 1.0).width;
        draw_text_shadow(&btitle, (sw - btw) * 0.5, by, 17.0, GOLD);
        draw_bar_blender(assets, bx, by + 6.0, bw, 28.0, boss.hp / boss.max_hp, Color::new(0.90, 0.12, 0.22, 1.0), &format!("{} / {}", boss.hp as i32, boss.max_hp as i32));
    }

    // Event Banner
    if run.banner_timer > 0.0 {
        let bw = measure_text(&run.banner_text, None, 22, 1.0).width;
        draw_panel(assets, (sw - bw) * 0.5 - 24.0, 134.0, bw + 48.0, 42.0, BORDER_GOLD);
        draw_text_shadow(&run.banner_text, (sw - bw) * 0.5, 161.0, 22.0, GOLD);
    }

    // Bottom Full-Width EXP Bar (safely padded inside viewport) + Weapons strip
    let exp_r = (run.exp / run.exp_next).clamp(0.0, 1.0);
    draw_rectangle(0.0, sh - 18.0, sw, 18.0, Color::new(0.06, 0.06, 0.11, 0.96));
    draw_rectangle(0.0, sh - 16.0, sw * exp_r, 14.0, Color::new(0.22, 0.74, 1.0, 1.0));
    let mut wx = 16.0;
    for w in &run.weapons {
        let wd = &WEAPONS[w.weapon_id];
        let lbl = if w.evolved { format!("[EVO] {}", wd.evo_name) } else { format!("{} Lv{}", wd.name, w.level) };
        let tw = measure_text(&lbl, None, 15, 1.0).width + 20.0;
        draw_panel(assets, wx, sh - 52.0, tw, 28.0, if w.evolved { BORDER_GOLD } else { BORDER_CRIMSON });
        draw_text_shadow(&lbl, wx + 10.0, sh - 33.0, 15.0, if w.evolved { GOLD } else { WHITE });
        wx += tw + 8.0;
    }
}

pub fn draw_level_up_modal(assets: &GameAssets, run: &mut RunState) {
    let sw = screen_width();
    let sh = screen_height();
    draw_rectangle(0.0, 0.0, sw, sh, Color::new(0.0, 0.0, 0.0, 0.74));
    let hdr = format!("LEVEL {} - CHOOSE AN UPGRADE", run.level);
    let htw = measure_text(&hdr, None, 28, 1.0).width;
    draw_text_shadow(&hdr, (sw - htw) * 0.5, sh * 0.18, 28.0, GOLD);
    let cw = 290.0;
    let ch = 260.0;
    let gap = 24.0;
    let start_x = (sw - (cw * 3.0 + gap * 2.0)) * 0.5;
    let y = sh * 0.26;
    let mut picked = None;
    for (i, choice) in run.level_choices.iter().enumerate() {
        let x = start_x + i as f32 * (cw + gap);
        let is_evo = matches!(choice, UpgradeChoice::EvolveWeapon(_));
        let (title, sub, desc) = match choice {
            UpgradeChoice::NewWeapon(id) => (WEAPONS[*id].name.to_string(), "NEW WEAPON".to_string(), format!("Base DMG {} | CD {:.2}s", WEAPONS[*id].base_damage as i32, WEAPONS[*id].base_cooldown)),
            UpgradeChoice::UpgradeWeapon(id) => (WEAPONS[*id].name.to_string(), "WEAPON LEVEL UP".to_string(), "+30% Damage & Faster CD".to_string()),
            UpgradeChoice::EvolveWeapon(id) => (WEAPONS[*id].evo_name.to_string(), "GOLDEN EVOLUTION!".to_string(), "+75% DMG, +35% Area!".to_string()),
            UpgradeChoice::UpgradePassive(id) => (PASSIVES[*id].name.to_string(), format!("PASSIVE Lv {}", run.passives[*id] + 1), PASSIVES[*id].desc.to_string()),
            UpgradeChoice::HealAndGold => ("Blood Chalice".to_string(), "CONSUMABLE".to_string(), "Heal 30% HP & +60 Gold".to_string()),
        };
        draw_panel(assets, x, y, cw, ch, if is_evo { BORDER_GOLD } else { BORDER_CRIMSON });
        draw_text_shadow(&sub, x + 22.0, y + 40.0, 15.0, if is_evo { GOLD } else { Color::new(0.95, 0.45, 0.55, 1.0) });
        draw_text_shadow(&title, x + 22.0, y + 78.0, 22.0, WHITE);
        draw_text_shadow(&desc, x + 22.0, y + 126.0, 15.0, TEXT_MUTED);
        if ui_button(assets, x + 22.0, y + ch - 62.0, cw - 44.0, 44.0, &format!("SELECT [{}]", i + 1), is_evo)
            || (i == 0 && is_key_pressed(KeyCode::Key1))
            || (i == 1 && is_key_pressed(KeyCode::Key2))
            || (i == 2 && is_key_pressed(KeyCode::Key3))
        {
            picked = Some(i);
        }
    }
    if let Some(idx) = picked {
        run.apply_upgrade(idx);
        return;
    }
    let by = y + ch + 22.0;
    if run.rerolls_left > 0 && ui_button(assets, sw * 0.5 - 210.0, by, 190.0, 42.0, &format!("REROLL ({})", run.rerolls_left), false) {
        run.rerolls_left -= 1;
        run.roll_level_choices();
    }
    if ui_button(assets, sw * 0.5 + 20.0, by, 190.0, 42.0, "SKIP (+40 Gold)", false) {
        run.earned.gold += 40;
        if run.pending_level_ups > 0 { run.pending_level_ups -= 1; }
        run.level_choices.clear();
    }
}

pub fn draw_endless_boon_modal(assets: &GameAssets, run: &mut RunState) {
    let sw = screen_width();
    let sh = screen_height();
    draw_rectangle(0.0, 0.0, sw, sh, Color::new(0.0, 0.0, 0.0, 0.78));
    let hdr = "BOSS SLAIN - CHOOSE AN ENDLESS BOON";
    let htw = measure_text(hdr, None, 26, 1.0).width;
    draw_text_shadow(hdr, (sw - htw) * 0.5, sh * 0.20, 26.0, GOLD);
    let cw = 290.0;
    let ch = 224.0;
    let start_x = (sw - (cw * 3.0 + 48.0)) * 0.5;
    let y = sh * 0.30;
    let choices = run.boon_choices.clone();
    for (i, &bid) in choices.iter().enumerate() {
        let b = &ENDLESS_BOONS[bid];
        let x = start_x + i as f32 * (cw + 24.0);
        draw_panel(assets, x, y, cw, ch, if b.is_cursed { MAGENTA } else { BORDER_GOLD });
        draw_text_shadow(if b.is_cursed { "CURSED PACT" } else { "BLESSING" }, x + 22.0, y + 36.0, 15.0, if b.is_cursed { MAGENTA } else { GOLD });
        draw_text_shadow(b.name, x + 22.0, y + 72.0, 21.0, WHITE);
        draw_text_shadow(b.desc, x + 22.0, y + 116.0, 15.0, TEXT_MUTED);
        if ui_button(assets, x + 22.0, y + ch - 58.0, cw - 44.0, 42.0, "ACCEPT", !b.is_cursed) {
            run.apply_endless_boon(bid);
            return;
        }
    }
}

pub fn draw_sanctuary(prof: &mut SaveProfile, assets: &GameAssets, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    draw_currency_bar(assets, prof.currencies);
    draw_text_shadow("CHARACTER SANCTUARY :: 5 RACES x 2 JOBS (10 HEROES & AWAKENING)", 28.0, 80.0, 20.0, GOLD);

    // Left: 10 Hero 2-line Blender Cards (zero text overflow!)
    let lw = 420.0f32;
    let mut y = 94.0;
    let (mx, my) = mouse_position();
    for h in &HEROES {
        let hp = &prof.heroes[h.id];
        let sel = prof.selected_hero == h.id;
        let hov = mx >= 24.0 && mx <= 24.0 + lw && my >= y && my <= y + 50.0;
        let tex = if sel || hov { &assets.ui_btn_active } else { &assets.ui_btn_normal };
        draw_texture_ex(tex, 24.0, y, WHITE, DrawTextureParams { dest_size: Some(vec2(lw, 50.0)), ..Default::default() });
        let tag = if !hp.unlocked { "[LOCKED]".to_string() } else if hp.awakening_tier > 0 { format!("[AWK {}]", hp.awakening_tier) } else { "[READY]".to_string() };
        draw_text_shadow(h.name, 42.0, y + 21.0, 18.0, if sel { GOLD } else { WHITE });
        let tw = measure_text(&tag, None, 14, 1.0).width;
        draw_text_shadow(&tag, 24.0 + lw - tw - 18.0, y + 21.0, 14.0, if !hp.unlocked { RED } else { SKYBLUE });
        draw_text_shadow(&format!("{} | {}", h.job_title, h.race.name()), 42.0, y + 40.0, 14.0, TEXT_MUTED);
        if hov && is_mouse_button_pressed(MouseButton::Left) {
            prof.selected_hero = h.id;
        }
        y += 54.0;
    }

    // Right: Ornate Blender Hero Showcase
    let hid = prof.selected_hero;
    let h = &HEROES[hid];
    let hp = prof.heroes[hid].clone();
    let rx = 464.0;
    let rw = (sw - rx - 24.0).max(400.0);
    draw_panel(assets, rx, 94.0, rw, (sh - 160.0).max(460.0), BORDER_GOLD);

    draw_portrait_framed(assets, hid, false, rx + 26.0, 118.0, 148.0);
    draw_text_shadow("NORMAL", rx + 66.0, 286.0, 15.0, TEXT_MUTED);
    draw_portrait_framed(assets, hid, true, rx + 190.0, 118.0, 148.0);
    draw_text_shadow("AWAKENED", rx + 224.0, 286.0, 15.0, GOLD);

    let tx = rx + 356.0;
    draw_text_shadow(&format!("{} - {}", h.name, h.job_title), tx, 146.0, 23.0, WHITE);
    draw_text_shadow(&format!("Race: {}", h.race.name()), tx, 176.0, 17.0, GOLD);
    draw_text_shadow(&format!("Racial: {}", h.race.racial_passive()), tx, 202.0, 15.0, TEXT_MUTED);
    draw_text_shadow(&format!("Weapon: {}", WEAPONS[h.signature_weapon].name), tx, 228.0, 15.0, SKYBLUE);
    draw_text_shadow(&format!("HP: {} | SPD: {} | ARM: {} | CRIT: {}%", h.base_hp as i32, h.base_speed as i32, h.base_armor as i32, (h.base_crit * 100.0) as i32), tx, 254.0, 15.0, WHITE);

    if !hp.unlocked {
        let cost = h.unlock_cost;
        if ui_button(assets, rx + 26.0, 314.0, 340.0, 48.0, &format!("UNLOCK HERO ({})", fmt_cost(cost)), true) {
            if prof.currencies.spend(cost) {
                prof.heroes[hid].unlocked = true;
                let _ = prof.save_atomic();
            }
        }
    } else {
        draw_text_shadow(&format!("AWAKENING TIER: {}/3 ({})", hp.awakening_tier, h.awakened_title), rx + 26.0, 326.0, 20.0, GOLD);
        if hp.awakening_tier < 3 {
            let cost = awakening_upgrade_cost(hp.awakening_tier + 1);
            if ui_button(assets, rx + 26.0, 342.0, 380.0, 46.0, &format!("AWAKEN TIER {} ({})", hp.awakening_tier + 1, fmt_cost(cost)), true) {
                if prof.currencies.spend(cost) {
                    prof.heroes[hid].awakening_tier += 1;
                    let _ = prof.save_atomic();
                }
            }
        } else {
            draw_text_shadow("MAX ASCENDED TIER REACHED!", rx + 26.0, 368.0, 19.0, GREEN);
        }

        draw_text_shadow("AWAKENING SKILL PATH:", rx + 26.0, 420.0, 17.0, WHITE);
        if ui_button(assets, rx + 26.0, 434.0, 300.0, 44.0, &format!("Path A: {}", h.branch_a_name), hp.awakening_branch == 0) {
            prof.heroes[hid].awakening_branch = 0;
            let _ = prof.save_atomic();
        }
        draw_text_shadow(h.branch_a_desc, rx + 340.0, 462.0, 15.0, TEXT_MUTED);
        if ui_button(assets, rx + 26.0, 488.0, 300.0, 44.0, &format!("Path B: {}", h.branch_b_name), hp.awakening_branch == 1) {
            prof.heroes[hid].awakening_branch = 1;
            let _ = prof.save_atomic();
        }
        draw_text_shadow(h.branch_b_desc, rx + 340.0, 516.0, 15.0, TEXT_MUTED);
    }

    if ui_button(assets, 24.0, sh - 56.0, 180.0, 44.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
}

pub fn draw_skill_tree(prof: &mut SaveProfile, assets: &GameAssets, hovered_node: &mut Option<usize>, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    draw_currency_bar(assets, prof.currencies);
    draw_text_shadow("ETERNAL SKILL TREE :: 3 BRANCHES & MULTI-CURRENCY PASSIVES", 28.0, 80.0, 20.0, GOLD);

    let cx = sw * 0.5;
    let cy = sh * 0.50;
    let rx = sw * 0.36;
    let ry = sh * 0.34;

    for n in &SKILL_NODES {
        if let Some(p) = n.parent {
            let pn = &SKILL_NODES[p];
            let unlocked = prof.skill_nodes[p] > 0;
            draw_line(cx + pn.gx * rx, cy + pn.gy * ry, cx + n.gx * rx, cy + n.gy * ry, if unlocked { 3.5 } else { 1.8 }, if unlocked { BORDER_GOLD } else { Color::new(0.28, 0.25, 0.35, 1.0) });
        }
    }

    let (mx, my) = mouse_position();
    *hovered_node = None;
    for n in &SKILL_NODES {
        let x = cx + n.gx * rx;
        let y = cy + n.gy * ry;
        let lv = prof.skill_nodes[n.id];
        let can = can_upgrade_node(&prof.skill_nodes, n.id);
        let r = if n.max_level == 1 { 28.0 } else { 23.0 };
        let hov = vec2(mx - x, my - y).length() <= r + 4.0;
        if hov { *hovered_node = Some(n.id); }
        let tint = if lv >= n.max_level {
            GOLD
        } else if lv > 0 {
            Color::new(1.0, 0.45, 0.52, 1.0)
        } else if can {
            Color::new(0.65, 0.80, 1.0, 1.0)
        } else {
            Color::new(0.45, 0.45, 0.52, 1.0)
        };
        draw_texture_ex(&assets.ui_skill_socket, x - r, y - r, tint, DrawTextureParams { dest_size: Some(vec2(r * 2.0, r * 2.0)), ..Default::default() });
        let lbl = format!("{}/{}", lv, n.max_level);
        draw_text_shadow(&lbl, x - 14.0, y + 5.0, 15.0, WHITE);

        if hov && is_mouse_button_pressed(MouseButton::Left) && can {
            let cost = node_cost(n.id, lv);
            if prof.currencies.spend(cost) {
                prof.skill_nodes[n.id] += 1;
                let _ = prof.save_atomic();
            }
        }
    }

    if let Some(nid) = *hovered_node {
        let n = &SKILL_NODES[nid];
        let lv = prof.skill_nodes[nid];
        draw_panel(assets, sw - 420.0, sh - 155.0, 395.0, 138.0, BORDER_GOLD);
        draw_text_shadow(&format!("{} ({}/{})", n.name, lv, n.max_level), sw - 398.0, sh - 122.0, 19.0, GOLD);
        draw_text_shadow(n.desc, sw - 398.0, sh - 96.0, 15.0, WHITE);
        if lv < n.max_level {
            let cost = node_cost(nid, lv);
            draw_text_shadow(&format!("Next Cost: {}", fmt_cost(cost)), sw - 398.0, sh - 66.0, 16.0, SKYBLUE);
            draw_text_shadow("Click socket to upgrade", sw - 398.0, sh - 38.0, 14.0, TEXT_MUTED);
        } else {
            draw_text_shadow("MAX LEVEL", sw - 398.0, sh - 66.0, 17.0, GREEN);
        }
    }

    if ui_button(assets, 24.0, sh - 56.0, 180.0, 44.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
    if ui_button(assets, 220.0, sh - 56.0, 240.0, 44.0, "REFUND ALL (100%)", false) {
        let ref_c = total_refund(&prof.skill_nodes);
        prof.currencies.add(ref_c);
        for lv in &mut prof.skill_nodes { *lv = 0; }
        let _ = prof.save_atomic();
    }
}

pub fn draw_bestiary(prof: &SaveProfile, assets: &GameAssets, page: &mut usize, show_bosses: &mut bool, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    let anim_fr = (get_time() as f32 * 6.0) as usize;
    draw_currency_bar(assets, prof.currencies);
    draw_text_shadow("BESTIARY & CODEX :: 50 MONSTERS & 15 BOSSES (BLENDER 5.3)", 28.0, 80.0, 20.0, GOLD);

    if ui_button(assets, 28.0, 94.0, 210.0, 40.0, "50 HORDE MONSTERS", !*show_bosses) { *show_bosses = false; *page = 0; }
    if ui_button(assets, 250.0, 94.0, 210.0, 40.0, "15 STAGE BOSSES", *show_bosses) { *show_bosses = true; *page = 0; }

    let per_page = 10usize;
    let total = if *show_bosses { 15 } else { 50 };
    let max_page = (total + per_page - 1) / per_page;
    if ui_button(assets, sw - 290.0, 94.0, 110.0, 40.0, "< PREV", false) && *page > 0 { *page -= 1; }
    draw_text_shadow(&format!("Page {}/{}", *page + 1, max_page), sw - 170.0, 120.0, 17.0, WHITE);
    if ui_button(assets, sw - 120.0, 94.0, 96.0, 40.0, "NEXT >", false) && *page + 1 < max_page { *page += 1; }

    let start = *page * per_page;
    let cw = (sw - 72.0) / 2.0;
    let ch = 92.0;
    for i in 0..per_page {
        let idx = start + i;
        if idx >= total { break; }
        let c = i % 2;
        let r = i / 2;
        let x = 28.0 + c as f32 * (cw + 16.0);
        let y = 146.0 + r as f32 * (ch + 10.0);
        draw_panel(assets, x, y, cw, ch, if *show_bosses { BORDER_GOLD } else { BORDER_CRIMSON });
        if *show_bosses {
            let b = &BOSSES[idx];
            let sr = assets.boss_rect(idx, anim_fr);
            draw_texture_ex(&assets.bosses, x + 12.0, y + 6.0, WHITE, DrawTextureParams { dest_size: Some(vec2(80.0, 80.0)), source: Some(sr), ..Default::default() });
            draw_text_shadow(&format!("#{} {} - {}", idx + 1, b.name, b.title), x + 102.0, y + 28.0, 18.0, GOLD);
            draw_text_shadow(&format!("Realm: {} | HP: {} | Slain: {}", REALMS[b.realm].name, b.base_hp as i32, prof.boss_kills[idx]), x + 102.0, y + 54.0, 15.0, WHITE);
            draw_text_shadow(&format!("Rewards: {} Cores, {} Astral", b.reward_cores, b.reward_astral), x + 102.0, y + 76.0, 14.0, SKYBLUE);
        } else {
            let m = &MONSTERS[idx];
            let sr = assets.enemy_rect(idx, anim_fr);
            draw_texture_ex(&assets.enemies, x + 12.0, y + 6.0, WHITE, DrawTextureParams { dest_size: Some(vec2(80.0, 80.0)), source: Some(sr), ..Default::default() });
            draw_text_shadow(&format!("#{} {} ({})", idx + 1, m.name, REALMS[m.realm].name), x + 102.0, y + 28.0, 17.0, WHITE);
            draw_text_shadow(&format!("Skill: {}", m.skill.label()), x + 102.0, y + 54.0, 14.0, GOLD);
            draw_text_shadow(&format!("HP: {} | SPD: {} | Slain: {}", m.hp as i32, m.speed as i32, prof.monster_kills[idx]), x + 102.0, y + 76.0, 14.0, TEXT_MUTED);
        }
    }

    if ui_button(assets, 24.0, sh - 56.0, 180.0, 44.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
}

pub fn draw_relics_bounties(prof: &mut SaveProfile, assets: &GameAssets, tab_bounties: &mut bool, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    draw_currency_bar(assets, prof.currencies);
    if ui_button(assets, 28.0, 66.0, 220.0, 40.0, "DARK RELICS (2 SLOTS)", !*tab_bounties) { *tab_bounties = false; }
    if ui_button(assets, 260.0, 66.0, 220.0, 40.0, "BOUNTIES & MILESTONES", *tab_bounties) { *tab_bounties = true; }

    if !*tab_bounties {
        for (i, r) in RELICS.iter().enumerate() {
            let col = i % 2;
            let row = i / 2;
            let w = (sw - 72.0) * 0.5;
            let x = 28.0 + col as f32 * (w + 16.0);
            let y = 120.0 + row as f32 * 118.0;
            let equipped = prof.equipped_relics[0] == Some(i) || prof.equipped_relics[1] == Some(i);
            draw_panel(assets, x, y, w, 108.0, if equipped { BORDER_GOLD } else { BORDER_CRIMSON });
            draw_text_shadow(r.name, x + 20.0, y + 30.0, 19.0, if equipped { GOLD } else { WHITE });
            draw_text_shadow(r.desc, x + 20.0, y + 54.0, 15.0, TEXT_MUTED);
            if !prof.relics_unlocked[i] {
                if ui_button(assets, x + 20.0, y + 64.0, 220.0, 34.0, &format!("UNLOCK ({})", fmt_cost(r.cost)), false) {
                    if prof.currencies.spend(r.cost) {
                        prof.relics_unlocked[i] = true;
                        let _ = prof.save_atomic();
                    }
                }
            } else if ui_button(assets, x + 20.0, y + 64.0, 160.0, 34.0, if equipped { "UNEQUIP" } else { "EQUIP" }, equipped) {
                if prof.equipped_relics[0] == Some(i) { prof.equipped_relics[0] = None; }
                else if prof.equipped_relics[1] == Some(i) { prof.equipped_relics[1] = None; }
                else if prof.equipped_relics[0].is_none() { prof.equipped_relics[0] = Some(i); }
                else { prof.equipped_relics[1] = Some(i); }
                let _ = prof.save_atomic();
            }
        }
    } else {
        for (i, b) in BOUNTIES.iter().enumerate() {
            let col = i % 2;
            let row = i / 2;
            let w = (sw - 72.0) * 0.5;
            let x = 28.0 + col as f32 * (w + 16.0);
            let y = 118.0 + row as f32 * 64.0;
            let done = bounty_completed(prof, i);
            let claimed = prof.bounties_claimed[i];
            draw_panel(assets, x, y, w, 58.0, if claimed { Color::new(0.2, 0.45, 0.25, 1.0) } else if done { BORDER_GOLD } else { BORDER_CRIMSON });
            draw_text_shadow(&format!("{} - {}", b.name, b.desc), x + 16.0, y + 25.0, 15.0, WHITE);
            draw_text_shadow(&format!("Reward: {}", fmt_cost(b.reward)), x + 16.0, y + 45.0, 14.0, GOLD);
            if done && !claimed {
                if ui_button(assets, x + w - 114.0, y + 10.0, 98.0, 36.0, "CLAIM", true) {
                    prof.bounties_claimed[i] = true;
                    prof.currencies.add(b.reward);
                    let _ = prof.save_atomic();
                }
            } else if claimed {
                draw_text_shadow("CLAIMED", x + w - 88.0, y + 35.0, 15.0, GREEN);
            }
        }
    }
    if ui_button(assets, 24.0, sh - 56.0, 180.0, 44.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
}
