use crate::data::characters::{RaceId, HEROES};
use crate::data::enemies::{MonsterSkill, BOSSES, MONSTERS};
use crate::game::{RunState, ARENA_HALF};
use macroquad::prelude::*;
use std::f32::consts::{PI, TAU};

pub const INK: Color = Color::new(0.03, 0.02, 0.05, 1.0);
pub const BONE: Color = Color::new(0.91, 0.87, 0.79, 1.0);
pub const CRIMSON: Color = Color::new(0.86, 0.14, 0.22, 1.0);
pub const GOLD_STAIN: Color = Color::new(0.95, 0.76, 0.28, 1.0);

pub struct Renderer2D;

impl Renderer2D {
    pub fn new() -> Self {
        Self
    }

    pub fn make_camera(&self, run: &RunState, shake_strength: f32) -> Camera2D {
        let s = run.trauma * run.trauma * shake_strength;
        let t = run.elapsed * 36.0;
        let sx = s * 16.0 * (t * 1.7).sin();
        let sy = s * 13.0 * (t * 2.3).sin();
        let zoom_scale = if run.is_awakened_active() { 1.08 } else { 1.0 };
        let sw = screen_width().max(1.0);
        let sh = screen_height().max(1.0);
        Camera2D {
            target: vec2(run.cam_pos.x + sx, run.cam_pos.y + sy),
            zoom: vec2(2.0 * zoom_scale / sw, -2.0 * zoom_scale / sh),
            ..Default::default()
        }
    }

    pub fn draw_world(&self, run: &RunState, shake_strength: f32) -> Camera2D {
        let (bg, stone_a, stone_b, accent, mote_col) = realm_palette(run.realm);
        clear_background(bg);

        let cam = self.make_camera(run, shake_strength);
        set_camera(&cam);

        // 1. Hand-Inked Gothic Flagstone Floor + Realm Borders
        draw_gothic_floor(run.cam_pos, stone_a, stone_b, accent, run.realm, run.elapsed);

        // 2. Persistent Ground Decals (Ink / Crimson / Scorch Splatters)
        for dec in &run.decals {
            let a = (dec.life / dec.max_life).clamp(0.0, 1.0) * 0.62;
            let c = Color::new(dec.color.r, dec.color.g, dec.color.b, a);
            draw_circle(dec.pos.x, dec.pos.y, dec.radius, c);
            for k in 0..4 {
                let ang = dec.seed + k as f32 * 1.63;
                let dist = dec.radius * (0.75 + (k % 2) as f32 * 0.45);
                draw_circle(dec.pos.x + ang.cos() * dist, dec.pos.y + ang.sin() * dist, dec.radius * 0.34, c);
            }
        }

        // 3. Ground Telegraphs & Blood Shrine Rings
        for tz in &run.telegraphs {
            let p = 1.0 - (tz.timer / tz.max_time).clamp(0.0, 1.0);
            let fill = Color::new(tz.color.r, tz.color.g, tz.color.b, 0.14 + 0.22 * p);
            draw_circle(tz.pos.x, tz.pos.y, tz.radius * p, fill);
            draw_circle_lines(tz.pos.x, tz.pos.y, tz.radius, 2.5, tz.color);
            draw_circle_lines(tz.pos.x, tz.pos.y, tz.radius * p, 1.8, Color::new(1.0, 0.92, 0.85, 0.75));
            for i in 0..4 {
                let a = run.elapsed * 1.8 + i as f32 * (PI * 0.5);
                let p0 = tz.pos + vec2(a.cos(), a.sin()) * (tz.radius - 6.0);
                let p1 = tz.pos + vec2(a.cos(), a.sin()) * (tz.radius + 6.0);
                draw_line(p0.x, p0.y, p1.x, p1.y, 2.2, tz.color);
            }
        }

        // 4. Collect Y-sorted drawable entities (Props, Pickups, Afterimages, Player, Enemies, Bosses)
        let cull_r2 = 880.0 * 880.0;

        // Pickups (under characters)
        for pk in &run.pickups {
            if pk.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            draw_pickup_2d(pk.pos, pk.item_idx, pk.y_height, run.elapsed);
        }

        // Dash / Awakening Afterimage Ghosts
        for af in &run.afterimages {
            let alpha = (af.timer / af.max_time).clamp(0.0, 1.0) * 0.42;
            let c = if af.awakened { Color::new(1.0, 0.72, 0.22, alpha) } else { Color::new(0.45, 0.85, 1.0, alpha) };
            draw_circle(af.pos.x, af.pos.y - 16.0 - af.y_height * 0.4, 18.0, c);
            draw_circle(af.pos.x, af.pos.y - 34.0 - af.y_height * 0.4, 11.0, c);
        }

        #[derive(Clone, Copy)]
        enum DrawKind { Prop(usize), Player, Enemy(usize) }
        let mut order: Vec<(f32, DrawKind)> = Vec::with_capacity(run.enemies.len() + run.props.len() + 2);
        for (i, p) in run.props.iter().enumerate() {
            if !p.used && p.pos.distance_squared(run.cam_pos) <= cull_r2 {
                order.push((p.pos.y, DrawKind::Prop(i)));
            }
        }
        order.push((run.player_pos.y, DrawKind::Player));
        for (i, e) in run.enemies.iter().enumerate() {
            if e.pos.distance_squared(run.cam_pos) <= cull_r2 {
                order.push((e.pos.y, DrawKind::Enemy(i)));
            }
        }
        order.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap_or(std::cmp::Ordering::Equal));

