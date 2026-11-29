use crate::assets::GameAssets;
use crate::data::stages::REALMS;
use crate::game::{RunState, ARENA_HALF};
use macroquad::prelude::*;

pub struct Renderer25D {
    pub billboard_mat: Material,
}

const BILLBOARD_VERT: &str = r#"#version 100
attribute vec3 position;
attribute vec2 texcoord;
attribute vec4 color0;
varying lowp vec2 uv;
varying lowp vec4 color;
uniform mat4 Model;
uniform mat4 Projection;
void main() {
    gl_Position = Projection * Model * vec4(position, 1.0);
    color = color0 / 255.0;
    uv = texcoord;
}
"#;

const BILLBOARD_FRAG: &str = r#"#version 100
varying lowp vec4 color;
varying lowp vec2 uv;
uniform sampler2D Texture;
void main() {
    lowp vec4 tex = texture2D(Texture, uv);
    if (tex.a < 0.04) discard;
    gl_FragColor = tex * color;
}
"#;

impl Renderer25D {
    pub fn new() -> Self {
        let pipeline_params = PipelineParams {
            depth_test: Comparison::LessOrEqual,
            depth_write: false,
            color_blend: Some(miniquad::BlendState::new(
                miniquad::Equation::Add,
                miniquad::BlendFactor::Value(miniquad::BlendValue::SourceAlpha),
                miniquad::BlendFactor::OneMinusValue(miniquad::BlendValue::SourceAlpha),
            )),
            ..Default::default()
        };
        let billboard_mat = load_material(
            ShaderSource::Glsl { vertex: BILLBOARD_VERT, fragment: BILLBOARD_FRAG },
            MaterialParams { pipeline_params, ..Default::default() },
        )
        .expect("Failed to compile 2.5D billboard shader");
        Self { billboard_mat }
    }

    pub fn make_camera(&self, run: &RunState, shake_strength: f32) -> Camera3D {
        let s = run.trauma * run.trauma * shake_strength;
        let t = run.elapsed * 32.0;
        let sx = s * 18.0 * (t * 1.7).sin();
        let sz = s * 14.0 * (t * 2.3).sin();
        let zoom = if run.is_awakened_active() { 0.90 } else { 1.0 };
        let cx = run.cam_pos.x + sx;
        let cz = run.cam_pos.y + sz;
        Camera3D {
            position: vec3(cx, 540.0 * zoom, cz + 430.0 * zoom),
            target: vec3(cx, 0.0, cz),
            up: vec3(0.0, 1.0, 0.0),
            fovy: 38.0_f32.to_radians(),
            projection: Projection::Perspective,
            ..Default::default()
        }
    }

