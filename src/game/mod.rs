use crate::audio::GameAudio;
use crate::data::characters::{RaceId, HEROES};
use crate::data::enemies::{BossPattern, MonsterSkill, BOSSES, MONSTERS};
use crate::data::skill_tree::{compute_meta_bonuses, MetaBonuses};
use crate::data::stages::{CHAPTERS, ENDLESS_BOONS, REALMS};
use crate::data::weapons::{WeaponKind, PASSIVES, WEAPONS};
use crate::save::{Currencies, SaveProfile};
use macroquad::prelude::*;
use std::collections::HashMap;

pub const ARENA_HALF: f32 = 2400.0; // Wide 4800x4800 2.5D arena!

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum RunMode {
    Campaign { chapter: usize, torment: u8 },
    Endless { realm: usize },
}

#[derive(Debug, Clone)]
pub struct ActiveWeapon {
    pub weapon_id: usize,
    pub level: u8,
    pub evolved: bool,
    pub cooldown_timer: f32,
    pub total_damage: f32,
}

#[derive(Debug, Clone)]
pub struct EnemyEntity {
    pub id: u32,
    pub kind_id: usize, // 0..49 for monster, or 0..14 for boss
    pub is_boss: bool,
    pub is_elite: bool,
    pub pos: Vec2,      // world (x, z)
    pub y_height: f32,  // 2.5D elevation
    pub vy: f32,
    pub vel: Vec2,
    pub hp: f32,
    pub max_hp: f32,
    pub speed: f32,
    pub damage: f32,
    pub radius: f32,
    pub scale: f32,
    pub hit_flash: f32,
    pub slow_timer: f32,
    pub skill_timer: f32,
    pub facing_left: bool,
    pub anim_phase: f32,
    pub phase2: bool,
    pub pattern_idx: usize,
}

#[derive(Debug, Clone)]
pub struct Projectile {
    pub pos: Vec2,
    pub y_height: f32,
    pub vel: Vec2,
    pub damage: f32,
    pub radius: f32,
    pub life: f32,
    pub pierce: i32,
    pub from_enemy: bool,
    pub homing: bool,
    pub boomerang: bool,
    pub max_life: f32,
    pub weapon_id: usize,
    pub vfx_idx: usize,
    pub color: Color,
}

#[derive(Debug, Clone)]
pub struct VfxEffect {
    pub pos: Vec2,
    pub y_height: f32,
    pub vfx_idx: usize,
    pub scale: f32,
    pub timer: f32,
    pub duration: f32,
    pub flat_ground: bool,
}

#[derive(Debug, Clone)]
pub struct TelegraphZone {
    pub pos: Vec2,
    pub radius: f32,
    pub timer: f32,
    pub max_time: f32,
    pub damage: f32,
    pub is_hazard: bool, // true = lingering toxic/frost pool
    pub color: Color,
}

#[derive(Debug, Clone)]
pub struct PickupEntity {
    pub pos: Vec2,
    pub y_height: f32,
    pub vy: f32,
    pub item_idx: usize, // 0..11 in atlas_items
    pub value: f32,
    pub magnetized: bool,
}

#[derive(Debug, Clone)]
pub struct ArenaProp {
    pub pos: Vec2,
    pub prop_idx: usize, // 0..14 in atlas_props
    pub kind: u8,        // 0=SolidLandmark3D, 1=Destructible, 2=BloodShrine, 3=CursedChest
    pub hp: f32,
    pub capture_progress: f32,
    pub used: bool,
}

#[derive(Debug, Clone)]
pub struct Particle3D {
    pub pos: Vec3,
    pub vel: Vec3,
    pub size: f32,
    pub color: Color,
    pub life: f32,
    pub max_life: f32,
    pub gravity: f32,
}

#[derive(Debug, Clone)]
pub struct SlashArc2D {
    pub pos: Vec2,
    pub angle: f32,
    pub arc_span: f32,
    pub radius: f32,
    pub color: Color,
    pub timer: f32,
    pub duration: f32,
}

#[derive(Debug, Clone)]
pub struct Shockwave2D {
    pub pos: Vec2,
    pub max_radius: f32,
    pub color: Color,
    pub timer: f32,
    pub duration: f32,
}

#[derive(Debug, Clone)]
pub struct LightningBolt2D {
    pub from: Vec2,
    pub to: Vec2,
    pub color: Color,
    pub timer: f32,
    pub duration: f32,
}

#[derive(Debug, Clone)]
pub struct Decal2D {
    pub pos: Vec2,
    pub radius: f32,
    pub color: Color,
    pub seed: f32,
    pub life: f32,
    pub max_life: f32,
}

#[derive(Debug, Clone)]
pub struct Afterimage {
    pub pos: Vec2,
    pub y_height: f32,
    pub frame: usize,
    pub facing_left: bool,
    pub awakened: bool,
    pub timer: f32,
    pub max_time: f32,
}

#[derive(Debug, Clone)]
pub struct DamageNumber {
    pub pos: Vec2,
    pub y_height: f32,
    pub text: String,
    pub color: Color,
    pub timer: f32,
    pub crit: bool,
}

#[derive(Debug, Clone)]
pub enum UpgradeChoice {
    NewWeapon(usize),
    UpgradeWeapon(usize),
    EvolveWeapon(usize),
    UpgradePassive(usize),
    HealAndGold,
}

pub struct RunState {
    pub mode: RunMode,
    pub realm: usize,
    pub hero_id: usize,
    pub awakening_tier: u8,
    pub awakening_branch: u8,
    pub meta: MetaBonuses,

    // Player
    pub player_pos: Vec2,
    pub player_y: f32,
    pub player_facing_left: bool,
    pub player_anim: f32,
    pub hp: f32,
    pub max_hp: f32,
    pub shield: f32,
    pub max_shield: f32,
    pub shield_regen_timer: f32,
    pub armor: f32,
    pub move_speed: f32,
    pub dash_cd: f32,
    pub dash_timer: f32,
    pub dash_dir: Vec2,
    pub invuln_timer: f32,
    pub revivals_left: u32,
    pub level: u32,
    pub exp: f32,
    pub exp_next: f32,
    pub rerolls_left: u32,
    pub banishes_left: u32,
    pub banished_weapons: Vec<usize>,
    pub weapons: Vec<ActiveWeapon>,
    pub passives: [u8; 8],

    // Awakening
    pub awaken_gauge: f32, // 0..100
    pub awaken_active_timer: f32,
    pub awaken_max_dur: f32,
    pub awaken_count: u32,

    // World & Entities
    pub elapsed: f32,
    pub kills: u32,
    pub boss_kills_run: u32,
    pub evolutions_run: u32,
    pub earned: Currencies,
    pub currency_mult: f32,
    pub enemy_hp_mult: f32,
    pub enemy_spd_mult: f32,
    pub bonus_dmg_mult: f32,
    pub bonus_cd_mult: f32,
    pub bonus_area_mult: f32,
    pub bonus_proj: u32,
    pub bonus_lifesteal: f32,

    pub next_eid: u32,
    pub enemies: Vec<EnemyEntity>,
    pub projectiles: Vec<Projectile>,
    pub vfx: Vec<VfxEffect>,
    pub telegraphs: Vec<TelegraphZone>,
    pub pickups: Vec<PickupEntity>,
    pub props: Vec<ArenaProp>,
    pub dmg_nums: Vec<DamageNumber>,
    pub particles: Vec<Particle3D>,
    pub afterimages: Vec<Afterimage>,
    pub slashes: Vec<SlashArc2D>,
    pub shockwaves: Vec<Shockwave2D>,
    pub lightnings: Vec<LightningBolt2D>,
    pub decals: Vec<Decal2D>,
    pub player_squash: f32,
    pub player_anim_speed: f32,
    pub attack_swing: f32,

    // Spawning & Events
    pub spawn_timer: f32,
    pub elite_timer: f32,
    pub next_boss_time: f32,
    pub boss_spawned_campaign: bool,
    pub endless_boss_idx: usize,
    pub swarm_event_timer: f32,
    pub blood_moon_timer: f32,
    pub banner_text: String,
    pub banner_timer: f32,

    // Camera Juice
    pub cam_pos: Vec2,
    pub trauma: f32,
    pub hit_stop: f32,
    pub aim_dir: Vec2,