        for (_, kind) in order {
            match kind {
                DrawKind::Prop(i) => {
                    let p = &run.props[i];
                    draw_prop_2d(p.pos, p.kind, p.capture_progress, accent, run.elapsed);
                }
                DrawKind::Player => {
                    let moving = run.player_anim_speed > 1.0;
                    let flash = run.invuln_timer > 0.0 && ((run.elapsed * 20.0) as i32 % 2 == 0);
                    draw_hero_2d(
                        vec2(run.player_pos.x, run.player_pos.y - run.player_y * 0.55),
                        run.hero_id,
                        run.is_awakened_active(),
                        run.elapsed,
                        run.player_anim,
                        moving,
                        run.player_facing_left,
                        run.aim_dir,
                        run.player_squash,
                        run.attack_swing,
                        flash,
                        1.0,
                    );
                }
                DrawKind::Enemy(i) => {
                    let e = &run.enemies[i];
                    let pos = vec2(e.pos.x, e.pos.y - e.y_height * 0.5);
                    if e.is_boss {
                        draw_boss_2d(pos, e.kind_id, run.elapsed, e.anim_phase, e.facing_left, e.hit_flash > 0.0, e.phase2, 1.0);
                    } else {
                        draw_monster_2d(pos, e.kind_id, run.elapsed, e.anim_phase, e.facing_left, e.hit_flash > 0.0, e.is_elite, e.scale);
                    }
                }
            }
        }

        // 5. Crisp 2D Combat VFX: Slash Arcs, Shockwaves, Lightning Bolts, Projectiles, Particles
        for sl in &run.slashes {
            draw_slash_arc_2d(sl.pos, sl.angle, sl.arc_span, sl.radius, sl.color, (sl.timer / sl.duration).clamp(0.0, 1.0));
        }
        for sw in &run.shockwaves {
            let p = (sw.timer / sw.duration).clamp(0.0, 1.0);
            let r = sw.max_radius * (1.0 - (1.0 - p).powi(3));
            let a = (1.0 - p) * 0.9;
            draw_circle_lines(sw.pos.x, sw.pos.y, r, 4.0 * (1.0 - p * 0.6), Color::new(sw.color.r, sw.color.g, sw.color.b, a));
            draw_circle_lines(sw.pos.x, sw.pos.y, r * 0.88, 1.8, Color::new(1.0, 0.96, 0.90, a * 0.75));
        }
        for lb in &run.lightnings {
            let a = (1.0 - lb.timer / lb.duration).clamp(0.0, 1.0);
            draw_lightning_2d(lb.from, lb.to, lb.color, a, run.elapsed);
        }
        for pr in &run.projectiles {
            if pr.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            let ang = pr.vel.y.atan2(pr.vel.x);
            let r = pr.radius.clamp(7.0, 22.0);
            // Outer ink silhouette + glowing core + trailing tail
            let tail = pr.pos - pr.vel.normalize_or_zero() * (r * 2.2);
            draw_line(tail.x, tail.y, pr.pos.x, pr.pos.y, r * 0.75, Color::new(pr.color.r, pr.color.g, pr.color.b, 0.45));
            draw_poly(pr.pos.x, pr.pos.y, 4, r + 2.5, ang.to_degrees(), INK);
            draw_poly(pr.pos.x, pr.pos.y, 4, r, ang.to_degrees(), pr.color);
            draw_circle(pr.pos.x, pr.pos.y, r * 0.42, WHITE);
        }
        for pt in &run.particles {
            let a = (pt.life / pt.max_life).clamp(0.0, 1.0);
            let r = pt.size * (0.35 + 0.65 * a);
            draw_circle(pt.pos.x, pt.pos.z - pt.pos.y * 0.55, r + 1.2, Color::new(0.03, 0.02, 0.05, a * 0.7));
            draw_circle(pt.pos.x, pt.pos.z - pt.pos.y * 0.55, r, Color::new(pt.color.r, pt.color.g, pt.color.b, pt.color.a * a));
        }

        // Floating Realm Atmospheric Motes (Ash / Rose Petals / Spores / Snow / Void Stars)
        draw_realm_weather(run.cam_pos, run.realm, mote_col, run.elapsed);

        set_default_camera();

        // 6. Screen-space Atmospheric Lantern Glow & Gothic Vignette
        draw_atmospheric_vignette(run.realm, run.is_awakened_active(), run.blood_moon_timer > 0.0, run.elapsed);
        cam
    }
}

pub fn world_to_screen(cam: &Camera2D, world: Vec2) -> Vec2 {
    cam.world_to_screen(world)
}

fn realm_palette(realm: usize) -> (Color, Color, Color, Color, Color) {
    match realm {
        0 => (Color::new(0.07, 0.065, 0.095, 1.0), Color::new(0.11, 0.105, 0.145, 1.0), Color::new(0.09, 0.085, 0.12, 1.0), Color::new(0.45, 0.75, 0.90, 0.55), Color::new(0.78, 0.76, 0.85, 0.45)),
        1 => (Color::new(0.10, 0.04, 0.06, 1.0), Color::new(0.15, 0.065, 0.085, 1.0), Color::new(0.12, 0.05, 0.07, 1.0), Color::new(0.92, 0.18, 0.28, 0.65), Color::new(0.95, 0.22, 0.30, 0.55)),
        2 => (Color::new(0.05, 0.085, 0.06, 1.0), Color::new(0.085, 0.125, 0.095, 1.0), Color::new(0.065, 0.10, 0.075, 1.0), Color::new(0.32, 0.92, 0.42, 0.60), Color::new(0.45, 0.95, 0.45, 0.50)),
        3 => (Color::new(0.05, 0.08, 0.125, 1.0), Color::new(0.09, 0.135, 0.195, 1.0), Color::new(0.07, 0.105, 0.16, 1.0), Color::new(0.45, 0.88, 1.0, 0.65), Color::new(0.86, 0.95, 1.0, 0.65)),
        _ => (Color::new(0.075, 0.04, 0.125, 1.0), Color::new(0.12, 0.07, 0.185, 1.0), Color::new(0.095, 0.055, 0.15, 1.0), Color::new(0.78, 0.38, 1.0, 0.65), Color::new(0.90, 0.65, 1.0, 0.55)),
    }
}

