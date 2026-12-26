"""Chapter 2 'El paletero': Canva clips (lip-synced voices) + ElevenLabs SFX/music layer."""
import os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CL = f"{HERE}/clips"
LIB = {"cap2": f"{HERE}/audio", "sfx": f"{HERE}/../audio/sfx", "mus": f"{HERE}/../audio/musica"}
TMP = f"{HERE}/_tmp"; os.makedirs(TMP, exist_ok=True)
FONT = "/home/user/video-similar-a-referencia/metro/fonts/Anton.ttf"
SR, CLIP = 48000, 15.083333
IDS = [f"c{i:02d}" for i in range(1, 14)]
CARD, CTA = 3.0, 4.0
SFX_G, MUS_G = 0.6, 0.45

# clip: (ambience, ambience gain, [(t, sound, gain)], (music, offset_into_cue, start_in_clip))
DESIGN = {
    "c01": ("cap2/amb_parque", .5, [(.4, "cap2/fx_campanita", .8), (6.2, "sfx/fx_latido", .7)], ("cap2/m_violin_triste", 0, 7.5)),
    "c02": ("sfx/amb_lluvia_noche", .6, [(0, "sfx/fx_celular_suena", .5), (12, "sfx/fx_trueno", .7)], ("mus/m1_tension", 0, 0)),
    "c03": ("sfx/amb_lluvia_noche", .6, [(.5, "sfx/fx_pasos_charco", .6)], ("mus/m4_triste", 0, 0)),
    "c04": ("sfx/amb_cocina_noche", .35, [(.2, "cap2/fx_gallo", .5)], ("mus/m4_triste", 0, 2)),
    "c05": ("sfx/amb_cuarto_nina", .45, [(1.6, "cap2/fx_galleta", .8)], ("mus/m3_picara", 0, 0)),
    "c06": ("sfx/amb_cuarto_nina", .45, [(10.4, "cap2/fx_ding", .8)], ("mus/m3_picara", 15, 0)),
    "c07": ("cap2/amb_parque", .5, [], ("cap2/m_espias", 0, 0)),
    "c08": ("cap2/amb_parque", .5, [(11, "cap2/fx_campanita", .5)], ("mus/m5_romantica", 0, 0)),
    "c09": ("cap2/amb_parque", .4, [(8.6, "cap2/fx_paleta_cae", .9)], ("cap2/m_violin_triste", 6, 0)),
    "c10": ("cap2/amb_parque", .4, [(3.2, "sfx/fx_golpe_drama", .35)], ("mus/m6_suspenso", 0, 3)),
    "c11": ("cap2/amb_parque", .3, [(11.6, "cap2/fx_pajaro_vuela", .8)], ("mus/m6_suspenso", 15, 11)),
    "c12": ("cap2/amb_parque", .25, [(4.5, "sfx/fx_latido", .7), (9, "sfx/fx_latido", .8)], ("mus/m6_suspenso", 30, 0)),
    "c13": ("cap2/amb_parque", .3, [], ("cap2/m_final_tantan", 15.5, 0)),
}


def run(cmd): subprocess.run(cmd, check=True)


_cache = {}
def load(path, dur=None):
    if path not in _cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        _cache[path] = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    x = _cache[path]
    if dur:
        n = int(round(dur * SR)); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    return x.copy()


def lib(name):
    k, n = name.split("/"); return f"{LIB[k]}/{n}.mp3"


def place(buf, x, t, g):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += g * x[: j - i]


def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def txt(name, s):
    p = f"{TMP}/{name}.txt"; open(p, "w").write(s); return p


def env(x):
    e = np.abs(x).max(1); w = int(0.3 * SR)
    e = (np.convolve(e, np.ones(w) / w, "same") > 0.02).astype(float)
    h = np.hanning(int(0.5 * SR)); return np.clip(np.convolve(e, h / h.sum() * 2, "same"), 0, 1)


