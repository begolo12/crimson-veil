use macroquad::prelude::*;

pub struct GameAssets {
    // Blender 5.3 V4 Game Atlases
    pub heroes: Texture2D,     // 896x2240 : 8 cols x 20 rows (112x112)
    pub portraits: Texture2D,  // 800x640  : 5 cols x 4 rows (160x160)
    pub enemies: Texture2D,    // 2400x800 : 30 cols (5 monsters x 6 frames) x 10 rows (80x80)
    pub bosses: Texture2D,     // 2592x720 : 18 cols (3 bosses x 6 frames) x 5 rows (144x144)
    pub vfx: Texture2D,        // 768x1536 : 8 cols x 16 rows (96x96)
    pub props: Texture2D,      // 560x336  : 5 cols x 3 rows (112x112)
    pub items: Texture2D,      // 384x576  : 8 cols x 12 rows (48x48)
    pub tiles: [Texture2D; 5], // 256x256 seamless biome tiles
    pub title_bg: Texture2D,   // 1280x720 Blender 3D Title Diorama

    // Blender 5.3 V5 Ornate Gothic UI/UX Kit
    pub ui_panel_frame: Texture2D,
    pub ui_btn_normal: Texture2D,
    pub ui_btn_active: Texture2D,
    pub ui_portrait_frame: Texture2D,
    pub ui_bar_frame: Texture2D,
    pub ui_title_emblem: Texture2D,
    pub ui_skill_socket: Texture2D,
}

fn load_tex(bytes: &[u8]) -> Texture2D {
    let tex = Texture2D::from_file_with_format(bytes, Some(ImageFormat::Png));
    tex.set_filter(FilterMode::Linear);
    tex
}

impl GameAssets {
    pub fn load_embedded() -> Self {
        Self {
            heroes: load_tex(include_bytes!("../assets/atlases/atlas_heroes.png")),
            portraits: load_tex(include_bytes!("../assets/atlases/atlas_portraits.png")),
            enemies: load_tex(include_bytes!("../assets/atlases/atlas_enemies.png")),
            bosses: load_tex(include_bytes!("../assets/atlases/atlas_bosses.png")),
            vfx: load_tex(include_bytes!("../assets/atlases/atlas_vfx.png")),
            props: load_tex(include_bytes!("../assets/atlases/atlas_props.png")),
            items: load_tex(include_bytes!("../assets/atlases/atlas_items.png")),
            tiles: [
                load_tex(include_bytes!("../assets/atlases/tile_0_crypt.png")),
                load_tex(include_bytes!("../assets/atlases/tile_1_bloodmoon.png")),
                load_tex(include_bytes!("../assets/atlases/tile_2_cathedral.png")),
                load_tex(include_bytes!("../assets/atlases/tile_3_frostspire.png")),
                load_tex(include_bytes!("../assets/atlases/tile_4_abyss.png")),
            ],
            title_bg: load_tex(include_bytes!("../assets/atlases/ui_title_diorama.png")),

            ui_panel_frame: load_tex(include_bytes!("../assets/ui/ui_panel_frame.png")),
            ui_btn_normal: load_tex(include_bytes!("../assets/ui/ui_btn_normal.png")),
            ui_btn_active: load_tex(include_bytes!("../assets/ui/ui_btn_active.png")),
            ui_portrait_frame: load_tex(include_bytes!("../assets/ui/ui_portrait_frame.png")),
            ui_bar_frame: load_tex(include_bytes!("../assets/ui/ui_bar_frame.png")),
            ui_title_emblem: load_tex(include_bytes!("../assets/ui/ui_title_emblem.png")),
            ui_skill_socket: load_tex(include_bytes!("../assets/ui/ui_skill_socket.png")),
        }
    }

    pub fn hero_rect(&self, hero_idx: usize, awakened: bool, frame: usize) -> Rect {
        let row = (hero_idx.min(9) * 2 + if awakened { 1 } else { 0 }) as f32;
        let col = (frame % 8) as f32;
        Rect::new(col * 112.0, row * 112.0, 112.0, 112.0)
    }

    pub fn portrait_rect(&self, hero_idx: usize, awakened: bool) -> Rect {
        let idx = hero_idx.min(9) * 2 + if awakened { 1 } else { 0 };
        let col = (idx % 5) as f32;
        let row = (idx / 5) as f32;
        Rect::new(col * 160.0, row * 160.0, 160.0, 160.0)
    }

    pub fn enemy_rect(&self, enemy_idx: usize, frame: usize) -> Rect {
        let idx = enemy_idx.min(49);
        let row = (idx / 5) as f32;
        let col = ((idx % 5) * 6 + (frame % 6)) as f32;
        Rect::new(col * 80.0, row * 80.0, 80.0, 80.0)
    }

    pub fn boss_rect(&self, boss_idx: usize, frame: usize) -> Rect {
        let idx = boss_idx.min(14);
        let row = (idx / 3) as f32;
        let col = ((idx % 3) * 6 + (frame % 6)) as f32;
        Rect::new(col * 144.0, row * 144.0, 144.0, 144.0)
    }

    pub fn vfx_rect(&self, vfx_idx: usize, frame: usize) -> Rect {
        let row = vfx_idx.min(15) as f32;
        let col = (frame % 8) as f32;
        Rect::new(col * 96.0, row * 96.0, 96.0, 96.0)
    }

    pub fn prop_rect(&self, prop_idx: usize) -> Rect {
        let idx = prop_idx.min(14);
        let col = (idx % 5) as f32;
        let row = (idx / 5) as f32;
        Rect::new(col * 112.0, row * 112.0, 112.0, 112.0)
    }

    pub fn item_rect(&self, item_idx: usize, frame: usize) -> Rect {
        let row = item_idx.min(11) as f32;
        let col = (frame % 8) as f32;
        Rect::new(col * 48.0, row * 48.0, 48.0, 48.0)
    }
}