fn draw_gothic_floor(cam_pos: Vec2, stone_a: Color, stone_b: Color, accent: Color, realm: usize, time: f32) {
    let tile = 110.0f32;
    let cx0 = (cam_pos.x / tile).floor() as i32;
    let cy0 = (cam_pos.y / tile).floor() as i32;
    for gx in (cx0 - 8)..=(cx0 + 8) {
        for gy in (cy0 - 5)..=(cy0 + 5) {
            let x = gx as f32 * tile;
            let y = gy as f32 * tile;
            if x.abs() > ARENA_HALF + tile || y.abs() > ARENA_HALF + tile { continue; }
            let h = ((gx.wrapping_mul(374761393) ^ gy.wrapping_mul(668265263)) as u32) % 100;
            let col = if (gx + gy) & 1 == 0 { stone_a } else { stone_b };
            draw_rectangle(x + 2.0, y + 2.0, tile - 4.0, tile - 4.0, col);
            draw_rectangle_lines(x + 2.0, y + 2.0, tile - 4.0, tile - 4.0, 1.5, INK);
            // Subtle engraved cracks & floor runes
            if h < 18 {
                draw_line(x + 18.0, y + 24.0, x + 52.0, y + 48.0, 1.3, INK);
                draw_line(x + 52.0, y + 48.0, x + 76.0, y + 36.0, 1.0, INK);
            } else if h == 42 || h == 77 {
                let pulse = 0.35 + 0.25 * (time * 2.0 + (gx + gy) as f32).sin();
                let rc = Color::new(accent.r, accent.g, accent.b, accent.a * pulse);
                draw_circle_lines(x + tile * 0.5, y + tile * 0.5, 22.0, 1.4, rc);
                draw_poly_lines(x + tile * 0.5, y + tile * 0.5, 4 + (realm as u8 % 3), 16.0, 45.0, 1.2, rc);
            }
        }
    }
    // Arena boundary obsidian border
    draw_rectangle_lines(-ARENA_HALF, -ARENA_HALF, ARENA_HALF * 2.0, ARENA_HALF * 2.0, 10.0, CRIMSON);
    draw_rectangle_lines(-ARENA_HALF + 8.0, -ARENA_HALF + 8.0, ARENA_HALF * 2.0 - 16.0, ARENA_HALF * 2.0 - 16.0, 3.0, GOLD_STAIN);
}

fn draw_prop_2d(pos: Vec2, kind: u8, capture_progress: f32, accent: Color, time: f32) {
    match kind {
        0 => {
            // Carved Gothic Stone Obelisk / Ruin Pillar
            draw_ellipse(pos.x, pos.y + 8.0, 28.0, 13.0, 0.0, Color::new(0.0, 0.0, 0.0, 0.45));
            draw_rectangle(pos.x - 20.0, pos.y - 54.0, 40.0, 60.0, INK);
            draw_rectangle(pos.x - 16.0, pos.y - 50.0, 32.0, 52.0, Color::new(0.22, 0.21, 0.28, 1.0));
            draw_rectangle(pos.x - 24.0, pos.y - 62.0, 48.0, 12.0, Color::new(0.30, 0.28, 0.36, 1.0));
            draw_rectangle_lines(pos.x - 24.0, pos.y - 62.0, 48.0, 12.0, 2.0, INK);
            let glow = 0.55 + 0.35 * (time * 2.4 + pos.x * 0.01).sin();
            draw_poly(pos.x, pos.y - 26.0, 4, 8.0, 0.0, Color::new(accent.r, accent.g, accent.b, glow));
        }
        2 => {
            // Blood Shrine Altar
            draw_circle_lines(pos.x, pos.y, 110.0, 2.0, Color::new(0.92, 0.16, 0.26, 0.45));
            if capture_progress > 0.01 {
                draw_circle(pos.x, pos.y, 110.0 * capture_progress.clamp(0.0, 1.0), Color::new(0.92, 0.16, 0.26, 0.18));
            }
            draw_ellipse(pos.x, pos.y + 6.0, 26.0, 12.0, 0.0, Color::new(0.0, 0.0, 0.0, 0.45));
            draw_poly(pos.x, pos.y - 16.0, 6, 22.0, 30.0, INK);
            draw_poly(pos.x, pos.y - 16.0, 6, 18.0, 30.0, Color::new(0.24, 0.08, 0.12, 1.0));
            let bob = (time * 3.8).sin() * 4.0;
            draw_circle(pos.x, pos.y - 34.0 + bob, 9.0, CRIMSON);
            draw_circle_lines(pos.x, pos.y - 34.0 + bob, 9.0, 2.0, GOLD_STAIN);
        }
        _ => {
            // Cursed Reliquary Chest
            draw_ellipse(pos.x, pos.y + 6.0, 22.0, 10.0, 0.0, Color::new(0.0, 0.0, 0.0, 0.45));
            draw_rectangle(pos.x - 18.0, pos.y - 22.0, 36.0, 24.0, INK);
            draw_rectangle(pos.x - 15.0, pos.y - 19.0, 30.0, 18.0, Color::new(0.32, 0.18, 0.10, 1.0));
            draw_rectangle_lines(pos.x - 15.0, pos.y - 19.0, 30.0, 18.0, 2.0, GOLD_STAIN);
            draw_circle(pos.x, pos.y - 10.0, 3.5, GOLD_STAIN);
        }
    }
}

fn draw_pickup_2d(pos: Vec2, item_idx: usize, y_height: f32, time: f32) {
    let bob = (time * 5.0 + pos.x * 0.03).sin() * 3.5 + y_height * 0.5;
    let p = vec2(pos.x, pos.y - 8.0 - bob);
    draw_ellipse(pos.x, pos.y + 2.0, 7.0, 3.5, 0.0, Color::new(0.0, 0.0, 0.0, 0.35));
    let (col, sides, r) = match item_idx {
        0 => (Color::new(0.28, 0.85, 1.0, 1.0), 4u8, 7.5f32), // EXP Crystal
        1 => (GOLD_STAIN, 6, 7.0),                             // Gold Coin
        2 => (Color::new(0.65, 0.35, 1.0, 1.0), 5, 8.5),      // Soul Shard
        3 => (CRIMSON, 4, 9.5),                                // Crimson Core
        4 => (Color::new(0.95, 0.92, 1.0, 1.0), 6, 10.0),     // Astral Essence
        _ => (Color::new(0.30, 0.95, 0.45, 1.0), 6, 8.0),     // Heal / Misc
    };
    draw_poly(p.x, p.y, sides, r + 2.0, time * 75.0, INK);
    draw_poly(p.x, p.y, sides, r, time * 75.0, col);
    draw_circle(p.x - r * 0.25, p.y - r * 0.25, r * 0.28, WHITE);
}

