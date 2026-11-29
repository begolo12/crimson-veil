use serde::{Deserialize, Serialize};
use std::fs;
use std::path::PathBuf;

#[derive(Debug, Clone, Copy, Default, Serialize, Deserialize, PartialEq, Eq)]
pub struct Currencies {
    pub gold: u64,
    pub soul_shards: u64,
    pub crimson_cores: u64,
    pub astral_essence: u64,
}

impl Currencies {
    pub fn can_afford(&self, cost: Currencies) -> bool {
        self.gold >= cost.gold
            && self.soul_shards >= cost.soul_shards
            && self.crimson_cores >= cost.crimson_cores
            && self.astral_essence >= cost.astral_essence
    }
    pub fn spend(&mut self, cost: Currencies) -> bool {
        if !self.can_afford(cost) { return false; }
        self.gold -= cost.gold;
        self.soul_shards -= cost.soul_shards;
        self.crimson_cores -= cost.crimson_cores;
        self.astral_essence -= cost.astral_essence;
        true
    }
    pub fn add(&mut self, gain: Currencies) {
        self.gold += gain.gold;
        self.soul_shards += gain.soul_shards;
        self.crimson_cores += gain.crimson_cores;
        self.astral_essence += gain.astral_essence;
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HeroProgress {
    pub unlocked: bool,
    pub awakening_tier: u8,   // 0=Dormant, 1=Awakened I, 2=Awakened II, 3=Ascended
    pub awakening_branch: u8, // 0 or 1
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct EndlessRecord {
    pub best_time_sec: f32,
    pub best_kills: u32,
    pub best_level: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GameSettings {
    pub bgm_vol: f32,
    pub sfx_vol: f32,
    pub shake_strength: f32,
    pub auto_aim: bool,
    pub auto_awaken: bool,
    pub show_damage_numbers: bool,
}

impl Default for GameSettings {
    fn default() -> Self {
        Self {
            bgm_vol: 0.65,
            sfx_vol: 0.80,
            shake_strength: 0.85,
            auto_aim: true,
            auto_awaken: false,
            show_damage_numbers: true,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SaveProfile {
    pub version: u32,
    pub currencies: Currencies,
    pub selected_hero: usize,
    pub heroes: Vec<HeroProgress>,           // 10 heroes (5 races x 2 jobs)
    pub skill_nodes: Vec<u8>,                // 19 skill tree nodes
    pub chapters_cleared: Vec<bool>,         // 15 campaign chapters
    pub chapter_torment: Vec<u8>,            // 0..=3 torment cleared per chapter
    pub endless_records: Vec<EndlessRecord>, // 5 realms
    pub relics_unlocked: Vec<bool>,          // 8 relics
    pub equipped_relics: [Option<usize>; 2],
    pub bounties_claimed: Vec<bool>,         // 16 bounties
    pub monster_kills: Vec<u32>,             // 50 unique monsters
    pub boss_kills: Vec<u32>,                // 15 unique bosses
    pub total_kills: u64,
    pub total_runs: u32,
    pub total_evolutions: u32,
    pub total_awakenings: u32,
    pub settings: GameSettings,
}

impl Default for SaveProfile {
    fn default() -> Self {
        let mut heroes = Vec::with_capacity(10);
        for i in 0..10 {
            // Unlock 1st job of first 3 races at start (Grul, Nyx, Zyrak) + give starter currencies
            heroes.push(HeroProgress {
                unlocked: i == 0 || i == 2 || i == 4,
                awakening_tier: if i == 0 { 1 } else { 0 },
                awakening_branch: 0,
            });
        }
        Self {
            version: 1,
            currencies: Currencies { gold: 350, soul_shards: 15, crimson_cores: 3, astral_essence: 1 },
            selected_hero: 0,
            heroes,
            skill_nodes: vec![0; 19],
            chapters_cleared: vec![false; 15],
            chapter_torment: vec![0; 15],
            endless_records: vec![EndlessRecord::default(); 5],
            relics_unlocked: vec![true, false, false, false, false, false, false, false],
            equipped_relics: [Some(0), None],
            bounties_claimed: vec![false; 16],
            monster_kills: vec![0; 50],
            boss_kills: vec![0; 15],
            total_kills: 0,
            total_runs: 0,
            total_evolutions: 0,
            total_awakenings: 0,
            settings: GameSettings::default(),
        }
    }
}

#[cfg(target_arch = "wasm32")]
extern "C" {
    fn cv_load_profile_len() -> usize;
    fn cv_load_profile_copy(ptr: *mut u8, max_len: usize) -> usize;
    fn cv_save_profile_json(ptr: *const u8, len: usize);
    fn cv_submit_run(
        mode_ptr: *const u8,
        mode_len: usize,
        realm: u32,
        hero_id: u32,
        awake_tier: u32,
        kills: u32,
        level: u32,
        survived_sec: f32,
        victory: u32,
    );
}

#[cfg(target_arch = "wasm32")]
pub fn notify_run_complete(
    mode: &str,
    realm: usize,
    hero_id: usize,
    awake_tier: u8,
    kills: u32,
    level: u32,
    survived_sec: f32,
    victory: bool,
) {
    unsafe {
        cv_submit_run(
            mode.as_ptr(),
            mode.len(),
            realm as u32,
            hero_id as u32,
            awake_tier as u32,
            kills,
            level,
            survived_sec,
            if victory { 1 } else { 0 },
        );
    }
}

#[cfg(not(target_arch = "wasm32"))]
pub fn notify_run_complete(
    _mode: &str,
    _realm: usize,
    _hero_id: usize,
    _awake_tier: u8,
    _kills: u32,
    _level: u32,
    _survived_sec: f32,
    _victory: bool,
) {}

impl SaveProfile {
    #[cfg(not(target_arch = "wasm32"))]
    pub fn save_path() -> PathBuf {
        let base = std::env::var("APPDATA")
            .map(PathBuf::from)
            .unwrap_or_else(|_| PathBuf::from("."));
        base.join("CrimsonVeil").join("save.json")
    }

    #[cfg(not(target_arch = "wasm32"))]
    pub fn load_or_default() -> Self {
        let p = Self::save_path();
        if let Ok(text) = fs::read_to_string(&p) {
            if let Ok(mut prof) = serde_json::from_str::<SaveProfile>(&text) {
                prof.normalize();
                return prof;
            }
        }
        Self::default()
    }

    #[cfg(target_arch = "wasm32")]
    pub fn load_or_default() -> Self {
        let len = unsafe { cv_load_profile_len() };
        if len > 2 && len < 512_000 {
            let mut buf = vec![0u8; len];
            let written = unsafe { cv_load_profile_copy(buf.as_mut_ptr(), len) };
            if let Ok(text) = std::str::from_utf8(&buf[..written]) {
                if let Ok(mut prof) = serde_json::from_str::<SaveProfile>(text) {
                    prof.normalize();
                    return prof;
                }
            }
        }
        Self::default()
    }

    pub fn normalize(&mut self) {
        self.heroes.resize(10, HeroProgress { unlocked: false, awakening_tier: 0, awakening_branch: 0 });
        self.skill_nodes.resize(19, 0);
        self.chapters_cleared.resize(15, false);
        self.chapter_torment.resize(15, 0);
        self.endless_records.resize(5, EndlessRecord::default());
        self.relics_unlocked.resize(8, false);
        self.bounties_claimed.resize(16, false);
        self.monster_kills.resize(50, 0);
        self.boss_kills.resize(15, 0);
        if self.selected_hero >= 10 { self.selected_hero = 0; }
    }

    #[cfg(not(target_arch = "wasm32"))]
    pub fn save_atomic(&self) -> Result<(), String> {
        let p = Self::save_path();
        if let Some(dir) = p.parent() {
            fs::create_dir_all(dir).map_err(|e| e.to_string())?;
        }
        let tmp = p.with_extension("json.tmp");
        let data = serde_json::to_string_pretty(self).map_err(|e| e.to_string())?;
        fs::write(&tmp, data).map_err(|e| e.to_string())?;
        fs::rename(&tmp, &p).map_err(|e| e.to_string())?;
        Ok(())
    }

    #[cfg(target_arch = "wasm32")]
    pub fn save_atomic(&self) -> Result<(), String> {
        let data = serde_json::to_string(self).map_err(|e| e.to_string())?;
        unsafe {
            cv_save_profile_json(data.as_ptr(), data.len());
        }
        Ok(())
    }

    pub fn highest_unlocked_chapter(&self) -> usize {
        let mut max_u = 0usize;
        for (i, &c) in self.chapters_cleared.iter().enumerate() {
            if c && i + 1 < 15 { max_u = i + 1; }
        }
        max_u
    }
}