# ---------- audio ----------
N = int(round(CLIP * SR))
parts = []
for cid in IDS:
    amb, ag, fx, (cue, off, start) = DESIGN[cid]
    voz = load(f"{CL}/{cid}.mp4", CLIP)
    sfx, mus = np.zeros((N, 2)), np.zeros((N, 2))
    a = load(lib(amb)); a = np.tile(a, (N // len(a) + 2, 1))[:N]
    fade = int(0.3 * SR); a[:fade] *= np.linspace(0, 1, fade)[:, None]; a[-fade:] *= np.linspace(1, 0, fade)[:, None]
    sfx += ag * a
    for t, nm, g in fx: place(sfx, load(lib(nm)), t, g)
    m = load(lib(cue))[int(off * SR):][: N - int(start * SR)]
    f = min(len(m), int(0.8 * SR)); m[-f:] *= np.linspace(1, 0, f)[:, None]
    place(mus, m, start, 1.0)
    duck = (1 - 0.6 * env(voz))[:, None]
    mix = voz + (SFX_G * sfx + MUS_G * mus) * duck
    n = int(0.03 * SR); r = np.linspace(0, 1, n)[:, None]; mix[:n] *= r; mix[-n:] *= r[::-1]
    parts.append(mix)
    if cid == "c01":
        card = np.zeros((int(CARD * SR), 2)); place(card, load(lib("sfx/fx_whoosh")), .1, .7); parts.append(card)
cta = np.zeros((int(CTA * SR), 2))
hit = load(lib("sfx/fx_golpe_drama"))[: len(cta)]; hit *= np.linspace(1, 0, len(hit))[:, None] ** .5
place(cta, hit, 0, .8)
tail = load(lib("cap2/m_final_tantan"))[-int(CTA * SR):]
place(cta, tail * np.linspace(1, 0, len(tail))[:, None], 0, .4)
parts.append(cta)
write(f"{TMP}/audio_raw.wav", np.concatenate(parts))

# ---------- video ----------
V = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
DT = f"drawtext=fontfile={FONT}:borderw=6:bordercolor=black"
segs = []
for cid in IDS:
    out = f"{TMP}/{cid}.mp4"; vf = V
    if cid == "c01":
        vf += (f",{DT}:textfile={txt('hook1', 'LOS SIGUIÓ…')}:fontsize=110:fontcolor=white:x=(w-tw)/2:y=330:enable='lt(t,4)'"
               f",{DT}:textfile={txt('hook2', 'Y VIO ESTO')}:fontsize=130:fontcolor=0xFF2A2A:x=(w-tw)/2:y=460:enable='lt(t,4)'"
               f",{DT}:textfile={txt('serie', 'MI CARNAL, MI TRAICIÓN · CAPÍTULO 2')}:fontsize=46:fontcolor=white:x=(w-tw)/2:y=1700:enable='lt(t,4)'")
    if cid == "c13":
        vf += f",tpad=stop_mode=clone:stop_duration={CTA}"
        vf += (f",{DT}:textfile={txt('cta1', '¿PARTE 3?')}:fontsize=170:fontcolor=white:x=(w-tw)/2:y=700:enable='gte(t,{CLIP:.3f})'"
               f",{DT}:textfile={txt('cta2', 'COMENTA “PARTE 3” Y SÍGUEME')}:fontsize=64:fontcolor=0xFF2A2A:x=(w-tw)/2:y=920:enable='gte(t,{CLIP:.3f})'")
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{CL}/{cid}.mp4", "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium",
         "-crf", "20", "-pix_fmt", "yuv420p", out])
    segs.append(out)
    if cid == "c01":
        out = f"{TMP}/card.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s=1080x1920:r=30:d={CARD}", "-vf",
             f"{DT}:textfile={txt('card', 'LA NOCHE ANTERIOR…')}:fontsize=110:fontcolor=white:x=(w-tw)/2:y=(h-th)/2,fade=in:0:10,fade=out:st={CARD - 0.4}:d=0.4",
             "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", out])
        segs.append(out)
open(f"{TMP}/lista.txt", "w").write("".join(f"file '{s}'\n" for s in segs))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/lista.txt", "-c", "copy", f"{TMP}/video.mp4"])

final = f"{HERE}/../Mi_Carnal_Mi_Traicion_BEBES_Cap2_FB.mp4"
run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/video.mp4", "-i", f"{TMP}/audio_raw.wav", "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
     "-movflags", "+faststart", final])
print(os.path.abspath(final))