fn draw_slash_arc_2d(pos: Vec2, angle: f32, arc_span: f32, radius: f32, col: Color, progress: f32) {
    let segs = 12;
    let alpha = (1.0 - progress).powf(0.8);
    let r_out = radius * (0.82 + 0.22 * progress);
    let r_in = r_out * (0.48 + 0.36 * progress);
    let start = angle - arc_span * 0.5;
    for i in 0..segs {
        let t0 = i as f32 / segs as f32;
        let t1 = (i + 1) as f32 / segs as f32;
        let a0 = start + arc_span * t0;
        let a1 = start + arc_span * t1;
        let w = (t0 * PI).sin();
        let p0_out = pos + vec2(a0.cos(), a0.sin()) * r_out;
        let p1_out = pos + vec2(a1.cos(), a1.sin()) * r_out;
        let p0_in = pos + vec2(a0.cos(), a0.sin()) * (r_out - (r_out - r_in) * w);
        let p1_in = pos + vec2(a1.cos(), a1.sin()) * (r_out - (r_out - r_in) * (t1 * PI).sin());
        let c = Color::new(col.r, col.g, col.b, alpha * 0.85);
        draw_triangle(p0_out, p1_out, p0_in, c);
        draw_triangle(p1_out, p1_in, p0_in, c);
        draw_line(p0_out.x, p0_out.y, p1_out.x, p1_out.y, 2.8, Color::new(1.0, 0.96, 0.92, alpha));
    }
}

fn draw_lightning_2d(from: Vec2, to: Vec2, col: Color, alpha: f32, time: f32) {
    let segs = 7;
    let diff = to - from;
    let perp = vec2(-diff.y, diff.x).normalize_or_zero();
    let mut prev = from;
    for i in 1..=segs {
        let t = i as f32 / segs as f32;
        let jitter = if i == segs { 0.0 } else { ((time * 90.0 + i as f32 * 13.7).sin()) * 18.0 };
        let cur = from + diff * t + perp * jitter;
        draw_line(prev.x, prev.y, cur.x, cur.y, 5.5, Color::new(col.r, col.g, col.b, alpha * 0.55));
        draw_line(prev.x, prev.y, cur.x, cur.y, 2.2, Color::new(1.0, 0.98, 1.0, alpha));
        prev = cur;
    }
}

fn draw_realm_weather(cam_pos: Vec2, realm: usize, col: Color, time: f32) {
    for i in 0..24 {
        let seed = i as f32 * 73.19;
        let dx = ((seed * 19.3 + time * (22.0 + (i % 5) as f32 * 7.0)) % 1400.0) - 700.0;
        let dy = ((seed * 31.7 + time * if realm == 3 { 48.0 } else { -18.0 }) % 840.0 + 840.0) % 840.0 - 420.0;
        let p = cam_pos + vec2(dx, dy);
        let sz = 2.0 + (i % 3) as f32 * 1.1;
        draw_circle(p.x, p.y, sz, col);
    }
}

fn draw_atmospheric_vignette(realm: usize, awakened: bool, blood_moon: bool, time: f32) {
    let sw = screen_width();
    let sh = screen_height();
    let edge = if awakened {
        Color::new(0.28, 0.14, 0.02, 0.24 + 0.06 * (time * 6.0).sin())
    } else if blood_moon {
        Color::new(0.32, 0.02, 0.05, 0.26)
    } else {
        match realm {
            1 => Color::new(0.14, 0.02, 0.04, 0.22),
            3 => Color::new(0.02, 0.06, 0.12, 0.20),
            _ => Color::new(0.02, 0.015, 0.04, 0.24),
        }
    };
    let bar = (sh * 0.10).max(52.0);
    draw_rectangle(0.0, 0.0, sw, bar, Color::new(edge.r, edge.g, edge.b, edge.a * 0.8));
    draw_rectangle(0.0, sh - bar, sw, bar, Color::new(edge.r, edge.g, edge.b, edge.a * 0.9));
    draw_rectangle(0.0, 0.0, bar, sh, Color::new(edge.r, edge.g, edge.b, edge.a * 0.65));
    draw_rectangle(sw - bar, 0.0, bar, sh, Color::new(edge.r, edge.g, edge.b, edge.a * 0.65));
}

