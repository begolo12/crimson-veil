use crate::assets::GameAssets;
use crate::data::stages::REALMS;
use crate::game::{RunState, ARENA_HALF};
use macroquad::prelude::*;
use std::f32::consts::PI;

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
        // CRITICAL: Macroquad 0.4 Camera2D::matrix() already applies invert_y = -1.0 for screen rendering,
        // so zoom.y MUST be POSITIVE to keep +Y pointing DOWN (right-side up!).
        Camera2D {
            target: vec2(run.cam_pos.x + sx, run.cam_pos.y + sy),
            zoom: vec2(2.0 * zoom_scale / sw, 2.0 * zoom_scale / sh),
            ..Default::default()
        }
    }

    pub fn draw_world(&self, run: &RunState, assets: &GameAssets, shake_strength: f32) -> Camera2D {
        let rdef = &REALMS[run.realm];
        clear_background(Color::new(rdef.fog_rgb[0], rdef.fog_rgb[1], rdef.fog_rgb[2], 1.0));

        let cam = self.make_camera(run, shake_strength);
        set_camera(&cam);

        // 1. Seamless Blender 5.3 Sculpted Biome Floor Tiles
        let tile_tex = &assets.tiles[rdef.tile_idx];
        let tile_sz = 220.0f32;
        let cx0 = (run.cam_pos.x / tile_sz).floor() as i32;
        let cy0 = (run.cam_pos.y / tile_sz).floor() as i32;
        for gx in (cx0 - 5)..=(cx0 + 5) {
            for gy in (cy0 - 4)..=(cy0 + 4) {
                let x = gx as f32 * tile_sz;
                let y = gy as f32 * tile_sz;
                if x.abs() > ARENA_HALF + tile_sz || y.abs() > ARENA_HALF + tile_sz { continue; }
                draw_texture_ex(
                    tile_tex,
                    x,
                    y,
                    Color::new(0.86, 0.84, 0.90, 1.0),
                    DrawTextureParams { dest_size: Some(vec2(tile_sz, tile_sz)), ..Default::default() },
                );
            }
        }
        // Arena Boundary
        draw_rectangle_lines(-ARENA_HALF, -ARENA_HALF, ARENA_HALF * 2.0, ARENA_HALF * 2.0, 10.0, CRIMSON);
        draw_rectangle_lines(-ARENA_HALF + 8.0, -ARENA_HALF + 8.0, ARENA_HALF * 2.0 - 16.0, ARENA_HALF * 2.0 - 16.0, 3.0, GOLD_STAIN);

        // 2. Persistent Ground Decals (Crimson / Ink Splatters)
        for dec in &run.decals {
            let a = (dec.life / dec.max_life).clamp(0.0, 1.0) * 0.58;
            let c = Color::new(dec.color.r, dec.color.g, dec.color.b, a);
            draw_circle(dec.pos.x, dec.pos.y, dec.radius, c);
            for k in 0..3 {
                let ang = dec.seed + k as f32 * 2.1;
                draw_circle(dec.pos.x + ang.cos() * dec.radius * 0.9, dec.pos.y + ang.sin() * dec.radius * 0.9, dec.radius * 0.35, c);
            }
        }

        // 3. Ground Telegraphs & Blood Shrine Rings
        draw_circle_lines(
            run.player_pos.x,
            run.player_pos.y + 4.0,
            if run.is_awakened_active() { 56.0 } else { 32.0 },
            2.0,
            if run.is_awakened_active() { Color::new(1.0, 0.72, 0.20, 0.65) } else { Color::new(0.55, 0.68, 0.95, 0.25) },
        );
        for tz in &run.telegraphs {
            let p = 1.0 - (tz.timer / tz.max_time).clamp(0.0, 1.0);
            draw_circle(tz.pos.x, tz.pos.y, tz.radius * p, Color::new(tz.color.r, tz.color.g, tz.color.b, 0.16 + 0.22 * p));
            draw_circle_lines(tz.pos.x, tz.pos.y, tz.radius, 2.5, tz.color);
            draw_circle_lines(tz.pos.x, tz.pos.y, tz.radius * p, 1.6, Color::new(1.0, 0.94, 0.88, 0.75));
        }

        let cull_r2 = 880.0 * 880.0;

        // 4. Blender 8-Frame Spinning Pickups
        let spin_fr = (run.elapsed * 10.0) as usize;
        for pk in &run.pickups {
            if pk.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            let bob = (run.elapsed * 5.0 + pk.pos.x * 0.03).sin() * 3.5 + pk.y_height * 0.45;
            draw_ellipse(pk.pos.x, pk.pos.y + 4.0, 9.0, 4.5, 0.0, Color::new(0.0, 0.0, 0.0, 0.38));
            let sr = assets.item_rect(pk.item_idx, spin_fr);
            draw_texture_ex(
                &assets.items,
                pk.pos.x - 18.0,
                pk.pos.y - 32.0 - bob,
                WHITE,
                DrawTextureParams { dest_size: Some(vec2(36.0, 36.0)), source: Some(sr), ..Default::default() },
            );
        }

        // 5. Dash / Awakening Blender Afterimages
        for af in &run.afterimages {
            let alpha = (af.timer / af.max_time).clamp(0.0, 1.0) * 0.45;
            let sz = if af.awakened { 104.0 } else { 90.0 };
            let sr = assets.hero_rect(run.hero_id, af.awakened, af.frame);
            let col = if af.awakened { Color::new(1.0, 0.76, 0.25, alpha) } else { Color::new(0.45, 0.88, 1.0, alpha) };
            draw_texture_ex(
                &assets.heroes,
                af.pos.x - sz * 0.5,
                af.pos.y - sz * 0.86 - af.y_height * 0.45,
                col,
                DrawTextureParams { dest_size: Some(vec2(sz, sz)), source: Some(sr), flip_x: af.facing_left, ..Default::default() },
            );
        }

        // 6. Strict Y-Sorted 2D Blender Entities (Props, Player, 50 Monsters, 15 Bosses)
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
                    if p.kind == 2 {
                        draw_circle_lines(p.pos.x, p.pos.y, 110.0, 2.0, Color::new(0.95, 0.16, 0.26, 0.50));
                        if p.capture_progress > 0.01 {
                            draw_circle(p.pos.x, p.pos.y, 110.0 * p.capture_progress.clamp(0.0, 1.0), Color::new(0.95, 0.16, 0.26, 0.18));
                        }
                    }
                    let sz = if p.kind == 0 { 104.0 } else { 84.0 };
                    draw_ellipse(p.pos.x, p.pos.y + 4.0, sz * 0.28, sz * 0.12, 0.0, Color::new(0.0, 0.0, 0.0, 0.44));
                    let sr = assets.prop_rect(p.prop_idx);
                    draw_texture_ex(
                        &assets.props,
                        p.pos.x - sz * 0.5,
                        p.pos.y - sz * 0.86,
                        WHITE,
                        DrawTextureParams { dest_size: Some(vec2(sz, sz)), source: Some(sr), ..Default::default() },
                    );
                }
                DrawKind::Player => {
                    let moving = run.player_anim_speed > 1.0;
                    let bob = if moving { run.player_anim.sin().abs() * 5.5 } else { (run.elapsed * 3.5).sin() * 2.0 };
                    let lean = if moving { if run.player_facing_left { -0.065 } else { 0.065 } } else { 0.0 };
                    let lunge = run.aim_dir.normalize_or_zero() * (run.attack_swing * 8.0);
                    let base_sz = if run.is_awakened_active() { 108.0 } else { 94.0 };
                    let w = base_sz * run.player_squash;
                    let h = base_sz / run.player_squash.max(0.76);
                    draw_ellipse(run.player_pos.x, run.player_pos.y + 4.0, 24.0, 10.0, 0.0, Color::new(0.0, 0.0, 0.0, 0.46));
                    let sr = assets.hero_rect(run.hero_id, run.is_awakened_active(), run.player_anim as usize);
                    let col = if run.invuln_timer > 0.0 && ((run.elapsed * 20.0) as i32 % 2 == 0) {
                        Color::new(1.0, 0.48, 0.48, 1.0)
                    } else {
                        WHITE
                    };
                    draw_texture_ex(
                        &assets.heroes,
                        run.player_pos.x + lunge.x - w * 0.5,
                        run.player_pos.y + lunge.y - h * 0.86 - bob - run.player_y * 0.5,
                        col,
                        DrawTextureParams {
                            dest_size: Some(vec2(w, h)),
                            source: Some(sr),
                            flip_x: run.player_facing_left,
                            rotation: lean,
                            ..Default::default()
                        },
                    );
                }
                DrawKind::Enemy(i) => {
                    let e = &run.enemies[i];
                    let fr = e.anim_phase as usize;
                    let bob = e.anim_phase.sin().abs() * 3.5;
                    let lean = if e.facing_left { -0.045 } else { 0.045 };
                    if e.is_boss {
                        let sz = 186.0;
                        draw_ellipse(e.pos.x, e.pos.y + 6.0, 48.0, 20.0, 0.0, Color::new(0.0, 0.0, 0.0, 0.52));
                        if e.phase2 {
                            draw_circle_lines(e.pos.x, e.pos.y + 4.0, 56.0, 2.5, CRIMSON);
                        }
                        let sr = assets.boss_rect(e.kind_id, fr);
                        let col = if e.hit_flash > 0.0 { Color::new(1.0, 0.92, 0.92, 1.0) } else if e.phase2 { Color::new(1.0, 0.72, 0.72, 1.0) } else { WHITE };
                        draw_texture_ex(
                            &assets.bosses,
                            e.pos.x - sz * 0.5,
                            e.pos.y - sz * 0.86 - bob - e.y_height * 0.5,
                            col,
                            DrawTextureParams { dest_size: Some(vec2(sz, sz)), source: Some(sr), flip_x: e.facing_left, rotation: lean * 0.6, ..Default::default() },
                        );
                    } else {
                        let sz = 74.0 * e.scale;
                        draw_ellipse(e.pos.x, e.pos.y + 4.0, sz * 0.28, sz * 0.12, 0.0, Color::new(0.0, 0.0, 0.0, 0.42));
                        if e.is_elite {
                            draw_circle_lines(e.pos.x, e.pos.y + 2.0, sz * 0.36, 1.8, GOLD_STAIN);
                        }
                        let sr = assets.enemy_rect(e.kind_id, fr);
                        let col = if e.hit_flash > 0.0 {
                            Color::new(1.0, 0.94, 0.94, 1.0)
                        } else if e.is_elite {
                            Color::new(1.0, 0.85, 0.48, 1.0)
                        } else {
                            WHITE
                        };
                        draw_texture_ex(
                            &assets.enemies,
                            e.pos.x - sz * 0.5,
                            e.pos.y - sz * 0.86 - bob - e.y_height * 0.5,
                            col,
                            DrawTextureParams { dest_size: Some(vec2(sz, sz)), source: Some(sr), flip_x: e.facing_left, rotation: lean, ..Default::default() },
                        );
                    }
                }
            }
        }

        // 7. Combat VFX: Slash Smears, Shockwaves, Lightning, Blender 8-Frame VFX & Projectiles, Particles
        for sl in &run.slashes {
            draw_slash_arc_2d(sl.pos, sl.angle, sl.arc_span, sl.radius, sl.color, (sl.timer / sl.duration).clamp(0.0, 1.0));
        }
        for sw in &run.shockwaves {
            let p = (sw.timer / sw.duration).clamp(0.0, 1.0);
            let r = sw.max_radius * (1.0 - (1.0 - p).powi(3));
            let a = (1.0 - p) * 0.88;
            draw_circle_lines(sw.pos.x, sw.pos.y, r, 3.8 * (1.0 - p * 0.5), Color::new(sw.color.r, sw.color.g, sw.color.b, a));
            draw_circle_lines(sw.pos.x, sw.pos.y, r * 0.88, 1.5, Color::new(1.0, 0.96, 0.90, a * 0.7));
        }
        for lb in &run.lightnings {
            let a = (1.0 - lb.timer / lb.duration).clamp(0.0, 1.0);
            draw_lightning_2d(lb.from, lb.to, lb.color, a, run.elapsed);
        }
        for pr in &run.projectiles {
            if pr.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            let sz = (pr.radius * 2.5).clamp(38.0, 68.0);
            let sr = assets.vfx_rect(pr.vfx_idx, (run.elapsed * 14.0) as usize);
            draw_texture_ex(
                &assets.vfx,
                pr.pos.x - sz * 0.5,
                pr.pos.y - sz * 0.5 - pr.y_height * 0.4,
                pr.color,
                DrawTextureParams { dest_size: Some(vec2(sz, sz)), source: Some(sr), ..Default::default() },
            );
        }
        for v in &run.vfx {
            let fr = ((v.timer / v.duration) * 8.0).min(7.0) as usize;
            let sz = 88.0 * v.scale;
            let sr = assets.vfx_rect(v.vfx_idx, fr);
            draw_texture_ex(
                &assets.vfx,
                v.pos.x - sz * 0.5,
                v.pos.y - sz * 0.5 - v.y_height * 0.4,
                WHITE,
                DrawTextureParams { dest_size: Some(vec2(sz, sz)), source: Some(sr), ..Default::default() },
            );
        }
        for pt in &run.particles {
            let a = (pt.life / pt.max_life).clamp(0.0, 1.0);
            let r = pt.size * (0.35 + 0.65 * a);
            draw_circle(pt.pos.x, pt.pos.z - pt.pos.y * 0.5, r, Color::new(pt.color.r, pt.color.g, pt.color.b, pt.color.a * a));
        }

        set_default_camera();
        draw_atmospheric_vignette(run.realm, run.is_awakened_active(), run.blood_moon_timer > 0.0, run.elapsed);
        cam
    }
}