    // UI Triggers
    pub pending_level_ups: u32,
    pub level_choices: Vec<UpgradeChoice>,
    pub pending_boon: bool,
    pub boon_choices: Vec<usize>,
    pub run_over: bool,
    pub victory: bool,
    pub cause_of_death: String,
    pub monster_kills_map: [u32; 50],
    pub boss_kills_map: [u32; 15],
}

impl RunState {
    pub fn new(mode: RunMode, profile: &SaveProfile) -> Self {
        let hero_id = profile.selected_hero.min(9);
        let hdef = &HEROES[hero_id];
        let hprog = &profile.heroes[hero_id];
        let meta = compute_meta_bonuses(&profile.skill_nodes);
        let realm = match mode {
            RunMode::Campaign { chapter, .. } => CHAPTERS[chapter.min(14)].realm,
            RunMode::Endless { realm } => realm.min(4),
        };

        // Relic modifiers
        let mut r_dmg = 1.0f32;
        let mut r_hp_mult = 1.0f32;
        let mut r_hp_flat = 0.0f32;
        let mut r_armor = 0.0f32;
        let mut r_spd = 1.0f32;
        let mut r_cd = 1.0f32;
        let mut r_area = 1.0f32;
        let mut r_proj = 0u32;
        let mut r_ls = 0.0f32;
        let mut r_curr = 1.0f32;
        let mut r_espd = 1.0f32;
        let mut start_awaken: f32 = if meta.start_resonance { 40.0 } else { 0.0 };

        for slot in profile.equipped_relics.iter().flatten() {
            match *slot {
                0 => { r_curr += 0.25; r_espd += 0.08; }
                1 => { r_dmg += 0.35; r_hp_mult -= 0.20; }
                2 => { start_awaken += 60.0; }
                3 => { r_ls += 0.10; r_hp_flat += 20.0; }
                4 => { r_cd *= 0.86; r_hp_mult -= 0.10; }
                5 => { r_armor += 6.0; r_hp_flat += 40.0; r_spd *= 0.92; }
                6 => { r_area += 0.30; }
                7 => { r_proj += 1; r_curr += 0.25; }
                _ => {}
            }
        }

        // Racial passives + Awakening tier permanent bonuses
        let race_hp_mult = if hdef.race == RaceId::BloodTuskTroll { 1.20 } else { 1.0 };
        let race_spd = if hdef.race == RaceId::AbyssalMantis { 1.15 } else { 1.0 };
        let race_armor = if hdef.race == RaceId::ObsidianGargoyle { 5.0 } else { 0.0 };
        let race_ls = if hdef.race == RaceId::HollowRevenant { 0.08 } else { 0.0 };
        let awk_tier_f = hprog.awakening_tier as f32;

        let max_hp = ((hdef.base_hp + meta.max_hp + r_hp_flat + awk_tier_f * 18.0) * race_hp_mult * r_hp_mult).max(50.0);
        let armor = hdef.base_armor + meta.armor + race_armor + r_armor + awk_tier_f * 1.5;
        let move_speed = hdef.base_speed * meta.move_mult * race_spd * r_spd;

        let (torment_hp, torment_curr, boss_time) = match mode {
            RunMode::Campaign { chapter, torment } => {
                let ch = &CHAPTERS[chapter.min(14)];
                (ch.hp_scale * (1.0 + torment as f32 * 0.45), 1.0 + torment as f32 * 0.35, ch.duration_sec)
            }
            RunMode::Endless { realm } => (1.0 + realm as f32 * 0.35, 1.0 + realm as f32 * 0.15, 180.0),
        };

        // Generate 2.5D wide arena landmarks, destructibles, Blood Shrines, Cursed Chests
        let mut props = Vec::new();
        let rdef = &REALMS[realm];
        let mut seed = (realm as u64 + 17) * 2654435761;
        let mut next_r = || -> f32 {
            seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            ((seed >> 33) as f32) / (u32::MAX as f32)
        };
        for i in 0..72 {
            let x = (next_r() * 2.0 - 1.0) * (ARENA_HALF - 220.0);
            let z = (next_r() * 2.0 - 1.0) * (ARENA_HALF - 220.0);
            if x * x + z * z < 260.0 * 260.0 { continue; }
            let (kind, pidx, hp) = if i < 36 {
                (0, rdef.prop_indices[i % 3], 9999.0) // 3D architectural landmark
            } else if i < 58 {
                (1, 2, 35.0) // Destructible candelabra
            } else if i < 66 {
                (2, 0, 9999.0) // Blood Shrine
            } else {
                (3, 1, 80.0) // Cursed Chest
            };
            props.push(ArenaProp { pos: vec2(x, z), prop_idx: pidx, kind, hp, capture_progress: 0.0, used: false });
        }

        let start_lvl = if meta.start_resonance { 2 } else { 1 };
        let mut state = Self {
            mode, realm, hero_id,
            awakening_tier: hprog.awakening_tier,
            awakening_branch: hprog.awakening_branch,
            meta,
            player_pos: Vec2::ZERO, player_y: 0.0, player_facing_left: false, player_anim: 0.0,
            hp: max_hp, max_hp,
            shield: compute_meta_bonuses(&profile.skill_nodes).max_shield,
            max_shield: compute_meta_bonuses(&profile.skill_nodes).max_shield,
            shield_regen_timer: 12.0, armor, move_speed,
            dash_cd: 0.0, dash_timer: 0.0, dash_dir: vec2(1.0, 0.0), invuln_timer: 0.0,
            revivals_left: compute_meta_bonuses(&profile.skill_nodes).revivals,
            level: start_lvl, exp: 0.0, exp_next: 25.0,
            rerolls_left: compute_meta_bonuses(&profile.skill_nodes).rerolls,
            banishes_left: compute_meta_bonuses(&profile.skill_nodes).banishes,
            banished_weapons: Vec::new(),
            weapons: vec![ActiveWeapon { weapon_id: hdef.signature_weapon, level: 1, evolved: false, cooldown_timer: 0.2, total_damage: 0.0 }],
            passives: [0; 8],
            awaken_gauge: start_awaken.min(100.0),
            awaken_active_timer: 0.0,
            awaken_max_dur: 10.0 + compute_meta_bonuses(&profile.skill_nodes).awaken_dur_bonus + awk_tier_f * 1.5,
            awaken_count: 0,
            elapsed: 0.0, kills: 0, boss_kills_run: 0, evolutions_run: 0,
            earned: Currencies::default(),
            currency_mult: compute_meta_bonuses(&profile.skill_nodes).greed_mult * r_curr * torment_curr,
            enemy_hp_mult: torment_hp,
            enemy_spd_mult: r_espd,
            bonus_dmg_mult: hdef.base_damage * r_dmg * (1.0 + awk_tier_f * 0.12),
            bonus_cd_mult: r_cd * if hdef.race == RaceId::NocturnalOwlKin { 0.88 } else { 1.0 },
            bonus_area_mult: r_area * if hdef.race == RaceId::NocturnalOwlKin { 1.18 } else { 1.0 },
            bonus_proj: r_proj,
            bonus_lifesteal: race_ls + r_ls,
            next_eid: 1,
            enemies: Vec::with_capacity(400),
            projectiles: Vec::with_capacity(200),
            vfx: Vec::with_capacity(120),
            telegraphs: Vec::with_capacity(48),
            pickups: Vec::with_capacity(250),
            props,
            dmg_nums: Vec::with_capacity(80),
            particles: Vec::with_capacity(400),
            afterimages: Vec::with_capacity(24),
            slashes: Vec::with_capacity(48),
            shockwaves: Vec::with_capacity(32),
            lightnings: Vec::with_capacity(32),
            decals: Vec::with_capacity(140),
            player_squash: 1.0,
            player_anim_speed: 0.0,
            attack_swing: 0.0,
            spawn_timer: 0.4, elite_timer: 35.0, next_boss_time: boss_time,
            boss_spawned_campaign: false, endless_boss_idx: realm * 3,
            swarm_event_timer: 55.0, blood_moon_timer: 0.0,
            banner_text: format!("Entering {}", rdef.name), banner_timer: 3.0,
            cam_pos: Vec2::ZERO, trauma: 0.0, hit_stop: 0.0, aim_dir: vec2(1.0, 0.0),
            pending_level_ups: 0, level_choices: Vec::new(),
            pending_boon: false, boon_choices: Vec::new(),
            run_over: false, victory: false, cause_of_death: String::new(),
            monster_kills_map: [0; 50], boss_kills_map: [0; 15],
        };
        if start_lvl > 1 {
            state.pending_level_ups = 1;
            state.roll_level_choices();
        }
        state
    }