    pub fn draw_world(&self, run: &RunState, assets: &GameAssets, shake_strength: f32) -> Camera3D {
        let rdef = &REALMS[run.realm];
        clear_background(Color::new(rdef.fog_rgb[0], rdef.fog_rgb[1], rdef.fog_rgb[2], 1.0));
        let cam = self.make_camera(run, shake_strength);
        set_camera(&cam);

        // 1. 3D Tiled Gothic Floor Plane (around camera for crisp UVs)
        let tile_tex = &assets.tiles[rdef.tile_idx];
        let tile_sz = 220.0f32;
        let cx0 = (run.cam_pos.x / tile_sz).floor() as i32;
        let cz0 = (run.cam_pos.y / tile_sz).floor() as i32;
        for gx in (cx0 - 6)..=(cx0 + 6) {
            for gz in (cz0 - 5)..=(cz0 + 5) {
                let x0 = gx as f32 * tile_sz;
                let z0 = gz as f32 * tile_sz;
                if x0.abs() > ARENA_HALF + tile_sz || z0.abs() > ARENA_HALF + tile_sz { continue; }
                draw_ground_quad(tile_tex, x0, z0, tile_sz, WHITE);
            }
        }

        // 2. Real 3D Extruded Gothic Stone Pillars & Architectural Landmarks (genuine 3D parallax!)
        for p in &run.props {
            if p.used || p.kind != 0 || p.pos.distance_squared(run.cam_pos) > 1050.0 * 1050.0 { continue; }
            let col_tint = Color::new(0.68, 0.66, 0.74, 1.0);
            draw_cube(vec3(p.pos.x, 12.0, p.pos.y), vec3(62.0, 24.0, 62.0), Some(tile_tex), Color::new(0.45, 0.43, 0.50, 1.0));
            draw_cube(vec3(p.pos.x, 78.0, p.pos.y), vec3(44.0, 118.0, 44.0), Some(tile_tex), col_tint);
            draw_cube(vec3(p.pos.x, 144.0, p.pos.y), vec3(58.0, 18.0, 58.0), Some(tile_tex), Color::new(0.55, 0.52, 0.60, 1.0));
        }

        // 3. Ground Telegraphs, Blood Shrine rings & Warm Light Pools (y = 1.5..4.0)
        draw_ground_ring(run.player_pos.x, run.player_pos.y, if run.is_awakened_active() { 72.0 } else { 42.0 }, 2.2,
            if run.is_awakened_active() { Color::new(1.0, 0.65, 0.15, 0.55) } else { Color::new(0.55, 0.65, 0.95, 0.22) });
        for tz in &run.telegraphs {
            let p = 1.0 - (tz.timer / tz.max_time).clamp(0.0, 1.0);
            draw_ground_ring(tz.pos.x, tz.pos.y, tz.radius, 3.0, Color::new(tz.color.r, tz.color.g, tz.color.b, 0.25 + 0.35 * p));
            draw_ground_ring(tz.pos.x, tz.pos.y, tz.radius * p, 3.5, tz.color);
        }
        for prop in &run.props {
            if prop.kind == 2 && !prop.used && prop.pos.distance_squared(run.cam_pos) < 950.0 * 950.0 {
                draw_ground_ring(prop.pos.x, prop.pos.y, 110.0, 3.0, Color::new(1.0, 0.15, 0.22, 0.55));
            }
        }

        // 4. 3D Particles (footstep dust, sparks, embers)
        for pt in &run.particles {
            let a = (pt.life / pt.max_life).clamp(0.0, 1.0);
            draw_sphere(pt.pos, pt.size * (0.4 + 0.6 * a), None, Color::new(pt.color.r, pt.color.g, pt.color.b, pt.color.a * a));
        }

        // 3. Collect all 2.5D upright billboards & sort back-to-front by Z (north -> south)
        struct Bill {
            z_sort: f32,
            pos: Vec3,
            w: f32,
            h: f32,
            tex_id: u8, // 0=heroes, 1=enemies, 2=bosses, 3=vfx, 4=props, 5=items
            uv0: Vec2,
            uv1: Vec2,
            color: Color,
            flip_x: bool,
        }
        let mut bills: Vec<Bill> = Vec::with_capacity(run.enemies.len() + run.props.len() + run.pickups.len() + run.vfx.len() + 8);
        let cull_r2 = 980.0 * 980.0;

        // Dash / Awakening Afterimage Ghosts
        for af in &run.afterimages {
            let (au0, au1) = assets.hero_uv(run.hero_id, af.awakened, af.frame);
            let alpha = (af.timer / af.max_time) * 0.48;
            let sz = if af.awakened { 116.0 } else { 98.0 };
            bills.push(Bill {
                z_sort: af.pos.y - 1.0, pos: vec3(af.pos.x, af.y_height, af.pos.y),
                w: sz, h: sz, tex_id: 0, uv0: au0, uv1: au1,
                color: Color::new(0.45, 0.85, 1.0, alpha), flip_x: af.facing_left,
            });
        }

        // Player (with elastic squash-and-stretch!)
        let (huv0, huv1) = assets.hero_uv(run.hero_id, run.is_awakened_active(), run.player_anim as usize);
        let h_sz = if run.is_awakened_active() { 118.0 } else { 100.0 };
        let hw = h_sz * run.player_squash;
        let hh = h_sz / run.player_squash.max(0.75);
        draw_ground_shadow(run.player_pos.x, run.player_pos.y, 30.0);
        bills.push(Bill {
            z_sort: run.player_pos.y,
            pos: vec3(run.player_pos.x, run.player_y, run.player_pos.y),
            w: hw, h: hh, tex_id: 0, uv0: huv0, uv1: huv1,
            color: if run.invuln_timer > 0.0 && ((run.elapsed * 20.0) as i32 % 2 == 0) { Color::new(1.0, 0.5, 0.5, 1.0) } else { WHITE },
            flip_x: run.player_facing_left,
        });

        // Interactive Props (non-pillar: Blood Shrines, Cursed Chests, Candelabras)
        for p in &run.props {
            if p.used || p.kind == 0 || p.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            let (u0, u1) = assets.prop_uv(p.prop_idx);
            let sz = 92.0;
            draw_ground_shadow(p.pos.x, p.pos.y, sz * 0.32);
            bills.push(Bill { z_sort: p.pos.y, pos: vec3(p.pos.x, 0.0, p.pos.y), w: sz, h: sz, tex_id: 4, uv0: u0, uv1: u1, color: WHITE, flip_x: false });
        }

        // Enemies & Bosses
        for e in &run.enemies {
            if e.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            let fr = e.anim_phase as usize;
            let (tex_id, u0, u1, sz) = if e.is_boss {
                let (a, b) = assets.boss_uv(e.kind_id, fr);
                (2, a, b, 196.0)
            } else {
                let (a, b) = assets.enemy_uv(e.kind_id, fr);
                (1, a, b, 78.0 * e.scale)
            };
            draw_ground_shadow(e.pos.x, e.pos.y, sz * 0.32);
            let col = if e.hit_flash > 0.0 {
                Color::new(1.0, 0.95, 0.95, 1.0)
            } else if e.is_elite {
                Color::new(1.0, 0.82, 0.42, 1.0)
            } else {
                WHITE
            };
            bills.push(Bill { z_sort: e.pos.y, pos: vec3(e.pos.x, e.y_height, e.pos.y), w: sz, h: sz, tex_id, uv0: u0, uv1: u1, color: col, flip_x: e.facing_left });
        }

        // Spinning Currencies & Pickups
        let spin_fr = (run.elapsed * 9.0) as usize;
        for pk in &run.pickups {
            if pk.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            let (u0, u1) = assets.item_uv(pk.item_idx, spin_fr);
            bills.push(Bill { z_sort: pk.pos.y, pos: vec3(pk.pos.x, pk.y_height + 6.0, pk.pos.y), w: 40.0, h: 40.0, tex_id: 5, uv0: u0, uv1: u1, color: WHITE, flip_x: false });
        }

        // Projectiles & Blender VFX Animations
        for pr in &run.projectiles {
            if pr.pos.distance_squared(run.cam_pos) > cull_r2 { continue; }
            let (u0, u1) = assets.vfx_uv(pr.vfx_idx, (run.elapsed * 14.0) as usize);
            let sz = (pr.radius * 2.4).max(46.0);
            bills.push(Bill { z_sort: pr.pos.y + 5.0, pos: vec3(pr.pos.x, pr.y_height, pr.pos.y), w: sz, h: sz, tex_id: 3, uv0: u0, uv1: u1, color: pr.color, flip_x: false });
        }
        for v in &run.vfx {
            let fr = ((v.timer / v.duration) * 8.0).min(7.0) as usize;
            let (u0, u1) = assets.vfx_uv(v.vfx_idx, fr);
            let sz = 92.0 * v.scale;
            bills.push(Bill { z_sort: v.pos.y + 8.0, pos: vec3(v.pos.x, v.y_height, v.pos.y), w: sz, h: sz, tex_id: 3, uv0: u0, uv1: u1, color: WHITE, flip_x: false });
        }

        // Sort strictly back-to-front (smaller Z = farther north from camera at +Z)
        bills.sort_by(|a, b| a.z_sort.partial_cmp(&b.z_sort).unwrap_or(std::cmp::Ordering::Equal));

        gl_use_material(&self.billboard_mat);
        for b in &bills {
            let tex = match b.tex_id {
                0 => &assets.heroes,
                1 => &assets.enemies,
                2 => &assets.bosses,
                3 => &assets.vfx,
                4 => &assets.props,
                _ => &assets.items,
            };
            draw_billboard_quad(tex, b.pos, b.w, b.h, b.uv0, b.uv1, b.color, b.flip_x);
        }
        gl_use_default_material();

        set_default_camera();
        cam
    }
}

