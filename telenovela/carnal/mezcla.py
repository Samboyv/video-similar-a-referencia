import json, os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = f"{HERE}/audio"
SR = 48000
CLIP = 15.083
G = json.load(open(f"{HERE}/guion_audio.json"))


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


def place(buf, x, t, g=1.0, fade_out=0.0, maxlen=None):
    if maxlen is not None: x = x[: int(maxlen * SR)]
    x = x * g
    if fade_out > 0:
        n = min(len(x), int(fade_out * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
    i = int(t * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[: j - i]


def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())


# per clip: ambience, spot effects [(t, name, gain)], music [(clip_offset_into_cue, cue, gain)]
DESIGN = {
    "c01": ("amb_lluvia_noche", [(0.0, "fx_radio_corta", 0.6), (3.0, "fx_latido", 0.5), (12.0, "fx_golpe_drama", 0.8)], ("m1_tension", 0.0, 3.0)),
    "c02": ("amb_patio_dia", [(0.4, "fx_caja_anillo", 0.7)], ("m2_alegre", 0.0, 0.0)),
    "c03": ("amb_patio_dia", [(0.2, "fx_tono_juguete", 0.6), (7.5, "fx_reja", 0.5)], ("m2_alegre", 15.0, 0.0)),
    "c04": ("amb_cuarto_nina", [(2.0, "fx_vibra_celular", 0.7)], ("m3_picara", 0.0, 0.0)),
    "c05": ("amb_cuarto_nina", [], ("m3_picara", 15.0, 0.0)),
    "c06": ("amb_cocina_noche", [], ("m4_triste", 0.0, 0.0)),
    "c07": ("amb_plaza_tarde", [], ("m5_romantica", 0.0, 0.0)),
    "c08": ("amb_plaza_tarde", [(9.0, "fx_elote", 0.6)], ("m5_romantica", 15.0, 0.0)),
    "c09": ("amb_plaza_tarde", [(2.0, "fx_latido", 0.45)], ("m6_suspenso", 0.0, 0.0)),
    "c10": ("amb_lluvia_noche", [(0.5, "fx_trueno", 0.7), (6.0, "fx_pasos_charco", 0.5)], ("m6_suspenso", 15.0, 0.0)),
    "c11": ("amb_lluvia_noche", [(6.0, "fx_latido", 0.5)], ("m6_suspenso", 30.0, 0.0)),
    "c12": ("amb_lluvia_noche", [(1.0, "fx_celular_suena", 0.7), (10.5, "fx_trueno", 0.8), (10.5, "fx_golpe_drama", 0.7)], ("m6_suspenso", 45.0, 0.0)),
}

cache = {}
def snd(name, folder):
    k = (folder, name)
    if k not in cache: cache[k] = load(f"{A}/{folder}/{name}.mp3")
    return cache[k]


os.makedirs(f"{A}/clips", exist_ok=True)
N = int(CLIP * SR)
stems = {}
for c in G["clips"]:
    cid = c["id"]; amb, fx, (cue, off, start) = DESIGN[cid]
    voz, sfx, mus = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
    for k, (t, who, _) in enumerate(c["lines"]):
        place(voz, load(f"{A}/voz/{cid}_{k + 1}_{who}.wav"), t, 1.0)
    a = snd(amb, "sfx")
    a = np.tile(a, (int(np.ceil(N / len(a))) + 1, 1))[:N]
    place(sfx, a, 0, 0.55)
    for t, nm, g in fx: place(sfx, snd(nm, "sfx"), t, g)
    m = snd(cue, "musica")[int(off * SR):]
    place(mus, m, start, 0.5, maxlen=CLIP - start)
    # ducking under dialogue
    e = np.abs(voz).max(1); w = int(0.3 * SR)
    e = np.convolve((np.convolve(e, np.ones(w) / w, "same") > 0.01).astype(float), np.hanning(int(0.4 * SR)) / (int(0.4 * SR) / 2), "same")
    duck = (1 - 0.5 * np.clip(e, 0, 1))[:, None]
    mix = voz + (sfx + mus) * duck
    stems[cid] = (voz, sfx, mus, mix)
    for nm, x in zip(("voz", "sonidos", "musica", "mezcla"), stems[cid]): write(f"{A}/clips/{cid}_{nm}.wav", x)

# full chapter guide track: c01 | "UNA SEMANA ANTES" card 3 s | c02..c12 | CTA 4 s
card = np.zeros((int(3.0 * SR), 2)); place(card, snd("fx_whoosh", "sfx"), 0.1, 0.6)
cta = np.zeros((int(4.0 * SR), 2)); place(cta, snd("fx_golpe_drama", "sfx"), 0.0, 0.5, fade_out=1.0)
parts = [stems["c01"][3], card] + [stems[c["id"]][3] for c in G["clips"][1:]] + [cta]
full = np.concatenate(parts)
full = full / np.abs(full).max() * 0.95
write(f"{A}/cap1_mezcla_raw.wav", full)
print("total", round(len(full) / SR, 2), "s")