    pub fn is_awakened_active(&self) -> bool {
        self.awaken_active_timer > 0.0
    }

    pub fn total_damage_mult(&self) -> f32 {
        let p0 = self.passives[0] as f32 * 0.12;
        let awk = if self.is_awakened_active() { 1.45 } else { 1.0 };
        self.meta.dmg_mult * self.bonus_dmg_mult * (1.0 + p0) * awk
    }

    pub fn total_cd_mult(&self) -> f32 {
        let p1 = (1.0 - self.passives[1] as f32 * 0.08).max(0.45);
        let awk = if self.is_awakened_active() { 0.68 } else { 1.0 };
        (self.meta.cooldown_mult * self.bonus_cd_mult * p1 * awk).max(0.25)
    }

    pub fn total_area_mult(&self) -> f32 {
        let p2 = self.passives[2] as f32 * 0.15;
        let awk = if self.is_awakened_active() { 1.32 } else { 1.0 };
        self.meta.area_mult * self.bonus_area_mult * (1.0 + p2) * awk
    }

    pub fn total_extra_proj(&self) -> u32 {
        let p3 = (self.passives[3] / 2) as u32;
        let awk = if self.is_awakened_active() { 2 } else { 0 };
        self.meta.extra_proj + self.bonus_proj + p3 + awk
    }

    pub fn trigger_awakening(&mut self, audio: &mut GameAudio, sfx_vol: f32) {
        if self.awakening_tier == 0 || self.awaken_gauge < 100.0 || self.is_awakened_active() {
            return;
        }
        self.awaken_gauge = 0.0;
        self.awaken_active_timer = self.awaken_max_dur;
        self.awaken_count += 1;
        self.hit_stop = 0.10;
        self.trauma = (self.trauma + 0.85).min(1.0);
        self.invuln_timer = self.invuln_timer.max(1.2);
        self.banner_text = format!("AWAKENING: {}!", HEROES[self.hero_id].awakened_title);
        self.banner_timer = 2.6;
        audio.play_awaken(sfx_vol);
        self.shockwaves.push(Shockwave2D { pos: self.player_pos, max_radius: 340.0, color: GOLD, timer: 0.0, duration: 0.55 });
        // Spawn Blender Awakening Burst VFX + shockwave knockback
        self.vfx.push(VfxEffect {
            pos: self.player_pos, y_height: 0.5, vfx_idx: 14, scale: 3.4, timer: 0.0, duration: 0.75, flat_ground: false,
        });
        let awk_dmg = 120.0 * self.total_damage_mult();
        for e in &mut self.enemies {
            let d = e.pos - self.player_pos;
            let dist = d.length();
            if dist < 340.0 {
                let dir = if dist > 1.0 { d / dist } else { vec2(1.0, 0.0) };
                e.pos += dir * (if e.is_boss { 45.0 } else { 150.0 });
                e.vy = 220.0;
                e.hp -= awk_dmg;
                e.hit_flash = 0.20;
            }
        }
    }

    pub fn roll_level_choices(&mut self) {
        let mut pool = Vec::new();
        // Check Weapon Evolutions first!
        for w in &self.weapons {
            let wd = &WEAPONS[w.weapon_id];
            if !w.evolved && w.level >= 5 && self.passives[wd.evo_passive] >= 1 {
                pool.push(UpgradeChoice::EvolveWeapon(w.weapon_id));
            } else if w.level < 5 {
                pool.push(UpgradeChoice::UpgradeWeapon(w.weapon_id));
            }
        }
        if self.weapons.len() < 6 {
            for wid in 0..WEAPONS.len() {
                if !self.weapons.iter().any(|w| w.weapon_id == wid) && !self.banished_weapons.contains(&wid) {
                    pool.push(UpgradeChoice::NewWeapon(wid));
                }
            }
        }
        for pid in 0..PASSIVES.len() {
            if self.passives[pid] < 5 {
                pool.push(UpgradeChoice::UpgradePassive(pid));
            }
        }
        // Shuffle deterministically-ish with macroquad::rand
        for i in (1..pool.len()).rev() {
            let j = rand::gen_range(0, i + 1);
            pool.swap(i, j);
        }
        // Put evolutions at front
        pool.sort_by_key(|c| if matches!(c, UpgradeChoice::EvolveWeapon(_)) { 0 } else { 1 });
        self.level_choices = pool.into_iter().take(3).collect();
        while self.level_choices.len() < 3 {
            self.level_choices.push(UpgradeChoice::HealAndGold);
        }
    }

    pub fn apply_upgrade(&mut self, idx: usize) {
        if idx >= self.level_choices.len() { return; }
        match self.level_choices[idx].clone() {
            UpgradeChoice::NewWeapon(wid) => {
                self.weapons.push(ActiveWeapon { weapon_id: wid, level: 1, evolved: false, cooldown_timer: 0.1, total_damage: 0.0 });
            }
            UpgradeChoice::UpgradeWeapon(wid) => {
                if let Some(w) = self.weapons.iter_mut().find(|w| w.weapon_id == wid) {
                    w.level = (w.level + 1).min(5);
                }
            }
            UpgradeChoice::EvolveWeapon(wid) => {
                if let Some(w) = self.weapons.iter_mut().find(|w| w.weapon_id == wid) {
                    w.evolved = true;
                    self.evolutions_run += 1;
                    self.banner_text = format!("EVOLVED: {}!", WEAPONS[wid].evo_name);
                    self.banner_timer = 2.5;
                }
            }
            UpgradeChoice::UpgradePassive(pid) => {
                self.passives[pid] = (self.passives[pid] + 1).min(5);
                if pid == 4 {
                    self.max_hp += 25.0;
                    self.hp = (self.hp + 25.0).min(self.max_hp);
                } else if pid == 6 {
                    self.armor += 2.0;
                }
            }
            UpgradeChoice::HealAndGold => {
                self.hp = (self.hp + self.max_hp * 0.30).min(self.max_hp);
                self.earned.gold += 60;
            }
        }
        if self.pending_level_ups > 0 { self.pending_level_ups -= 1; }
        if self.pending_level_ups > 0 {
            self.roll_level_choices();
        } else {
            self.level_choices.clear();
        }
    }

    pub fn apply_endless_boon(&mut self, boon_id: usize) {
        match boon_id {
            0 => { self.bonus_dmg_mult *= 1.25; self.hp = self.max_hp; }
            1 => { self.bonus_cd_mult *= 0.85; self.move_speed *= 1.15; }
            2 => { self.bonus_proj += 2; self.bonus_area_mult *= 1.25; }
            3 => { self.awaken_gauge = 100.0; }
            4 => { self.currency_mult *= 1.60; self.enemy_spd_mult *= 1.20; }
            5 => { self.bonus_dmg_mult *= 1.45; self.currency_mult *= 1.50; self.enemy_hp_mult *= 1.25; }
            _ => {}
        }
        self.pending_boon = false;
        self.boon_choices.clear();
    }

