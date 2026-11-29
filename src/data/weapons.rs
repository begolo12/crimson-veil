#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum WeaponKind {
    MeleeCleave,
    AuraPulse,
    HomingBolt,
    OrbitRing,
    PiercingFan,
    ChainLightning,
    MeteorStrike,
    BoomerangScythe,
}

#[derive(Debug, Clone, Copy)]
pub struct WeaponDef {
    pub id: usize,
    pub name: &'static str,
    pub evo_name: &'static str,
    pub evo_passive: usize, // matching passive 0..7
    pub kind: WeaponKind,
    pub vfx_idx: usize,     // 0..15 in atlas_vfx.png
    pub base_damage: f32,
    pub base_cooldown: f32,
    pub base_area: f32,
    pub base_count: u32,
    pub color_rgb: [f32; 3],
}

// 10 Job Signature Weapons (0..9) + 8 Universal Weapons (10..17) = 18 Weapons!
pub const WEAPONS: [WeaponDef; 18] = [
    WeaponDef { id: 0, name: "Bone Cleaver", evo_name: "Crimson Executioner", evo_passive: 0, kind: WeaponKind::MeleeCleave, vfx_idx: 0, base_damage: 34.0, base_cooldown: 1.05, base_area: 125.0, base_count: 1, color_rgb: [1.0, 0.22, 0.18] },
    WeaponDef { id: 1, name: "Voodoo Totem", evo_name: "Plague Sovereign Totem", evo_passive: 4, kind: WeaponKind::AuraPulse, vfx_idx: 1, base_damage: 22.0, base_cooldown: 1.25, base_area: 145.0, base_count: 1, color_rgb: [0.30, 1.0, 0.28] },
    WeaponDef { id: 2, name: "Eclipse Orbs", evo_name: "Astral Cataclysm", evo_passive: 2, kind: WeaponKind::HomingBolt, vfx_idx: 2, base_damage: 26.0, base_cooldown: 0.90, base_area: 48.0, base_count: 2, color_rgb: [0.72, 0.28, 1.0] },
    WeaponDef { id: 3, name: "Chrono Pendulum", evo_name: "Eternity Singularity", evo_passive: 3, kind: WeaponKind::OrbitRing, vfx_idx: 3, base_damage: 24.0, base_cooldown: 1.40, base_area: 130.0, base_count: 2, color_rgb: [0.18, 0.92, 1.0] },
    WeaponDef { id: 4, name: "Phantom Kunai", evo_name: "Void Rift Blades", evo_passive: 5, kind: WeaponKind::PiercingFan, vfx_idx: 4, base_damage: 21.0, base_cooldown: 0.65, base_area: 36.0, base_count: 3, color_rgb: [0.16, 0.95, 1.0] },
    WeaponDef { id: 5, name: "Venom Needles", evo_name: "Blight Tempest", evo_passive: 1, kind: WeaponKind::PiercingFan, vfx_idx: 5, base_damage: 18.0, base_cooldown: 0.58, base_area: 34.0, base_count: 4, color_rgb: [0.34, 1.0, 0.22] },
    WeaponDef { id: 6, name: "Quake Hammer", evo_name: "Molten Earthshaker", evo_passive: 6, kind: WeaponKind::AuraPulse, vfx_idx: 6, base_damage: 42.0, base_cooldown: 1.45, base_area: 155.0, base_count: 1, color_rgb: [1.0, 0.58, 0.16] },
    WeaponDef { id: 7, name: "Gale Lance", evo_name: "Stormwing Spear", evo_passive: 7, kind: WeaponKind::PiercingFan, vfx_idx: 7, base_damage: 30.0, base_cooldown: 0.82, base_area: 44.0, base_count: 2, color_rgb: [0.45, 0.95, 1.0] },
    WeaponDef { id: 8, name: "Blood Lance", evo_name: "Sanguine Impaler", evo_passive: 0, kind: WeaponKind::HomingBolt, vfx_idx: 8, base_damage: 32.0, base_cooldown: 0.88, base_area: 46.0, base_count: 2, color_rgb: [1.0, 0.12, 0.22] },
    WeaponDef { id: 9, name: "Soul Scythe", evo_name: "Reaper's Dominion", evo_passive: 2, kind: WeaponKind::BoomerangScythe, vfx_idx: 9, base_damage: 35.0, base_cooldown: 1.15, base_area: 60.0, base_count: 1, color_rgb: [0.68, 0.26, 1.0] },
    // 8 Universal Weapons
    WeaponDef { id: 10, name: "Storm Grimoire", evo_name: "Tempest Cataclysm", evo_passive: 1, kind: WeaponKind::ChainLightning, vfx_idx: 10, base_damage: 38.0, base_cooldown: 1.35, base_area: 120.0, base_count: 2, color_rgb: [0.28, 0.92, 1.0] },
    WeaponDef { id: 11, name: "Hellfire Meteor", evo_name: "Apocalypse Star", evo_passive: 3, kind: WeaponKind::MeteorStrike, vfx_idx: 11, base_damage: 55.0, base_cooldown: 2.10, base_area: 145.0, base_count: 1, color_rgb: [1.0, 0.36, 0.10] },
    WeaponDef { id: 12, name: "Frost Nova", evo_name: "Absolute Zero", evo_passive: 4, kind: WeaponKind::AuraPulse, vfx_idx: 12, base_damage: 25.0, base_cooldown: 1.50, base_area: 165.0, base_count: 1, color_rgb: [0.30, 0.90, 1.0] },
    WeaponDef { id: 13, name: "Void Singularity", evo_name: "Event Horizon", evo_passive: 2, kind: WeaponKind::MeteorStrike, vfx_idx: 13, base_damage: 44.0, base_cooldown: 1.85, base_area: 140.0, base_count: 1, color_rgb: [0.65, 0.18, 1.0] },
    WeaponDef { id: 14, name: "Crimson Whip", evo_name: "Bloodmoon Lash", evo_passive: 0, kind: WeaponKind::MeleeCleave, vfx_idx: 0, base_damage: 29.0, base_cooldown: 0.95, base_area: 140.0, base_count: 1, color_rgb: [1.0, 0.16, 0.26] },
    WeaponDef { id: 15, name: "Runic Chakram", evo_name: "Astral Sawblade", evo_passive: 5, kind: WeaponKind::BoomerangScythe, vfx_idx: 4, base_damage: 27.0, base_cooldown: 1.05, base_area: 52.0, base_count: 2, color_rgb: [0.95, 0.78, 0.25] },
    WeaponDef { id: 16, name: "Spirit Orbit", evo_name: "Phantom Halo", evo_passive: 6, kind: WeaponKind::OrbitRing, vfx_idx: 2, base_damage: 20.0, base_cooldown: 1.20, base_area: 120.0, base_count: 3, color_rgb: [0.55, 0.85, 1.0] },
    WeaponDef { id: 17, name: "Plague Flask", evo_name: "Blight Cataclysm", evo_passive: 7, kind: WeaponKind::MeteorStrike, vfx_idx: 5, base_damage: 36.0, base_cooldown: 1.65, base_area: 135.0, base_count: 1, color_rgb: [0.32, 1.0, 0.24] },
];

#[derive(Debug, Clone, Copy)]
pub struct PassiveDef {
    pub id: usize,
    pub name: &'static str,
    pub desc: &'static str,
}

pub const PASSIVES: [PassiveDef; 8] = [
    PassiveDef { id: 0, name: "Vampiric Fang", desc: "+12% Damage & +2% Lifesteal per lv" },
    PassiveDef { id: 1, name: "Tome of Haste", desc: "-8% Weapon Cooldown per lv" },
    PassiveDef { id: 2, name: "Arcane Lens", desc: "+15% Attack Area per lv" },
    PassiveDef { id: 3, name: "Duplicator Sigil", desc: "+1 Projectile / Strike every 2 lvs" },
    PassiveDef { id: 4, name: "Vitality Heart", desc: "+25 Max HP & +0.6 HP/s Regen per lv" },
    PassiveDef { id: 5, name: "Shadow Cloak", desc: "+8% Move Speed & +6% Crit per lv" },
    PassiveDef { id: 6, name: "Obsidian Plate", desc: "+2 Armor & +10% Knockback per lv" },
    PassiveDef { id: 7, name: "Soul Magnet", desc: "+35% Pickup Radius & +10% EXP per lv" },
];
