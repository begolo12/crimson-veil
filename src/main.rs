#![cfg_attr(all(target_os = "windows", not(debug_assertions), not(test)), windows_subsystem = "windows")]

mod assets;
mod audio;
mod data;
mod game;
mod render25d;
mod save;
mod ui;

use assets::GameAssets;
use audio::GameAudio;
use data::characters::HEROES;
use data::stages::{CHAPTERS, REALMS};
use data::weapons::WEAPONS;
use game::{RunMode, RunState};
use macroquad::prelude::*;
use render25d::Renderer25D;
use save::SaveProfile;
use ui::{draw_bestiary, draw_currency_bar, draw_endless_boon_modal, draw_hud, draw_level_up_modal, draw_panel, draw_relics_bounties, draw_sanctuary, draw_skill_tree, ui_button, BORDER_CRIMSON, BORDER_GOLD, TEXT_MUTED};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum AppScreen {
    Title,
    Hub,
    CampaignSelect,
    EndlessSelect,
    Sanctuary,
    SkillTree,
    RelicsBounties,
    Bestiary,
    Settings,
    Playing,
    Paused,
    Summary,
}

fn window_conf() -> Conf {
    Conf {
        window_title: "Crimson Veil 2.5D — Dark Gothic Horde Survival".to_owned(),
        window_width: 1280,
        window_height: 720,
        window_resizable: true,
        high_dpi: true,
        ..Default::default()
    }
}