    pub fn step(&mut self, dt_raw: f32, move_input: Vec2, want_dash: bool, want_awaken: bool, auto_awaken: bool, audio: &mut GameAudio, sfx_vol: f32) {
        if self.run_over || self.pending_level_ups > 0 || self.pending_boon {
            return;
        }
        self.trauma = (self.trauma - 1.3 * dt_raw).max(0.0);
        if self.hit_stop > 0.0 {
            self.hit_stop = (self.hit_stop - dt_raw).max(0.0);
            return;
        }
        let dt = dt_raw.min(0.05);
        audio.tick(dt);
        self.elapsed += dt;
        self.attack_swing = (self.attack_swing - dt * 4.5).max(0.0);
        if self.banner_timer > 0.0 { self.banner_timer -= dt; }
        if self.blood_moon_timer > 0.0 { self.blood_moon_timer -= dt; }
        if self.invuln_timer > 0.0 { self.invuln_timer -= dt; }
        if self.dash_cd > 0.0 { self.dash_cd -= dt; }

        // Awakening active timer & Finisher!
        if self.awaken_active_timer > 0.0 {
            self.awaken_active_timer -= dt;
            self.player_y = 22.0 + (self.elapsed * 7.0).sin() * 6.0;
            if self.awaken_active_timer <= 0.0 {
                self.player_y = 0.0;
                // Awakening Finisher Nova!
                self.vfx.push(VfxEffect {
                    pos: self.player_pos, y_height: 0.5, vfx_idx: 14, scale: 4.0, timer: 0.0, duration: 0.70, flat_ground: false,
                });
                let fin_dmg = 220.0 * self.total_damage_mult();
                for e in &mut self.enemies {
                    if e.pos.distance(self.player_pos) < 380.0 {
                        e.hp -= fin_dmg;
                        e.hit_flash = 0.22;
                    }
                }
                self.trauma = (self.trauma + 0.75).min(1.0);
            }
        } else {
            self.player_y = (self.player_y - 120.0 * dt).max(0.0);
            if (want_awaken || auto_awaken) && self.awakening_tier > 0 && self.awaken_gauge >= 100.0 {
                self.trigger_awakening(audio, sfx_vol);
            }
        }

        // HP Regen & Blood Aegis Shield Regen
        let race_regen = if HEROES[self.hero_id].race == RaceId::BloodTuskTroll { 1.2 } else { 0.0 };
        let regen = self.meta.regen + self.passives[4] as f32 * 0.6 + race_regen;
        if regen > 0.0 {
            self.hp = (self.hp + regen * dt).min(self.max_hp);
        }
        if self.max_shield > 0.0 && self.shield < self.max_shield {
            self.shield_regen_timer -= dt;
            if self.shield_regen_timer <= 0.0 {
                self.shield = self.max_shield;
                self.shield_regen_timer = 12.0;
            }
        }

        // Player Movement + Dash + Fluid Squash/Stretch & Afterimages
        self.player_squash += (1.0 - self.player_squash) * (dt * 14.0).min(1.0);
        if want_dash && self.dash_cd <= 0.0 && move_input.length_squared() > 0.01 {
            self.dash_dir = move_input.normalize();
            self.dash_timer = 0.20;
            self.dash_cd = 2.2;
            self.invuln_timer = self.invuln_timer.max(0.26);
            self.player_squash = 1.32;
            audio.play_dash(sfx_vol);
            self.shockwaves.push(Shockwave2D { pos: self.player_pos, max_radius: 68.0, color: SKYBLUE, timer: 0.0, duration: 0.25 });
            self.vfx.push(VfxEffect { pos: self.player_pos, y_height: 0.3, vfx_idx: 4, scale: 1.4, timer: 0.0, duration: 0.28, flat_ground: false });
        }
        let spd = self.move_speed * (1.0 + self.passives[5] as f32 * 0.08) * if self.is_awakened_active() { 1.22 } else { 1.0 };
        if self.dash_timer > 0.0 {
            self.dash_timer -= dt;
            self.player_pos += self.dash_dir * (spd * 2.9) * dt;
            if self.afterimages.len() < 24 {
                self.afterimages.push(Afterimage {
                    pos: self.player_pos, y_height: self.player_y, frame: self.player_anim as usize,
                    facing_left: self.player_facing_left, awakened: self.is_awakened_active(),
                    timer: 0.24, max_time: 0.24,
                });
            }
        } else if move_input.length_squared() > 0.01 {
            let dir = move_input.normalize();
            self.player_pos += dir * spd * dt;
            self.aim_dir = dir;
            if dir.x.abs() > 0.1 { self.player_facing_left = dir.x < 0.0; }
            self.player_anim += dt * 13.5;
            self.player_anim_speed = 13.5;
            audio.play_step(sfx_vol);
            if self.particles.len() < 420 && rand::gen_range(0, 4) == 0 {
                self.particles.push(Particle3D {
                    pos: vec3(self.player_pos.x + rand::gen_range(-10.0, 10.0), 4.0, self.player_pos.y + rand::gen_range(-6.0, 6.0)),
                    vel: vec3(rand::gen_range(-20.0, 20.0), rand::gen_range(18.0, 45.0), rand::gen_range(-20.0, 20.0)),
                    size: 5.5, color: Color::new(0.62, 0.58, 0.68, 0.55), life: 0.35, max_life: 0.35, gravity: 90.0,
                });
            }
        } else {
            self.player_anim += dt * 3.0;
            self.player_anim_speed = 0.0;
        }
        if self.is_awakened_active() && self.particles.len() < 420 && rand::gen_range(0, 2) == 0 {
            self.particles.push(Particle3D {
                pos: vec3(self.player_pos.x + rand::gen_range(-26.0, 26.0), 12.0, self.player_pos.y + rand::gen_range(-20.0, 20.0)),
                vel: vec3(rand::gen_range(-15.0, 15.0), rand::gen_range(65.0, 130.0), rand::gen_range(-15.0, 15.0)),
                size: 6.0, color: Color::new(1.0, 0.45, 0.12, 0.85), life: 0.55, max_life: 0.55, gravity: -20.0,
            });
        }
        self.player_pos.x = self.player_pos.x.clamp(-ARENA_HALF + 80.0, ARENA_HALF - 80.0);
        self.player_pos.y = self.player_pos.y.clamp(-ARENA_HALF + 80.0, ARENA_HALF - 80.0);
        let cam_target = self.player_pos + self.aim_dir * 38.0;
        self.cam_pos = self.cam_pos.lerp(cam_target, (dt * 6.5).min(1.0));

        // Interactive Props (Blood Shrines & Cursed Chests)
        for i in 0..self.props.len() {
            if self.props[i].used { continue; }
            let d = self.props[i].pos.distance(self.player_pos);
            if self.props[i].kind == 2 && d < 115.0 {
                self.props[i].capture_progress += dt / 2.6;
                if self.props[i].capture_progress >= 1.0 {
                    self.props[i].used = true;
                    self.hp = (self.hp + self.max_hp * 0.35).min(self.max_hp);
                    self.awaken_gauge = (self.awaken_gauge + 35.0).min(100.0);
                    self.earned.soul_shards += (3.0 * self.currency_mult) as u64;
                    self.banner_text = "BLOOD SHRINE BLESSING: +35% HP, +Awakening & Soul Shards!".into();
                    self.banner_timer = 2.6;
                    self.vfx.push(VfxEffect { pos: self.props[i].pos, y_height: 0.4, vfx_idx: 14, scale: 2.2, timer: 0.0, duration: 0.6, flat_ground: false });
                }
            }
        }

        // Spawning: Horde + Elites + Swarm Events + Bosses
        self.update_spawning(dt, audio, sfx_vol);
        // Weapons & Combat
        self.update_weapons(dt, audio, sfx_vol);
        self.update_projectiles(dt, audio, sfx_vol);
        // Enemies AI & Skills
        self.update_enemies(dt, audio, sfx_vol);
        // Telegraphs & Hazards
        self.update_telegraphs(dt, audio, sfx_vol);
        // Pickups & EXP
        self.update_pickups(dt, audio, sfx_vol);
        // VFX, Particles, Afterimages, 2D Slashes/Shockwaves/Lightnings/Decals & Floating numbers
        for v in &mut self.vfx { v.timer += dt; }
        self.vfx.retain(|v| v.timer < v.duration);
        for sl in &mut self.slashes { sl.timer += dt; }
        self.slashes.retain(|sl| sl.timer < sl.duration);
        for sw in &mut self.shockwaves { sw.timer += dt; }
        self.shockwaves.retain(|sw| sw.timer < sw.duration);
        for lb in &mut self.lightnings { lb.timer += dt; }
        self.lightnings.retain(|lb| lb.timer < lb.duration);
        for dec in &mut self.decals { dec.life -= dt; }
        self.decals.retain(|dec| dec.life > 0.0);
        for d in &mut self.dmg_nums { d.timer -= dt; d.y_height += 38.0 * dt; }
        self.dmg_nums.retain(|d| d.timer > 0.0);
        for pt in &mut self.particles {
            pt.life -= dt;
            pt.pos += pt.vel * dt;
            pt.vel.y -= pt.gravity * dt;
            if pt.pos.y < 2.0 { pt.pos.y = 2.0; pt.vel.y *= -0.3; }
        }
        self.particles.retain(|pt| pt.life > 0.0);
        for af in &mut self.afterimages { af.timer -= dt; }
        self.afterimages.retain(|af| af.timer > 0.0);
    }

