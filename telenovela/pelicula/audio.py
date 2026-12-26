import os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from plan import SHOTS

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
FPS = 24
rng = np.random.default_rng(3)


def dur_of(s):
    d = s["dur"] if "dur" in s else (s["b"] - s["a"]) / s["speed"]
    return round(d * FPS) / FPS


def bp(x, lo=None, hi=None, order=2):
    if lo and hi: sos = butter(order, [lo, hi], "band", fs=SR, output="sos")
    elif lo: sos = butter(order, lo, "high", fs=SR, output="sos")
    else: sos = butter(order, hi, "low", fs=SR, output="sos")
    return sosfilt(sos, x)


def T(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.02, r=0.1):
    e = np.ones(n); na, nr = min(int(a * SR), n), min(int(r * SR), n)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def norm(x, peak=0.9):
    m = np.abs(x).max(); return x * (peak / m) if m > 0 else x


NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
def hz(n):  # "A4"
    name, octv = n[:-1], int(n[-1]); return 440 * 2 ** ((NOTE[name] + 12 * (octv - 4) - 9) / 12)


# ---------------- instruments ----------------
def saw(f, t, vib=0.0, vr=5.0):
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * vr * t))) / SR
    return 2 * ((ph / (2 * np.pi)) % 1) - 1


def strings(notes, d, bright=2500, att=0.6):
    t = T(d); x = np.zeros_like(t)
    for n in notes:
        for det in (-0.004, 0, 0.005):
            x += saw(hz(n) * (1 + det), t, vib=0.003, vr=5 + rng.random())
    return bp(x, hi=bright, order=2) * env(len(t), att, min(1.0, d / 2))


def violin(melody, bright=3500):  # [(note, dur)]
    out = []
    for n, d in melody:
        t = T(d); x = saw(hz(n), t, vib=0.006, vr=5.5)
        out.append(bp(x, 300, bright) * env(len(t), 0.18, 0.2))
    return np.concatenate(out)


def bell(n, d, dec=1.6):
    t = T(d); f = hz(n)
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.0 * f * t) + 0.18 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 6))
    return x * np.exp(-t * dec) * env(len(t), 0.002, 0.05)


def piano(n, d):
    t = T(d); f = hz(n); x = np.zeros_like(t)
    for k, a in enumerate([1, 0.5, 0.25, 0.12, 0.06]):
        x += a * np.sin(2 * np.pi * f * (k + 1) * t) * np.exp(-t * (2.2 + k * 1.2))
    return x * env(len(t), 0.004, 0.08)


def pluck(n, d):  # Karplus-Strong
    f = hz(n); N = int(SR / f); buf = rng.uniform(-1, 1, N); out = np.zeros(int(d * SR))
    for i in range(len(out)):
        out[i] = buf[i % N]; buf[i % N] = 0.497 * (buf[i % N] + buf[(i + 1) % N])
    return out * env(len(out), 0.001, 0.05)


def seq(events, d):  # [(time, array)]
    x = np.zeros(int(d * SR) + SR * 4)
    for t, a in events:
        i = int(t * SR); x[i:i + len(a)] += a[: len(x) - i]
    return x[: int(d * SR)]