fn draw_ground_quad(tex: &Texture2D, x0: f32, z0: f32, sz: f32, col: Color) {
    let c = [col.r, col.g, col.b, col.a];
    let cb = [(c[0] * 255.0) as u8, (c[1] * 255.0) as u8, (c[2] * 255.0) as u8, (c[3] * 255.0) as u8];
    let mesh = Mesh {
        vertices: vec![
            Vertex { position: vec3(x0, 0.0, z0), uv: vec2(0.0, 0.0), color: cb, normal: vec4(0.0, 1.0, 0.0, 0.0) },
            Vertex { position: vec3(x0 + sz, 0.0, z0), uv: vec2(1.0, 0.0), color: cb, normal: vec4(0.0, 1.0, 0.0, 0.0) },
            Vertex { position: vec3(x0 + sz, 0.0, z0 + sz), uv: vec2(1.0, 1.0), color: cb, normal: vec4(0.0, 1.0, 0.0, 0.0) },
            Vertex { position: vec3(x0, 0.0, z0 + sz), uv: vec2(0.0, 1.0), color: cb, normal: vec4(0.0, 1.0, 0.0, 0.0) },
        ],
        indices: vec![0, 1, 2, 0, 2, 3],
        texture: Some(tex.clone()),
    };
    draw_mesh(&mesh);
}

