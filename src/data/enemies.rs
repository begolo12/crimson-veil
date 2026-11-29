#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MonsterSkill {
    SwarmRush,
    SwoopDive,
    BoltVolley,
    VolatileExplode,
    ToxicTrail,
    FrontShield,
    BullCharge,
    MinionSummon,
    FrostNova,
    LeapPounce,
    MortarLob,
    SplitOnDeath,
    BlinkStalk,
    WarBannerAura,
}

impl MonsterSkill {
    pub fn label(&self) -> &'static str {
        match self {
            Self::SwarmRush => "Swarm Rush (Relentless pack speed)",
            Self::SwoopDive => "Swoop Dive (Aerial flank burst)",
            Self::BoltVolley => "Bolt Volley (Fires dark projectiles)",
            Self::VolatileExplode => "Volatile Blast (Explodes on death)",
            Self::ToxicTrail => "Toxic Trail (Leaves acid hazard pools)",
            Self::FrontShield => "Iron Guard (50% frontal armor)",
            Self::BullCharge => "Bull Charge (Telegraphed rush dash)",
            Self::MinionSummon => "Dark Summon (Raises bone minions)",
            Self::FrostNova => "Frost Nova (Chilling slow ring)",
            Self::LeapPounce => "Leap Pounce (3D high-arc jump)",
            Self::MortarLob => "Mortar Lob (Arcing AoE bomb)",
            Self::SplitOnDeath => "Split Mitosis (Splits into 2 mini-units)",
            Self::BlinkStalk => "Shadow Blink (Teleports behind hero)",
            Self::WarBannerAura => "War Banner (Buffs nearby horde speed)",
        }
    }
}

#[derive(Debug, Clone, Copy)]
pub struct MonsterDef {
    pub id: usize,
    pub name: &'static str,
    pub realm: usize, // 0..4
    pub hp: f32,
    pub speed: f32,
    pub damage: f32,
    pub scale: f32,
    pub exp: f32,
    pub skill: MonsterSkill,
}

