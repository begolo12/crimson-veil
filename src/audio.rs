use macroquad::audio::{load_sound_from_bytes, play_sound, stop_sound, PlaySoundParams, Sound};

pub struct GameAudio {
    pub bgm_explore: Option<Sound>,
    pub bgm_boss: Option<Sound>,
    pub sfx_slash: [Option<Sound>; 3],
    pub sfx_hit: [Option<Sound>; 4],
    pub sfx_crit: [Option<Sound>; 2],
    pub sfx_cast: [Option<Sound>; 2],
    pub sfx_kill: [Option<Sound>; 3],
    pub sfx_step: [Option<Sound>; 3],
    pub sfx_exp: [Option<Sound>; 5],
    pub sfx_dash: Option<Sound>,
    pub sfx_levelup: Option<Sound>,
    pub sfx_awaken: Option<Sound>,
    pub sfx_boss_horn: Option<Sound>,
    pub sfx_hurt: Option<Sound>,
    pub sfx_click: Option<Sound>,

    pub current_bgm: u8, // 0=none, 1=explore, 2=boss
    pub last_bgm_vol: f32,
    slash_idx: usize,
    hit_idx: usize,
    crit_idx: usize,
    cast_idx: usize,
    kill_idx: usize,
    step_idx: usize,
    exp_combo: usize,

    // Rate-limiters so horde combat stays punchy and never clips/buzzes
    slash_cd: f32,
    hit_cd: f32,
    kill_cd: f32,
    cast_cd: f32,
    step_cd: f32,
    exp_cd: f32,
}

#[inline]
fn perceptual_gain(vol: f32) -> f32 {
    let v = vol.clamp(0.0, 1.0);
    v * v
}

impl GameAudio {
    pub async fn init() -> Self {
        let bgm_explore = load_sound_from_bytes(include_bytes!("../assets/audio/bgm_explore.wav")).await.ok();
        let bgm_boss = load_sound_from_bytes(include_bytes!("../assets/audio/bgm_boss.wav")).await.ok();
        let sfx_slash = [
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_slash_0.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_slash_1.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_slash_2.wav")).await.ok(),
        ];
        let sfx_hit = [
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_hit_0.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_hit_1.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_hit_2.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_hit_3.wav")).await.ok(),
        ];
        let sfx_crit = [
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_crit_0.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_crit_1.wav")).await.ok(),
        ];
        let sfx_cast = [
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_cast_0.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_cast_1.wav")).await.ok(),
        ];
        let sfx_kill = [
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_kill_0.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_kill_1.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_kill_2.wav")).await.ok(),
        ];
        let sfx_step = [
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_step_0.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_step_1.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_step_2.wav")).await.ok(),
        ];
        let sfx_exp = [
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_exp_0.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_exp_1.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_exp_2.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_exp_3.wav")).await.ok(),
            load_sound_from_bytes(include_bytes!("../assets/audio/sfx_exp_4.wav")).await.ok(),
        ];
        let sfx_dash = load_sound_from_bytes(include_bytes!("../assets/audio/sfx_dash.wav")).await.ok();
        let sfx_levelup = load_sound_from_bytes(include_bytes!("../assets/audio/sfx_levelup.wav")).await.ok();
        let sfx_awaken = load_sound_from_bytes(include_bytes!("../assets/audio/sfx_awaken.wav")).await.ok();
        let sfx_boss_horn = load_sound_from_bytes(include_bytes!("../assets/audio/sfx_boss_horn.wav")).await.ok();
        let sfx_hurt = load_sound_from_bytes(include_bytes!("../assets/audio/sfx_hurt.wav")).await.ok();
        let sfx_click = load_sound_from_bytes(include_bytes!("../assets/audio/sfx_ui_click.wav")).await.ok();

        Self {
            bgm_explore, bgm_boss, sfx_slash, sfx_hit, sfx_crit, sfx_cast, sfx_kill, sfx_step, sfx_exp,
            sfx_dash, sfx_levelup, sfx_awaken, sfx_boss_horn, sfx_hurt, sfx_click,
            current_bgm: 0, last_bgm_vol: -1.0,
            slash_idx: 0, hit_idx: 0, crit_idx: 0, cast_idx: 0, kill_idx: 0, step_idx: 0, exp_combo: 0,
            slash_cd: 0.0, hit_cd: 0.0, kill_cd: 0.0, cast_cd: 0.0, step_cd: 0.0, exp_cd: 0.0,
        }
    }

