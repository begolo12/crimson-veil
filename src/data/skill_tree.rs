use crate::save::Currencies;

#[derive(Debug, Clone, Copy)]
pub struct SkillNodeDef {
    pub id: usize,
    pub name: &'static str,
    pub branch: u8, // 0=Core, 1=Crimson(Offense), 2=Iron(Survival), 3=Arcane(Utility)
    pub parent: Option<usize>,
    pub max_level: u8,
    pub gx: f32, // normalized graph coords (-1.0..1.0)
    pub gy: f32,
    pub base_cost: Currencies,
    pub desc: &'static str,
}

pub const SKILL_NODES: [SkillNodeDef; 19] = [
    // Core (0)
    SkillNodeDef { id: 0, name: "Crimson Awakening", branch: 0, parent: None, max_level: 3, gx: 0.0, gy: 0.0,
        base_cost: Currencies { gold: 100, soul_shards: 0, crimson_cores: 0, astral_essence: 0 },
        desc: "+5% All Damage & +10 Max HP per lv" },
    // Branch 1: Crimson Offense (1..6)
    SkillNodeDef { id: 1, name: "Brutal Might", branch: 1, parent: Some(0), max_level: 5, gx: -0.30, gy: -0.18,
        base_cost: Currencies { gold: 120, soul_shards: 0, crimson_cores: 0, astral_essence: 0 },
        desc: "+8% Base Damage per lv" },
    SkillNodeDef { id: 2, name: "Keen Precision", branch: 1, parent: Some(1), max_level: 5, gx: -0.56, gy: -0.34,
        base_cost: Currencies { gold: 180, soul_shards: 4, crimson_cores: 0, astral_essence: 0 },
        desc: "+4% Crit Chance & +10% Crit DMG per lv" },
    SkillNodeDef { id: 3, name: "Relentless Haste", branch: 1, parent: Some(1), max_level: 5, gx: -0.34, gy: -0.50,
        base_cost: Currencies { gold: 200, soul_shards: 5, crimson_cores: 0, astral_essence: 0 },
        desc: "-5% Weapon Cooldown per lv" },
    SkillNodeDef { id: 4, name: "Multishot Mastery", branch: 1, parent: Some(2), max_level: 2, gx: -0.78, gy: -0.56,
        base_cost: Currencies { gold: 450, soul_shards: 12, crimson_cores: 2, astral_essence: 0 },
        desc: "+1 Extra Projectile/Strike per lv" },
    SkillNodeDef { id: 5, name: "Wide Cleave", branch: 1, parent: Some(3), max_level: 4, gx: -0.46, gy: -0.76,
        base_cost: Currencies { gold: 260, soul_shards: 8, crimson_cores: 1, astral_essence: 0 },
        desc: "+10% Attack Area per lv" },
    SkillNodeDef { id: 6, name: "Keystone: Executioner", branch: 1, parent: Some(4), max_level: 1, gx: -0.84, gy: -0.86,
        base_cost: Currencies { gold: 1000, soul_shards: 30, crimson_cores: 6, astral_essence: 2 },
        desc: "+35% DMG vs Bosses & Elites" },
    // Branch 2: Iron Survival (7..12)
    SkillNodeDef { id: 7, name: "Titan Vitality", branch: 2, parent: Some(0), max_level: 5, gx: 0.30, gy: -0.18,
        base_cost: Currencies { gold: 120, soul_shards: 0, crimson_cores: 0, astral_essence: 0 },
        desc: "+20 Max HP per lv" },
    SkillNodeDef { id: 8, name: "Obsidian Skin", branch: 2, parent: Some(7), max_level: 5, gx: 0.56, gy: -0.34,
        base_cost: Currencies { gold: 160, soul_shards: 4, crimson_cores: 0, astral_essence: 0 },
        desc: "+1.5 Armor per lv" },
    SkillNodeDef { id: 9, name: "Troll Regeneration", branch: 2, parent: Some(7), max_level: 5, gx: 0.34, gy: -0.50,
        base_cost: Currencies { gold: 180, soul_shards: 5, crimson_cores: 0, astral_essence: 0 },
        desc: "+0.6 HP/s Regen per lv" },
    SkillNodeDef { id: 10, name: "Second Wind", branch: 2, parent: Some(8), max_level: 2, gx: 0.78, gy: -0.56,
        base_cost: Currencies { gold: 500, soul_shards: 15, crimson_cores: 2, astral_essence: 0 },
        desc: "+1 Revival per run (50% HP + Nova)" },
    SkillNodeDef { id: 11, name: "Swift Stride", branch: 2, parent: Some(9), max_level: 4, gx: 0.46, gy: -0.76,
        base_cost: Currencies { gold: 220, soul_shards: 6, crimson_cores: 0, astral_essence: 0 },
        desc: "+6% Move Speed per lv" },
    SkillNodeDef { id: 12, name: "Keystone: Blood Aegis", branch: 2, parent: Some(10), max_level: 1, gx: 0.84, gy: -0.86,
        base_cost: Currencies { gold: 1000, soul_shards: 30, crimson_cores: 6, astral_essence: 2 },
        desc: "Gain +40 Max Shield regenerating every 12s" },
    // Branch 3: Arcane Utility & Awakening (13..18)
    SkillNodeDef { id: 13, name: "Soul Magnet", branch: 3, parent: Some(0), max_level: 5, gx: 0.0, gy: 0.30,
        base_cost: Currencies { gold: 110, soul_shards: 0, crimson_cores: 0, astral_essence: 0 },
        desc: "+25% Pickup Radius per lv" },
    SkillNodeDef { id: 14, name: "Arcane Scholar", branch: 3, parent: Some(13), max_level: 5, gx: -0.28, gy: 0.54,
        base_cost: Currencies { gold: 180, soul_shards: 5, crimson_cores: 0, astral_essence: 0 },
        desc: "+10% EXP Gain per lv" },
    SkillNodeDef { id: 15, name: "Gilded Fortune", branch: 3, parent: Some(13), max_level: 5, gx: 0.28, gy: 0.54,
        base_cost: Currencies { gold: 200, soul_shards: 5, crimson_cores: 0, astral_essence: 0 },
        desc: "+14% Gold & Currency Drop per lv" },
    SkillNodeDef { id: 16, name: "Fate Dice", branch: 3, parent: Some(14), max_level: 3, gx: -0.46, gy: 0.80,
        base_cost: Currencies { gold: 320, soul_shards: 10, crimson_cores: 1, astral_essence: 0 },
        desc: "+1 Reroll & +1 Banish charge per run" },
    SkillNodeDef { id: 17, name: "Awakening Surge", branch: 3, parent: Some(15), max_level: 4, gx: 0.46, gy: 0.80,
        base_cost: Currencies { gold: 350, soul_shards: 12, crimson_cores: 2, astral_essence: 0 },
        desc: "+18% Awakening Charge & +1.5s Duration" },
    SkillNodeDef { id: 18, name: "Keystone: Soul Resonance", branch: 3, parent: Some(17), max_level: 1, gx: 0.0, gy: 0.92,
        base_cost: Currencies { gold: 1100, soul_shards: 35, crimson_cores: 6, astral_essence: 2 },
        desc: "Start every run at Lv 2 with +40% Awakening Gauge" },
];