    fn update_spawning(&mut self, dt: f32, audio: &mut GameAudio, sfx_vol: f32) {
        self.spawn_timer -= dt;
        let max_enemies = 220 + (self.elapsed as usize / 20) * 18;
        let rate = (0.65 - (self.elapsed / 360.0) * 0.42).max(0.14) * if self.blood_moon_timer > 0.0 { 0.5 } else { 1.0 };
        if self.spawn_timer <= 0.0 && self.enemies.len() < max_enemies.min(480) {
            self.spawn_timer = rate;
            let count = if self.blood_moon_timer > 0.0 { 4 } else { 2 };
            for _ in 0..count {
                let kind = self.pick_monster_kind();
                self.spawn_monster(kind, false);
            }
        }
        self.elite_timer -= dt;
        if self.elite_timer <= 0.0 {
            self.elite_timer = 38.0;
            let kind = self.pick_monster_kind();
            self.spawn_monster(kind, true);
        }
        self.swarm_event_timer -= dt;
        if self.swarm_event_timer <= 0.0 {
            self.swarm_event_timer = 65.0;
            self.blood_moon_timer = 18.0;
            self.banner_text = "BLOOD MOON ECLIPSE! 2x Swarm & 2x Currency!".into();
            self.banner_timer = 3.2;
            for i in 0..14 {
                let a = (i as f32 / 14.0) * std::f32::consts::TAU;
                let kind = self.pick_monster_kind();
                self.spawn_monster_at(kind, self.player_pos + vec2(a.cos(), a.sin()) * 560.0, false);
            }
        }

        // Boss Spawning
        match self.mode {
            RunMode::Campaign { chapter, .. } => {
                if !self.boss_spawned_campaign && self.elapsed >= self.next_boss_time {
                    self.boss_spawned_campaign = true;
                    let bid = CHAPTERS[chapter.min(14)].boss_id;
                    self.spawn_boss(bid, audio, sfx_vol);
                }
            }
            RunMode::Endless { .. } => {
                if self.elapsed >= self.next_boss_time {
                    self.next_boss_time += 180.0;
                    let bid = self.endless_boss_idx % 15;
                    self.endless_boss_idx += 1;
                    self.spawn_boss(bid, audio, sfx_vol);
                }
            }
        }
    }

    fn pick_monster_kind(&self) -> usize {
        match self.mode {
            RunMode::Campaign { .. } => {
                let base = self.realm * 10;
                let unlock = ((self.elapsed / 25.0) as usize + 3).min(10);
                base + rand::gen_range(0, unlock)
            }
            RunMode::Endless { .. } => {
                let pool = ((self.elapsed / 18.0) as usize + 8).min(50);
                rand::gen_range(0, pool)
            }
        }
    }

    pub fn spawn_monster(&mut self, kind_id: usize, is_elite: bool) {
        let ang = rand::gen_range(0.0, std::f32::consts::TAU);
        let dist = rand::gen_range(540.0, 740.0);
        let mut p = self.player_pos + vec2(ang.cos(), ang.sin()) * dist;
        p.x = p.x.clamp(-ARENA_HALF + 80.0, ARENA_HALF - 80.0);
        p.y = p.y.clamp(-ARENA_HALF + 80.0, ARENA_HALF - 80.0);
        self.spawn_monster_at(kind_id, p, is_elite);
    }

    pub fn spawn_monster_at(&mut self, kind_id: usize, pos: Vec2, is_elite: bool) {
        let md = &MONSTERS[kind_id.min(49)];
        let time_scale = 1.0 + self.elapsed / 220.0;
        let hp = md.hp * self.enemy_hp_mult * time_scale * if is_elite { 4.2 } else { 1.0 };
        let id = self.next_eid;
        self.next_eid += 1;
        self.enemies.push(EnemyEntity {
            id, kind_id: md.id, is_boss: false, is_elite,
            pos, y_height: 0.0, vy: 0.0, vel: Vec2::ZERO,
            hp, max_hp: hp,
            speed: md.speed * self.enemy_spd_mult * if is_elite { 1.12 } else { 1.0 },
            damage: md.damage * (1.0 + self.elapsed / 420.0) * if is_elite { 1.4 } else { 1.0 },
            radius: 22.0 * md.scale * if is_elite { 1.35 } else { 1.0 },
            scale: md.scale * if is_elite { 1.38 } else { 1.0 },
            hit_flash: 0.0, slow_timer: 0.0,
            skill_timer: rand::gen_range(2.2, 4.5),
            facing_left: false, anim_phase: rand::gen_range(0.0, 6.28),
            phase2: false, pattern_idx: 0,
        });
    }

    pub fn spawn_boss(&mut self, boss_id: usize, audio: &mut GameAudio, sfx_vol: f32) {
        let bd = &BOSSES[boss_id.min(14)];
        let ang = rand::gen_range(0.0, std::f32::consts::TAU);
        let pos = (self.player_pos + vec2(ang.cos(), ang.sin()) * 520.0).clamp(vec2(-ARENA_HALF + 120.0, -ARENA_HALF + 120.0), vec2(ARENA_HALF - 120.0, ARENA_HALF - 120.0));
        let hp = bd.base_hp * self.enemy_hp_mult * (1.0 + self.elapsed / 360.0);
        let id = self.next_eid;
        self.next_eid += 1;
        self.enemies.push(EnemyEntity {
            id, kind_id: bd.id, is_boss: true, is_elite: false,
            pos, y_height: 0.0, vy: 0.0, vel: Vec2::ZERO,
            hp, max_hp: hp, speed: bd.speed, damage: bd.damage,
            radius: 56.0, scale: 2.35, hit_flash: 0.0, slow_timer: 0.0,
            skill_timer: 2.8, facing_left: false, anim_phase: 0.0,
            phase2: false, pattern_idx: 0,
        });
        self.banner_text = format!("BOSS APPEARS: {} — {}!", bd.name, bd.title);
        self.banner_timer = 4.0;
        self.trauma = (self.trauma + 0.7).min(1.0);
        audio.play_boss_horn(sfx_vol);
        self.shockwaves.push(Shockwave2D { pos, max_radius: 260.0, color: RED, timer: 0.0, duration: 0.65 });
    }

    fn nearest_enemy_dir(&self, from: Vec2) -> Vec2 {
        let mut best_d = f32::MAX;
        let mut best_p = None;
        for e in &self.enemies {
            let d = e.pos.distance_squared(from);
            if d < best_d { best_d = d; best_p = Some(e.pos); }
        }
        if let Some(p) = best_p {
            let v = p - from;
            if v.length_squared() > 1.0 { return v.normalize(); }
        }
        self.aim_dir
    }