    pub fn tick(&mut self, dt: f32) {
        self.slash_cd = (self.slash_cd - dt).max(0.0);
        self.hit_cd = (self.hit_cd - dt).max(0.0);
        self.kill_cd = (self.kill_cd - dt).max(0.0);
        self.cast_cd = (self.cast_cd - dt).max(0.0);
        self.step_cd = (self.step_cd - dt).max(0.0);
        self.exp_cd = (self.exp_cd - dt).max(0.0);
    }

    pub fn set_bgm(&mut self, mode: u8, vol: f32) {
        if self.current_bgm == mode && (self.last_bgm_vol - vol).abs() < 0.02 {
            return;
        }
        if let Some(s) = &self.bgm_explore { stop_sound(s); }
        if let Some(s) = &self.bgm_boss { stop_sound(s); }
        self.current_bgm = mode;
        self.last_bgm_vol = vol;
        let g = perceptual_gain(vol);
        if g <= 0.005 { return; }
        let target = match mode {
            1 => self.bgm_explore.as_ref(),
            2 => self.bgm_boss.as_ref(),
            _ => None,
        };
        if let Some(s) = target {
            play_sound(s, PlaySoundParams { looped: true, volume: g * 0.52 });
        }
    }

    fn play_one(&self, s: &Option<Sound>, vol: f32, bus_scale: f32) {
        let g = perceptual_gain(vol) * bus_scale;
        if g <= 0.005 { return; }
        if let Some(snd) = s {
            play_sound(snd, PlaySoundParams { looped: false, volume: g.min(1.0) });
        }
    }

    pub fn play_slash(&mut self, vol: f32) {
        if self.slash_cd > 0.0 { return; }
        self.slash_cd = 0.075;
        let idx = self.slash_idx;
        self.slash_idx = (self.slash_idx + 1) % self.sfx_slash.len();
        self.play_one(&self.sfx_slash[idx], vol, 0.55);
    }

    pub fn play_cast(&mut self, vol: f32) {
        if self.cast_cd > 0.0 { return; }
        self.cast_cd = 0.09;
        let idx = self.cast_idx;
        self.cast_idx = (self.cast_idx + 1) % self.sfx_cast.len();
        self.play_one(&self.sfx_cast[idx], vol, 0.50);
    }

    pub fn play_hit(&mut self, vol: f32) {
        if self.hit_cd > 0.0 { return; }
        self.hit_cd = 0.048;
        let idx = self.hit_idx;
        self.hit_idx = (self.hit_idx + 1) % self.sfx_hit.len();
        self.play_one(&self.sfx_hit[idx], vol, 0.58);
    }

    pub fn play_crit(&mut self, vol: f32) {
        if self.hit_cd > 0.0 { return; }
        self.hit_cd = 0.055;
        let idx = self.crit_idx;
        self.crit_idx = (self.crit_idx + 1) % self.sfx_crit.len();
        self.play_one(&self.sfx_crit[idx], vol, 0.72);
    }

    pub fn play_kill(&mut self, vol: f32) {
        if self.kill_cd > 0.0 { return; }
        self.kill_cd = 0.065;
        let idx = self.kill_idx;
        self.kill_idx = (self.kill_idx + 1) % self.sfx_kill.len();
        self.play_one(&self.sfx_kill[idx], vol, 0.52);
    }

    pub fn play_step(&mut self, vol: f32) {
        if self.step_cd > 0.0 { return; }
        self.step_cd = 0.27;
        let idx = self.step_idx;
        self.step_idx = (self.step_idx + 1) % self.sfx_step.len();
        self.play_one(&self.sfx_step[idx], vol, 0.28);
    }

    pub fn play_exp(&mut self, vol: f32) {
        if self.exp_cd > 0.0 { return; }
        self.exp_cd = 0.05;
        let idx = self.exp_combo;
        self.exp_combo = (self.exp_combo + 1) % self.sfx_exp.len();
        self.play_one(&self.sfx_exp[idx], vol, 0.48);
    }

    pub fn play_dash(&self, vol: f32) { self.play_one(&self.sfx_dash, vol, 0.65); }
    pub fn play_levelup(&self, vol: f32) { self.play_one(&self.sfx_levelup, vol, 0.80); }
    pub fn play_awaken(&self, vol: f32) { self.play_one(&self.sfx_awaken, vol, 0.90); }
    pub fn play_boss_horn(&self, vol: f32) { self.play_one(&self.sfx_boss_horn, vol, 0.88); }
    pub fn play_hurt(&self, vol: f32) { self.play_one(&self.sfx_hurt, vol, 0.78); }
    pub fn play_click(&self, vol: f32) { self.play_one(&self.sfx_click, vol, 0.55); }
}