pub fn node_cost(node_id: usize, current_lv: u8) -> Currencies {
    let n = &SKILL_NODES[node_id];
    let mult = (current_lv as u64) + 1;
    Currencies {
        gold: n.base_cost.gold * mult,
        soul_shards: n.base_cost.soul_shards * mult,
        crimson_cores: n.base_cost.crimson_cores * mult,
        astral_essence: n.base_cost.astral_essence * mult,
    }
}

pub fn can_upgrade_node(levels: &[u8], node_id: usize) -> bool {
    let n = &SKILL_NODES[node_id];
    if levels[node_id] >= n.max_level { return false; }
    if let Some(p) = n.parent {
        if levels[p] == 0 { return false; }
    }
    true
}

pub fn total_refund(levels: &[u8]) -> Currencies {
    let mut sum = Currencies::default();
    for (id, &lv) in levels.iter().enumerate() {
        for step in 0..lv {
            sum.add(node_cost(id, step));
        }
    }
    sum
}

#[derive(Debug, Clone, Default)]
pub struct MetaBonuses {
    pub dmg_mult: f32,
    pub max_hp: f32,
    pub armor: f32,
    pub regen: f32,
    pub crit_chance: f32,
    pub crit_dmg: f32,
    pub cooldown_mult: f32,
    pub area_mult: f32,
    pub extra_proj: u32,
    pub move_mult: f32,
    pub pickup_mult: f32,
    pub exp_mult: f32,
    pub greed_mult: f32,
    pub revivals: u32,
    pub rerolls: u32,
    pub banishes: u32,
    pub boss_dmg_mult: f32,
    pub max_shield: f32,
    pub awaken_charge_mult: f32,
    pub awaken_dur_bonus: f32,
    pub start_resonance: bool,
}

pub fn compute_meta_bonuses(levels: &[u8]) -> MetaBonuses {
    let g = |i: usize| levels.get(i).copied().unwrap_or(0) as f32;
    MetaBonuses {
        dmg_mult: 1.0 + g(0) * 0.05 + g(1) * 0.08,
        max_hp: g(0) * 10.0 + g(7) * 20.0,
        armor: g(8) * 1.5,
        regen: g(9) * 0.6,
        crit_chance: g(2) * 0.04,
        crit_dmg: 1.65 + g(2) * 0.10,
        cooldown_mult: (1.0 - g(3) * 0.05).max(0.55),
        area_mult: 1.0 + g(5) * 0.10,
        extra_proj: levels.get(4).copied().unwrap_or(0) as u32,
        move_mult: 1.0 + g(11) * 0.06,
        pickup_mult: 1.0 + g(13) * 0.25,
        exp_mult: 1.0 + g(14) * 0.10,
        greed_mult: 1.0 + g(15) * 0.14,
        revivals: levels.get(10).copied().unwrap_or(0) as u32,
        rerolls: 1 + levels.get(16).copied().unwrap_or(0) as u32,
        banishes: levels.get(16).copied().unwrap_or(0) as u32,
        boss_dmg_mult: if g(6) > 0.0 { 1.35 } else { 1.0 },
        max_shield: if g(12) > 0.0 { 40.0 } else { 0.0 },
        awaken_charge_mult: 1.0 + g(17) * 0.18,
        awaken_dur_bonus: g(17) * 1.5,
        start_resonance: g(18) > 0.0,
    }
}
