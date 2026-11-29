use crate::save::Currencies;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum RaceId {
    BloodTuskTroll = 0,
    NocturnalOwlKin = 1,
    AbyssalMantis = 2,
    ObsidianGargoyle = 3,
    HollowRevenant = 4,
}

impl RaceId {
    pub fn name(&self) -> &'static str {
        match self {
            Self::BloodTuskTroll => "Blood-Tusk Troll",
            Self::NocturnalOwlKin => "Nocturnal Owl-Kin",
            Self::AbyssalMantis => "Abyssal Mantis",
            Self::ObsidianGargoyle => "Obsidian Gargoyle",
            Self::HollowRevenant => "Hollow Revenant",
        }
    }
    pub fn racial_passive(&self) -> &'static str {
        match self {
            Self::BloodTuskTroll => "+20% Max HP & +1.2 HP/s Regen",
            Self::NocturnalOwlKin => "+18% Area & -12% Cooldown",
            Self::AbyssalMantis => "+15% Move Speed & +12% Crit",
            Self::ObsidianGargoyle => "+5 Armor & Knockback Immunity",
            Self::HollowRevenant => "+8% Lifesteal & +15% Awakening Charge",
        }
    }
}

#[derive(Debug, Clone, Copy)]
pub struct HeroDef {
    pub id: usize,
    pub race: RaceId,
    pub name: &'static str,
    pub job_title: &'static str,
    pub awakened_title: &'static str,
    pub signature_weapon: usize, // 0..9
    pub base_hp: f32,
    pub base_speed: f32,
    pub base_damage: f32,
    pub base_armor: f32,
    pub base_crit: f32,
    pub unlock_cost: Currencies,
    pub branch_a_name: &'static str,
    pub branch_a_desc: &'static str,
    pub branch_b_name: &'static str,
    pub branch_b_desc: &'static str,
    pub accent_rgb: [f32; 3],
}

