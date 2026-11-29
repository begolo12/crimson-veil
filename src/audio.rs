use macroquad::audio::{load_sound_from_bytes, play_sound, stop_sound, PlaySoundParams, Sound};
use std::f32::consts::PI;

pub struct GameAudio {
    pub bgm_explore: Option<Sound>,
    pub bgm_boss: Option<Sound>,
    pub sfx_hit: Option<Sound>,
    pub sfx_crit: Option<Sound>,
    pub sfx_exp: [Option<Sound>; 5],
    pub sfx_levelup: Option<Sound>,
    pub sfx_awaken: Option<Sound>,
    pub sfx_boss_horn: Option<Sound>,
    pub sfx_click: Option<Sound>,
    pub current_bgm: u8, // 0=none, 1=explore, 2=boss
    pub exp_combo: usize,
}

fn encode_wav_mono(samples: &[f32], sample_rate: u32) -> Vec<u8> {
    let data_len = (samples.len() * 2) as u32;
    let mut out = Vec::with_capacity(44 + data_len as usize);
    out.extend_from_slice(b"RIFF");
    out.extend_from_slice(&(36 + data_len).to_le_bytes());
    out.extend_from_slice(b"WAVEfmt ");
    out.extend_from_slice(&16u32.to_le_bytes());
    out.extend_from_slice(&1u16.to_le_bytes()); // PCM
    out.extend_from_slice(&1u16.to_le_bytes()); // Mono
    out.extend_from_slice(&sample_rate.to_le_bytes());
    out.extend_from_slice(&(sample_rate * 2).to_le_bytes());
    out.extend_from_slice(&2u16.to_le_bytes());
    out.extend_from_slice(&16u16.to_le_bytes());
    out.extend_from_slice(b"data");
    out.extend_from_slice(&data_len.to_le_bytes());
    for &s in samples {
        let v = (s.clamp(-1.0, 1.0) * 32767.0) as i16;
        out.extend_from_slice(&v.to_le_bytes());
    }
    out
}

fn synth_tone(freq0: f32, freq1: f32, dur: f32, wave: u8, vol: f32) -> Vec<u8> {
    let sr = 22050u32;
    let n = (dur * sr as f32) as usize;
    let mut buf = Vec::with_capacity(n);
    let mut phase = 0.0f32;
    for i in 0..n {
        let t = i as f32 / n as f32;
        let f = freq0 + (freq1 - freq0) * t;
        phase += 2.0 * PI * f / sr as f32;
        let raw = match wave {
            0 => phase.sin(),
            1 => if phase.sin() >= 0.0 { 0.7 } else { -0.7 },
            2 => (phase / PI).fract() * 2.0 - 1.0,
            _ => (phase.sin() + 0.5 * (phase * 2.0).sin() + 0.25 * (phase * 3.0).sin()) * 0.55,
        };
        let env = (1.0 - t).powf(1.6) * (t * 25.0).min(1.0);
        buf.push(raw * env * vol);
    }
    encode_wav_mono(&buf, sr)
}