#[macroquad::main(window_conf)]
async fn main() {
    #[cfg(not(target_arch = "wasm32"))]
    let smoke_test = std::env::args().any(|a| a == "--smoke-test");
    #[cfg(target_arch = "wasm32")]
    let smoke_test = false;

    let assets = GameAssets::load_embedded();
    let renderer = Renderer25D::new();
    let mut audio = GameAudio::init().await;
    let mut profile = SaveProfile::load_or_default();

    if smoke_test {
        let mut run = RunState::new(RunMode::Campaign { chapter: 0, torment: 0 }, &profile);
        run.awaken_gauge = 100.0;
        run.awakening_tier = 1;
        run.spawn_boss(0, &mut audio, 0.0);
        for tick in 0..120 {
            let dir = vec2((tick as f32 * 0.1).cos(), (tick as f32 * 0.1).sin());
            run.step(1.0 / 60.0, dir, tick == 20, tick == 40, false, &mut audio, 0.0);
            let cam = renderer.draw_world(&run, &assets, 0.5);
            draw_hud(&run, &cam, &assets, true);
            if run.pending_level_ups > 0 { run.apply_upgrade(0); }
            next_frame().await;
        }
        assert!(run.player_pos.is_finite());
        assert!(run.hp.is_finite());
        println!("SMOKE_TEST_PASSED: 120 2.5D frames, kills={}, enemies={}, vfx={}", run.kills, run.enemies.len(), run.vfx.len());
        return;
    }

    let mut screen = AppScreen::Title;
    let mut run: Option<RunState> = None;
    let mut selected_torment: u8 = 0;
    let mut hovered_skill: Option<usize> = None;
    let mut bestiary_page: usize = 0;
    let mut bestiary_bosses: bool = false;
    let mut tab_bounties: bool = false;
    let mut is_fullscreen = false;

    loop {
        if is_key_pressed(KeyCode::F11) {
            is_fullscreen = !is_fullscreen;
            set_fullscreen(is_fullscreen);
        }

        let sw = screen_width();
        let sh = screen_height();

        match screen {
            AppScreen::Title => {
                audio.set_bgm(1, profile.settings.bgm_vol);
                draw_texture_ex(&assets.title_bg, 0.0, 0.0, WHITE, DrawTextureParams { dest_size: Some(vec2(sw, sh)), ..Default::default() });
                draw_rectangle(0.0, 0.0, sw, sh, Color::new(0.02, 0.01, 0.04, 0.45));
                let title = "CRIMSON VEIL";
                let tw = measure_text(title, None, 64, 1.0).width;
                draw_text(title, (sw - tw) * 0.5, sh * 0.28, 64.0, GOLD);
                let sub = "2.5D Dark Gothic Horde Survival  •  5 Races  •  10 Heroes  •  50 Monsters  •  15 Bosses";
                let sw2 = measure_text(sub, None, 20, 1.0).width;
                draw_text(sub, (sw - sw2) * 0.5, sh * 0.35, 20.0, WHITE);
                if ui_button(sw * 0.5 - 150.0, sh * 0.62, 300.0, 56.0, "ENTER THE VEIL", true) || is_key_pressed(KeyCode::Enter) {
                    audio.play_sfx(&audio.sfx_click, profile.settings.sfx_vol);
                    screen = AppScreen::Hub;
                }
                if ui_button(sw * 0.5 - 110.0, sh * 0.72, 220.0, 42.0, "EXIT", false) {
                    break;
                }
            }

            AppScreen::Hub => {
                audio.set_bgm(1, profile.settings.bgm_vol);
                draw_texture_ex(&assets.title_bg, 0.0, 0.0, Color::new(0.45, 0.40, 0.50, 1.0), DrawTextureParams { dest_size: Some(vec2(sw, sh)), ..Default::default() });
                draw_currency_bar(profile.currencies);

                let h = &HEROES[profile.selected_hero];
                let hp = &profile.heroes[profile.selected_hero];
                draw_panel(30.0, 80.0, 360.0, 200.0, BORDER_GOLD);
                let pr = assets.portrait_rect(h.id, hp.awakening_tier > 0);
                draw_texture_ex(&assets.portraits, 46.0, 102.0, WHITE, DrawTextureParams { dest_size: Some(vec2(120.0, 120.0)), source: Some(pr), ..Default::default() });
                draw_text(h.name, 182.0, 130.0, 26.0, WHITE);
                draw_text(h.job_title, 182.0, 156.0, 17.0, GOLD);
                draw_text(h.race.name(), 182.0, 180.0, 16.0, TEXT_MUTED);
                draw_text(&format!("Awakening Tier: {}/3", hp.awakening_tier), 182.0, 208.0, 16.0, SKYBLUE);

                let bx = sw * 0.5 - 150.0;
                if ui_button(bx, 140.0, 300.0, 52.0, "CAMPAIGN MODE (15 CHAPTERS)", true) { screen = AppScreen::CampaignSelect; }
                if ui_button(bx, 206.0, 300.0, 52.0, "ENDLESS MODE (5 REALMS)", false) { screen = AppScreen::EndlessSelect; }
                if ui_button(bx, 272.0, 300.0, 50.0, "CHARACTER SANCTUARY (10 HEROES)", false) { screen = AppScreen::Sanctuary; }
                if ui_button(bx, 336.0, 300.0, 50.0, "SKILL TREE (19 NODES)", false) { screen = AppScreen::SkillTree; }
                if ui_button(bx, 400.0, 300.0, 48.0, "RELICS & BOUNTIES", false) { screen = AppScreen::RelicsBounties; }
                if ui_button(bx, 462.0, 300.0, 48.0, "BESTIARY (50 MONSTERS / 15 BOSSES)", false) { screen = AppScreen::Bestiary; }
                if ui_button(bx, 524.0, 300.0, 44.0, "SETTINGS", false) { screen = AppScreen::Settings; }
            }

            AppScreen::CampaignSelect => {
                clear_background(Color::new(0.05, 0.04, 0.08, 1.0));
                draw_currency_bar(profile.currencies);
                draw_text("CAMPAIGN — 15 CHAPTERS ACROSS 5 REALMS", 30.0, 82.0, 24.0, GOLD);
                draw_text(&format!("Torment Tier: {} (+{}% Enemy HP, +{}% Currency)", selected_torment, selected_torment as i32 * 45, selected_torment as i32 * 35), 30.0, 110.0, 17.0, SKYBLUE);
                for t in 0..=3u8 {
                    if ui_button(sw - 340.0 + t as f32 * 78.0, 80.0, 70.0, 32.0, &format!("T{}", t), selected_torment == t) {
                        selected_torment = t;
                    }
                }
                let max_u = profile.highest_unlocked_chapter();
                for ch in &CHAPTERS {
                    let col = ch.id % 3;
                    let row = ch.id / 3;
                    let w = (sw - 92.0) / 3.0;
                    let x = 30.0 + col as f32 * (w + 16.0);
                    let y = 132.0 + row as f32 * 102.0;
                    let unlocked = ch.id <= max_u;
                    let cleared = profile.chapters_cleared[ch.id];
                    draw_panel(x, y, w, 92.0, if cleared { BORDER_GOLD } else if unlocked { BORDER_CRIMSON } else { DARKGRAY });
                    draw_text(ch.name, x + 12.0, y + 24.0, 17.0, if unlocked { WHITE } else { GRAY });
                    draw_text(&format!("Realm: {} | Boss: {}", REALMS[ch.realm].name, data::enemies::BOSSES[ch.boss_id].name), x + 12.0, y + 46.0, 14.0, TEXT_MUTED);
                    if unlocked && ui_button(x + 12.0, y + 54.0, 130.0, 30.0, if cleared { "REPLAY" } else { "PLAY" }, !cleared) {
                        run = Some(RunState::new(RunMode::Campaign { chapter: ch.id, torment: selected_torment }, &profile));
                        screen = AppScreen::Playing;
                    }
                }
                if ui_button(26.0, sh - 56.0, 180.0, 42.0, "BACK TO HUB", false) { screen = AppScreen::Hub; }
            }

            AppScreen::EndlessSelect => {
                clear_background(Color::new(0.05, 0.04, 0.08, 1.0));
                draw_currency_bar(profile.currencies);
                draw_text("ENDLESS MODE — SURVIVE INFINITE WAVES & BOSS RUSH", 30.0, 86.0, 24.0, GOLD);
                for r in &REALMS {
                    let y = 126.0 + r.id as f32 * 98.0;
                    let rec = &profile.endless_records[r.id];
                    draw_panel(30.0, y, sw - 60.0, 86.0, BORDER_CRIMSON);
                    draw_text(&format!("Realm {}: {}", r.id + 1, r.name), 50.0, y + 32.0, 22.0, WHITE);
                    draw_text(&format!("Best Time: {:02}:{:02}  |  Best Kills: {}  |  Best Level: {}", (rec.best_time_sec as u32) / 60, (rec.best_time_sec as u32) % 60, rec.best_kills, rec.best_level), 50.0, y + 60.0, 16.0, TEXT_MUTED);
                    if ui_button(sw - 220.0, y + 20.0, 160.0, 44.0, "START ENDLESS", true) {
                        run = Some(RunState::new(RunMode::Endless { realm: r.id }, &profile));
                        screen = AppScreen::Playing;
                    }
                }
                if ui_button(26.0, sh - 56.0, 180.0, 42.0, "BACK TO HUB", false) { screen = AppScreen::Hub; }
            }

            AppScreen::Sanctuary => {
                clear_background(Color::new(0.05, 0.04, 0.08, 1.0));
                let mut back = false;
                draw_sanctuary(&mut profile, &assets, &mut back);
                if back { screen = AppScreen::Hub; }
            }

            AppScreen::SkillTree => {
                clear_background(Color::new(0.04, 0.035, 0.07, 1.0));
                let mut back = false;
                draw_skill_tree(&mut profile, &mut hovered_skill, &mut back);
                if back { screen = AppScreen::Hub; }
            }

            AppScreen::RelicsBounties => {
                clear_background(Color::new(0.05, 0.04, 0.08, 1.0));
                let mut back = false;
                draw_relics_bounties(&mut profile, &mut tab_bounties, &mut back);
                if back { screen = AppScreen::Hub; }
            }

            AppScreen::Bestiary => {
                clear_background(Color::new(0.05, 0.04, 0.08, 1.0));
                let mut back = false;
                draw_bestiary(&profile, &assets, &mut bestiary_page, &mut bestiary_bosses, &mut back);
                if back { screen = AppScreen::Hub; }
            }

            AppScreen::Settings => {
                clear_background(Color::new(0.05, 0.04, 0.08, 1.0));
                draw_currency_bar(profile.currencies);
                draw_panel(sw * 0.5 - 260.0, 120.0, 520.0, 420.0, BORDER_GOLD);
                draw_text("SETTINGS", sw * 0.5 - 60.0, 160.0, 28.0, GOLD);
                let mut changed = false;
                {
                    let s = &mut profile.settings;
                    if ui_button(sw * 0.5 - 210.0, 190.0, 420.0, 42.0, &format!("BGM Volume: {}% (Click to cycle)", (s.bgm_vol * 100.0) as i32), false) {
                        s.bgm_vol = if s.bgm_vol >= 0.95 { 0.0 } else { (s.bgm_vol + 0.25).min(1.0) };
                        changed = true;
                    }
                    if ui_button(sw * 0.5 - 210.0, 246.0, 420.0, 42.0, &format!("SFX Volume: {}% (Click to cycle)", (s.sfx_vol * 100.0) as i32), false) {
                        s.sfx_vol = if s.sfx_vol >= 0.95 { 0.0 } else { (s.sfx_vol + 0.25).min(1.0) };
                        changed = true;
                    }
                    if ui_button(sw * 0.5 - 210.0, 302.0, 420.0, 42.0, &format!("Screen Shake: {}%", (s.shake_strength * 100.0) as i32), false) {
                        s.shake_strength = if s.shake_strength >= 0.95 { 0.0 } else { (s.shake_strength + 0.25).min(1.0) };
                        changed = true;
                    }
                    if ui_button(sw * 0.5 - 210.0, 358.0, 420.0, 42.0, &format!("Auto-Awaken: {}", if s.auto_awaken { "ON" } else { "OFF" }), s.auto_awaken) {
                        s.auto_awaken = !s.auto_awaken;
                        changed = true;
                    }
                    if ui_button(sw * 0.5 - 210.0, 414.0, 420.0, 42.0, &format!("Damage Numbers: {}", if s.show_damage_numbers { "ON" } else { "OFF" }), s.show_damage_numbers) {
                        s.show_damage_numbers = !s.show_damage_numbers;
                        changed = true;
                    }
                }
                if changed { let _ = profile.save_atomic(); }
                if ui_button(sw * 0.5 - 100.0, 480.0, 200.0, 42.0, "BACK TO HUB", false) { screen = AppScreen::Hub; }
            }

            AppScreen::Playing => {
                if let Some(r) = run.as_mut() {
                    let boss_alive = r.enemies.iter().any(|e| e.is_boss) || r.blood_moon_timer > 0.0;
                    audio.set_bgm(if boss_alive { 2 } else { 1 }, profile.settings.bgm_vol);

                    if is_key_pressed(KeyCode::Escape) && r.pending_level_ups == 0 && !r.pending_boon {
                        screen = AppScreen::Paused;
                    } else {
                        let mut mv = Vec2::ZERO;
                        if is_key_down(KeyCode::W) || is_key_down(KeyCode::Up) { mv.y -= 1.0; }
                        if is_key_down(KeyCode::S) || is_key_down(KeyCode::Down) { mv.y += 1.0; }
                        if is_key_down(KeyCode::A) || is_key_down(KeyCode::Left) { mv.x -= 1.0; }
                        if is_key_down(KeyCode::D) || is_key_down(KeyCode::Right) { mv.x += 1.0; }
                        let dash = is_key_pressed(KeyCode::LeftShift) || is_key_pressed(KeyCode::RightShift);
                        let awk = is_key_pressed(KeyCode::Space) || is_key_pressed(KeyCode::E);
                        r.step(get_frame_time(), mv, dash, awk, profile.settings.auto_awaken, &mut audio, profile.settings.sfx_vol);
                    }

                    let cam = renderer.draw_world(r, &assets, profile.settings.shake_strength);
                    draw_hud(r, &cam, &assets, profile.settings.show_damage_numbers);
                    if r.pending_level_ups > 0 {
                        draw_level_up_modal(r);
                    } else if r.pending_boon {
                        draw_endless_boon_modal(r);
                    }
                    if r.run_over {
                        // Commit run rewards & stats to profile
                        profile.currencies.add(r.earned);
                        profile.total_kills += r.kills as u64;
                        profile.total_runs += 1;
                        profile.total_evolutions += r.evolutions_run;
                        profile.total_awakenings += r.awaken_count;
                        for i in 0..50 { profile.monster_kills[i] += r.monster_kills_map[i]; }
                        for i in 0..15 { profile.boss_kills[i] += r.boss_kills_map[i]; }
                        match r.mode {
                            RunMode::Campaign { chapter, torment } if r.victory => {
                                profile.chapters_cleared[chapter] = true;
                                profile.chapter_torment[chapter] = profile.chapter_torment[chapter].max(torment);
                            }
                            RunMode::Endless { realm } => {
                                let rec = &mut profile.endless_records[realm];
                                if r.elapsed > rec.best_time_sec { rec.best_time_sec = r.elapsed; }
                                if r.kills > rec.best_kills { rec.best_kills = r.kills; }
                                if r.level > rec.best_level { rec.best_level = r.level; }
                            }
                            _ => {}
                        }
                        let _ = profile.save_atomic();
                        let mode_str = match r.mode {
                            RunMode::Campaign { .. } => "campaign",
                            RunMode::Endless { .. } => "endless",
                        };
                        save::notify_run_complete(
                            mode_str,
                            r.realm,
                            r.hero_id,
                            r.awakening_tier,
                            r.kills,
                            r.level,
                            r.elapsed,
                            r.victory,
                        );
                        screen = AppScreen::Summary;
                    }
                }
            }

            AppScreen::Paused => {
                if let Some(r) = run.as_ref() {
                    let cam = renderer.draw_world(r, &assets, 0.0);
                    draw_hud(r, &cam, &assets, false);
                }
                draw_rectangle(0.0, 0.0, sw, sh, Color::new(0.0, 0.0, 0.0, 0.65));
                draw_panel(sw * 0.5 - 180.0, sh * 0.30, 360.0, 240.0, BORDER_GOLD);
                draw_text("PAUSED", sw * 0.5 - 54.0, sh * 0.37, 32.0, GOLD);
                if ui_button(sw * 0.5 - 120.0, sh * 0.42, 240.0, 46.0, "RESUME [ESC]", true) || is_key_pressed(KeyCode::Escape) {
                    screen = AppScreen::Playing;
                }
                if ui_button(sw * 0.5 - 120.0, sh * 0.51, 240.0, 44.0, "ABANDON TO HUB", false) {
                    run = None;
                    screen = AppScreen::Hub;
                }
            }

            AppScreen::Summary => {
                clear_background(Color::new(0.04, 0.03, 0.07, 1.0));
                if let Some(r) = run.as_ref() {
                    draw_panel(sw * 0.5 - 320.0, 70.0, 640.0, 560.0, if r.victory { BORDER_GOLD } else { BORDER_CRIMSON });
                    draw_text(if r.victory { "STAGE CLEARED — VICTORY!" } else { "FALLEN IN THE VEIL" }, sw * 0.5 - 210.0, 120.0, 34.0, if r.victory { GOLD } else { RED });
                    if !r.victory {
                        draw_text(&format!("Slain by: {}", r.cause_of_death), sw * 0.5 - 120.0, 154.0, 18.0, TEXT_MUTED);
                    }
                    draw_text(&format!("Survived: {:02}:{:02}  |  Level: {}  |  Kills: {}", (r.elapsed as u32) / 60, (r.elapsed as u32) % 60, r.level, r.kills), sw * 0.5 - 260.0, 194.0, 20.0, WHITE);
                    draw_text(&format!("Earned: {} Gold, {} Soul Shards, {} Crimson Cores, {} Astral", r.earned.gold, r.earned.soul_shards, r.earned.crimson_cores, r.earned.astral_essence), sw * 0.5 - 280.0, 226.0, 17.0, GOLD);

                    // Weapon DPS Breakdown Bars
                    draw_text("WEAPON DAMAGE BREAKDOWN:", sw * 0.5 - 280.0, 270.0, 18.0, SKYBLUE);
                    let max_d = r.weapons.iter().map(|w| w.total_damage).fold(1.0f32, f32::max);
                    for (i, w) in r.weapons.iter().enumerate() {
                        let y = 290.0 + i as f32 * 38.0;
                        let name = if w.evolved { WEAPONS[w.weapon_id].evo_name } else { WEAPONS[w.weapon_id].name };
                        draw_text(name, sw * 0.5 - 280.0, y + 18.0, 16.0, WHITE);
                        let bar_w = 280.0 * (w.total_damage / max_d).clamp(0.02, 1.0);
                        draw_rectangle(sw * 0.5 - 70.0, y + 4.0, bar_w, 18.0, BORDER_CRIMSON);
                        draw_text(&format!("{} DMG", w.total_damage as u64), sw * 0.5 + 220.0, y + 18.0, 15.0, GOLD);
                    }

                    if ui_button(sw * 0.5 - 220.0, 565.0, 200.0, 46.0, "RETRY RUN", true) {
                        let mode = r.mode;
                        run = Some(RunState::new(mode, &profile));
                        screen = AppScreen::Playing;
                    }
                    if ui_button(sw * 0.5 + 20.0, 565.0, 200.0, 46.0, "RETURN TO HUB", false) {
                        run = None;
                        screen = AppScreen::Hub;
                    }
                }
            }
        }
        next_frame().await;
    }
}