pub fn project_to_screen(cam: &Camera3D, world: Vec3) -> Vec2 {
    let clip = cam.matrix().project_point3(world);
    vec2((clip.x * 0.5 + 0.5) * screen_width(), (0.5 - clip.y * 0.5) * screen_height())
}

fn draw_ground_shadow(x: f32, z: f32, r: f32) {
    draw_cylinder_ex(vec3(x, 1.2, z), r, r, 0.5, None, Color::new(0.0, 0.0, 0.0, 0.42), DrawCylinderParams { sides: 10, ..Default::default() });
}

fn draw_ground_ring(x: f32, z: f32, r: f32, y: f32, col: Color) {
    let segs = 20;
    for i in 0..segs {
        let a0 = (i as f32 / segs as f32) * std::f32::consts::TAU;
        let a1 = ((i + 1) as f32 / segs as f32) * std::f32::consts::TAU;
        draw_line_3d(vec3(x + a0.cos() * r, y, z + a0.sin() * r), vec3(x + a1.cos() * r, y, z + a1.sin() * r), col);
    }
}

fn draw_billboard_quad(tex: &Texture2D, base_pos: Vec3, w: f32, h: f32, uv0: Vec2, uv1: Vec2, col: Color, flip_x: bool) {
    let hw = w * 0.5;
    // Slight 2.5D tilt toward camera so sprites feel grounded & tall in 3D perspective
    let tilt_z = -h * 0.30;
    let top_y = h * 0.94;
    let (u_left, u_right) = if flip_x { (uv1.x, uv0.x) } else { (uv0.x, uv1.x) };
    let cb = [(col.r * 255.0) as u8, (col.g * 255.0) as u8, (col.b * 255.0) as u8, (col.a * 255.0) as u8];
    let mesh = Mesh {
        vertices: vec![
            Vertex { position: vec3(base_pos.x - hw, base_pos.y + top_y, base_pos.z + tilt_z), uv: vec2(u_left, uv0.y), color: cb, normal: vec4(0.0, 0.0, 1.0, 0.0) },
            Vertex { position: vec3(base_pos.x + hw, base_pos.y + top_y, base_pos.z + tilt_z), uv: vec2(u_right, uv0.y), color: cb, normal: vec4(0.0, 0.0, 1.0, 0.0) },
            Vertex { position: vec3(base_pos.x + hw, base_pos.y, base_pos.z), uv: vec2(u_right, uv1.y), color: cb, normal: vec4(0.0, 0.0, 1.0, 0.0) },
            Vertex { position: vec3(base_pos.x - hw, base_pos.y, base_pos.z), uv: vec2(u_left, uv1.y), color: cb, normal: vec4(0.0, 0.0, 1.0, 0.0) },
        ],
        indices: vec![0, 1, 2, 0, 2, 3],
        texture: Some(tex.clone()),
    };
    draw_mesh(&mesh);
}