# ---------------- music cues ----------------
MB_MEL = ["E5", "A5", "C6", "B5", "A5", "E5", "G5", "A5", "E5", "A5", "C6", "E6", "D6", "C6", "B5", "A5"]
def music(name, d):
    if name == "tension":
        t = T(d); trem = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)
        x = 0.5 * strings(["E5", "F5"], d, 4000, 1.2) * trem + strings(["A1", "E2"], d, 600, 1.5)
        return norm(x)
    if name in ("musicbox", "musicbox_sad"):
        step = 0.42 if name == "musicbox" else 0.6
        ev = [(i * step, bell(MB_MEL[i % len(MB_MEL)], 2.0)) for i in range(int(d / step))]
        x = seq(ev, d)
        if name == "musicbox_sad": x += 0.5 * strings(["A3", "C4", "E4"], d, 1500, 1.5)
        return norm(x * env(len(x), 0.05, 1.0))
    if name in ("romance", "romance2"):
        prog = [["A3", "C4", "E4"], ["F3", "A3", "C4"], ["C3", "E3", "G3", "C4"], ["G3", "B3", "D4"]]
        cd = 2.6; parts = []
        for i in range(int(np.ceil(d / cd))): parts.append(strings(prog[i % 4], cd + 0.4, 1800, 0.8)[: int(cd * SR)])
        x = np.concatenate(parts)[: int(d * SR)]
        mel = [("E5", 1.3), ("C5", 1.3), ("A4", 2.6), ("F5", 1.3), ("E5", 1.3), ("C5", 2.6), ("G5", 2.6), ("D5", 2.6)]
        v = violin(mel * 3)[: len(x)]
        x[: len(v)] += 0.35 * v
        return norm(x * env(len(x), 1.5, 1.5))
    if name == "cello":
        t = T(d); x = strings(["A1", "A2"], d, 500, 2.0)
        x += 0.6 * bp(saw(hz("D#2"), t, 0.004), hi=700) * env(len(t), 3.0, 1.0)  # tritone, unsettling
        return norm(x)
    if name == "drone":
        t = T(d); x = strings(["D2", "A2", "D#3"], d, 700, 1.2)
        x += 0.3 * np.sin(2 * np.pi * 36 * t) * env(len(t), 1.0, 1.0)
        return norm(x)
    if name == "pizz":
        pat = ["C4", "E4", "G4", "C5", "G4", "E4", "F4", "A4", "C5", "F5", "C5", "A4", "G4", "B4", "D5", "G5"]
        ev = [(i * 0.25, pluck(pat[i % 16], 0.6) * (1.0 if i % 4 == 0 else 0.7)) for i in range(int(d / 0.25))]
        ev += [(i * 1.0, 0.8 * pluck(["C3", "F3", "G3", "C3"][(i // 1) % 4], 1.0)) for i in range(int(d))]
        return norm(seq(ev, d) * env(int(d * SR), 0.02, 0.8))
    if name == "sadviolin":
        mel = [("A4", 1.4), ("C5", 0.9), ("B4", 0.9), ("A4", 1.8), ("E4", 1.6)]
        v = violin(mel); x = np.zeros(int(d * SR)); x[: min(len(v), len(x))] += v[: len(x)]
        x += 0.6 * strings(["A2", "E3"], d, 900, 1.0)
        return norm(x * env(len(x), 0.3, 1.0))
    if name == "piano":
        arp = ["A3", "E4", "A4", "C5", "F3", "C4", "F4", "A4", "C3", "G3", "C4", "E4", "E3", "B3", "E4", "G#4"]
        ev = [(i * 0.6, piano(arp[i % 16], 3.0) * (1 if i % 4 == 0 else 0.6)) for i in range(int(d / 0.6))]
        return norm(seq(ev, d) * env(int(d * SR), 0.01, 1.2))
    if name == "swell_dark":
        x = strings(["D3", "F3", "A3", "D4"], d, 1500, d * 0.8) + strings(["D2"], d, 400, d * 0.6)
        return norm(x)
    if name == "swell":
        prog = [["C3", "E3", "G3", "C4", "E4"], ["G2", "D3", "G3", "B3", "D4"], ["A2", "E3", "A3", "C4", "E4"], ["F2", "C3", "F3", "A3", "C4"]]
        cd = 3.2; parts = []
        for i in range(int(np.ceil(d / cd))): parts.append(strings(prog[i % 4], cd + 0.5, 3000, 0.6)[: int(cd * SR)])
        x = np.concatenate(parts)[: int(d * SR)]
        mel = [("E5", 1.6), ("G5", 1.6), ("D5", 3.2), ("C5", 1.6), ("E5", 1.6), ("A5", 3.2), ("G5", 3.2)]
        v = violin(mel * 2)[: len(x)]; x[: len(v)] += 0.4 * v
        return norm(x * env(len(x), 1.0, 2.0))
    raise KeyError(name)


# ---------------- sound effects ----------------
def sfx(name):
    if name in ("thunder", "thunder_far"):
        d = 5.0; t = T(d); n = np.cumsum(rng.normal(0, 1, len(t))); n -= bp(n, hi=3)  # brown noise
        rumble = bp(n, 30, 250) * np.exp(-t * 0.8) * (1 + 0.6 * np.sin(2 * np.pi * 1.3 * t))
        if name == "thunder":
            crack = bp(rng.normal(0, 1, len(t)), 400, 5000) * np.exp(-t * 7) * 0.9
            x = norm(rumble) + norm(crack) * 0.6
        else:
            x = norm(rumble) * 0.6
        return norm(x * env(len(t), 0.01, 1.0))
    if name == "hit":  # tan-tan-taaan
        out = np.zeros(int(3.2 * SR))
        for st, dd, notes in ((0.0, 0.28, ["D3", "A3", "D4"]), (0.36, 0.28, ["D3", "A3", "D4"]), (0.72, 2.4, ["C#3", "G#3", "C#4", "D2"])):
            a = strings(notes, dd, 3500, 0.01) * env(int(dd * SR), 0.005, 0.15 if dd < 1 else 1.4)
            i = int(st * SR); out[i:i + len(a)] += a
        t = T(3.2); out += 0.5 * np.sin(2 * np.pi * 55 * t) * np.exp(-((t - 0.72).clip(0)) * 1.5) * (t > 0.72)
        return norm(out)
    if name == "stinger":
        return norm(strings(["G#4", "A4"], 1.2, 5000, 0.01) * np.exp(-T(1.2) * 2.5))
    if name == "shimmer":
        ev = [(i * 0.07, bell(n, 2.5, 2.2)) for i, n in enumerate(["A5", "C6", "E6", "A6", "C7", "E7"])]
        return norm(seq(ev, 3.0))
    if name == "bounce":
        t = T(0.25); return norm(np.sin(2 * np.pi * (140 - 200 * t) * t) * np.exp(-t * 30) + 0.2 * bp(rng.normal(0, 1, len(t)), 200, 2000) * np.exp(-t * 60))
    if name == "drop":
        t = T(0.4); return norm(bp(rng.normal(0, 1, len(t)), 300, 3000) * np.exp(-t * 25)) * 0.6
    if name == "paper":
        d = 1.2; t = T(d); m = (rng.random(len(t)) < 0.002).astype(float)
        m = np.convolve(m, np.hanning(600), "same")
        return norm(bp(rng.normal(0, 1, len(t)), 2000, 9000) * (0.2 + m) * env(len(t), 0.05, 0.3))
    if name == "splash":
        out = np.zeros(int(3.0 * SR))
        for k in range(6):
            t = T(0.35); a = bp(rng.normal(0, 1, len(t)), 500, 6000) * np.exp(-t * 14) * (0.6 + 0.4 * rng.random())
            a += 0.5 * np.sin(2 * np.pi * 90 * t) * np.exp(-t * 25)
            i = int(k * 0.42 * SR); out[i:i + len(a)] += a
        return norm(out)
    raise KeyError(name)


# ---------------- ambiences ----------------
def amb(name, d):
    t = T(d); n = len(t)
    if name in ("rain", "rain_soft", "rain_window"):
        x = bp(rng.normal(0, 1, n), 800, 9000) * (0.8 + 0.2 * bp(rng.normal(0, 1, n), hi=0.5) * 20)
        x += 0.6 * bp(rng.normal(0, 1, n), 150, 900)
        drops = (rng.random(n) < (0.004 if name == "rain" else 0.0015)).astype(float) * rng.random(n)
        x += 2.0 * bp(drops, 1500, 7000)
        g = {"rain": 1.0, "rain_soft": 0.45, "rain_window": 0.6}[name]
        if name == "rain_window": x = bp(x, hi=2500)
        return norm(x) * g
    if name == "fountain":
        x = bp(rng.normal(0, 1, n), 500, 4000) * (1 + 0.3 * np.sin(2 * np.pi * 0.3 * t))
        x += 0.5 * bp((rng.random(n) < 0.003).astype(float), 1000, 5000)
        return norm(x) * 0.5
    if name == "birds":
        x = np.zeros(n); k = 0.3
        while k < d - 0.5:
            f0 = rng.uniform(2500, 4500); ln = rng.uniform(0.06, 0.15); tt = T(ln)
            for r in range(rng.integers(1, 4)):
                ch = np.sin(2 * np.pi * (f0 + rng.uniform(-800, 1200) * tt / ln) * tt) * np.hanning(len(tt))
                i = int((k + r * ln * 1.3) * SR); x[i:i + len(ch)] += ch[: n - i]
            k += rng.uniform(0.6, 2.0)
        return x * 0.35
    if name == "crickets":
        car = np.sin(2 * np.pi * 4600 * t) * (np.sin(2 * np.pi * 30 * t) > 0)
        gate = (np.sin(2 * np.pi * 1.6 * t) > 0.3).astype(float)
        car2 = np.sin(2 * np.pi * 5200 * t) * (np.sin(2 * np.pi * 26 * t) > 0) * (np.sin(2 * np.pi * 1.1 * t + 1) > 0.4)
        return bp(car * gate + 0.6 * car2, hi=8000) * 0.18
    if name == "clock":
        x = np.zeros(n)
        for k in np.arange(0.2, d, 1.0):
            tt = T(0.03); tick = bp(rng.normal(0, 1, len(tt)), 2000, 6000) * np.exp(-tt * 200)
            i = int(k * SR); x[i:i + len(tick)] += tick[: n - i]
        return norm(x) * 0.5
    if name == "room":
        return norm(bp(rng.normal(0, 1, n), 80, 600)) * 0.08
    raise KeyError(name)


def load_line(lid):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{HERE}/dialogo/{lid}.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def main():
    durs = [dur_of(s) for s in SHOTS]; starts = np.concatenate([[0], np.cumsum(durs)])
    total = starts[-1]; N = int(total * SR) + SR
    dia, mus, amb_b, fx = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N)

    # ambience per shot with short crossfades
    for s, st, d in zip(SHOTS, starts, durs):
        for nm, g in s.get("amb", []):
            a = amb(nm, d + 0.6) * g * env(int((d + 0.6) * SR), 0.3, 0.6)
            i = max(0, int((st - 0.3) * SR)); amb_b[i:i + len(a)] += a[: N - i]

    # music cues: each one is cut (with fade) when the next one starts
    cues = []
    for s, st in zip(SHOTS, starts):
        for e in s.get("ev", []):
            if e[1] == "music": cues.append((st + e[0], e[2], e[3], e[4]))
    cues.sort()
    for k, (t0, nm, d, g) in enumerate(cues):
        end = min(t0 + d, cues[k + 1][0] + 0.8 if k + 1 < len(cues) else t0 + d)
        dd = max(0.5, end - t0)
        m = music(nm, d)[: int(dd * SR)]
        m = m * env(len(m), 0.05, min(1.2, dd / 3)) * g
        i = int(t0 * SR); mus[i:i + len(m)] += m[: N - i]

    lines_at = []
    for s, st in zip(SHOTS, starts):
        for e in s.get("ev", []):
            if e[1] == "sfx":
                a = sfx(e[2]) * e[3]; i = int((st + e[0]) * SR); fx[i:i + len(a)] += a[: N - i]
            elif e[1] == "line":
                a = load_line(e[2]); i = int((st + e[0]) * SR); dia[i:i + len(a)] += a[: N - i]
                lines_at.append((st + e[0], len(a) / SR, e[2]))

    # light room reverb on dialogue
    ir_t = T(0.45); ir = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 9); ir[0] = 0
    wet = fftconvolve(dia, ir)[:N]; dia_m = dia + 0.08 * wet / (np.abs(ir).sum() / 40)

    # ducking of music + ambience under dialogue
    e = np.abs(dia); w = int(0.25 * SR)
    e = np.convolve(e, np.ones(w) / w, "same"); e = (e > 0.01).astype(float)
    e = np.convolve(e, np.hanning(int(0.4 * SR)) / (np.hanning(int(0.4 * SR)).sum()), "same")
    duck = 1 - 0.55 * np.clip(e, 0, 1)

    mix_L = dia_m * 1.0 + (mus * 0.32 + amb_b * 0.22) * duck + fx * 0.42
    # simple stereo width for music/ambience
    mus_r = np.roll(mus, int(0.012 * SR)); amb_r = np.roll(amb_b, int(0.018 * SR))
    mix_R = dia_m * 1.0 + (mus_r * 0.32 + amb_r * 0.22) * duck + fx * 0.42
    st = np.stack([mix_L, mix_R], 1)[: int(total * SR)]
    st = st / max(1e-9, np.abs(st).max()) * 0.95
    raw = f"{HERE}/build/mix_raw.wav"
    import wave
    with wave.open(raw, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())
    print("mix", round(total, 2), "s; lines:", len(lines_at))
    for t, d, l in lines_at: print(f"  {t:7.2f}  {d:4.2f}  {l}")


if __name__ == "__main__":
    main()