// ============================================================================
// TRUE 60 FPS ARTICULATED 2D HERO PUPPET (5 RACES x 2 JOBS, NORMAL & AWAKENED)
// ============================================================================
#[allow(clippy::too_many_arguments)]
pub fn draw_hero_2d(
    pos: Vec2,
    hero_id: usize,
    awakened: bool,
    time: f32,
    move_phase: f32,
    moving: bool,
    facing_left: bool,
    aim_dir: Vec2,
    squash: f32,
    attack_swing: f32,
    hit_flash: bool,
    scale: f32,
) {
    let h = &HEROES[hero_id.min(9)];
    let s = scale * if awakened { 1.14 } else { 1.0 };
    let dir_x = if facing_left { -1.0 } else { 1.0 };
    let accent = Color::new(h.accent_rgb[0], h.accent_rgb[1], h.accent_rgb[2], 1.0);
    let accent_awk = if awakened { GOLD_STAIN } else { accent };
    let stride = if moving { move_phase.sin() } else { 0.0 };
    let bob = if moving { move_phase.sin().abs() * 4.5 * s } else { (time * 3.4).sin() * 2.2 * s };
    let sx = squash * s;
    let sy = (1.0 / squash.max(0.76)) * s;

    // 1. Ground Shadow
    draw_ellipse(pos.x, pos.y + 4.0 * s, 19.0 * s, 8.0 * s, 0.0, Color::new(0.0, 0.0, 0.0, 0.45));

    // 2. Awakened Rotating Stained-Glass Eclipse Halo & Wings
    if awakened {
        let halo_c = vec2(pos.x, pos.y - 26.0 * sy - bob);
        draw_circle_lines(halo_c.x, halo_c.y, 34.0 * s, 2.2, Color::new(GOLD_STAIN.r, GOLD_STAIN.g, GOLD_STAIN.b, 0.72));
        draw_poly_lines(halo_c.x, halo_c.y, 6, 30.0 * s, time * 55.0, 1.8, Color::new(accent.r, accent.g, accent.b, 0.65));
        for side in [-1.0f32, 1.0] {
            let flap = (time * 9.0).sin() * 8.0 * s;
            let p0 = vec2(pos.x + side * 8.0 * s, pos.y - 26.0 * sy - bob);
            let p1 = vec2(pos.x + side * 36.0 * s, pos.y - 42.0 * sy - bob + flap);
            let p2 = vec2(pos.x + side * 24.0 * s, pos.y - 16.0 * sy - bob);
            draw_triangle(p0, p1, p2, Color::new(accent.r, accent.g, accent.b, 0.48));
            draw_line(p0.x, p0.y, p1.x, p1.y, 2.2, GOLD_STAIN);
        }
    }

    // 3. Spring-Trailing Billowing Cloak
    let cloak_sway = (time * 5.0).sin() * 4.0 * s - dir_x * if moving { 10.0 * s } else { 3.0 * s };
    let cloak_col = if hit_flash { WHITE } else { Color::new(accent.r * 0.35 + 0.08, accent.g * 0.25 + 0.05, accent.b * 0.35 + 0.10, 1.0) };
    let c_top = vec2(pos.x, pos.y - 28.0 * sy - bob);
    let c_l = vec2(pos.x - 14.0 * sx + cloak_sway, pos.y - 2.0 * sy);
    let c_r = vec2(pos.x + 12.0 * sx + cloak_sway * 0.6, pos.y - 2.0 * sy);
    draw_triangle(c_top, c_l, c_r, INK);
    draw_triangle(c_top + vec2(0.0, 2.0 * s), c_l + vec2(2.0 * s, -2.0 * s), c_r + vec2(-2.0 * s, -2.0 * s), cloak_col);

    // 4. Velocity-Driven 2-Step Legs
    let leg_l = vec2(pos.x - 6.0 * sx + stride * 7.0 * s, pos.y - stride.max(0.0) * 5.0 * s);
    let leg_r = vec2(pos.x + 6.0 * sx - stride * 7.0 * s, pos.y - (-stride).max(0.0) * 5.0 * s);
    for leg in [leg_l, leg_r] {
        draw_circle(leg.x, leg.y, 5.2 * s, INK);
        draw_circle(leg.x, leg.y, 3.4 * s, Color::new(0.24, 0.22, 0.28, 1.0));
    }

    // 5. Race-Specific Torso & Head Silhouette
    let body_y = pos.y - 19.0 * sy - bob;
    let head_y = pos.y - 34.0 * sy - bob;
    let (body_col, head_col) = if hit_flash {
        (WHITE, WHITE)
    } else {
        match h.race {
            RaceId::BloodTuskTroll => (Color::new(0.32, 0.24, 0.22, 1.0), Color::new(0.42, 0.32, 0.28, 1.0)),
            RaceId::NocturnalOwlKin => (Color::new(0.18, 0.16, 0.28, 1.0), BONE),
            RaceId::AbyssalMantis => (Color::new(0.12, 0.24, 0.22, 1.0), Color::new(0.16, 0.34, 0.30, 1.0)),
            RaceId::ObsidianGargoyle => (Color::new(0.22, 0.21, 0.26, 1.0), Color::new(0.28, 0.27, 0.33, 1.0)),
            RaceId::HollowRevenant => (Color::new(0.14, 0.10, 0.18, 1.0), INK),
        }
    };

    // Torso
    let torso_w = match h.race {
        RaceId::BloodTuskTroll | RaceId::ObsidianGargoyle => 16.0 * sx,
        _ => 12.5 * sx,
    };
    draw_ellipse(pos.x, body_y, torso_w + 2.5 * s, 13.5 * sy, 0.0, INK);
    draw_ellipse(pos.x, body_y, torso_w, 11.0 * sy, 0.0, body_col);
    // Armor Sash / Rune Trim
    draw_line(pos.x - torso_w * 0.7, body_y - 5.0 * sy, pos.x + torso_w * 0.7, body_y + 5.0 * sy, 3.0 * s, accent_awk);

    // Head + Race Anatomy
    draw_circle(pos.x, head_y, 12.0 * s, INK);
    draw_circle(pos.x, head_y, 9.6 * s, head_col);
    match h.race {
        RaceId::BloodTuskTroll => {
            // Curved Ivory Tusks & Horned Brow
            draw_line(pos.x - 5.0 * s, head_y + 5.0 * s, pos.x - 10.0 * s, head_y - 1.0 * s, 2.8 * s, BONE);
            draw_line(pos.x + 5.0 * s, head_y + 5.0 * s, pos.x + 10.0 * s, head_y - 1.0 * s, 2.8 * s, BONE);
        }
        RaceId::NocturnalOwlKin => {
            // Horned-Owl Ear Tufts & Gold Beak
            draw_triangle(vec2(pos.x - 9.0 * s, head_y - 6.0 * s), vec2(pos.x - 14.0 * s, head_y - 15.0 * s), vec2(pos.x - 3.0 * s, head_y - 9.0 * s), accent_awk);
            draw_triangle(vec2(pos.x + 9.0 * s, head_y - 6.0 * s), vec2(pos.x + 14.0 * s, head_y - 15.0 * s), vec2(pos.x + 3.0 * s, head_y - 9.0 * s), accent_awk);
            draw_triangle(vec2(pos.x - 3.0 * s, head_y + 1.0 * s), vec2(pos.x + 3.0 * s, head_y + 1.0 * s), vec2(pos.x, head_y + 6.0 * s), GOLD_STAIN);
        }
        RaceId::AbyssalMantis => {
            // Twitching Antennae
            let tw = (time * 12.0).sin() * 2.5 * s;
            draw_line(pos.x - 4.0 * s, head_y - 9.0 * s, pos.x - 11.0 * s, head_y - 19.0 * s + tw, 2.0 * s, accent_awk);
            draw_line(pos.x + 4.0 * s, head_y - 9.0 * s, pos.x + 11.0 * s, head_y - 19.0 * s - tw, 2.0 * s, accent_awk);
        }
        RaceId::ObsidianGargoyle => {
            // Carved Stone Horns
            draw_triangle(vec2(pos.x - 8.0 * s, head_y - 5.0 * s), vec2(pos.x - 15.0 * s, head_y - 16.0 * s), vec2(pos.x - 2.0 * s, head_y - 9.0 * s), Color::new(0.35, 0.34, 0.42, 1.0));
            draw_triangle(vec2(pos.x + 8.0 * s, head_y - 5.0 * s), vec2(pos.x + 15.0 * s, head_y - 16.0 * s), vec2(pos.x + 2.0 * s, head_y - 9.0 * s), Color::new(0.35, 0.34, 0.42, 1.0));
        }
        RaceId::HollowRevenant => {
            // Pointed Reaper Hood
            draw_triangle(vec2(pos.x - 12.0 * s, head_y - 2.0 * s), vec2(pos.x + 12.0 * s, head_y - 2.0 * s), vec2(pos.x - dir_x * 4.0 * s, head_y - 19.0 * s), Color::new(0.18, 0.12, 0.24, 1.0));
        }
    }

    // Glowing Tracking Eyes
    let eye_off = aim_dir.normalize_or_zero() * (2.5 * s);
    let eye_col = if awakened { GOLD_STAIN } else { accent };
    draw_circle(pos.x - 3.5 * s + eye_off.x, head_y - 1.0 * s + eye_off.y * 0.5, 2.3 * s, eye_col);
    draw_circle(pos.x + 3.5 * s + eye_off.x, head_y - 1.0 * s + eye_off.y * 0.5, 2.3 * s, eye_col);

    // 6. Physically Animated Signature Weapon (swings on attack_swing!)
    let base_ang = aim_dir.y.atan2(aim_dir.x);
    let swing_off = if attack_swing > 0.0 { ((1.0 - attack_swing) * PI * 1.4 - 0.7) * dir_x } else { (time * 3.0).sin() * 0.08 };
    let wang = base_ang + swing_off;
    let hand = vec2(pos.x + dir_x * 13.0 * s, body_y + 2.0 * s);
    let tip = hand + vec2(wang.cos(), wang.sin()) * (28.0 * s);
    draw_line(hand.x, hand.y, tip.x, tip.y, 5.0 * s, INK);
    draw_line(hand.x, hand.y, tip.x, tip.y, 2.6 * s, BONE);
    // Distinct weapon head per job
    match hero_id % 5 {
        0 => draw_poly(tip.x, tip.y, 3, 10.0 * s, wang.to_degrees(), accent_awk),          // Cleaver / Axe
        1 => draw_circle(tip.x, tip.y, 6.5 * s, accent_awk),                               // Totem / Staff Orb
        2 => draw_poly_lines(tip.x, tip.y, 5, 9.0 * s, time * 110.0, 2.2 * s, accent_awk), // Astrolabe / Ring
        3 => draw_line(tip.x, tip.y, tip.x + (wang + 1.1).cos() * 14.0 * s, tip.y + (wang + 1.1).sin() * 14.0 * s, 3.2 * s, accent_awk), // Scythe
        _ => draw_poly(tip.x, tip.y, 4, 9.5 * s, wang.to_degrees(), accent_awk),           // Maul / Spear
    }
}

