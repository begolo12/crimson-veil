use crate::assets::GameAssets;
use crate::data::characters::{awakening_upgrade_cost, HEROES};
use crate::data::enemies::{BOSSES, MONSTERS};
use crate::data::meta::{bounty_completed, BOUNTIES, RELICS};
use crate::data::skill_tree::{can_upgrade_node, node_cost, total_refund, SKILL_NODES};
use crate::data::stages::{ENDLESS_BOONS, REALMS};
use crate::data::weapons::{PASSIVES, WEAPONS};
use crate::game::{RunState, UpgradeChoice, ARENA_HALF};
use crate::save::{Currencies, SaveProfile};
use macroquad::prelude::*;

pub const BG_PANEL: Color = Color::new(0.07, 0.06, 0.10, 0.94);
pub const BORDER_CRIMSON: Color = Color::new(0.65, 0.14, 0.22, 1.0);
pub const BORDER_GOLD: Color = Color::new(0.90, 0.70, 0.24, 1.0);
pub const TEXT_MUTED: Color = Color::new(0.72, 0.70, 0.78, 1.0);

pub fn draw_panel(x: f32, y: f32, w: f32, h: f32, border: Color) {
    draw_rectangle(x + 4.0, y + 4.0, w, h, Color::new(0.0, 0.0, 0.0, 0.45));
    draw_rectangle(x, y, w, h, BG_PANEL);
    draw_rectangle_lines(x, y, w, h, 2.0, border);
    draw_rectangle_lines(x + 3.0, y + 3.0, w - 6.0, h - 6.0, 1.0, Color::new(border.r, border.g, border.b, 0.35));
    // Ornate gothic corner accents
    for &(cx, cy) in &[(x, y), (x + w, y), (x, y + h), (x + w, y + h)] {
        draw_circle(cx, cy, 3.0, border);
    }
}

pub fn ui_button(x: f32, y: f32, w: f32, h: f32, label: &str, active: bool) -> bool {
    let (mx, my) = mouse_position();
    let hover = mx >= x && mx <= x + w && my >= y && my <= y + h;
    let bg = if active {
        Color::new(0.42, 0.09, 0.15, 0.95)
    } else if hover {
        Color::new(0.24, 0.10, 0.16, 0.95)
    } else {
        Color::new(0.11, 0.09, 0.15, 0.92)
    };
    draw_rectangle(x, y, w, h, bg);
    draw_rectangle_lines(x, y, w, h, if hover || active { 2.5 } else { 1.5 }, if active { BORDER_GOLD } else { BORDER_CRIMSON });
    let tw = measure_text(label, None, 20, 1.0).width;
    draw_text(label, x + (w - tw) * 0.5, y + h * 0.5 + 6.0, 20.0, WHITE);
    hover && is_mouse_button_pressed(MouseButton::Left)
}

pub fn draw_currency_bar(c: Currencies) {
    let sw = screen_width();
    draw_panel(16.0, 12.0, sw - 32.0, 40.0, BORDER_CRIMSON);
    draw_text("CRIMSON VEIL 2.5D", 30.0, 38.0, 22.0, BORDER_GOLD);
    let txt = format!(
        "Gold: {}   |   Soul Shards: {}   |   Crimson Cores: {}   |   Astral Essence: {}",
        c.gold, c.soul_shards, c.crimson_cores, c.astral_essence
    );
    let tw = measure_text(&txt, None, 19, 1.0).width;
    draw_text(&txt, sw - tw - 30.0, 38.0, 19.0, Color::new(0.95, 0.88, 0.65, 1.0));
}

pub fn fmt_cost(c: Currencies) -> String {
    let mut parts = Vec::new();
    if c.gold > 0 { parts.push(format!("{}G", c.gold)); }
    if c.soul_shards > 0 { parts.push(format!("{}S", c.soul_shards)); }
    if c.crimson_cores > 0 { parts.push(format!("{}C", c.crimson_cores)); }
    if c.astral_essence > 0 { parts.push(format!("{}A", c.astral_essence)); }
    if parts.is_empty() { "FREE".into() } else { parts.join(" ") }
}