pub const MONSTERS: [MonsterDef; 50] = [
    // Realm 0: Ashen Crypt (0..9)
    MonsterDef { id: 0, name: "Bone Hound", realm: 0, hp: 28.0, speed: 128.0, damage: 9.0, scale: 1.0, exp: 5.0, skill: MonsterSkill::LeapPounce },
    MonsterDef { id: 1, name: "Rusted Skeleton", realm: 0, hp: 34.0, speed: 88.0, damage: 10.0, scale: 1.0, exp: 5.0, skill: MonsterSkill::SwarmRush },
    MonsterDef { id: 2, name: "Crypt Bat", realm: 0, hp: 22.0, speed: 138.0, damage: 8.0, scale: 0.9, exp: 4.0, skill: MonsterSkill::SwoopDive },
    MonsterDef { id: 3, name: "Grave Robber", realm: 0, hp: 42.0, speed: 108.0, damage: 12.0, scale: 1.0, exp: 7.0, skill: MonsterSkill::BlinkStalk },
    MonsterDef { id: 4, name: "Tomb Archer", realm: 0, hp: 36.0, speed: 82.0, damage: 11.0, scale: 1.0, exp: 7.0, skill: MonsterSkill::BoltVolley },
    MonsterDef { id: 5, name: "Ossuary Shieldbearer", realm: 0, hp: 74.0, speed: 74.0, damage: 14.0, scale: 1.15, exp: 10.0, skill: MonsterSkill::FrontShield },
    MonsterDef { id: 6, name: "Crawling Ghoul", realm: 0, hp: 48.0, speed: 96.0, damage: 12.0, scale: 1.05, exp: 8.0, skill: MonsterSkill::ToxicTrail },
    MonsterDef { id: 7, name: "Crypt Lantern Wisp", realm: 0, hp: 40.0, speed: 104.0, damage: 13.0, scale: 0.95, exp: 9.0, skill: MonsterSkill::VolatileExplode },
    MonsterDef { id: 8, name: "Sarcophagus Brute", realm: 0, hp: 115.0, speed: 68.0, damage: 18.0, scale: 1.32, exp: 14.0, skill: MonsterSkill::BullCharge },
    MonsterDef { id: 9, name: "Barrow Necromancer", realm: 0, hp: 80.0, speed: 78.0, damage: 14.0, scale: 1.12, exp: 15.0, skill: MonsterSkill::MinionSummon },
    // Realm 1: Bloodmoon Courtyard (10..19)
    MonsterDef { id: 10, name: "Blood Thrall", realm: 1, hp: 44.0, speed: 105.0, damage: 13.0, scale: 1.0, exp: 7.0, skill: MonsterSkill::SwarmRush },
    MonsterDef { id: 11, name: "Crimson Imp", realm: 1, hp: 36.0, speed: 144.0, damage: 12.0, scale: 0.92, exp: 7.0, skill: MonsterSkill::SwoopDive },
    MonsterDef { id: 12, name: "Gargoyle Fledgling", realm: 1, hp: 64.0, speed: 120.0, damage: 15.0, scale: 1.08, exp: 10.0, skill: MonsterSkill::LeapPounce },
    MonsterDef { id: 13, name: "Sanguine Cultist", realm: 1, hp: 56.0, speed: 88.0, damage: 14.0, scale: 1.02, exp: 10.0, skill: MonsterSkill::BoltVolley },
    MonsterDef { id: 14, name: "Bloodhound Fiend", realm: 1, hp: 52.0, speed: 148.0, damage: 15.0, scale: 1.05, exp: 10.0, skill: MonsterSkill::BullCharge },
    MonsterDef { id: 15, name: "Vampire Duelist", realm: 1, hp: 78.0, speed: 126.0, damage: 17.0, scale: 1.08, exp: 13.0, skill: MonsterSkill::BlinkStalk },
    MonsterDef { id: 16, name: "Crimson Chalice Weaver", realm: 1, hp: 72.0, speed: 94.0, damage: 16.0, scale: 1.06, exp: 14.0, skill: MonsterSkill::MortarLob },
    MonsterDef { id: 17, name: "Flayed Charger", realm: 1, hp: 125.0, speed: 86.0, damage: 21.0, scale: 1.28, exp: 16.0, skill: MonsterSkill::BullCharge },
    MonsterDef { id: 18, name: "Scarlet Knight", realm: 1, hp: 145.0, speed: 82.0, damage: 20.0, scale: 1.22, exp: 18.0, skill: MonsterSkill::FrontShield },
    MonsterDef { id: 19, name: "Bloodmoon Herald", realm: 1, hp: 110.0, speed: 90.0, damage: 16.0, scale: 1.18, exp: 20.0, skill: MonsterSkill::WarBannerAura },
    // Realm 2: Blighted Cathedral (20..29)
    MonsterDef { id: 20, name: "Plague Rat-Cultist", realm: 2, hp: 62.0, speed: 112.0, damage: 16.0, scale: 1.0, exp: 10.0, skill: MonsterSkill::ToxicTrail },
    MonsterDef { id: 21, name: "Blight Mite", realm: 2, hp: 46.0, speed: 148.0, damage: 14.0, scale: 0.88, exp: 8.0, skill: MonsterSkill::SplitOnDeath },
    MonsterDef { id: 22, name: "Toxic Spitter", realm: 2, hp: 74.0, speed: 84.0, damage: 17.0, scale: 1.08, exp: 12.0, skill: MonsterSkill::MortarLob },
    MonsterDef { id: 23, name: "Bell-Tower Raven", realm: 2, hp: 58.0, speed: 152.0, damage: 15.0, scale: 0.96, exp: 11.0, skill: MonsterSkill::SwoopDive },
    MonsterDef { id: 24, name: "Bloated Bile-Brute", realm: 2, hp: 160.0, speed: 74.0, damage: 22.0, scale: 1.34, exp: 18.0, skill: MonsterSkill::VolatileExplode },
    MonsterDef { id: 25, name: "Pestilent Monk", realm: 2, hp: 92.0, speed: 96.0, damage: 18.0, scale: 1.06, exp: 14.0, skill: MonsterSkill::MinionSummon },
    MonsterDef { id: 26, name: "Fungal Stalker", realm: 2, hp: 86.0, speed: 118.0, damage: 18.0, scale: 1.06, exp: 14.0, skill: MonsterSkill::ToxicTrail },
    MonsterDef { id: 27, name: "Leper Flail-Bearer", realm: 2, hp: 104.0, speed: 102.0, damage: 20.0, scale: 1.12, exp: 15.0, skill: MonsterSkill::SwarmRush },
    MonsterDef { id: 28, name: "Acid Ooze-Golem", realm: 2, hp: 150.0, speed: 78.0, damage: 21.0, scale: 1.26, exp: 19.0, skill: MonsterSkill::SplitOnDeath },
    MonsterDef { id: 29, name: "Cathedral Inquisitor", realm: 2, hp: 175.0, speed: 92.0, damage: 24.0, scale: 1.24, exp: 22.0, skill: MonsterSkill::WarBannerAura },
    // Realm 3: Frostspire Ruin (30..39)
    MonsterDef { id: 30, name: "Rime Skeleton", realm: 3, hp: 88.0, speed: 104.0, damage: 19.0, scale: 1.02, exp: 13.0, skill: MonsterSkill::SwarmRush },
    MonsterDef { id: 31, name: "Ice Wraith", realm: 3, hp: 82.0, speed: 128.0, damage: 19.0, scale: 1.04, exp: 14.0, skill: MonsterSkill::FrostNova },
    MonsterDef { id: 32, name: "Frostbite Wolf", realm: 3, hp: 94.0, speed: 156.0, damage: 21.0, scale: 1.08, exp: 15.0, skill: MonsterSkill::LeapPounce },
    MonsterDef { id: 33, name: "Glacial Archer", realm: 3, hp: 86.0, speed: 92.0, damage: 20.0, scale: 1.02, exp: 15.0, skill: MonsterSkill::BoltVolley },
    MonsterDef { id: 34, name: "Shatter Golem", realm: 3, hp: 210.0, speed: 72.0, damage: 27.0, scale: 1.38, exp: 22.0, skill: MonsterSkill::VolatileExplode },
    MonsterDef { id: 35, name: "Frozen Banshee", realm: 3, hp: 112.0, speed: 122.0, damage: 22.0, scale: 1.08, exp: 18.0, skill: MonsterSkill::FrostNova },
    MonsterDef { id: 36, name: "Permafrost Spearman", realm: 3, hp: 148.0, speed: 102.0, damage: 24.0, scale: 1.16, exp: 19.0, skill: MonsterSkill::BullCharge },
    MonsterDef { id: 37, name: "Crystal Spider", realm: 3, hp: 105.0, speed: 146.0, damage: 21.0, scale: 1.05, exp: 17.0, skill: MonsterSkill::SplitOnDeath },
    MonsterDef { id: 38, name: "Hailstorm Invoker", realm: 3, hp: 132.0, speed: 90.0, damage: 25.0, scale: 1.12, exp: 21.0, skill: MonsterSkill::MortarLob },
    MonsterDef { id: 39, name: "Obsidian Frost-Knight", realm: 3, hp: 235.0, speed: 88.0, damage: 28.0, scale: 1.30, exp: 26.0, skill: MonsterSkill::FrontShield },
    // Realm 4: Abyssal Sanctum (40..49)
    MonsterDef { id: 40, name: "Void Crawler", realm: 4, hp: 120.0, speed: 152.0, damage: 24.0, scale: 1.02, exp: 18.0, skill: MonsterSkill::BlinkStalk },
    MonsterDef { id: 41, name: "Abyssal Moth", realm: 4, hp: 110.0, speed: 158.0, damage: 23.0, scale: 1.04, exp: 18.0, skill: MonsterSkill::SwoopDive },
    MonsterDef { id: 42, name: "Rift Stalker", realm: 4, hp: 138.0, speed: 162.0, damage: 26.0, scale: 1.10, exp: 21.0, skill: MonsterSkill::BlinkStalk },
    MonsterDef { id: 43, name: "Shadow Crossbowman", realm: 4, hp: 124.0, speed: 104.0, damage: 26.0, scale: 1.06, exp: 20.0, skill: MonsterSkill::BoltVolley },
    MonsterDef { id: 44, name: "Chaos Tentacle-Fiend", realm: 4, hp: 195.0, speed: 92.0, damage: 28.0, scale: 1.28, exp: 24.0, skill: MonsterSkill::ToxicTrail },
    MonsterDef { id: 45, name: "Hellfire Imp", realm: 4, hp: 118.0, speed: 154.0, damage: 26.0, scale: 0.98, exp: 20.0, skill: MonsterSkill::VolatileExplode },
    MonsterDef { id: 46, name: "Obsidian Executioner", realm: 4, hp: 290.0, speed: 96.0, damage: 34.0, scale: 1.36, exp: 30.0, skill: MonsterSkill::BullCharge },
    MonsterDef { id: 47, name: "Astral Sentinel", realm: 4, hp: 260.0, speed: 88.0, damage: 30.0, scale: 1.32, exp: 28.0, skill: MonsterSkill::FrontShield },
    MonsterDef { id: 48, name: "Void Mimic-Eye", realm: 4, hp: 180.0, speed: 112.0, damage: 28.0, scale: 1.18, exp: 26.0, skill: MonsterSkill::MortarLob },
    MonsterDef { id: 49, name: "Abyssal War-Banner", realm: 4, hp: 240.0, speed: 96.0, damage: 26.0, scale: 1.26, exp: 32.0, skill: MonsterSkill::WarBannerAura },
];

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BossPattern {
    RadialBarrage,
    TelegraphSlam,
    DashStampede,
    MeteorRain,
    SummonGuard,
    SpiralVortex,
}