// ============================================================================
// TRUE 60 FPS ARTICULATED 2D MONSTER PUPPET (50 UNIQUE MONSTERS, 8 ARCHETYPES)
// ============================================================================
#[allow(clippy::too_many_arguments)]
pub fn draw_monster_2d(
    pos: Vec2,
    kind_id: usize,
    time: f32,
    anim_phase: f32,
    facing_left: bool,
    hit_flash: bool,
    is_elite: bool,
    scale: f32,
) {
    let md = &MONSTERS[kind_id.min(49)];
    let s = scale;
    let dir_x = if facing_left { -1.0 } else { 1.0 };
    let bob = anim_phase.sin().abs() * 3.5 * s;
    let (_, _, _, accent, _) = realm_palette(md.realm);
    let base_col = if hit_flash {
        WHITE
    } else if is_elite {
        Color::new(0.85, 0.56, 0.16, 1.0)
    } else {
        match md.realm {
            0 => Color::new(0.55, 0.54, 0.62, 1.0),
            1 => Color::new(0.62, 0.18, 0.24, 1.0),
            2 => Color::new(0.28, 0.54, 0.30, 1.0),
            3 => Color::new(0.36, 0.62, 0.80, 1.0),
            _ => Color::new(0.46, 0.24, 0.68, 1.0),
        }
    };

    draw_ellipse(pos.x, pos.y + 3.0 * s, 14.0 * s, 6.0 * s, 0.0, Color::new(0.0, 0.0, 0.0, 0.42));

    if is_elite {
        draw_circle_lines(pos.x, pos.y - 14.0 * s, 22.0 * s, 1.8, GOLD_STAIN);
    }

    match md.skill {
        MonsterSkill::SwoopDive => {
            // Flapping Winged Horror (Bat / Raven / Imp)
            let flap = (time * 15.0 + anim_phase).sin() * 12.0 * s;
            let cy = pos.y - 22.0 * s - bob;
            for side in [-1.0f32, 1.0] {
                let p0 = vec2(pos.x, cy);
                let p1 = vec2(pos.x + side * 22.0 * s, cy - 8.0 * s + flap);
                let p2 = vec2(pos.x + side * 12.0 * s, cy + 7.0 * s);
                draw_triangle(p0, p1, p2, INK);
                draw_triangle(p0, p1 * 0.96 + p0 * 0.04, p2, base_col);
            }
            draw_circle(pos.x, cy, 8.5 * s, INK);
            draw_circle(pos.x, cy, 6.5 * s, base_col);
            draw_circle(pos.x + dir_x * 3.0 * s, cy - 1.0 * s, 2.0 * s, CRIMSON);
        }
        MonsterSkill::LeapPounce | MonsterSkill::BullCharge => {
            // Quadruped Beast / Charger
            let gallop = anim_phase.sin() * 5.0 * s;
            let cy = pos.y - 13.0 * s - bob;
            draw_ellipse(pos.x, cy, 16.0 * s, 10.0 * s, 0.0, INK);
            draw_ellipse(pos.x, cy, 13.5 * s, 8.0 * s, 0.0, base_col);
            draw_circle(pos.x + dir_x * 12.0 * s, cy - 4.0 * s, 7.5 * s, INK);
            draw_circle(pos.x + dir_x * 12.0 * s, cy - 4.0 * s, 5.6 * s, base_col);
            draw_circle(pos.x + dir_x * 14.0 * s, cy - 5.0 * s, 2.0 * s, GOLD_STAIN);
            draw_line(pos.x - 8.0 * s, cy + 6.0 * s, pos.x - 10.0 * s + gallop, pos.y + 1.0 * s, 3.0 * s, INK);
            draw_line(pos.x + 8.0 * s, cy + 6.0 * s, pos.x + 10.0 * s - gallop, pos.y + 1.0 * s, 3.0 * s, INK);
        }
        MonsterSkill::SplitOnDeath | MonsterSkill::ToxicTrail => {
            // Wobbling Ooze / Mite / Crawler
            let wob = (time * 8.0 + anim_phase).sin() * 0.14;
            let cy = pos.y - 10.0 * s;
            draw_ellipse(pos.x, cy, 15.0 * s * (1.0 + wob), 11.0 * s * (1.0 - wob), 0.0, INK);
            draw_ellipse(pos.x, cy, 12.5 * s * (1.0 + wob), 8.8 * s * (1.0 - wob), 0.0, base_col);
            draw_circle(pos.x - 3.5 * s, cy - 2.0 * s, 2.2 * s, accent);
            draw_circle(pos.x + 3.5 * s, cy - 2.0 * s, 2.2 * s, accent);
        }
        MonsterSkill::VolatileExplode | MonsterSkill::FrostNova => {
            // Floating Wisp / Lantern / Ice Wraith
            let cy = pos.y - 22.0 * s + (time * 5.0 + anim_phase).sin() * 4.5 * s;
            draw_poly(pos.x, cy, 6, 13.0 * s, time * 40.0, INK);
            draw_poly(pos.x, cy, 6, 10.5 * s, time * 40.0, base_col);
            draw_circle(pos.x, cy, 5.0 * s, accent);
        }
        MonsterSkill::MinionSummon | MonsterSkill::MortarLob | MonsterSkill::WarBannerAura => {
            // Hooded Cultist / Necromancer / Herald
            let cy = pos.y - 16.0 * s - bob;
            draw_triangle(vec2(pos.x, cy - 16.0 * s), vec2(pos.x - 13.0 * s, pos.y), vec2(pos.x + 13.0 * s, pos.y), INK);
            draw_triangle(vec2(pos.x, cy - 13.0 * s), vec2(pos.x - 10.5 * s, pos.y - 2.0 * s), vec2(pos.x + 10.5 * s, pos.y - 2.0 * s), base_col);
            draw_circle(pos.x, cy - 9.0 * s, 5.5 * s, INK);
            draw_circle(pos.x - 2.0 * s, cy - 9.0 * s, 1.8 * s, accent);
            draw_circle(pos.x + 2.0 * s, cy - 9.0 * s, 1.8 * s, accent);
        }
        _ => {
            // Skeleton / Shieldbearer / Knight / Stalker
            let cy = pos.y - 15.0 * s - bob;
            draw_ellipse(pos.x, cy, 11.0 * s, 12.0 * s, 0.0, INK);
            draw_ellipse(pos.x, cy, 8.8 * s, 9.8 * s, 0.0, base_col);
            draw_circle(pos.x, cy - 12.0 * s, 8.0 * s, INK);
            draw_circle(pos.x, cy - 12.0 * s, 6.2 * s, if hit_flash { WHITE } else { BONE });
            draw_circle(pos.x + dir_x * 2.5 * s, cy - 12.5 * s, 2.0 * s, CRIMSON);
            if md.skill == MonsterSkill::FrontShield {
                draw_rectangle(pos.x + dir_x * 9.0 * s - 4.0 * s, cy - 9.0 * s, 8.0 * s, 18.0 * s, GOLD_STAIN);
                draw_rectangle_lines(pos.x + dir_x * 9.0 * s - 4.0 * s, cy - 9.0 * s, 8.0 * s, 18.0 * s, 1.8, INK);
            }
        }
    }
}