    fn update_weapons(&mut self, dt: f32, audio: &mut GameAudio, sfx_vol: f32) {
        let dmg_m = self.total_damage_mult();
        let cd_m = self.total_cd_mult();
        let area_m = self.total_area_mult();
        let extra_p = self.total_extra_proj();
        let ppos = self.player_pos;

        for wi in 0..self.weapons.len() {
            self.weapons[wi].cooldown_timer -= dt;
            if self.weapons[wi].cooldown_timer > 0.0 { continue; }
            let wid = self.weapons[wi].weapon_id;
            let lv = self.weapons[wi].level as f32;
            let evo = self.weapons[wi].evolved;
            let wd = &WEAPONS[wid];
            self.weapons[wi].cooldown_timer = (wd.base_cooldown * (1.0 - (lv - 1.0) * 0.07) * cd_m * if evo { 0.72 } else { 1.0 }).max(0.18);

            let dmg = wd.base_damage * (1.0 + (lv - 1.0) * 0.30) * dmg_m * if evo { 1.75 } else { 1.0 };
            let area = wd.base_area * area_m * if evo { 1.35 } else { 1.0 };
            let count = wd.base_count + ((lv as u32) / 2) + extra_p + if evo { 2 } else { 0 };
            let col = Color::new(wd.color_rgb[0], wd.color_rgb[1], wd.color_rgb[2], 1.0);
            let dir = self.nearest_enemy_dir(ppos);

            match wd.kind {
                WeaponKind::MeleeCleave | WeaponKind::AuraPulse => {
                    let center = if wd.kind == WeaponKind::MeleeCleave { ppos + dir * (area * 0.55) } else { ppos };
                    self.attack_swing = 1.0;
                    audio.play_slash(sfx_vol);
                    if wd.kind == WeaponKind::MeleeCleave {
                        self.slashes.push(SlashArc2D {
                            pos: ppos, angle: dir.y.atan2(dir.x), arc_span: 1.9, radius: area * 1.05,
                            color: col, timer: 0.0, duration: 0.24,
                        });
                    } else {
                        self.shockwaves.push(Shockwave2D {
                            pos: ppos, max_radius: area, color: col, timer: 0.0, duration: 0.34,
                        });
                    }
                    self.vfx.push(VfxEffect {
                        pos: center, y_height: 18.0, vfx_idx: wd.vfx_idx,
                        scale: (area / 62.0).max(1.2), timer: 0.0, duration: 0.36, flat_ground: false,
                    });
                    self.damage_enemies_in_radius(center, area, dmg, wid, audio, sfx_vol);
                }
                WeaponKind::HomingBolt | WeaponKind::PiercingFan | WeaponKind::BoomerangScythe => {
                    self.attack_swing = 0.72;
                    audio.play_cast(sfx_vol);
                    let base_ang = dir.y.atan2(dir.x);
                    for i in 0..count {
                        let spread = if count > 1 { (i as f32 - (count - 1) as f32 * 0.5) * 0.16 } else { 0.0 };
                        let a = base_ang + spread;
                        self.projectiles.push(Projectile {
                            pos: ppos, y_height: 22.0,
                            vel: vec2(a.cos(), a.sin()) * 480.0,
                            damage: dmg, radius: (area * 0.48).max(18.0),
                            life: 1.5, max_life: 1.5,
                            pierce: if wd.kind == WeaponKind::HomingBolt { 1 } else { 4 + lv as i32 },
                            from_enemy: false,
                            homing: wd.kind == WeaponKind::HomingBolt,
                            boomerang: wd.kind == WeaponKind::BoomerangScythe,
                            weapon_id: wid, vfx_idx: wd.vfx_idx, color: col,
                        });
                    }
                }
                WeaponKind::OrbitRing => {
                    for i in 0..count {
                        let a = self.elapsed * 3.5 + (i as f32 / count as f32) * std::f32::consts::TAU;
                        let pos = ppos + vec2(a.cos(), a.sin()) * area;
                        self.vfx.push(VfxEffect { pos, y_height: 20.0, vfx_idx: wd.vfx_idx, scale: 1.3, timer: 0.0, duration: 0.35, flat_ground: false });
                        self.damage_enemies_in_radius(pos, 68.0 * area_m, dmg, wid, audio, sfx_vol);
                    }
                }
                WeaponKind::ChainLightning | WeaponKind::MeteorStrike => {
                    self.attack_swing = 0.85;
                    audio.play_cast(sfx_vol);
                    for _ in 0..count.min(6) {
                        let target = if !self.enemies.is_empty() {
                            self.enemies[rand::gen_range(0, self.enemies.len())].pos
                        } else {
                            ppos + vec2(rand::gen_range(-220.0, 220.0), rand::gen_range(-220.0, 220.0))
                        };
                        if wd.kind == WeaponKind::ChainLightning {
                            self.lightnings.push(LightningBolt2D { from: ppos, to: target, color: col, timer: 0.0, duration: 0.24 });
                        } else {
                            self.shockwaves.push(Shockwave2D { pos: target, max_radius: area * 0.9, color: col, timer: 0.0, duration: 0.42 });
                        }
                        self.vfx.push(VfxEffect {
                            pos: target, y_height: 16.0, vfx_idx: wd.vfx_idx,
                            scale: (area / 58.0).max(1.4), timer: 0.0, duration: 0.45, flat_ground: false,
                        });
                        self.damage_enemies_in_radius(target, area * 0.85, dmg, wid, audio, sfx_vol);
                    }
                }
            }
        }
    }

    fn damage_enemies_in_radius(&mut self, center: Vec2, radius: f32, raw_dmg: f32, weapon_id: usize, audio: &mut GameAudio, sfx_vol: f32) {
        let crit_ch = HEROES[self.hero_id].base_crit + self.meta.crit_chance + self.passives[5] as f32 * 0.06;
        let ls = self.bonus_lifesteal + self.passives[0] as f32 * 0.02;
        let mut dealt_total = 0.0f32;
        let r2 = radius * radius;
        for e in &mut self.enemies {
            let d2 = e.pos.distance_squared(center);
            let hit_r = radius + e.radius;
            if d2 <= hit_r * hit_r {
                let is_crit = rand::gen_range(0.0, 1.0) < crit_ch;
                let boss_m = if e.is_boss || e.is_elite { self.meta.boss_dmg_mult } else { 1.0 };
                let mut dmg = raw_dmg * boss_m * if is_crit { self.meta.crit_dmg } else { 1.0 };
                if !e.is_boss && MONSTERS[e.kind_id].skill == MonsterSkill::FrontShield {
                    dmg *= 0.65;
                }
                e.hp -= dmg;
                e.hit_flash = 0.14;
                dealt_total += dmg;
                if !e.is_boss {
                    let push = (e.pos - center).normalize_or_zero() * 28.0;
                    e.pos += push;
                    e.vy = e.vy.max(95.0);
                }
                if self.dmg_nums.len() < 70 {
                    self.dmg_nums.push(DamageNumber {
                        pos: e.pos + vec2(rand::gen_range(-14.0, 14.0), rand::gen_range(-10.0, 10.0)),
                        y_height: 45.0, text: format!("{}", dmg as i32),
                        color: if is_crit { YELLOW } else { WHITE },
                        timer: 0.55, crit: is_crit,
                    });
                }
                if is_crit {
                    audio.play_crit(sfx_vol);
                } else {
                    audio.play_hit(sfx_vol);
                }
            }
        }
        // Also damage destructible props & chests
        for p in &mut self.props {
            if !p.used && (p.kind == 1 || p.kind == 3) && p.pos.distance_squared(center) <= r2 {
                p.hp -= raw_dmg;
                if p.hp <= 0.0 {
                    p.used = true;
                    let drop_item = if p.kind == 3 { 4 } else if rand::gen_range(0, 3) == 0 { 7 } else { 3 };
                    self.pickups.push(PickupEntity { pos: p.pos, y_height: 15.0, vy: 160.0, item_idx: drop_item, value: 25.0, magnetized: false });
                }
            }
        }
        if dealt_total > 0.0 {
            if let Some(w) = self.weapons.iter_mut().find(|w| w.weapon_id == weapon_id) {
                w.total_damage += dealt_total;
            }
            if ls > 0.0 {
                self.hp = (self.hp + (dealt_total * ls * 0.08).min(8.0)).min(self.max_hp);
            }
        }
    }

    fn update_projectiles(&mut self, dt: f32, audio: &mut GameAudio, sfx_vol: f32) {
        let ppos = self.player_pos;
        let mut i = 0;
        while i < self.projectiles.len() {
            self.projectiles[i].life -= dt;
            if self.projectiles[i].life <= 0.0 {
                self.projectiles.swap_remove(i);
                continue;
            }
            if self.projectiles[i].boomerang && self.projectiles[i].life < self.projectiles[i].max_life * 0.5 {
                let to_p = (ppos - self.projectiles[i].pos).normalize_or_zero();
                self.projectiles[i].vel = self.projectiles[i].vel.lerp(to_p * 520.0, dt * 6.0);
            } else if self.projectiles[i].homing && !self.projectiles[i].from_enemy {
                let dir = self.nearest_enemy_dir(self.projectiles[i].pos);
                self.projectiles[i].vel = self.projectiles[i].vel.lerp(dir * 500.0, dt * 7.0);
            }
            let vel = self.projectiles[i].vel;
            self.projectiles[i].pos += vel * dt;

            if self.projectiles[i].from_enemy {
                if self.projectiles[i].pos.distance(ppos) < self.projectiles[i].radius + 18.0 {
                    let dmg = self.projectiles[i].damage;
                    self.projectiles.swap_remove(i);
                    self.damage_player(dmg, "Dark Projectile", audio, sfx_vol);
                    continue;
                }
            } else {
                let pr_pos = self.projectiles[i].pos;
                let pr_rad = self.projectiles[i].radius;
                let pr_dmg = self.projectiles[i].damage;
                let wid = self.projectiles[i].weapon_id;
                let mut hit = false;
                for e in &mut self.enemies {
                    if e.pos.distance(pr_pos) < pr_rad + e.radius {
                        hit = true;
                        break;
                    }
                }
                if hit {
                    self.damage_enemies_in_radius(pr_pos, pr_rad * 1.4, pr_dmg, wid, audio, sfx_vol);
                    self.projectiles[i].pierce -= 1;
                    if self.projectiles[i].pierce <= 0 {
                        self.projectiles.swap_remove(i);
                        continue;
                    }
                }
            }
            i += 1;
        }
    }

