#[derive(Debug, Clone, Copy)]
pub struct RealmDef {
    pub id: usize,
    pub name: &'static str,
    pub tile_idx: usize,
    pub prop_indices: [usize; 3], // 3D biome landmarks from atlas_props
    pub fog_rgb: [f32; 3],
}

pub const REALMS: [RealmDef; 5] = [
    RealmDef { id: 0, name: "Ashen Crypt", tile_idx: 0, prop_indices: [3, 4, 12], fog_rgb: [0.06, 0.06, 0.09] },
    RealmDef { id: 1, name: "Bloodmoon Courtyard", tile_idx: 1, prop_indices: [3, 5, 6], fog_rgb: [0.11, 0.03, 0.05] },
    RealmDef { id: 2, name: "Blighted Cathedral", tile_idx: 2, prop_indices: [3, 7, 11], fog_rgb: [0.04, 0.09, 0.05] },
    RealmDef { id: 3, name: "Frostspire Ruin", tile_idx: 3, prop_indices: [8, 9, 13], fog_rgb: [0.05, 0.09, 0.14] },
    RealmDef { id: 4, name: "Abyssal Sanctum", tile_idx: 4, prop_indices: [10, 13, 14], fog_rgb: [0.07, 0.03, 0.12] },
];

#[derive(Debug, Clone, Copy)]
pub struct ChapterDef {
    pub id: usize,          // 0..14
    pub realm: usize,       // 0..4
    pub name: &'static str,
    pub boss_id: usize,     // 0..14
    pub duration_sec: f32,  // Boss spawns at duration_sec (e.g. 240s = 4:00)
    pub hp_scale: f32,
    pub reward_gold: u64,
    pub reward_shards: u64,
}

pub const CHAPTERS: [ChapterDef; 15] = [
    ChapterDef { id: 0, realm: 0, name: "Ch 1: Outer Catacombs", boss_id: 0, duration_sec: 210.0, hp_scale: 1.0, reward_gold: 220, reward_shards: 6 },
    ChapterDef { id: 1, realm: 0, name: "Ch 2: Lantern Ossuary", boss_id: 1, duration_sec: 220.0, hp_scale: 1.18, reward_gold: 260, reward_shards: 8 },
    ChapterDef { id: 2, realm: 0, name: "Ch 3: Barrow Throne", boss_id: 2, duration_sec: 240.0, hp_scale: 1.35, reward_gold: 320, reward_shards: 10 },
    ChapterDef { id: 3, realm: 1, name: "Ch 4: Crimson Gates", boss_id: 3, duration_sec: 240.0, hp_scale: 1.55, reward_gold: 380, reward_shards: 12 },
    ChapterDef { id: 4, realm: 1, name: "Ch 5: Rose Garden of Blood", boss_id: 4, duration_sec: 240.0, hp_scale: 1.75, reward_gold: 440, reward_shards: 14 },
    ChapterDef { id: 5, realm: 1, name: "Ch 6: Bloodmoon Keep", boss_id: 5, duration_sec: 255.0, hp_scale: 2.00, reward_gold: 520, reward_shards: 16 },
    ChapterDef { id: 6, realm: 2, name: "Ch 7: Plague Undercroft", boss_id: 6, duration_sec: 255.0, hp_scale: 2.25, reward_gold: 600, reward_shards: 18 },
    ChapterDef { id: 7, realm: 2, name: "Ch 8: Nave of Pestilence", boss_id: 7, duration_sec: 255.0, hp_scale: 2.55, reward_gold: 680, reward_shards: 20 },
    ChapterDef { id: 8, realm: 2, name: "Ch 9: The Blighted Belfry", boss_id: 8, duration_sec: 270.0, hp_scale: 2.85, reward_gold: 780, reward_shards: 24 },
    ChapterDef { id: 9, realm: 3, name: "Ch 10: Howling Glacier", boss_id: 9, duration_sec: 270.0, hp_scale: 3.20, reward_gold: 880, reward_shards: 26 },
    ChapterDef { id: 10, realm: 3, name: "Ch 11: Permafrost Citadel", boss_id: 10, duration_sec: 270.0, hp_scale: 3.60, reward_gold: 980, reward_shards: 30 },
    ChapterDef { id: 11, realm: 3, name: "Ch 12: Shattered Spire", boss_id: 11, duration_sec: 285.0, hp_scale: 4.00, reward_gold: 1100, reward_shards: 34 },
    ChapterDef { id: 12, realm: 4, name: "Ch 13: Rift Threshold", boss_id: 12, duration_sec: 285.0, hp_scale: 4.50, reward_gold: 1250, reward_shards: 38 },
    ChapterDef { id: 13, realm: 4, name: "Ch 14: Astral Labyrinth", boss_id: 13, duration_sec: 285.0, hp_scale: 5.10, reward_gold: 1450, reward_shards: 44 },
    ChapterDef { id: 14, realm: 4, name: "Ch 15: Throne of the Eclipse", boss_id: 14, duration_sec: 300.0, hp_scale: 5.80, reward_gold: 1800, reward_shards: 55 },
];

#[derive(Debug, Clone, Copy)]
pub struct EndlessBoonDef {
    pub id: usize,
    pub name: &'static str,
    pub desc: &'static str,
    pub is_cursed: bool,
}

pub const ENDLESS_BOONS: [EndlessBoonDef; 6] = [
    EndlessBoonDef { id: 0, name: "Titan's Blessing", desc: "+25% All Damage & Full Heal", is_cursed: false },
    EndlessBoonDef { id: 1, name: "Chrono Surge", desc: "-15% All Cooldowns & +15% Speed", is_cursed: false },
    EndlessBoonDef { id: 2, name: "Astral Overflow", desc: "+2 Extra Projectiles & +25% Area", is_cursed: false },
    EndlessBoonDef { id: 3, name: "Awakening Catalyst", desc: "+50% Awakening Charge & Instant Full Gauge", is_cursed: false },
    EndlessBoonDef { id: 4, name: "Cursed Greed Pact", desc: "+60% Currency Drops, Enemies +20% Speed", is_cursed: true },
    EndlessBoonDef { id: 5, name: "Bloodmoon Frenzy", desc: "+45% Damage & +50% Currency, Enemies +25% HP", is_cursed: true },
];
