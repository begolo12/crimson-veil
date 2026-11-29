use macroquad::prelude::*;

pub struct GameAssets {
    pub heroes: Texture2D,      // 896x2240 : 8 cols x 20 rows (112x112)
    pub portraits: Texture2D,   // 800x640  : 5 cols x 4 rows (160x160)
    pub enemies: Texture2D,     // 2400x800 : 30 cols (5 monsters x 6 frames) x 10 rows (80x80)
    pub bosses: Texture2D,      // 2592x720 : 18 cols (3 bosses x 6 frames) x 5 rows (144x144)
    pub vfx: Texture2D,         // 768x1536 : 8 cols x 16 rows (96x96)
    pub props: Texture2D,       // 560x336  : 5 cols x 3 rows (112x112)
    pub items: Texture2D,       // 384x576  : 8 cols x 12 rows (48x48)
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
        let col = (frame % 8) as f32;
        (vec2(col / 8.0, row / 20.0), vec2((col + 1.0) / 8.0, (row + 1.0) / 20.0))
    }

    pub fn portrait_rect(&self, hero_idx: usize, awakened: bool) -> Rect {
        let idx = hero_idx.min(9) * 2 + if awakened { 1 } else { 0 };
        let col = (idx % 5) as f32;
        let row = (idx / 5) as f32;
        Rect::new(col * 160.0, row * 160.0, 160.0, 160.0)
    }

    pub fn enemy_uv(&self, enemy_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let idx = enemy_idx.min(49);
        let row = (idx / 5) as f32;
        let col = ((idx % 5) * 6 + (frame % 6)) as f32;
        (vec2(col / 30.0, row / 10.0), vec2((col + 1.0) / 30.0, (row + 1.0) / 10.0))
    }

    pub fn enemy_rect(&self, enemy_idx: usize, frame: usize) -> Rect {
        let idx = enemy_idx.min(49);
        let row = (idx / 5) as f32;
        let col = ((idx % 5) * 6 + (frame % 6)) as f32;
        Rect::new(col * 80.0, row * 80.0, 80.0, 80.0)
    }

    pub fn boss_uv(&self, boss_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let idx = boss_idx.min(14);
        let row = (idx / 3) as f32;
        let col = ((idx % 3) * 6 + (frame % 6)) as f32;
        (vec2(col / 18.0, row / 5.0), vec2((col + 1.0) / 18.0, (row + 1.0) / 5.0))
    }

    pub fn boss_rect(&self, boss_idx: usize, frame: usize) -> Rect {
        let idx = boss_idx.min(14);
        let row = (idx / 3) as f32;
        let col = ((idx % 3) * 6 + (frame % 6)) as f32;
        Rect::new(col * 144.0, row * 144.0, 144.0, 144.0)
    }

    pub fn vfx_uv(&self, vfx_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let row = vfx_idx.min(15) as f32;
        let col = (frame % 8) as f32;
        (vec2(col / 8.0, row / 16.0), vec2((col + 1.0) / 8.0, (row + 1.0) / 16.0))
    }

    pub fn prop_uv(&self, prop_idx: usize) -> (Vec2, Vec2) {
        let idx = prop_idx.min(14);
        let col = (idx % 5) as f32;
        let row = (idx / 5) as f32;
        (vec2(col / 5.0, row / 3.0), vec2((col + 1.0) / 5.0, (row + 1.0) / 3.0))
    }

    pub fn item_uv(&self, item_idx: usize, frame: usize) -> (Vec2, Vec2) {
        let row = item_idx.min(11) as f32;
        let col = (frame % 8) as f32;
        (vec2(col / 8.0, row / 12.0), vec2((col + 1.0) / 8.0, (row + 1.0) / 12.0))
    }
}