pub fn world_to_screen(cam: &Camera2D, world: Vec2) -> Vec2 {
    cam.world_to_screen(world)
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
        let c = Color::new(col.r, col.g, col.b, alpha * 0.82);
        draw_triangle(p0_out, p1_out, p0_in, c);
        draw_triangle(p1_out, p1_in, p0_in, c);
        draw_line(p0_out.x, p0_out.y, p1_out.x, p1_out.y, 2.6, Color::new(1.0, 0.96, 0.92, alpha));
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
        draw_line(prev.x, prev.y, cur.x, cur.y, 5.2, Color::new(col.r, col.g, col.b, alpha * 0.55));
        draw_line(prev.x, prev.y, cur.x, cur.y, 2.0, Color::new(1.0, 0.98, 1.0, alpha));
        prev = cur;
    }
}

fn draw_atmospheric_vignette(realm: usize, awakened: bool, blood_moon: bool, time: f32) {
    let sw = screen_width();
    let sh = screen_height();
    let edge = if awakened {
        Color::new(0.28, 0.14, 0.02, 0.24 + 0.05 * (time * 6.0).sin())
    } else if blood_moon {
        Color::new(0.32, 0.02, 0.05, 0.25)
    } else {
        match realm {
            1 => Color::new(0.14, 0.02, 0.04, 0.20),
            3 => Color::new(0.02, 0.06, 0.12, 0.18),
            _ => Color::new(0.02, 0.015, 0.04, 0.22),
        }
    };
    let bar = (sh * 0.09).max(46.0);
    draw_rectangle(0.0, 0.0, sw, bar, Color::new(edge.r, edge.g, edge.b, edge.a * 0.78));
    draw_rectangle(0.0, sh - bar, sw, bar, Color::new(edge.r, edge.g, edge.b, edge.a * 0.85));
    draw_rectangle(0.0, 0.0, bar, sh, Color::new(edge.r, edge.g, edge.b, edge.a * 0.60));
    draw_rectangle(sw - bar, 0.0, bar, sh, Color::new(edge.r, edge.g, edge.b, edge.a * 0.60));
}