fn synth_gothic_bgm(boss: bool) -> Vec<u8> {
    let sr = 22050u32;
    let dur = if boss { 6.0 } else { 8.0 };
    let n = (dur * sr as f32) as usize;
    let mut buf = Vec::with_capacity(n);
    // D minor dark gothic progression
    let roots = if boss { [73.42f32, 82.41, 87.31, 65.41] } else { [73.42f32, 58.27, 65.41, 69.30] };
    let arp = [293.66f32, 349.23, 440.0, 523.25, 440.0, 349.23, 329.63, 293.66];
    let mut ph_bass = 0.0f32;
    let mut ph_arp = 0.0f32;
    for i in 0..n {
        let t = i as f32 / sr as f32;
        let bar = ((t / (dur / 4.0)) as usize) % 4;
        let step = ((t * if boss { 6.0 } else { 4.0 }) as usize) % arp.len();
        let f_bass = roots[bar];
        let f_arp = arp[step] * if boss { 1.0 } else { 0.5 };
        ph_bass += 2.0 * PI * f_bass / sr as f32;
        ph_arp += 2.0 * PI * f_arp / sr as f32;
        let organ = (ph_bass.sin() * 0.55 + (ph_bass * 2.0).sin() * 0.28 + (ph_bass * 3.0).sin() * 0.14) * 0.28;
        let note_t = (t * if boss { 6.0 } else { 4.0 }).fract();
        let bell = ph_arp.sin() * (1.0 - note_t).powf(2.0) * 0.16;
        let kick = if boss && (t * 3.0).fract() < 0.09 {
            ((t * 3.0).fract() * 140.0 * PI).sin() * 0.22 * (1.0 - (t * 3.0).fract() / 0.09)
        } else {
            0.0
        };
        buf.push((organ + bell + kick).clamp(-0.9, 0.9));
    }
    encode_wav_mono(&buf, sr)
}

impl GameAudio {
    pub async fn init() -> Self {
        let bgm_explore = load_sound_from_bytes(&synth_gothic_bgm(false)).await.ok();
        let bgm_boss = load_sound_from_bytes(&synth_gothic_bgm(true)).await.ok();
        let sfx_hit = load_sound_from_bytes(&synth_tone(210.0, 75.0, 0.08, 2, 0.35)).await.ok();
        let sfx_crit = load_sound_from_bytes(&synth_tone(520.0, 140.0, 0.14, 1, 0.45)).await.ok();
        let pent = [523.25f32, 587.33, 659.25, 783.99, 880.0];
        let mut sfx_exp = [None, None, None, None, None];
        for (i, &f) in pent.iter().enumerate() {
            sfx_exp[i] = load_sound_from_bytes(&synth_tone(f, f * 1.15, 0.09, 0, 0.28)).await.ok();
        }
        let sfx_levelup = load_sound_from_bytes(&synth_tone(392.0, 784.0, 0.42, 3, 0.45)).await.ok();
        let sfx_awaken = load_sound_from_bytes(&synth_tone(140.0, 560.0, 0.55, 3, 0.55)).await.ok();
        let sfx_boss_horn = load_sound_from_bytes(&synth_tone(110.0, 82.0, 0.65, 2, 0.50)).await.ok();
        let sfx_click = load_sound_from_bytes(&synth_tone(640.0, 480.0, 0.04, 0, 0.22)).await.ok();
        Self {
            bgm_explore, bgm_boss, sfx_hit, sfx_crit, sfx_exp,
            sfx_levelup, sfx_awaken, sfx_boss_horn, sfx_click,
            current_bgm: 0, exp_combo: 0,
        }
    }

    pub fn set_bgm(&mut self, mode: u8, vol: f32) {
        if self.current_bgm == mode { return; }
        if let Some(s) = &self.bgm_explore { stop_sound(s); }
        if let Some(s) = &self.bgm_boss { stop_sound(s); }
        self.current_bgm = mode;
        if vol <= 0.01 { return; }
        let target = match mode {
            1 => self.bgm_explore.as_ref(),
            2 => self.bgm_boss.as_ref(),
            _ => None,
        };
        if let Some(s) = target {
            play_sound(s, PlaySoundParams { looped: true, volume: vol * 0.45 });
        }
    }

    pub fn play_sfx(&self, s: &Option<Sound>, vol: f32) {
        if vol <= 0.01 { return; }
        if let Some(snd) = s {
            play_sound(snd, PlaySoundParams { looped: false, volume: vol * 0.65 });
        }
    }

    pub fn play_exp(&mut self, vol: f32) {
        let idx = self.exp_combo % 5;
        self.exp_combo = (self.exp_combo + 1) % 5;
        self.play_sfx(&self.sfx_exp[idx], vol);
    }
}
