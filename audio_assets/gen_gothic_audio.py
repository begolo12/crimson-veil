import os
import wave
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve

SR = 22050
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "audio")
os.makedirs(OUT_DIR, exist_ok=True)
RNG = np.random.default_rng(42)


def save_wav(name: str, data: np.ndarray, sr: int = SR):
    path = os.path.join(OUT_DIR, name)
    # Remove DC offset + soft-clip limiter to guarantee <= -1.0 dBTP
    b, a = butter(2, 24.0 / (sr * 0.5), btype="high")
    x = lfilter(b, a, data.astype(np.float64))
    peak = np.max(np.abs(x)) + 1e-9
    if peak > 0.88:
        x = np.tanh(x / peak * 1.15) / np.tanh(1.15) * 0.86
    pcm = np.clip(x * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return os.path.getsize(path)


def lp(x: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    c = np.clip(cutoff / (SR * 0.5), 0.002, 0.98)
    b, a = butter(order, c, btype="low")
    return lfilter(b, a, x)


def hp(x: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    c = np.clip(cutoff / (SR * 0.5), 0.002, 0.98)
    b, a = butter(order, c, btype="high")
    return lfilter(b, a, x)


def bp(x: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
    l = np.clip(lo / (SR * 0.5), 0.002, 0.95)
    h = np.clip(hi / (SR * 0.5), l + 0.005, 0.98)
    b, a = butter(order, [l, h], btype="band")
    return lfilter(b, a, x)


def make_cathedral_ir(dur: float = 2.4) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = RNG.standard_normal(n)
    # Early stone reflections + lush dark tail
    ir = noise * np.exp(-t * 2.6) * 0.45
    ir = lp(ir, 2800.0, 2)
    ir[0] = 1.0
    for ms, amp in [(18, 0.42), (37, 0.34), (63, 0.28), (95, 0.22), (142, 0.16)]:
        idx = int(ms * SR / 1000.0)
        if idx < n:
            ir[idx] += amp
    return ir / (np.sqrt(np.sum(ir ** 2)) + 1e-9)


CATHEDRAL_IR = make_cathedral_ir(2.2)
SHORT_ROOM_IR = make_cathedral_ir(0.45)


def add_reverb(x: np.ndarray, ir: np.ndarray, wet: float = 0.28) -> np.ndarray:
    conv = fftconvolve(x, ir, mode="full")[: len(x)]
    return (1.0 - wet) * x + wet * conv


def karplus_strong(freq: float, dur: float, damping: float = 0.996, brightness: float = 0.55) -> np.ndarray:
    n = int(dur * SR)
    period = max(2, int(round(SR / max(freq, 30.0))))
    buf = RNG.uniform(-1.0, 1.0, period)
    buf = lp(buf, 1400.0 + brightness * 4200.0, 1)
    out = np.zeros(n, dtype=np.float64)
    idx = 0
    for i in range(n):
        out[i] = buf[idx]
        nxt = (idx + 1) % period
        buf[idx] = damping * 0.5 * (buf[idx] + buf[nxt])
        idx = nxt
    env = np.minimum(1.0, np.arange(n) / (SR * 0.004)) * np.linspace(1.0, 0.0, n) ** 0.35
    return out * env


def bowed_string(freq: float, dur: float, vib_hz: float = 4.6, bright: float = 1100.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    vib = 1.0 + 0.0045 * np.sin(2 * np.pi * vib_hz * t)
    sig = np.zeros(n, dtype=np.float64)
    for det in (-0.004, 0.0, 0.0045):
        ph = np.cumsum(2 * np.pi * freq * (1.0 + det) * vib / SR)
        saw = 2.0 * ((ph / (2 * np.pi)) % 1.0) - 1.0
        sig += saw * 0.33
    # Subtle bow rosin noise
    rosin = bp(RNG.standard_normal(n), 900.0, 3200.0) * 0.06
    sig = lp(sig + rosin, bright, 2)
    atk = np.minimum(1.0, t / 0.18)
    rel = np.minimum(1.0, (dur - t) / 0.25)
    return sig * atk * rel


def formant_choir(freq: float, dur: float, vowel: str = "ah") -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    vib = 1.0 + 0.006 * np.sin(2 * np.pi * 5.2 * t)
    src = np.zeros(n, dtype=np.float64)
    for det in (-0.006, 0.0, 0.006):
        ph = np.cumsum(2 * np.pi * freq * (1.0 + det) * vib / SR)
        src += (2.0 * ((ph / (2 * np.pi)) % 1.0) - 1.0) * 0.33
    formants = [(650, 110), (1080, 140), (2650, 220)] if vowel == "ah" else [(320, 80), (870, 120), (2240, 200)]
    out = np.zeros(n, dtype=np.float64)
    for f0, bw in formants:
        out += bp(src, max(80.0, f0 - bw), min(SR * 0.45, f0 + bw), 2)
    atk = np.minimum(1.0, t / 0.35)
    rel = np.minimum(1.0, (dur - t) / 0.45)
    return out * atk * rel * 1.4


def war_taiko(dur: float = 0.42, f0: float = 118.0, f1: float = 44.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    f = f1 + (f0 - f1) * np.exp(-t * 22.0)
    ph = np.cumsum(2 * np.pi * f / SR)
    body = np.sin(ph) * np.exp(-t * 8.5)
    beater = lp(RNG.standard_normal(n), 950.0, 2) * np.exp(-t * 48.0) * 0.55
    return np.tanh((body + beater) * 1.6) * 0.85


def modal_metal(base_freq: float, dur: float, decay: float = 6.5) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    out = np.zeros(n, dtype=np.float64)
    for ratio, amp, d_mult in [(1.0, 0.50, 1.0), (2.756, 0.32, 1.4), (5.404, 0.18, 2.0), (8.93, 0.10, 2.8)]:
        f = base_freq * ratio
        if f < SR * 0.46:
            out += amp * np.sin(2 * np.pi * f * t) * np.exp(-t * decay * d_mult)
    return out


def crossfade_loop(buf: np.ndarray, fade_sec: float = 1.4) -> np.ndarray:
    fn = int(fade_sec * SR)
    if fn * 2 >= len(buf):
        return buf
    body = buf[:-fn].copy()
    tail = buf[-fn:]
    w = np.linspace(0.0, 1.0, fn)
    body[:fn] = body[:fn] * w + tail * (1.0 - w)
    return body


def place(dest: np.ndarray, src: np.ndarray, start_sec: float, gain: float = 1.0):
    i0 = int(start_sec * SR)
    if i0 >= len(dest):
        return
    i1 = min(len(dest), i0 + len(src))
    dest[i0:i1] += src[: i1 - i0] * gain


# ---------------------------------------------------------------------------
# 1. BGM EXPLORE: "Ashen Nave" (Seamless ~20s loop, 84 BPM, D harmonic minor)
# ---------------------------------------------------------------------------
def gen_bgm_explore():
    bpm = 84.0
    beat = 60.0 / bpm
    total_beats = 28  # 20.0s loop (+ 1.4s crossfade tail)
    dur = total_beats * beat + 1.4
    buf = np.zeros(int(dur * SR), dtype=np.float64)

    # Layer A: Crypt ambient wind
    wind = bp(RNG.standard_normal(len(buf)), 180.0, 620.0, 2)
    t = np.linspace(0, dur, len(buf), endpoint=False)
    buf += wind * (0.045 + 0.025 * np.sin(2 * np.pi * 0.14 * t))

    # Layer B: Bowed Cello Bass Progression (D2, Bb1, C2, A1, D2, G1, A1)
    chords = [73.42, 58.27, 65.41, 55.00, 73.42, 49.00, 55.00]
    for ci, root in enumerate(chords):
        st = ci * 4 * beat
        place(buf, bowed_string(root, 4.2 * beat, 4.2, 520.0), st, 0.34)
        place(buf, bowed_string(root * 2.0, 4.2 * beat, 4.8, 860.0), st, 0.16)
        # Distant cathedral bell on bar 1 & 5
        if ci in (0, 4):
            place(buf, modal_metal(root * 4.0, 3.2, 1.4), st, 0.14)

    # Layer C: Karplus-Strong Gothic Lute / Harp Arpeggio (D harmonic minor)
    arp_notes = [293.66, 349.23, 440.00, 466.16, 440.00, 349.23, 329.63, 277.18]
    for step in range(total_beats * 2):
        st = step * (beat * 0.5)
        f = arp_notes[step % len(arp_notes)]
        if (step // 8) % 2 == 1:
            f *= 0.5 if step % 4 == 0 else 1.0
        place(buf, karplus_strong(f, 1.35, 0.9965, 0.45), st, 0.22)

    # Layer D: Subtle Bodhran frame drum pulse
    for b in range(total_beats):
        if b % 2 == 0:
            place(buf, war_taiko(0.28, 92.0, 48.0), b * beat, 0.14)

    buf = add_reverb(buf, CATHEDRAL_IR, wet=0.38)
    buf = crossfade_loop(buf, 1.4)
    # Master to ~ -18 LUFS (gentle, atmospheric)
    rms = np.sqrt(np.mean(buf ** 2)) + 1e-9
    buf = buf * (0.125 / rms)
    return save_wav("bgm_explore.wav", buf)


# ---------------------------------------------------------------------------
# 2. BGM BOSS: "Bloodmoon Requiem" (Seamless ~16s loop, 132 BPM, D Phrygian)
# ---------------------------------------------------------------------------
def gen_bgm_boss():
    bpm = 132.0
    beat = 60.0 / bpm
    total_beats = 32  # ~14.5s loop (+ 1.4s crossfade tail)
    dur = total_beats * beat + 1.4
    buf = np.zeros(int(dur * SR), dtype=np.float64)

    # Layer A: Thundering War Taiko + Anvil Clangs
    for b in range(total_beats):
        st = b * beat
        place(buf, war_taiko(0.36, 128.0, 42.0), st, 0.42 if b % 4 == 0 else 0.28)
        if b % 2 == 1:
            place(buf, war_taiko(0.22, 165.0, 68.0), st + beat * 0.5, 0.22)
        if b % 4 == 2:
            place(buf, modal_metal(587.33, 0.35, 9.0), st, 0.16)

    # Layer B: Driving Staccato Cello Ostinato (D2, Eb2, F2, D2)
    ost = [73.42, 73.42, 77.78, 73.42, 87.31, 73.42, 77.78, 69.30]
    for step in range(total_beats * 2):
        st = step * (beat * 0.5)
        f = ost[step % len(ost)]
        place(buf, bowed_string(f, beat * 0.48, 5.5, 1300.0), st, 0.30)

    # Layer C: Formant Dark Gothic Choir Swells ("Ah" & "Oo")
    choir_chords = [(146.83, 220.00, "ah"), (155.56, 233.08, "oo"), (130.81, 196.00, "ah"), (138.59, 220.00, "oo")]
    for ci, (f1, f2, vw) in enumerate(choir_chords):
        st = ci * 8 * beat
        place(buf, formant_choir(f1, 7.8 * beat, vw), st, 0.24)
        place(buf, formant_choir(f2, 7.8 * beat, vw), st, 0.18)

    buf = add_reverb(buf, CATHEDRAL_IR, wet=0.30)
    buf = crossfade_loop(buf, 1.4)
    rms = np.sqrt(np.mean(buf ** 2)) + 1e-9
    buf = buf * (0.16 / rms)
    return save_wav("bgm_boss.wav", buf)


# ---------------------------------------------------------------------------
# 3. LAYERED FOLEY & COMBAT SFX (ZERO "TUW TUW TUW" BEEPS!)
# ---------------------------------------------------------------------------
def gen_all_sfx():
    sizes = {}
    # 3 Slash variations: air whoosh + metallic modal ring
    for i, pitch in enumerate([0.92, 1.0, 1.10]):
        dur = 0.22
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        noise = RNG.standard_normal(n)
        whoosh = bp(noise, 420.0 * pitch, 2400.0 * pitch, 2) * (np.sin(np.pi * t / dur) ** 1.4)
        steel = modal_metal(880.0 * pitch, dur, 14.0) * 0.35
        sig = add_reverb(whoosh * 0.75 + steel, SHORT_ROOM_IR, 0.20)
        sizes[f"sfx_slash_{i}.wav"] = save_wav(f"sfx_slash_{i}.wav", sig * 0.72)

    # 4 Hit impact variations: sub thud + crisp armor/bone crunch
    for i, p in enumerate([0.88, 0.97, 1.05, 1.14]):
        dur = 0.14
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        thud = war_taiko(dur, 155.0 * p, 48.0 * p) * 0.75
        crunch = hp(RNG.standard_normal(n), 1400.0, 2) * np.exp(-t * 42.0) * 0.55
        sig = np.tanh((thud + crunch) * 1.4) * 0.75
        sizes[f"sfx_hit_{i}.wav"] = save_wav(f"sfx_hit_{i}.wav", sig)

    # 2 Crit variations: heavy sub impact + steel chime + crunch
    for i, p in enumerate([0.95, 1.08]):
        dur = 0.28
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        thud = war_taiko(dur, 180.0 * p, 38.0) * 0.85
        crunch = bp(RNG.standard_normal(n), 1100.0, 4800.0, 2) * np.exp(-t * 28.0) * 0.65
        ring = modal_metal(1180.0 * p, dur, 9.0) * 0.38
        sig = add_reverb(np.tanh((thud + crunch) * 1.5) * 0.72 + ring, SHORT_ROOM_IR, 0.25)
        sizes[f"sfx_crit_{i}.wav"] = save_wav(f"sfx_crit_{i}.wav", sig)

    # 2 Arcane Cast variations: airy shimmer + Karplus crystal pluck
    for i, f in enumerate([587.33, 698.46]):
        dur = 0.26
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        air = bp(RNG.standard_normal(n), 900.0, 3600.0, 2) * np.exp(-t * 14.0) * 0.45
        pluck = karplus_strong(f, dur, 0.994, 0.8) * 0.55
        sig = add_reverb(air + pluck, SHORT_ROOM_IR, 0.35)
        sizes[f"sfx_cast_{i}.wav"] = save_wav(f"sfx_cast_{i}.wav", sig * 0.75)

    # 3 Kill / Ink-shatter variations
    for i, p in enumerate([0.9, 1.0, 1.12]):
        dur = 0.20
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        pop = war_taiko(dur, 210.0 * p, 62.0 * p) * 0.55
        shatter = bp(RNG.standard_normal(n), 1800.0 * p, 5200.0 * p, 2) * np.exp(-t * 26.0) * 0.60
        sig = add_reverb(pop + shatter, SHORT_ROOM_IR, 0.22)
        sizes[f"sfx_kill_{i}.wav"] = save_wav(f"sfx_kill_{i}.wav", sig * 0.72)

    # Dash shadow whoosh
    dur = 0.24
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    dash_n = bp(RNG.standard_normal(n), 280.0, 1900.0, 2) * (np.sin(np.pi * t / dur) ** 1.1)
    dash_sub = np.sin(2 * np.pi * (95.0 - 45.0 * t / dur) * t) * np.exp(-t * 12.0) * 0.35
    sizes["sfx_dash.wav"] = save_wav("sfx_dash.wav", add_reverb(dash_n * 0.75 + dash_sub, SHORT_ROOM_IR, 0.22) * 0.75)

    # 3 Soft stone footsteps
    for i, p in enumerate([0.92, 1.0, 1.09]):
        dur = 0.08
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        grit = bp(RNG.standard_normal(n), 400.0 * p, 2200.0 * p, 2) * np.exp(-t * 65.0) * 0.45
        tap = np.sin(2 * np.pi * 110.0 * p * t) * np.exp(-t * 75.0) * 0.35
        sizes[f"sfx_step_{i}.wav"] = save_wav(f"sfx_step_{i}.wav", (grit + tap) * 0.55)

    # 5 Musical D-minor crystal harp chimes for EXP orbs
    for i, f in enumerate([587.33, 698.46, 783.99, 880.00, 1046.50]):
        dur = 0.26
        harp = karplus_strong(f, dur, 0.996, 0.85) * 0.65
        bell = modal_metal(f * 2.0, dur, 14.0) * 0.22
        sig = add_reverb(harp + bell, SHORT_ROOM_IR, 0.32)
        sizes[f"sfx_exp_{i}.wav"] = save_wav(f"sfx_exp_{i}.wav", sig * 0.65)

    # Level Up: Gothic harp glissando + cathedral chime chord
    dur = 0.95
    buf = np.zeros(int(dur * SR), dtype=np.float64)
    for idx, f in enumerate([293.66, 349.23, 440.00, 587.33, 698.46, 880.00]):
        place(buf, karplus_strong(f, 0.65, 0.996, 0.75), idx * 0.06, 0.38)
    place(buf, formant_choir(293.66, 0.85, "ah"), 0.05, 0.22)
    sizes["sfx_levelup.wav"] = save_wav("sfx_levelup.wav", add_reverb(buf, CATHEDRAL_IR, 0.35) * 0.82)

    # Awakening Overdrive: Sub BRAAAM + rising dark choir + crackling burst
    dur = 1.25
    buf = np.zeros(int(dur * SR), dtype=np.float64)
    place(buf, war_taiko(0.85, 130.0, 34.0), 0.0, 0.85)
    place(buf, bowed_string(73.42, 1.15, 6.0, 1600.0), 0.02, 0.55)
    place(buf, formant_choir(220.0, 1.15, "ah"), 0.05, 0.45)
    place(buf, modal_metal(440.0, 0.9, 4.5), 0.0, 0.35)
    crackle = bp(RNG.standard_normal(int(0.6 * SR)), 1600.0, 5500.0, 2) * np.exp(-np.linspace(0, 0.6, int(0.6 * SR)) * 8.0)
    place(buf, crackle, 0.02, 0.40)
    sizes["sfx_awaken.wav"] = save_wav("sfx_awaken.wav", add_reverb(buf, CATHEDRAL_IR, 0.38) * 0.85)

    # Boss Warning Horn: Deep gothic brass war-horn + distant heavy bell
    dur = 1.45
    buf = np.zeros(int(dur * SR), dtype=np.float64)
    place(buf, bowed_string(73.42, 1.35, 3.2, 780.0), 0.0, 0.70)
    place(buf, bowed_string(110.0, 1.35, 3.5, 920.0), 0.0, 0.42)
    place(buf, modal_metal(146.83, 1.4, 2.2), 0.05, 0.48)
    sizes["sfx_boss_horn.wav"] = save_wav("sfx_boss_horn.wav", add_reverb(buf, CATHEDRAL_IR, 0.42) * 0.85)

    # Player Hurt: Heavy dull impact + dark sub pulse
    dur = 0.24
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    hurt = war_taiko(dur, 110.0, 36.0) * 0.85 + lp(RNG.standard_normal(n), 600.0, 2) * np.exp(-t * 25.0) * 0.45
    sizes["sfx_hurt.wav"] = save_wav("sfx_hurt.wav", np.tanh(hurt * 1.4) * 0.82)

    # UI Click: Tactile carved-stone / parchment seal click (zero beep)
    dur = 0.06
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    clk = bp(RNG.standard_normal(n), 700.0, 3400.0, 2) * np.exp(-t * 95.0) * 0.75
    wood = np.sin(2 * np.pi * 240.0 * t) * np.exp(-t * 85.0) * 0.35
    sizes["sfx_ui_click.wav"] = save_wav("sfx_ui_click.wav", (clk + wood) * 0.75)
    return sizes


if __name__ == "__main__":
    s1 = gen_bgm_explore()
    s2 = gen_bgm_boss()
    sfx_sizes = gen_all_sfx()
    total = s1 + s2 + sum(sfx_sizes.values())
    print(f"Generated {2 + len(sfx_sizes)} studio gothic WAV assets in {OUT_DIR}")
    print(f"  bgm_explore.wav: {s1/1024:.1f} KB")
    print(f"  bgm_boss.wav:    {s2/1024:.1f} KB")
    print(f"  22 layered SFX:  {sum(sfx_sizes.values())/1024:.1f} KB")
    print(f"  TOTAL AUDIO:     {total/1024/1024:.2f} MB")