pub fn draw_hud(run: &RunState, cam: &Camera3D, assets: &GameAssets, show_dmg: bool) {
    let sw = screen_width();
    let sh = screen_height();

    // Screen-space projected damage numbers
    if show_dmg {
        for d in &run.dmg_nums {
            let sp = crate::render25d::project_to_screen(cam, vec3(d.pos.x, d.y_height, d.pos.y));
            if sp.x >= 0.0 && sp.x <= sw && sp.y >= 0.0 && sp.y <= sh {
                let sz = if d.crit { 24.0 } else { 17.0 };
                draw_text(&d.text, sp.x - 10.0, sp.y, sz, d.color);
            }
        }
    }

    // Top-left Hero Portrait + HP / Shield / Awakening Bars
    draw_panel(14.0, 14.0, 340.0, 118.0, if run.is_awakened_active() { BORDER_GOLD } else { BORDER_CRIMSON });
    let prect = assets.portrait_rect(run.hero_id, run.is_awakened_active());
    draw_texture_ex(&assets.portraits, 22.0, 22.0, WHITE, DrawTextureParams { dest_size: Some(vec2(98.0, 98.0)), source: Some(prect), ..Default::default() });
    let hdef = &HEROES[run.hero_id];
    draw_text(&format!("{} (Lv {})", if run.is_awakened_active() { hdef.awakened_title } else { hdef.name }, run.level), 130.0, 40.0, 19.0, WHITE);

    // HP Bar
    let hp_r = (run.hp / run.max_hp).clamp(0.0, 1.0);
    draw_rectangle(130.0, 50.0, 210.0, 18.0, Color::new(0.2, 0.05, 0.06, 1.0));
    draw_rectangle(130.0, 50.0, 210.0 * hp_r, 18.0, Color::new(0.85, 0.14, 0.20, 1.0));
    if run.shield > 0.0 {
        let sr = (run.shield / run.max_hp).clamp(0.0, 1.0);
        draw_rectangle(130.0, 50.0, 210.0 * sr, 6.0, SKYBLUE);
    }
    draw_text(&format!("HP {}/{}", run.hp as i32, run.max_hp as i32), 136.0, 64.0, 14.0, WHITE);

    // Awakening Bar
    let aw_r = if run.is_awakened_active() { run.awaken_active_timer / run.awaken_max_dur } else { run.awaken_gauge / 100.0 };
    draw_rectangle(130.0, 76.0, 210.0, 16.0, Color::new(0.14, 0.10, 0.20, 1.0));
    draw_rectangle(130.0, 76.0, 210.0 * aw_r.clamp(0.0, 1.0), 16.0, if run.is_awakened_active() { GOLD } else { Color::new(0.75, 0.25, 1.0, 1.0) });
    let aw_lbl = if run.awakening_tier == 0 {
        "AWAKEN: Unlock in Sanctuary".to_string()
    } else if run.is_awakened_active() {
        format!("OVERDRIVE {:.1}s", run.awaken_active_timer)
    } else if run.awaken_gauge >= 100.0 {
        "PRESS [SPACE] TO AWAKEN!".to_string()
    } else {
        format!("AWAKENING {}%", run.awaken_gauge as i32)
    };
    draw_text(&aw_lbl, 134.0, 89.0, 13.0, WHITE);

    // Dash CD
    let dash_lbl = if run.dash_cd <= 0.0 { "[SHIFT] Dash READY".into() } else { format!("Dash {:.1}s", run.dash_cd) };
    draw_text(&dash_lbl, 130.0, 114.0, 14.0, TEXT_MUTED);

    // Top-center Timer, Kills & Currencies
    let mins = (run.elapsed as u32) / 60;
    let secs = (run.elapsed as u32) % 60;
    let t_str = format!("{:02}:{:02}", mins, secs);
    let tw = measure_text(&t_str, None, 34, 1.0).width;
    draw_text(&t_str, (sw - tw) * 0.5, 42.0, 34.0, WHITE);
    let stat_s = format!("Kills: {}  |  G:{} S:{} C:{} A:{}", run.kills, run.earned.gold, run.earned.soul_shards, run.earned.crimson_cores, run.earned.astral_essence);
    let sw2 = measure_text(&stat_s, None, 17, 1.0).width;
    draw_text(&stat_s, (sw - sw2) * 0.5, 64.0, 17.0, Color::new(0.95, 0.85, 0.60, 1.0));

    // Top-right 2.5D Mini-Map Radar
    let mm_sz = 132.0;
    let mm_x = sw - mm_sz - 16.0;
    let mm_y = 14.0;
    draw_panel(mm_x, mm_y, mm_sz, mm_sz, BORDER_CRIMSON);
    let to_mm = |p: Vec2| -> Vec2 {
        vec2(
            mm_x + ((p.x / (ARENA_HALF * 2.0)) + 0.5) * mm_sz,
            mm_y + ((p.y / (ARENA_HALF * 2.0)) + 0.5) * mm_sz,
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

    // Boss HP Bar if boss alive
    if let Some(boss) = run.enemies.iter().find(|e| e.is_boss) {
        let bd = &BOSSES[boss.kind_id];
        let bw = 520.0;
        let bx = (sw - bw) * 0.5;
        let by = 82.0;
        draw_panel(bx - 8.0, by - 24.0, bw + 16.0, 48.0, BORDER_GOLD);
        let btitle = format!("{} — {}{}", bd.name, bd.title, if boss.phase2 { " [PHASE 2]" } else { "" });
        draw_text(&btitle, bx, by - 5.0, 18.0, GOLD);
        let br = (boss.hp / boss.max_hp).clamp(0.0, 1.0);
        draw_rectangle(bx, by + 2.0, bw, 14.0, Color::new(0.2, 0.04, 0.06, 1.0));
        draw_rectangle(bx, by + 2.0, bw * br, 14.0, Color::new(0.92, 0.12, 0.22, 1.0));
    }

    // Event Banner
    if run.banner_timer > 0.0 {
        let bw = measure_text(&run.banner_text, None, 24, 1.0).width;
        draw_panel((sw - bw) * 0.5 - 20.0, 142.0, bw + 40.0, 38.0, BORDER_GOLD);
        draw_text(&run.banner_text, (sw - bw) * 0.5, 168.0, 24.0, GOLD);
    }

    // Bottom Full-Width EXP Bar + Weapons strip
    let exp_r = (run.exp / run.exp_next).clamp(0.0, 1.0);
    draw_rectangle(0.0, sh - 16.0, sw, 16.0, Color::new(0.08, 0.08, 0.14, 0.95));
    draw_rectangle(0.0, sh - 16.0, sw * exp_r, 16.0, Color::new(0.24, 0.72, 1.0, 1.0));
    let mut wx = 16.0;
    for w in &run.weapons {
        let wd = &WEAPONS[w.weapon_id];
        let lbl = if w.evolved { format!("[EVO] {}", wd.evo_name) } else { format!("{} Lv{}", wd.name, w.level) };
        let tw = measure_text(&lbl, None, 15, 1.0).width + 16.0;
        draw_panel(wx, sh - 46.0, tw, 24.0, if w.evolved { BORDER_GOLD } else { BORDER_CRIMSON });
        draw_text(&lbl, wx + 8.0, sh - 29.0, 15.0, if w.evolved { GOLD } else { WHITE });
        wx += tw + 8.0;
    }
}

pub fn draw_level_up_modal(run: &mut RunState) {
    let sw = screen_width();
    let sh = screen_height();
    draw_rectangle(0.0, 0.0, sw, sh, Color::new(0.0, 0.0, 0.0, 0.72));
    draw_text(&format!("LEVEL {} — CHOOSE AN UPGRADE", run.level), sw * 0.5 - 210.0, sh * 0.18, 30.0, GOLD);
    let cw = 290.0;
    let ch = 260.0;
    let gap = 24.0;
    let start_x = (sw - (cw * 3.0 + gap * 2.0)) * 0.5;
    let y = sh * 0.28;
    let mut picked = None;
    for (i, choice) in run.level_choices.iter().enumerate() {
        let x = start_x + i as f32 * (cw + gap);
        let is_evo = matches!(choice, UpgradeChoice::EvolveWeapon(_));
        let (title, sub, desc) = match choice {
            UpgradeChoice::NewWeapon(id) => (WEAPONS[*id].name.to_string(), "NEW WEAPON".to_string(), format!("Base DMG {} | CD {:.2}s", WEAPONS[*id].base_damage as i32, WEAPONS[*id].base_cooldown)),
            UpgradeChoice::UpgradeWeapon(id) => (WEAPONS[*id].name.to_string(), "WEAPON LEVEL UP".to_string(), "+30% Damage & Faster Cooldown".to_string()),
            UpgradeChoice::EvolveWeapon(id) => (WEAPONS[*id].evo_name.to_string(), "GOLDEN EVOLUTION!".to_string(), "+75% DMG, +35% Area, +2 Projectiles!".to_string()),
            UpgradeChoice::UpgradePassive(id) => (PASSIVES[*id].name.to_string(), format!("PASSIVE Lv {}", run.passives[*id] + 1), PASSIVES[*id].desc.to_string()),
            UpgradeChoice::HealAndGold => ("Blood Chalice".to_string(), "CONSUMABLE".to_string(), "Heal 30% HP & +60 Gold".to_string()),
        };
        draw_panel(x, y, cw, ch, if is_evo { BORDER_GOLD } else { BORDER_CRIMSON });
        draw_text(&sub, x + 16.0, y + 34.0, 16.0, if is_evo { GOLD } else { Color::new(0.9, 0.45, 0.55, 1.0) });
        draw_text(&title, x + 16.0, y + 72.0, 23.0, WHITE);
        draw_text(&desc, x + 16.0, y + 125.0, 16.0, TEXT_MUTED);
        if ui_button(x + 20.0, y + ch - 56.0, cw - 40.0, 40.0, &format!("SELECT [{}]", i + 1), is_evo)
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
    let by = y + ch + 24.0;
    if run.rerolls_left > 0 && ui_button(sw * 0.5 - 210.0, by, 190.0, 40.0, &format!("REROLL ({})", run.rerolls_left), false) {
        run.rerolls_left -= 1;
        run.roll_level_choices();
    }
    if ui_button(sw * 0.5 + 20.0, by, 190.0, 40.0, "SKIP (+40 Gold)", false) {
        run.earned.gold += 40;
        if run.pending_level_ups > 0 { run.pending_level_ups -= 1; }
        run.level_choices.clear();
    }
}

pub fn draw_endless_boon_modal(run: &mut RunState) {
    let sw = screen_width();
    let sh = screen_height();
    draw_rectangle(0.0, 0.0, sw, sh, Color::new(0.0, 0.0, 0.0, 0.78));
    draw_text("BOSS SLAIN — CHOOSE AN ENDLESS BOON", sw * 0.5 - 240.0, sh * 0.20, 28.0, GOLD);
    let cw = 290.0;
    let ch = 220.0;
    let start_x = (sw - (cw * 3.0 + 48.0)) * 0.5;
    let y = sh * 0.32;
    let choices = run.boon_choices.clone();
    for (i, &bid) in choices.iter().enumerate() {
        let b = &ENDLESS_BOONS[bid];
        let x = start_x + i as f32 * (cw + 24.0);
        draw_panel(x, y, cw, ch, if b.is_cursed { MAGENTA } else { BORDER_GOLD });
        draw_text(if b.is_cursed { "CURSED PACT" } else { "BLESSING" }, x + 16.0, y + 32.0, 16.0, if b.is_cursed { MAGENTA } else { GOLD });
        draw_text(b.name, x + 16.0, y + 68.0, 22.0, WHITE);
        draw_text(b.desc, x + 16.0, y + 115.0, 16.0, TEXT_MUTED);
        if ui_button(x + 20.0, y + ch - 54.0, cw - 40.0, 38.0, "ACCEPT", false) {
            run.apply_endless_boon(bid);
            return;
        }
    }
}

pub fn draw_sanctuary(prof: &mut SaveProfile, assets: &GameAssets, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    draw_currency_bar(prof.currencies);
    draw_text("CHARACTER SANCTUARY — 5 RACES x 2 JOBS (10 HEROES & AWAKENING)", 30.0, 82.0, 22.0, GOLD);

    // Left: 10 Hero selector buttons grouped by 5 races
    let mut y = 102.0;
    for h in &HEROES {
        let hp = &prof.heroes[h.id];
        let sel = prof.selected_hero == h.id;
        let lbl = format!(
            "{} — {} ({}) {}",
            h.name,
            h.job_title,
            h.race.name(),
            if !hp.unlocked { "[LOCKED]".to_string() } else if hp.awakening_tier > 0 { format!("[AWK {}]", hp.awakening_tier) } else { String::new() }
        );
        if ui_button(26.0, y, 470.0, 44.0, &lbl, sel) {
            prof.selected_hero = h.id;
        }
        y += 50.0;
    }

    // Right: Detailed Hero Preview (Normal + Awakened Portraits, Stats, Awakening Upgrade & Branch)
    let hid = prof.selected_hero;
    let h = &HEROES[hid];
    let hp = prof.heroes[hid].clone();
    let rx = 520.0;
    let rw = sw - rx - 26.0;
    draw_panel(rx, 102.0, rw, sh - 170.0, BORDER_GOLD);

    // Draw Normal & Awakened Blender Portraits side-by-side!
    let r_norm = assets.portrait_rect(hid, false);
    let r_awk = assets.portrait_rect(hid, true);
    draw_texture_ex(&assets.portraits, rx + 24.0, 124.0, WHITE, DrawTextureParams { dest_size: Some(vec2(140.0, 140.0)), source: Some(r_norm), ..Default::default() });
    draw_rectangle_lines(rx + 24.0, 124.0, 140.0, 140.0, 2.0, BORDER_CRIMSON);
    draw_text("NORMAL", rx + 56.0, 282.0, 16.0, TEXT_MUTED);

    draw_texture_ex(&assets.portraits, rx + 186.0, 124.0, WHITE, DrawTextureParams { dest_size: Some(vec2(140.0, 140.0)), source: Some(r_awk), ..Default::default() });
    draw_rectangle_lines(rx + 186.0, 124.0, 140.0, 140.0, 2.5, BORDER_GOLD);
    draw_text("AWAKENED", rx + 210.0, 282.0, 16.0, GOLD);

    draw_text(&format!("{} — {}", h.name, h.job_title), rx + 350.0, 150.0, 26.0, WHITE);
    draw_text(&format!("Race: {}", h.race.name()), rx + 350.0, 180.0, 18.0, GOLD);
    draw_text(&format!("Racial: {}", h.race.racial_passive()), rx + 350.0, 206.0, 16.0, TEXT_MUTED);
    draw_text(&format!("Signature Weapon: {}", WEAPONS[h.signature_weapon].name), rx + 350.0, 232.0, 16.0, SKYBLUE);
    draw_text(&format!("HP: {} | SPD: {} | ARM: {} | CRIT: {}%", h.base_hp as i32, h.base_speed as i32, h.base_armor as i32, (h.base_crit * 100.0) as i32), rx + 350.0, 258.0, 16.0, WHITE);

    if !hp.unlocked {
        let cost = h.unlock_cost;
        if ui_button(rx + 24.0, 316.0, 340.0, 48.0, &format!("UNLOCK HERO ({})", fmt_cost(cost)), false) {
            if prof.currencies.spend(cost) {
                prof.heroes[hid].unlocked = true;
                let _ = prof.save_atomic();
            }
        }
    } else {
        draw_text(&format!("AWAKENING TIER: {}/3 ({})", hp.awakening_tier, h.awakened_title), rx + 24.0, 326.0, 22.0, GOLD);
        if hp.awakening_tier < 3 {
            let cost = awakening_upgrade_cost(hp.awakening_tier + 1);
            if ui_button(rx + 24.0, 342.0, 380.0, 46.0, &format!("AWAKEN TO TIER {} ({})", hp.awakening_tier + 1, fmt_cost(cost)), true) {
                if prof.currencies.spend(cost) {
                    prof.heroes[hid].awakening_tier += 1;
                    let _ = prof.save_atomic();
                }
            }
        } else {
            draw_text("MAX ASCENDED TIER REACHED!", rx + 24.0, 368.0, 20.0, GREEN);
        }

        // Awakening Branch Path Selector
        draw_text("AWAKENING SKILL PATH (Select Branch):", rx + 24.0, 424.0, 18.0, WHITE);
        if ui_button(rx + 24.0, 438.0, 320.0, 44.0, &format!("Path A: {}", h.branch_a_name), hp.awakening_branch == 0) {
            prof.heroes[hid].awakening_branch = 0;
            let _ = prof.save_atomic();
        }
        draw_text(h.branch_a_desc, rx + 360.0, 466.0, 16.0, TEXT_MUTED);
        if ui_button(rx + 24.0, 492.0, 320.0, 44.0, &format!("Path B: {}", h.branch_b_name), hp.awakening_branch == 1) {
            prof.heroes[hid].awakening_branch = 1;
            let _ = prof.save_atomic();
        }
        draw_text(h.branch_b_desc, rx + 360.0, 520.0, 16.0, TEXT_MUTED);
    }

    if ui_button(26.0, sh - 56.0, 180.0, 42.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
}

pub fn draw_skill_tree(prof: &mut SaveProfile, hovered_node: &mut Option<usize>, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    draw_currency_bar(prof.currencies);
    draw_text("ETERNAL SKILL TREE — 3 BRANCHES & MULTI-CURRENCY PASSIVES", 30.0, 82.0, 22.0, GOLD);

    let cx = sw * 0.5;
    let cy = sh * 0.50;
    let rx = sw * 0.36;
    let ry = sh * 0.34;

    // Draw edges first
    for n in &SKILL_NODES {
        if let Some(p) = n.parent {
            let pn = &SKILL_NODES[p];
            let x0 = cx + pn.gx * rx;
            let y0 = cy + pn.gy * ry;
            let x1 = cx + n.gx * rx;
            let y1 = cy + n.gy * ry;
            let unlocked = prof.skill_nodes[p] > 0;
            draw_line(x0, y0, x1, y1, if unlocked { 3.5 } else { 1.8 }, if unlocked { BORDER_GOLD } else { Color::new(0.28, 0.25, 0.35, 1.0) });
        }
    }

    // Draw nodes
    let (mx, my) = mouse_position();
    *hovered_node = None;
    for n in &SKILL_NODES {
        let x = cx + n.gx * rx;
        let y = cy + n.gy * ry;
        let lv = prof.skill_nodes[n.id];
        let can = can_upgrade_node(&prof.skill_nodes, n.id);
        let r = if n.max_level == 1 { 26.0 } else { 21.0 };
        let hov = vec2(mx - x, my - y).length() <= r + 4.0;
        if hov { *hovered_node = Some(n.id); }
        let col = if lv >= n.max_level {
            GOLD
        } else if lv > 0 {
            Color::new(0.85, 0.25, 0.35, 1.0)
        } else if can {
            Color::new(0.25, 0.32, 0.55, 1.0)
        } else {
            Color::new(0.14, 0.13, 0.18, 1.0)
        };
        draw_circle(x, y, r, col);
        draw_circle_lines(x, y, r, if hov { 3.0 } else { 2.0 }, if hov { WHITE } else { BORDER_GOLD });
        let lbl = format!("{}/{}", lv, n.max_level);
        draw_text(&lbl, x - 14.0, y + 5.0, 15.0, WHITE);

        if hov && is_mouse_button_pressed(MouseButton::Left) && can {
            let cost = node_cost(n.id, lv);
            if prof.currencies.spend(cost) {
                prof.skill_nodes[n.id] += 1;
                let _ = prof.save_atomic();
            }
        }
    }

    // Tooltip bottom-right
    if let Some(nid) = *hovered_node {
        let n = &SKILL_NODES[nid];
        let lv = prof.skill_nodes[nid];
        draw_panel(sw - 420.0, sh - 155.0, 395.0, 138.0, BORDER_GOLD);
        draw_text(&format!("{} ({}/{})", n.name, lv, n.max_level), sw - 404.0, sh - 126.0, 20.0, GOLD);
        draw_text(n.desc, sw - 404.0, sh - 98.0, 16.0, WHITE);
        if lv < n.max_level {
            let cost = node_cost(nid, lv);
            draw_text(&format!("Next Cost: {}", fmt_cost(cost)), sw - 404.0, sh - 68.0, 17.0, SKYBLUE);
            draw_text("Click node to upgrade", sw - 404.0, sh - 40.0, 15.0, TEXT_MUTED);
        } else {
            draw_text("MAX LEVEL", sw - 404.0, sh - 68.0, 18.0, GREEN);
        }
    }

    if ui_button(26.0, sh - 56.0, 180.0, 42.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
    if ui_button(224.0, sh - 56.0, 240.0, 42.0, "REFUND ALL (100%)", false) {
        let ref_c = total_refund(&prof.skill_nodes);
        prof.currencies.add(ref_c);
        for lv in &mut prof.skill_nodes { *lv = 0; }
        let _ = prof.save_atomic();
    }
}

pub fn draw_bestiary(prof: &SaveProfile, assets: &GameAssets, page: &mut usize, show_bosses: &mut bool, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    draw_currency_bar(prof.currencies);
    draw_text("BESTIARY & CODEX — 50 UNIQUE MONSTERS & 15 STAGE BOSSES (100% BLENDER 3D)", 30.0, 82.0, 20.0, GOLD);

    if ui_button(30.0, 96.0, 200.0, 36.0, "50 HORDE MONSTERS", !*show_bosses) { *show_bosses = false; *page = 0; }
    if ui_button(244.0, 96.0, 200.0, 36.0, "15 STAGE BOSSES", *show_bosses) { *show_bosses = true; *page = 0; }

    let per_page = 10usize;
    let total = if *show_bosses { 15 } else { 50 };
    let max_page = (total + per_page - 1) / per_page;
    if ui_button(sw - 280.0, 96.0, 110.0, 36.0, "< PREV", false) && *page > 0 { *page -= 1; }
    draw_text(&format!("Page {}/{}", *page + 1, max_page), sw - 162.0, 120.0, 18.0, WHITE);
    if ui_button(sw - 120.0, 96.0, 96.0, 36.0, "NEXT >", false) && *page + 1 < max_page { *page += 1; }

    let start = *page * per_page;
    let cols = 2;
    let cw = (sw - 76.0) / 2.0;
    let ch = 92.0;
    for i in 0..per_page {
        let idx = start + i;
        if idx >= total { break; }
        let c = i % cols;
        let r = i / cols;
        let x = 30.0 + c as f32 * (cw + 16.0);
        let y = 146.0 + r as f32 * (ch + 10.0);
        draw_panel(x, y, cw, ch, if *show_bosses { BORDER_GOLD } else { BORDER_CRIMSON });
        if *show_bosses {
            let b = &BOSSES[idx];
            let sr = assets.boss_rect(idx, 0);
            draw_texture_ex(&assets.bosses, x + 8.0, y + 6.0, WHITE, DrawTextureParams { dest_size: Some(vec2(80.0, 80.0)), source: Some(sr), ..Default::default() });
            draw_text(&format!("#{} {} — {}", idx + 1, b.name, b.title), x + 98.0, y + 28.0, 19.0, GOLD);
            draw_text(&format!("Realm: {} | HP: {} | Slain: {}", REALMS[b.realm].name, b.base_hp as i32, prof.boss_kills[idx]), x + 98.0, y + 54.0, 15.0, WHITE);
            draw_text(&format!("Rewards: {} Cores, {} Astral", b.reward_cores, b.reward_astral), x + 98.0, y + 76.0, 14.0, SKYBLUE);
        } else {
            let m = &MONSTERS[idx];
            let sr = assets.enemy_rect(idx, 0);
            draw_texture_ex(&assets.enemies, x + 8.0, y + 6.0, WHITE, DrawTextureParams { dest_size: Some(vec2(80.0, 80.0)), source: Some(sr), ..Default::default() });
            draw_text(&format!("#{} {} ({})", idx + 1, m.name, REALMS[m.realm].name), x + 98.0, y + 28.0, 18.0, WHITE);
            draw_text(&format!("Skill: {}", m.skill.label()), x + 98.0, y + 54.0, 15.0, GOLD);
            draw_text(&format!("HP: {} | SPD: {} | Slain: {}", m.hp as i32, m.speed as i32, prof.monster_kills[idx]), x + 98.0, y + 76.0, 14.0, TEXT_MUTED);
        }
    }

    if ui_button(26.0, sh - 56.0, 180.0, 42.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
}

pub fn draw_relics_bounties(prof: &mut SaveProfile, tab_bounties: &mut bool, back_clicked: &mut bool) {
    let sw = screen_width();
    let sh = screen_height();
    draw_currency_bar(prof.currencies);
    if ui_button(30.0, 68.0, 210.0, 38.0, "DARK RELICS (2 SLOTS)", !*tab_bounties) { *tab_bounties = false; }
    if ui_button(254.0, 68.0, 210.0, 38.0, "BOUNTIES & MILESTONES", *tab_bounties) { *tab_bounties = true; }

    if !*tab_bounties {
        for (i, r) in RELICS.iter().enumerate() {
            let col = i % 2;
            let row = i / 2;
            let x = 30.0 + col as f32 * ((sw - 76.0) * 0.5 + 16.0);
            let y = 122.0 + row as f32 * 118.0;
            let w = (sw - 76.0) * 0.5;
            let equipped = prof.equipped_relics[0] == Some(i) || prof.equipped_relics[1] == Some(i);
            draw_panel(x, y, w, 106.0, if equipped { BORDER_GOLD } else { BORDER_CRIMSON });
            draw_text(r.name, x + 16.0, y + 28.0, 20.0, if equipped { GOLD } else { WHITE });
            draw_text(r.desc, x + 16.0, y + 54.0, 15.0, TEXT_MUTED);
            if !prof.relics_unlocked[i] {
                if ui_button(x + 16.0, y + 66.0, 220.0, 30.0, &format!("UNLOCK ({})", fmt_cost(r.cost)), false) {
                    if prof.currencies.spend(r.cost) {
                        prof.relics_unlocked[i] = true;
                        let _ = prof.save_atomic();
                    }
                }
            } else if ui_button(x + 16.0, y + 66.0, 160.0, 30.0, if equipped { "UNEQUIP" } else { "EQUIP" }, equipped) {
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
            let x = 30.0 + col as f32 * ((sw - 76.0) * 0.5 + 16.0);
            let y = 118.0 + row as f32 * 64.0;
            let w = (sw - 76.0) * 0.5;
            let done = bounty_completed(prof, i);
            let claimed = prof.bounties_claimed[i];
            draw_panel(x, y, w, 56.0, if claimed { Color::new(0.2, 0.45, 0.25, 1.0) } else if done { BORDER_GOLD } else { BORDER_CRIMSON });
            draw_text(&format!("{} — {}", b.name, b.desc), x + 12.0, y + 24.0, 16.0, WHITE);
            draw_text(&format!("Reward: {}", fmt_cost(b.reward)), x + 12.0, y + 44.0, 14.0, GOLD);
            if done && !claimed {
                if ui_button(x + w - 110.0, y + 10.0, 96.0, 36.0, "CLAIM", true) {
                    prof.bounties_claimed[i] = true;
                    prof.currencies.add(b.reward);
                    let _ = prof.save_atomic();
                }
            } else if claimed {
                draw_text("CLAIMED", x + w - 88.0, y + 34.0, 15.0, GREEN);
            }
        }
    }
    if ui_button(26.0, sh - 56.0, 180.0, 42.0, "BACK TO HUB", false) {
        *back_clicked = true;
    }
}
