use macroquad::prelude::*;

pub struct GameAssets {
    pub heroes: Texture2D,      // 384x1920 : 4 cols x 20 rows (row = hero*2 + awakened)
    pub portraits: Texture2D,   // 640x512  : 5 cols x 4 rows (idx = hero*2 + awakened)
    pub enemies: Texture2D,     // 1600x800 : 20 cols (5 monsters x 4 frames) x 10 rows
    pub bosses: Texture2D,      // 1728x720 : 12 cols (3 bosses x 4 frames) x 5 rows
    pub vfx: Texture2D,         // 576x1536 : 6 cols x 16 rows
    pub props: Texture2D,       // 480x288  : 5 cols x 3 rows
    pub items: Texture2D,       // 288x576  : 6 cols x 12 rows
    pub tiles: [Texture2D; 5],  // 256x256 seamless biome tiles
    pub title_bg: Texture2D,    // 1280x720 Blender 3D Title Diorama
}

fn load_tex(bytes: &[u8], filter: FilterMode) -> Texture2D {
    let tex = Texture2D::from_file_with_format(bytes, Some(ImageFormat::Png));
    tex.set_filter(filter);
    tex
}

impl GameAssets {
    pub fn load_embedded() -> Self {
        let heroes = load_tex(include_bytes!("../assets/atlases/atlas_heroes.png"), FilterMode::Linear);
        let portraits = load_tex(include_bytes!("../assets/atlases/atlas_portraits.png"), FilterMode::Linear);
        let enemies = load_tex(include_bytes!("../assets/atlases/atlas_enemies.png"), FilterMode::Linear);
        let bosses = load_tex(include_bytes!("../assets/atlases/atlas_bosses.png"), FilterMode::Linear);
        let vfx = load_tex(include_bytes!("../assets/atlases/atlas_vfx.png"), FilterMode::Linear);
        let props = load_tex(include_bytes!("../assets/atlases/atlas_props.png"), FilterMode::Linear);
        let items = load_tex(include_bytes!("../assets/atlases/atlas_items.png"), FilterMode::Linear);
        let tiles = [
            load_tex(include_bytes!("../assets/atlases/tile_0_crypt.png"), FilterMode::Linear),
            load_tex(include_bytes!("../assets/atlases/tile_1_bloodmoon.png"), FilterMode::Linear),
            load_tex(include_bytes!("../assets/atlases/tile_2_cathedral.png"), FilterMode::Linear),
            load_tex(include_bytes!("../assets/atlases/tile_3_frostspire.png"), FilterMode::Linear),
            load_tex(include_bytes!("../assets/atlases/tile_4_abyss.png"), FilterMode::Linear),
        ];
        let title_bg = load_tex(include_bytes!("../assets/atlases/ui_title_diorama.png"), FilterMode::Linear);
        Self { heroes, portraits, enemies, bosses, vfx, props, items, tiles, title_bg }
    }

    pub fn hero_uv(&self, hero_idx: usize, awakened: bool, frame: usize) -> (Vec2, Vec2) {
        let row = (hero_idx.min(9) * 2 + if awakened { 1 } else { 0 }) as f32;
        let col = (frame % 4) as f32;
        (vec2(col / 4.0, row / 20.0), vec2((col + 1.0) / 4.0, (row + 1.0) / 20.0))
    }

    pub fn hero_rect(&self, hero_idx: usize, awakened: bool, frame: usize) -> Rect {
        let row = (hero_idx.min(9) * 2 + if awakened { 1 } else { 0 }) as f32;
        let col = (frame % 4) as f32;
        Rect::new(col * 96.0, row * 96.0, 96.0, 96.0)
    }

    pub fn portrait_rect(&self, hero_idx: usize, awakened: bool) -> Rect {
        let idx = hero_idx.min(9) * 2 + if awakened { 1 } else { 0 };
        let col = (idx % 5) as f32;
        let row = (idx / 5) as f32;
        Rect::new(col * 128.0, row * 128.0, 128.0, 128.0)
    }

    pub fn enemy_uv(&self, enemy_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let idx = enemy_idx.min(49);
        let row = (idx / 5) as f32;
        let col = ((idx % 5) * 4 + (frame % 4)) as f32;
        (vec2(col / 20.0, row / 10.0), vec2((col + 1.0) / 20.0, (row + 1.0) / 10.0))
    }

    pub fn enemy_rect(&self, enemy_idx: usize, frame: usize) -> Rect {
        let idx = enemy_idx.min(49);
        let row = (idx / 5) as f32;
        let col = ((idx % 5) * 4 + (frame % 4)) as f32;
        Rect::new(col * 80.0, row * 80.0, 80.0, 80.0)
    }

    pub fn boss_uv(&self, boss_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let idx = boss_idx.min(14);
        let row = (idx / 3) as f32;
        let col = ((idx % 3) * 4 + (frame % 4)) as f32;
        (vec2(col / 12.0, row / 5.0), vec2((col + 1.0) / 12.0, (row + 1.0) / 5.0))
    }

    pub fn boss_rect(&self, boss_idx: usize, frame: usize) -> Rect {
        let idx = boss_idx.min(14);
        let row = (idx / 3) as f32;
        let col = ((idx % 3) * 4 + (frame % 4)) as f32;
        Rect::new(col * 144.0, row * 144.0, 144.0, 144.0)
    }

    pub fn vfx_uv(&self, vfx_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let row = vfx_idx.min(15) as f32;
        let col = (frame % 6) as f32;
        (vec2(col / 6.0, row / 16.0), vec2((col + 1.0) / 6.0, (row + 1.0) / 16.0))
    }

    pub fn prop_uv(&self, prop_idx: usize) -> (Vec2, Vec2) {
        let idx = prop_idx.min(14);
        let col = (idx % 5) as f32;
        let row = (idx / 5) as f32;
        (vec2(col / 5.0, row / 3.0), vec2((col + 1.0) / 5.0, (row + 1.0) / 3.0))
    }

    pub fn item_uv(&self, item_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let row = item_idx.min(11) as f32;
        let col = (frame % 6) as f32;
        (vec2(col / 6.0, row / 12.0), vec2((col + 1.0) / 6.0, (row + 1.0) / 12.0))
    }
}