#[cfg(test)]
mod tests {
    use crate::data::characters::{awakening_upgrade_cost, HEROES};
    use crate::data::enemies::{BOSSES, MONSTERS};
    use crate::data::meta::{BOUNTIES, RELICS};
    use crate::data::skill_tree::{can_upgrade_node, compute_meta_bonuses, node_cost, total_refund, SKILL_NODES};
    use crate::data::stages::{CHAPTERS, REALMS};
    use crate::data::weapons::{PASSIVES, WEAPONS};
    use crate::save::{Currencies, SaveProfile};

    #[test]
    fn test_roster_5_races_10_heroes() {
        assert_eq!(HEROES.len(), 10);
        for race_idx in 0..5 {
            let count = HEROES.iter().filter(|h| h.race as usize == race_idx).count();
            assert_eq!(count, 2, "Each of 5 races must have exactly 2 jobs");
        }
        for tier in 1..=3 {
            let c = awakening_upgrade_cost(tier);
            assert!(c.gold > 0 && c.crimson_cores > 0);
        }
    }

    #[test]
    fn test_50_monsters_and_15_bosses_and_15_chapters() {
        assert_eq!(MONSTERS.len(), 50);
        assert_eq!(BOSSES.len(), 15);
        assert_eq!(CHAPTERS.len(), 15);
        assert_eq!(REALMS.len(), 5);
        assert_eq!(WEAPONS.len(), 18);
        assert_eq!(PASSIVES.len(), 8);
        assert_eq!(RELICS.len(), 8);
        assert_eq!(BOUNTIES.len(), 16);
    }