    fn update_enemies(&mut self, dt: f32, audio: &mut GameAudio, sfx_vol: f32) {
        // Build simple spatial hash for O(1) separation
        let cell_sz = 96.0f32;
        let mut grid: HashMap<(i32, i32), Vec<usize>> = HashMap::with_capacity(self.enemies.len());
        for (idx, e) in self.enemies.iter().enumerate() {
            let cx = (e.pos.x / cell_sz).floor() as i32;
            let cz = (e.pos.y / cell_sz).floor() as i32;
            grid.entry((cx, cz)).or_default().push(idx);
        }

        let ppos = self.player_pos;
        let mut new_spawns: Vec<(usize, Vec2)> = Vec::new();
        let mut dead_indices: Vec<usize> = Vec::new();

        for idx in 0..self.enemies.len() {
            if self.enemies[idx].hp <= 0.0 {
                dead_indices.push(idx);
                continue;
            }
            let epos = self.enemies[idx].pos;
            if self.enemies[idx].hit_flash > 0.0 { self.enemies[idx].hit_flash -= dt; }
            if self.enemies[idx].slow_timer > 0.0 { self.enemies[idx].slow_timer -= dt; }
            self.enemies[idx].anim_phase += dt * 7.5;

            // 2.5D gravity for jumps/knockups
            if self.enemies[idx].y_height > 0.0 || self.enemies[idx].vy > 0.0 {
                self.enemies[idx].y_height += self.enemies[idx].vy * dt;
                self.enemies[idx].vy -= 680.0 * dt;
                if self.enemies[idx].y_height <= 0.0 {
                    self.enemies[idx].y_height = 0.0;
                    self.enemies[idx].vy = 0.0;
                }
            }

            let to_p = ppos - epos;
            let dist = to_p.length().max(0.01);
            let dir = to_p / dist;
            if dir.x.abs() > 0.1 { self.enemies[idx].facing_left = dir.x < 0.0; }

            // Separation from nearby monsters
            let cx = (epos.x / cell_sz).floor() as i32;
            let cz = (epos.y / cell_sz).floor() as i32;
            let mut sep = Vec2::ZERO;
            for ox in -1..=1 {
                for oz in -1..=1 {
                    if let Some(bucket) = grid.get(&(cx + ox, cz + oz)) {
                        for &other in bucket {
                            if other == idx { continue; }
                            let diff = epos - self.enemies[other].pos;
                            let d2 = diff.length_squared();
                            let min_d = (self.enemies[idx].radius + self.enemies[other].radius) * 0.85;
                            if d2 > 0.01 && d2 < min_d * min_d {
                                sep += diff / d2.sqrt();
                            }
                        }
                    }
                }
            }

            let slow_m = if self.enemies[idx].slow_timer > 0.0 { 0.55 } else { 1.0 };
            let spd = self.enemies[idx].speed * slow_m;
            let mut move_v = dir * spd + sep * 70.0;

            // Execute Unique Monster Skills OR Boss Patterns!
            self.enemies[idx].skill_timer -= dt;
            if self.enemies[idx].is_boss {
                if !self.enemies[idx].phase2 && self.enemies[idx].hp < self.enemies[idx].max_hp * 0.5 {
                    self.enemies[idx].phase2 = true;
                    self.enemies[idx].speed *= 1.22;
                    self.banner_text = format!("{} ENRAGED — PHASE 2!", BOSSES[self.enemies[idx].kind_id].name);
                    self.banner_timer = 2.6;
                }
                if self.enemies[idx].skill_timer <= 0.0 {
                    let bd = &BOSSES[self.enemies[idx].kind_id];
                    let pat = bd.patterns[self.enemies[idx].pattern_idx % 3];
                    self.enemies[idx].pattern_idx += 1;
                    self.enemies[idx].skill_timer = if self.enemies[idx].phase2 { 2.4 } else { 3.4 };
                    let bdmg = self.enemies[idx].damage;
                    match pat {
                        BossPattern::RadialBarrage | BossPattern::SpiralVortex => {
                            let n = if self.enemies[idx].phase2 { 12 } else { 8 };
                            for k in 0..n {
                                let a = (k as f32 / n as f32) * std::f32::consts::TAU + self.elapsed;
                                self.projectiles.push(Projectile {
                                    pos: epos, y_height: 22.0, vel: vec2(a.cos(), a.sin()) * 270.0,
                                    damage: bdmg, radius: 14.0, life: 3.5, max_life: 3.5, pierce: 1,
                                    from_enemy: true, homing: false, boomerang: false, weapon_id: 0, vfx_idx: 15, color: RED,
                                });
                            }
                        }
                        BossPattern::TelegraphSlam | BossPattern::MeteorRain => {
                            let n = if pat == BossPattern::MeteorRain { 4 } else { 1 };
                            for k in 0..n {
                                let off = if k == 0 { Vec2::ZERO } else { vec2(rand::gen_range(-180.0, 180.0), rand::gen_range(-180.0, 180.0)) };
                                self.telegraphs.push(TelegraphZone {
                                    pos: ppos + off, radius: 95.0, timer: 1.15, max_time: 1.15,
                                    damage: bdmg * 1.4, is_hazard: false, color: Color::new(1.0, 0.15, 0.2, 0.5),
                                });
                            }
                        }
                        BossPattern::DashStampede => {
                            move_v = dir * spd * 4.5;
                            self.enemies[idx].vy = 160.0;
                        }
                        BossPattern::SummonGuard => {
                            for k in 0..3 {
                                let a = k as f32 * 2.09;
                                new_spawns.push((bd.realm * 10 + (k % 10), epos + vec2(a.cos(), a.sin()) * 90.0));
                            }
                        }
                    }
                }
            } else if self.enemies[idx].skill_timer <= 0.0 && dist < 480.0 {
                let skill = MONSTERS[self.enemies[idx].kind_id].skill;
                self.enemies[idx].skill_timer = rand::gen_range(3.2, 5.2);
                let edmg = self.enemies[idx].damage;
                match skill {
                    MonsterSkill::BoltVolley => {
                        self.projectiles.push(Projectile {
                            pos: epos, y_height: 20.0, vel: dir * 260.0,
                            damage: edmg, radius: 11.0, life: 2.6, max_life: 2.6, pierce: 1,
                            from_enemy: true, homing: false, boomerang: false, weapon_id: 0, vfx_idx: 15, color: PURPLE,
                        });
                    }
                    MonsterSkill::LeapPounce => {
                        self.enemies[idx].vy = 240.0;
                        move_v = dir * spd * 3.0;
                    }
                    MonsterSkill::BullCharge => {
                        move_v = dir * spd * 3.4;
                    }
                    MonsterSkill::BlinkStalk => {
                        self.enemies[idx].pos = ppos - dir * 130.0;
                    }
                    MonsterSkill::ToxicTrail | MonsterSkill::FrostNova | MonsterSkill::MortarLob => {
                        self.telegraphs.push(TelegraphZone {
                            pos: if skill == MonsterSkill::MortarLob { ppos } else { epos },
                            radius: 68.0, timer: 1.0, max_time: 1.0, damage: edmg,
                            is_hazard: skill == MonsterSkill::ToxicTrail,
                            color: if skill == MonsterSkill::FrostNova { SKYBLUE } else { GREEN },
                        });
                    }
                    MonsterSkill::MinionSummon => {
                        new_spawns.push((self.realm * 10, epos + vec2(40.0, 0.0)));
                    }
                    _ => {}
                }
            }

            self.enemies[idx].pos += move_v * dt;
            // Contact damage with player
            if self.enemies[idx].pos.distance(ppos) < self.enemies[idx].radius + 18.0 {
                let cname = if self.enemies[idx].is_boss {
                    BOSSES[self.enemies[idx].kind_id].name
                } else {
                    MONSTERS[self.enemies[idx].kind_id].name
                };
                let edmg = self.enemies[idx].damage;
                self.damage_player(edmg, cname, audio, sfx_vol);
            }
        }

        // Process Deaths (in reverse order so swap_remove is safe)
        dead_indices.sort_unstable_by(|a, b| b.cmp(a));
        for idx in dead_indices {
            let e = self.enemies.swap_remove(idx);
            self.kills += 1;
            let awk_gain = if e.is_boss { 40.0 } else if e.is_elite { 12.0 } else { 1.4 };
            self.awaken_gauge = (self.awaken_gauge + awk_gain * self.meta.awaken_charge_mult).min(100.0);

            if e.is_boss {
                self.boss_kills_run += 1;
                self.boss_kills_map[e.kind_id] += 1;
                let bd = &BOSSES[e.kind_id];
                self.earned.crimson_cores += (bd.reward_cores as f32 * self.currency_mult).round() as u64;
                self.earned.astral_essence += bd.reward_astral;
                self.earned.gold += (250.0 * self.currency_mult) as u64;
                self.hit_stop = 0.12;
                self.trauma = (self.trauma + 0.9).min(1.0);
                audio.play_levelup(sfx_vol);
                self.shockwaves.push(Shockwave2D { pos: e.pos, max_radius: 280.0, color: GOLD, timer: 0.0, duration: 0.65 });
                match self.mode {
                    RunMode::Campaign { chapter, .. } => {
                        let ch = &CHAPTERS[chapter.min(14)];
                        self.earned.gold += (ch.reward_gold as f32 * self.currency_mult) as u64;
                        self.earned.soul_shards += (ch.reward_shards as f32 * self.currency_mult) as u64;
                        self.run_over = true;
                        self.victory = true;
                    }
                    RunMode::Endless { .. } => {
                        self.pending_boon = true;
                        self.boon_choices = vec![0, 1, 2];
                        let mut all: Vec<usize> = (0..ENDLESS_BOONS.len()).collect();
                        for i in (1..all.len()).rev() { all.swap(i, rand::gen_range(0, i + 1)); }
                        self.boon_choices = all.into_iter().take(3).collect();
                    }
                }
            } else {
                audio.play_kill(sfx_vol);
                if self.decals.len() < 140 {
                    self.decals.push(Decal2D {
                        pos: e.pos, radius: 11.0 * e.scale,
                        color: Color::new(0.42, 0.05, 0.09, 0.85),
                        seed: rand::gen_range(0.0, 6.28), life: 9.0, max_life: 9.0,
                    });
                }
                self.monster_kills_map[e.kind_id] += 1;
                let md = &MONSTERS[e.kind_id];
                let bm = if self.blood_moon_timer > 0.0 { 2.0 } else { 1.0 };
                // Drop EXP gem
                let gem_idx = if e.is_elite { 2 } else if md.exp >= 15.0 { 1 } else { 0 };
                self.pickups.push(PickupEntity { pos: e.pos, y_height: 12.0, vy: 140.0, item_idx: gem_idx, value: md.exp * if e.is_elite { 4.0 } else { 1.0 }, magnetized: false });
                if e.is_elite {
                    self.pickups.push(PickupEntity { pos: e.pos + vec2(18.0, 0.0), y_height: 14.0, vy: 160.0, item_idx: 4, value: 3.0 * bm, magnetized: false });
                } else if rand::gen_range(0, 5) == 0 {
                    self.pickups.push(PickupEntity { pos: e.pos + vec2(-12.0, 8.0), y_height: 10.0, vy: 120.0, item_idx: 3, value: 8.0 * bm, magnetized: false });
                }
                if md.skill == MonsterSkill::VolatileExplode {
                    self.telegraphs.push(TelegraphZone { pos: e.pos, radius: 75.0, timer: 0.45, max_time: 0.45, damage: e.damage * 1.3, is_hazard: false, color: ORANGE });
                } else if md.skill == MonsterSkill::SplitOnDeath && e.scale > 0.75 {
                    new_spawns.push((e.kind_id, e.pos + vec2(24.0, 0.0)));
                }
            }
        }
        for (k, p) in new_spawns {
            if self.enemies.len() < 480 { self.spawn_monster_at(k, p, false); }
        }
    }