#[derive(Debug, Clone, Copy)]
pub struct BossDef {
    pub id: usize,
    pub name: &'static str,
    pub title: &'static str,
    pub realm: usize,
    pub base_hp: f32,
    pub speed: f32,
    pub damage: f32,
    pub patterns: [BossPattern; 3],
    pub reward_cores: u64,
    pub reward_astral: u64,
}

pub const BOSSES: [BossDef; 15] = [
    // Realm 0
    BossDef { id: 0, name: "Ossuary Behemoth", title: "Warden of the Ashen Crypt", realm: 0, base_hp: 1800.0, speed: 88.0, damage: 22.0, patterns: [BossPattern::TelegraphSlam, BossPattern::RadialBarrage, BossPattern::SummonGuard], reward_cores: 2, reward_astral: 1 },
    BossDef { id: 1, name: "Gravekeeper Morvath", title: "Lantern of the Damned", realm: 0, base_hp: 2400.0, speed: 96.0, damage: 24.0, patterns: [BossPattern::MeteorRain, BossPattern::SummonGuard, BossPattern::RadialBarrage], reward_cores: 2, reward_astral: 1 },
    BossDef { id: 2, name: "Crypt Sovereign Malrik", title: "Lord of the Barrow Throne", realm: 0, base_hp: 3100.0, speed: 102.0, damage: 26.0, patterns: [BossPattern::SpiralVortex, BossPattern::DashStampede, BossPattern::TelegraphSlam], reward_cores: 3, reward_astral: 1 },
    // Realm 1
    BossDef { id: 3, name: "Bloodhound Fenrir", title: "Alpha of the Crimson Hunt", realm: 1, base_hp: 3800.0, speed: 124.0, damage: 28.0, patterns: [BossPattern::DashStampede, BossPattern::TelegraphSlam, BossPattern::SummonGuard], reward_cores: 3, reward_astral: 1 },
    BossDef { id: 4, name: "Lady Carmilla", title: "The Crimson Countess", realm: 1, base_hp: 4600.0, speed: 112.0, damage: 30.0, patterns: [BossPattern::SpiralVortex, BossPattern::RadialBarrage, BossPattern::DashStampede], reward_cores: 4, reward_astral: 1 },
    BossDef { id: 5, name: "Lord Vladislav", title: "Bloodmoon Patriarch", realm: 1, base_hp: 5500.0, speed: 116.0, damage: 33.0, patterns: [BossPattern::MeteorRain, BossPattern::SpiralVortex, BossPattern::SummonGuard], reward_cores: 4, reward_astral: 2 },
    // Realm 2
    BossDef { id: 6, name: "Rat-King Gnawbone", title: "Scourge of the Undercroft", realm: 2, base_hp: 6400.0, speed: 118.0, damage: 34.0, patterns: [BossPattern::SummonGuard, BossPattern::DashStampede, BossPattern::MeteorRain], reward_cores: 4, reward_astral: 2 },
    BossDef { id: 7, name: "Arch-Blight Pestilence", title: "Prelate of Rot", realm: 2, base_hp: 7500.0, speed: 98.0, damage: 36.0, patterns: [BossPattern::MeteorRain, BossPattern::RadialBarrage, BossPattern::TelegraphSlam], reward_cores: 5, reward_astral: 2 },
    BossDef { id: 8, name: "Blighted Bell-Colossus", title: "Toller of the Final Plague", realm: 2, base_hp: 8800.0, speed: 90.0, damage: 40.0, patterns: [BossPattern::TelegraphSlam, BossPattern::SpiralVortex, BossPattern::MeteorRain], reward_cores: 5, reward_astral: 2 },
    // Realm 3
    BossDef { id: 9, name: "Frostfang Matriarch", title: "Queen of the Glacial Pack", realm: 3, base_hp: 10200.0, speed: 128.0, damage: 40.0, patterns: [BossPattern::DashStampede, BossPattern::RadialBarrage, BossPattern::SummonGuard], reward_cores: 6, reward_astral: 2 },
    BossDef { id: 10, name: "Glacial Warden Boreas", title: "Bastion of Permafrost", realm: 3, base_hp: 11800.0, speed: 94.0, damage: 44.0, patterns: [BossPattern::TelegraphSlam, BossPattern::MeteorRain, BossPattern::RadialBarrage], reward_cores: 6, reward_astral: 3 },
    BossDef { id: 11, name: "Shattered Ice-Lich", title: "Architect of Winter's End", realm: 3, base_hp: 13500.0, speed: 108.0, damage: 46.0, patterns: [BossPattern::SpiralVortex, BossPattern::MeteorRain, BossPattern::SummonGuard], reward_cores: 7, reward_astral: 3 },
    // Realm 4
    BossDef { id: 12, name: "Abyssal Hydra-Maw", title: "Devourer of Rifts", realm: 4, base_hp: 15800.0, speed: 114.0, damage: 48.0, patterns: [BossPattern::RadialBarrage, BossPattern::DashStampede, BossPattern::MeteorRain], reward_cores: 8, reward_astral: 3 },
    BossDef { id: 13, name: "Astral Weaver Nyarlath", title: "Herald of the Void", realm: 4, base_hp: 18500.0, speed: 118.0, damage: 52.0, patterns: [BossPattern::SpiralVortex, BossPattern::SummonGuard, BossPattern::MeteorRain], reward_cores: 9, reward_astral: 4 },
    BossDef { id: 14, name: "The Hollow Eclipse King", title: "Final Abyssal Sovereign", realm: 4, base_hp: 22000.0, speed: 122.0, damage: 56.0, patterns: [BossPattern::SpiralVortex, BossPattern::DashStampede, BossPattern::MeteorRain], reward_cores: 12, reward_astral: 5 },
];