    #[test]
    fn test_skill_tree_multi_currency_and_exact_refund() {
        assert_eq!(SKILL_NODES.len(), 19);
        let mut levels = vec![0u8; 19];
        assert!(can_upgrade_node(&levels, 0));
        assert!(!can_upgrade_node(&levels, 1)); // parent 0 required
        let mut wallet = Currencies { gold: 50000, soul_shards: 5000, crimson_cores: 500, astral_essence: 100 };
        let initial = wallet;
        for id in [0usize, 1, 2, 4, 6, 7, 13] {
            assert!(can_upgrade_node(&levels, id));
            let cost = node_cost(id, levels[id]);
            assert!(wallet.spend(cost));
            levels[id] += 1;
        }
        let bonuses = compute_meta_bonuses(&levels);
        assert!(bonuses.dmg_mult > 1.10);
        assert!(bonuses.boss_dmg_mult > 1.30);
        let refunded = total_refund(&levels);
        wallet.add(refunded);
        assert_eq!(wallet, initial, "100% refund must restore exact multi-currency total");
    }

    #[test]
    fn test_save_profile_roundtrip() {
        let mut prof = SaveProfile::default();
        prof.currencies.gold = 12345;
        prof.heroes[2].awakening_tier = 2;
        prof.chapters_cleared[0] = true;
        let json = serde_json::to_string(&prof).unwrap();
        let loaded: SaveProfile = serde_json::from_str(&json).unwrap();
        assert_eq!(loaded.currencies.gold, 12345);
        assert_eq!(loaded.heroes[2].awakening_tier, 2);
        assert_eq!(loaded.highest_unlocked_chapter(), 1);
    }
}