pub const HEROES: [HeroDef; 10] = [
    // RACE 1: BLOOD-TUSK TROLL
    HeroDef {
        id: 0, race: RaceId::BloodTuskTroll, name: "Grul", job_title: "Skullbreaker Berserker",
        awakened_title: "Magma Warlord", signature_weapon: 0,
        base_hp: 150.0, base_speed: 195.0, base_damage: 1.15, base_armor: 3.0, base_crit: 0.10,
        unlock_cost: Currencies { gold: 0, soul_shards: 0, crimson_cores: 0, astral_essence: 0 },
        branch_a_name: "Blood Frenzy", branch_a_desc: "Awakening: +45% Atk Speed & 12% Lifesteal",
        branch_b_name: "Magma Juggernaut", branch_b_desc: "Awakening: +12 Armor & 2x Cleave Size",
        accent_rgb: [1.0, 0.22, 0.18],
    },
    HeroDef {
        id: 1, race: RaceId::BloodTuskTroll, name: "Vorka", job_title: "Totem Witchdoctor",
        awakened_title: "Blood-Spirit Shaman", signature_weapon: 1,
        base_hp: 130.0, base_speed: 190.0, base_damage: 1.05, base_armor: 2.0, base_crit: 0.08,
        unlock_cost: Currencies { gold: 400, soul_shards: 10, crimson_cores: 0, astral_essence: 0 },
        branch_a_name: "Plague Hex", branch_a_desc: "Awakening: Totem pulses poison +35% DMG",
        branch_b_name: "Ancestral Ward", branch_b_desc: "Awakening: Heals 6 HP/s & +40% Area",
        accent_rgb: [0.32, 1.0, 0.28],
    },
    // RACE 2: NOCTURNAL OWL-KIN
    HeroDef {
        id: 2, race: RaceId::NocturnalOwlKin, name: "Nyx", job_title: "Eclipse Arcanist",
        awakened_title: "Celestial Void-Seraph", signature_weapon: 2,
        base_hp: 105.0, base_speed: 205.0, base_damage: 1.12, base_armor: 1.0, base_crit: 0.12,
        unlock_cost: Currencies { gold: 0, soul_shards: 0, crimson_cores: 0, astral_essence: 0 },
        branch_a_name: "Starfall Surge", branch_a_desc: "Awakening: +2 Projectiles & +30% Area",
        branch_b_name: "Eclipse Conduit", branch_b_desc: "Awakening: -35% Cooldown & +25% Crit",
        accent_rgb: [0.72, 0.30, 1.0],
    },
    HeroDef {
        id: 3, race: RaceId::NocturnalOwlKin, name: "Orin", job_title: "Chrono Astromancer",
        awakened_title: "Sovereign of Eternity", signature_weapon: 3,
        base_hp: 110.0, base_speed: 200.0, base_damage: 1.08, base_armor: 1.5, base_crit: 0.10,
        unlock_cost: Currencies { gold: 500, soul_shards: 15, crimson_cores: 1, astral_essence: 0 },
        branch_a_name: "Time Dilation", branch_a_desc: "Awakening: Enemies slowed 40% globally",
        branch_b_name: "Astral Singularity", branch_b_desc: "Awakening: +50% Gravity Well DMG",
        accent_rgb: [0.20, 0.90, 1.0],
    },
    // RACE 3: ABYSSAL MANTIS
    HeroDef {
        id: 4, race: RaceId::AbyssalMantis, name: "Zyrak", job_title: "Phantom Reaper",
        awakened_title: "Void Rift-Reaper", signature_weapon: 4,
        base_hp: 100.0, base_speed: 235.0, base_damage: 1.10, base_armor: 1.0, base_crit: 0.22,
        unlock_cost: Currencies { gold: 0, soul_shards: 0, crimson_cores: 0, astral_essence: 0 },
        branch_a_name: "Rift Assassin", branch_a_desc: "Awakening: +35% Crit Chance & +80% Crit DMG",
        branch_b_name: "Shadow Flurry", branch_b_desc: "Awakening: +50% Atk Speed & +25% Speed",
        accent_rgb: [0.16, 0.95, 1.0],
    },
    HeroDef {
        id: 5, race: RaceId::AbyssalMantis, name: "Skix", job_title: "Venom Tempest",
        awakened_title: "Blight Apex Predator", signature_weapon: 5,
        base_hp: 105.0, base_speed: 230.0, base_damage: 1.08, base_armor: 1.0, base_crit: 0.18,
        unlock_cost: Currencies { gold: 550, soul_shards: 18, crimson_cores: 1, astral_essence: 0 },
        branch_a_name: "Corrosive Swarm", branch_a_desc: "Awakening: +3 Acid Needles & +40% DMG",
        branch_b_name: "Apex Mobility", branch_b_desc: "Awakening: Dash CD -50% & Venom Nova",
        accent_rgb: [0.34, 1.0, 0.24],
    },
    // RACE 4: OBSIDIAN GARGOYLE
    HeroDef {
        id: 6, race: RaceId::ObsidianGargoyle, name: "Malakor", job_title: "Stone Bastion",
        awakened_title: "Molten Colossus", signature_weapon: 6,
        base_hp: 170.0, base_speed: 180.0, base_damage: 1.18, base_armor: 6.0, base_crit: 0.08,
        unlock_cost: Currencies { gold: 650, soul_shards: 20, crimson_cores: 2, astral_essence: 0 },
        branch_a_name: "Volcanic Quake", branch_a_desc: "Awakening: +60% Slam Radius & +40% DMG",
        branch_b_name: "Obsidian Fortress", branch_b_desc: "Awakening: +15 Armor & Reflect Thorns",
        accent_rgb: [1.0, 0.48, 0.16],
    },
    HeroDef {
        id: 7, race: RaceId::ObsidianGargoyle, name: "Vespera", job_title: "Gale Lancer",
        awakened_title: "Stormwing Valkyrie", signature_weapon: 7,
        base_hp: 135.0, base_speed: 220.0, base_damage: 1.12, base_armor: 4.0, base_crit: 0.15,
        unlock_cost: Currencies { gold: 700, soul_shards: 22, crimson_cores: 2, astral_essence: 0 },
        branch_a_name: "Tempest Dive", branch_a_desc: "Awakening: +3 Piercing Lances & +35% Speed",
        branch_b_name: "Valkyrie Aegis", branch_b_desc: "Awakening: Cyclone pushes horde +60% Area",
        accent_rgb: [0.30, 0.88, 1.0],
    },
    // RACE 5: HOLLOW REVENANT
    HeroDef {
        id: 8, race: RaceId::HollowRevenant, name: "Kaelith", job_title: "Crimson Bloodmancer",
        awakened_title: "Sanguine Monarch", signature_weapon: 8,
        base_hp: 120.0, base_speed: 210.0, base_damage: 1.16, base_armor: 2.0, base_crit: 0.14,
        unlock_cost: Currencies { gold: 800, soul_shards: 25, crimson_cores: 3, astral_essence: 1 },
        branch_a_name: "Crimson Dominion", branch_a_desc: "Awakening: 20% Lifesteal & +45% Blood DMG",
        branch_b_name: "Sanguine Nova", branch_b_desc: "Awakening: +3 Blood Lances & +30% Area",
        accent_rgb: [1.0, 0.14, 0.24],
    },
    HeroDef {
        id: 9, race: RaceId::HollowRevenant, name: "Morthos", job_title: "Soul Necrolord",
        awakened_title: "Dread Lich Emperor", signature_weapon: 9,
        base_hp: 115.0, base_speed: 200.0, base_damage: 1.18, base_armor: 2.5, base_crit: 0.14,
        unlock_cost: Currencies { gold: 900, soul_shards: 30, crimson_cores: 4, astral_essence: 1 },
        branch_a_name: "Soul Harvest", branch_a_desc: "Awakening: +3 Orbiting Scythes & +35% DMG",
        branch_b_name: "Eternal Legion", branch_b_desc: "Awakening: -30% Cooldown & +40% Charge",
        accent_rgb: [0.68, 0.26, 1.0],
    },
];

pub fn awakening_upgrade_cost(next_tier: u8) -> Currencies {
    match next_tier {
        1 => Currencies { gold: 300, soul_shards: 10, crimson_cores: 2, astral_essence: 0 },
        2 => Currencies { gold: 750, soul_shards: 25, crimson_cores: 5, astral_essence: 1 },
        3 => Currencies { gold: 1600, soul_shards: 50, crimson_cores: 10, astral_essence: 3 },
        _ => Currencies { gold: 999999, soul_shards: 99999, crimson_cores: 9999, astral_essence: 9999 },
    }
}