// ============================================================================
// TRUE 60 FPS ARTICULATED 2D BOSS PUPPET (15 UNIQUE STAGE BOSSES)
// ============================================================================
#[allow(clippy::too_many_arguments)]
pub fn draw_boss_2d(
    pos: Vec2,
    boss_id: usize,
    time: f32,
    anim_phase: f32,
    facing_left: bool,
    hit_flash: bool,
    phase2: bool,
    scale: f32,
) {
    let bd = &BOSSES[boss_id.min(14)];
    let s = scale * 1.15;
    let bob = (time * 3.2 + anim_phase).sin() * 5.0 * s;
    let (_, _, _, accent, _) = realm_palette(bd.realm);
    let glow = if phase2 { CRIMSON } else { GOLD_STAIN };
    let body_col = if hit_flash {
        WHITE
    } else if phase2 {
        Color::new(0.52, 0.10, 0.16, 1.0)
    } else {
        Color::new(0.22 + accent.r * 0.25, 0.16 + accent.g * 0.20, 0.26 + accent.b * 0.25, 1.0)
    };

    // Monumental Ground Shadow & Rotating Boss Rune Ring
    draw_ellipse(pos.x, pos.y + 8.0 * s, 44.0 * s, 18.0 * s, 0.0, Color::new(0.0, 0.0, 0.0, 0.52));
    draw_circle_lines(pos.x, pos.y + 4.0 * s, 48.0 * s, 2.2, Color::new(glow.r, glow.g, glow.b, 0.65));
    draw_poly_lines(pos.x, pos.y + 4.0 * s, 6, 44.0 * s, time * 28.0, 1.6, Color::new(accent.r, accent.g, accent.b, 0.50));

    let cy = pos.y - 36.0 * s - bob;

    // Boss Wings / Multi-Neck / Aura by boss_id
    if boss_id == 12 {
        // Abyssal Hydra Maw: 3 independently swaying serpentine necks
        for k in [-1.0f32, 0.0, 1.0] {
            let sw = (time * 4.5 + k * 2.1).sin() * 14.0 * s;
            let hx = pos.x + k * 24.0 * s + sw;
            let hy = cy - 28.0 * s - k.abs() * 6.0 * s;
            draw_line(pos.x + k * 10.0 * s, cy, hx, hy, 10.0 * s, INK);
            draw_line(pos.x + k * 10.0 * s, cy, hx, hy, 6.5 * s, body_col);
            draw_circle(hx, hy, 11.0 * s, INK);
            draw_circle(hx, hy, 8.5 * s, body_col);
            draw_circle(hx, hy - 1.0 * s, 3.0 * s, glow);
        }
    } else {
        // Monumental Boss Mantle / Wings
        let flap = (time * 5.0).sin() * 10.0 * s;
        for side in [-1.0f32, 1.0] {
            let p0 = vec2(pos.x + side * 12.0 * s, cy - 6.0 * s);
            let p1 = vec2(pos.x + side * 52.0 * s, cy - 26.0 * s + flap);
            let p2 = vec2(pos.x + side * 32.0 * s, cy + 20.0 * s);
            draw_triangle(p0, p1, p2, INK);
            draw_triangle(p0, p1 * 0.94 + p0 * 0.06, p2, Color::new(body_col.r * 0.8, body_col.g * 0.7, body_col.b * 0.85, 1.0));
        }
    }

    // Armored Boss Torso
    draw_poly(pos.x, cy, 6, 30.0 * s, 30.0, INK);
    draw_poly(pos.x, cy, 6, 26.0 * s, 30.0, body_col);
    draw_poly_lines(pos.x, cy, 6, 26.0 * s, 30.0, 2.5, glow);

    // Boss Head + Crown
    let head_y = cy - 26.0 * s;
    draw_circle(pos.x, head_y, 17.0 * s, INK);
    draw_circle(pos.x, head_y, 14.0 * s, if hit_flash { WHITE } else { BONE });
    // Crown Spikes
    for k in [-1.0f32, 0.0, 1.0] {
        draw_triangle(
            vec2(pos.x + k * 9.0 * s - 4.0 * s, head_y - 10.0 * s),
            vec2(pos.x + k * 9.0 * s + 4.0 * s, head_y - 10.0 * s),
            vec2(pos.x + k * 11.0 * s, head_y - 24.0 * s - (1.0 - k.abs()) * 6.0 * s),
            glow,
        );
    }
    let dir_x = if facing_left { -1.0 } else { 1.0 };
    draw_circle(pos.x - 5.0 * s + dir_x * 2.0 * s, head_y - 1.0 * s, 3.2 * s, CRIMSON);
    draw_circle(pos.x + 5.0 * s + dir_x * 2.0 * s, head_y - 1.0 * s, 3.2 * s, CRIMSON);
}