    fn update_telegraphs(&mut self, dt: f32, audio: &mut GameAudio, sfx_vol: f32) {
        let ppos = self.player_pos;
        let mut i = 0;
        while i < self.telegraphs.len() {
            self.telegraphs[i].timer -= dt;
            if self.telegraphs[i].timer <= 0.0 {
                let tz = self.telegraphs.swap_remove(i);
                self.shockwaves.push(Shockwave2D { pos: tz.pos, max_radius: tz.radius, color: tz.color, timer: 0.0, duration: 0.35 });
                self.vfx.push(VfxEffect { pos: tz.pos, y_height: 12.0, vfx_idx: 11, scale: tz.radius / 55.0, timer: 0.0, duration: 0.35, flat_ground: false });
                if tz.pos.distance(ppos) < tz.radius {
                    self.damage_player(tz.damage, "Boss / Hazard Blast", audio, sfx_vol);
                }
                continue;
            }
            i += 1;
        }
    }

    fn update_pickups(&mut self, dt: f32, audio: &mut GameAudio, sfx_vol: f32) {
        let ppos = self.player_pos;
        let mag_r = 95.0 * self.meta.pickup_mult * (1.0 + self.passives[7] as f32 * 0.35);
        let mut i = 0;
        while i < self.pickups.len() {
            if self.pickups[i].y_height > 0.0 || self.pickups[i].vy > 0.0 {
                self.pickups[i].y_height += self.pickups[i].vy * dt;
                self.pickups[i].vy -= 520.0 * dt;
                if self.pickups[i].y_height <= 0.0 { self.pickups[i].y_height = 0.0; self.pickups[i].vy = 0.0; }
            }
            let d = self.pickups[i].pos.distance(ppos);
            if d < mag_r { self.pickups[i].magnetized = true; }
            if self.pickups[i].magnetized {
                let dir = (ppos - self.pickups[i].pos).normalize_or_zero();
                self.pickups[i].pos += dir * 560.0 * dt;
            }
            if d < 28.0 {
                let pk = self.pickups.swap_remove(i);
                match pk.item_idx {
                    0..=2 => {
                        let gain = pk.value * self.meta.exp_mult * (1.0 + self.passives[7] as f32 * 0.10);
                        self.exp += gain;
                        audio.play_exp(sfx_vol);
                        while self.exp >= self.exp_next {
                            self.exp -= self.exp_next;
                            self.level += 1;
                            self.exp_next = 25.0 + (self.level as f32).powf(1.42) * 14.0;
                            self.pending_level_ups += 1;
                            audio.play_levelup(sfx_vol);
                            self.roll_level_choices();
                        }
                    }
                    3 => { self.earned.gold += (pk.value * self.currency_mult).round() as u64; }
                    4 => { self.earned.soul_shards += (pk.value * self.currency_mult).round() as u64; }
                    5 => { self.earned.crimson_cores += pk.value.round() as u64; }
                    6 => { self.earned.astral_essence += pk.value.round() as u64; }
                    7 => { self.hp = (self.hp + self.max_hp * 0.30).min(self.max_hp); }
                    8 => { for o in &mut self.pickups { o.magnetized = true; } }
                    _ => {}
                }
                continue;
            }
            i += 1;
        }
    }

    pub fn damage_player(&mut self, raw: f32, source: &str, audio: &mut GameAudio, sfx_vol: f32) {
        if self.invuln_timer > 0.0 || self.run_over { return; }
        let dmg = (raw - self.armor * 0.65).max(2.0);
        self.invuln_timer = 0.42;
        self.trauma = (self.trauma + 0.38).min(1.0);
        audio.play_hurt(sfx_vol);
        if self.shield > 0.0 {
            let absorb = self.shield.min(dmg);
            self.shield -= absorb;
            let rem = dmg - absorb;
            self.hp -= rem;
        } else {
            self.hp -= dmg;
        }
        if self.hp <= 0.0 {
            if self.revivals_left > 0 {
                self.revivals_left -= 1;
                self.hp = self.max_hp * 0.55;
                self.invuln_timer = 2.0;
                self.banner_text = "SECOND WIND! Revived with 55% HP!".into();
                self.banner_timer = 2.5;
                self.vfx.push(VfxEffect { pos: self.player_pos, y_height: 0.5, vfx_idx: 14, scale: 3.0, timer: 0.0, duration: 0.65, flat_ground: false });
            } else {
                self.hp = 0.0;
                self.run_over = true;
                self.victory = false;
                self.cause_of_death = source.to_string();
            }
        }
    }
}
