use crate::save::{Currencies, SaveProfile};

#[derive(Debug, Clone, Copy)]
pub struct RelicDef {
    pub id: usize,
    pub name: &'static str,
    pub desc: &'static str,
    pub cost: Currencies,
}

pub const RELICS: [RelicDef; 8] = [
    RelicDef { id: 0, name: "Lantern of Greed", desc: "+25% Gold & Soul Shards, Enemies +8% Speed",
        cost: Currencies { gold: 0, soul_shards: 0, crimson_cores: 0, astral_essence: 0 } },
    RelicDef { id: 1, name: "Glass Crown", desc: "+35% All Damage, -20% Max HP",
        cost: Currencies { gold: 450, soul_shards: 10, crimson_cores: 1, astral_essence: 0 } },
    RelicDef { id: 2, name: "Soul Lantern", desc: "Start every run with 60% Awakening Gauge",
        cost: Currencies { gold: 500, soul_shards: 15, crimson_cores: 2, astral_essence: 0 } },
    RelicDef { id: 3, name: "Blood Chalice", desc: "+10% Lifesteal & +20 Max HP",
        cost: Currencies { gold: 600, soul_shards: 18, crimson_cores: 2, astral_essence: 0 } },
    RelicDef { id: 4, name: "Chrono Pocketwatch", desc: "-14% Weapon Cooldown, -10% Max HP",
        cost: Currencies { gold: 700, soul_shards: 20, crimson_cores: 3, astral_essence: 1 } },
    RelicDef { id: 5, name: "Obsidian Heart", desc: "+6 Armor & +40 Max HP, -8% Move Speed",
        cost: Currencies { gold: 650, soul_shards: 16, crimson_cores: 2, astral_essence: 0 } },
    RelicDef { id: 6, name: "Eclipse Prism", desc: "+30% Attack Area & +15% Crit Chance",
        cost: Currencies { gold: 900, soul_shards: 28, crimson_cores: 4, astral_essence: 1 } },
    RelicDef { id: 7, name: "Sovereign Signet", desc: "+1 Extra Projectile & +25% All Currencies",
        cost: Currencies { gold: 1400, soul_shards: 40, crimson_cores: 6, astral_essence: 2 } },
];

#[derive(Debug, Clone, Copy)]
pub struct BountyDef {
    pub id: usize,
    pub name: &'static str,
    pub desc: &'static str,
    pub reward: Currencies,
}

pub const BOUNTIES: [BountyDef; 16] = [
    BountyDef { id: 0, name: "First Blood", desc: "Slay 100 monsters total", reward: Currencies { gold: 250, soul_shards: 8, crimson_cores: 1, astral_essence: 0 } },
    BountyDef { id: 1, name: "Horde Reaper", desc: "Slay 1,000 monsters total", reward: Currencies { gold: 600, soul_shards: 20, crimson_cores: 2, astral_essence: 1 } },
    BountyDef { id: 2, name: "Legion Slayer", desc: "Slay 5,000 monsters total", reward: Currencies { gold: 1500, soul_shards: 45, crimson_cores: 5, astral_essence: 2 } },
    BountyDef { id: 3, name: "Crypt Victor", desc: "Clear Campaign Chapter 1", reward: Currencies { gold: 300, soul_shards: 10, crimson_cores: 2, astral_essence: 1 } },
    BountyDef { id: 4, name: "Bloodmoon Conqueror", desc: "Clear Campaign Chapter 6", reward: Currencies { gold: 700, soul_shards: 22, crimson_cores: 4, astral_essence: 2 } },
    BountyDef { id: 5, name: "Cathedral Purifier", desc: "Clear Campaign Chapter 9", reward: Currencies { gold: 1000, soul_shards: 30, crimson_cores: 5, astral_essence: 2 } },
    BountyDef { id: 6, name: "Frostspire Breaker", desc: "Clear Campaign Chapter 12", reward: Currencies { gold: 1400, soul_shards: 40, crimson_cores: 6, astral_essence: 3 } },
    BountyDef { id: 7, name: "Eclipse Vanquisher", desc: "Clear Final Chapter 15", reward: Currencies { gold: 2500, soul_shards: 75, crimson_cores: 12, astral_essence: 6 } },
    BountyDef { id: 8, name: "Awakened Power", desc: "Trigger Awakening Overdrive 3 times", reward: Currencies { gold: 400, soul_shards: 12, crimson_cores: 2, astral_essence: 1 } },
    BountyDef { id: 9, name: "Ascended Champion", desc: "Upgrade any Hero to Awakening Tier III", reward: Currencies { gold: 1200, soul_shards: 35, crimson_cores: 6, astral_essence: 3 } },
    BountyDef { id: 10, name: "Weapon Evolution", desc: "Evolve 1 weapon during a run", reward: Currencies { gold: 450, soul_shards: 15, crimson_cores: 2, astral_essence: 1 } },
    BountyDef { id: 11, name: "Master Arsenal", desc: "Evolve 5 weapons total", reward: Currencies { gold: 1000, soul_shards: 30, crimson_cores: 5, astral_essence: 2 } },
    BountyDef { id: 12, name: "Endless Survivor", desc: "Survive 5 minutes in Endless Mode", reward: Currencies { gold: 500, soul_shards: 18, crimson_cores: 3, astral_essence: 1 } },
    BountyDef { id: 13, name: "Endless Legend", desc: "Survive 10 minutes in Endless Mode", reward: Currencies { gold: 1200, soul_shards: 40, crimson_cores: 6, astral_essence: 3 } },
    BountyDef { id: 14, name: "Five Races United", desc: "Unlock at least 5 Heroes", reward: Currencies { gold: 800, soul_shards: 25, crimson_cores: 4, astral_essence: 2 } },
    BountyDef { id: 15, name: "Boss Hunter", desc: "Defeat 10 Bosses total", reward: Currencies { gold: 1100, soul_shards: 35, crimson_cores: 6, astral_essence: 3 } },
];

pub fn bounty_completed(prof: &SaveProfile, id: usize) -> bool {
    let boss_sum: u32 = prof.boss_kills.iter().sum();
    let max_endless = prof.endless_records.iter().map(|r| r.best_time_sec).fold(0.0f32, f32::max);
    let unlocked_heroes = prof.heroes.iter().filter(|h| h.unlocked).count();
    let any_tier3 = prof.heroes.iter().any(|h| h.awakening_tier >= 3);
    match id {
        0 => prof.total_kills >= 100,
        1 => prof.total_kills >= 1000,
        2 => prof.total_kills >= 5000,
        3 => prof.chapters_cleared.get(0).copied().unwrap_or(false),
        4 => prof.chapters_cleared.get(5).copied().unwrap_or(false),
        5 => prof.chapters_cleared.get(8).copied().unwrap_or(false),
        6 => prof.chapters_cleared.get(11).copied().unwrap_or(false),
        7 => prof.chapters_cleared.get(14).copied().unwrap_or(false),
        8 => prof.total_awakenings >= 3,
        9 => any_tier3,
        10 => prof.total_evolutions >= 1,
        11 => prof.total_evolutions >= 5,
        12 => max_endless >= 300.0,
        13 => max_endless >= 600.0,
        14 => unlocked_heroes >= 5,
        15 => boss_sum >= 10,
        _ => false,
    }
}