// ============================================================================
// LIVE-ANIMATED 2D GOTHIC BLOODMOON TITLE & HUB BACKDROP
// ============================================================================
pub fn draw_title_backdrop_2d(time: f32, hero_id: usize, awakened: bool) {
    let sw = screen_width();
    let sh = screen_height();
    clear_background(Color::new(0.04, 0.03, 0.065, 1.0));

    // Crimson Bloodmoon Eclipse
    let moon = vec2(sw * 0.5, sh * 0.34);
    let mr = (sh * 0.21).clamp(90.0, 170.0);
    let pulse = 1.0 + 0.035 * (time * 2.2).sin();
    draw_circle(moon.x, moon.y, mr * 1.28 * pulse, Color::new(0.55, 0.06, 0.12, 0.22));
    draw_circle(moon.x, moon.y, mr * 1.12 * pulse, Color::new(0.86, 0.14, 0.20, 0.38));
    draw_circle(moon.x, moon.y, mr, CRIMSON);
    draw_circle(moon.x + mr * 0.10, moon.y - mr * 0.04, mr * 0.88, Color::new(0.05, 0.03, 0.08, 1.0));

    // Parallax Gothic Cathedral Spires Silhouette
    for i in 0..9 {
        let bx = sw * (i as f32 / 8.0);
        let h = sh * (0.28 + ((i * 37) % 10) as f32 * 0.025);
        let w = sw * 0.055;
        draw_rectangle(bx - w * 0.5, sh - h, w, h, Color::new(0.03, 0.02, 0.05, 0.92));
        draw_triangle(vec2(bx - w * 0.6, sh - h), vec2(bx + w * 0.6, sh - h), vec2(bx, sh - h - 58.0), Color::new(0.03, 0.02, 0.05, 0.95));
    }

    // Rising Embers
    for i in 0..32 {
        let seed = i as f32 * 41.7;
        let x = ((seed * 29.0 + (time * 18.0 + seed).sin() * 35.0) % sw + sw) % sw;
        let y = sh - ((time * (28.0 + (i % 5) as f32 * 9.0) + seed * 17.0) % sh);
        draw_circle(x, y, 2.2 + (i % 3) as f32 * 0.8, Color::new(1.0, 0.45, 0.18, 0.65));
    }

    // Carved Obsidian Dais + Live Animated Hero Silhouette
    let dais = vec2(sw * 0.5, sh * 0.86);
    draw_ellipse(dais.x, dais.y + 8.0, 120.0, 26.0, 0.0, INK);
    draw_ellipse(dais.x, dais.y + 4.0, 108.0, 20.0, 0.0, Color::new(0.14, 0.11, 0.18, 1.0));
    draw_hero_2d(
        vec2(dais.x, dais.y - 4.0),
        hero_id,
        awakened,
        time,
        time * 2.0,
        false,
        false,
        vec2(1.0, 0.0),
        1.0,
        0.0,
        false,
        1.75,
    );
}
