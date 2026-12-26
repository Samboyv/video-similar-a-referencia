"""Chapter 1 final edit: Canva clips (lip-synced voices) + ElevenLabs SFX/music stems."""
import os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CL, A = f"{HERE}/clips", f"{HERE}/audio"
TMP = f"{HERE}/_tmp"; os.makedirs(TMP, exist_ok=True)
FONT = "/home/user/video-similar-a-referencia/metro/fonts/Anton.ttf"
SR, CLIP = 48000, 15.083333
IDS = [f"c{i:02d}" for i in range(1, 13)]
CARD, CTA = 3.0, 4.0
# spoken emotion tags to silence (clip, start, end)
MUTE = {"c04": [(7.85, 8.46)], "c06": [(0.0, 1.2)], "c08": [(0.0, 1.0)]}


def run(cmd): subprocess.run(cmd, check=True)


def load(path, dur=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    if dur:
        n = int(round(dur * SR)); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    return x


def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def txt(name, s):
    p = f"{TMP}/{name}.txt"; open(p, "w").write(s); return p


# ---------- audio ----------
def env(x, win=0.3):
    e = np.abs(x).max(1); w = int(win * SR)
    e = (np.convolve(e, np.ones(w) / w, "same") > 0.02).astype(float)
    h = np.hanning(int(0.5 * SR)); return np.clip(np.convolve(e, h / h.sum() * 2, "same"), 0, 1)


parts = []
for cid in IDS:
    voz = load(f"{CL}/{cid}.mp4", CLIP)
    for a, b in MUTE.get(cid, []):
        i, j, f = int(a * SR), int(b * SR), int(0.04 * SR)
        g = np.ones(len(voz)); g[i:j] = 0
        g[max(0, i - f):i] = np.linspace(1, 0, i - max(0, i - f)); g[j:j + f] = np.linspace(0, 1, len(g[j:j + f]))
        voz *= g[:, None]
    sfx = load(f"{A}/clips/{cid}_sonidos.wav", CLIP)
    mus = load(f"{A}/clips/{cid}_musica.wav", CLIP)
    duck = (1 - 0.55 * env(voz))[:, None]
    mix = 1.0 * voz + (0.75 * sfx + 0.85 * mus) * duck
    n = int(0.03 * SR); ramp = np.linspace(0, 1, n)[:, None]
    mix[:n] *= ramp; mix[-n:] *= ramp[::-1]
    parts.append(mix)
    if cid == "c01":
        card = np.zeros((int(CARD * SR), 2))
        wh = load(f"{A}/sfx/fx_whoosh.mp3"); card[int(.1 * SR):int(.1 * SR) + len(wh)] += 0.7 * wh[:len(card) - int(.1 * SR)]
        parts.append(card)
cta = np.zeros((int(CTA * SR), 2))
hit = load(f"{A}/sfx/fx_golpe_drama.mp3")[:len(cta)]; hit *= np.linspace(1, 0, len(hit))[:, None] ** 0.5
cta[:len(hit)] += 0.8 * hit
tail = load(f"{A}/musica/m6_suspenso.mp3")[int(60 * SR) - int(CTA * SR):][:len(cta)]
cta[:len(tail)] += 0.4 * tail * np.linspace(1, 0, len(tail))[:, None]
parts.append(cta)
write(f"{TMP}/audio_raw.wav", np.concatenate(parts))

# ---------- video ----------
V = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
DT = f"drawtext=fontfile={FONT}:borderw=6:bordercolor=black"
segs = []
for cid in IDS:
    out = f"{TMP}/{cid}.mp4"; vf = V
    if cid == "c01":
        vf += (f",{DT}:textfile={txt('hook1', '¿POR QUÉ ÉL TIENE')}:fontsize=96:fontcolor=white:x=(w-tw)/2:y=330:enable='lt(t,4)'"
               f",{DT}:textfile={txt('hook2', 'SU PULSERA?')}:fontsize=120:fontcolor=0xFF2A2A:x=(w-tw)/2:y=440:enable='lt(t,4)'"
               f",{DT}:textfile={txt('serie', 'MI CARNAL, MI TRAICIÓN · CAPÍTULO 1')}:fontsize=46:fontcolor=white:x=(w-tw)/2:y=1700:enable='lt(t,4)'")
    if cid == "c12":
        vf += f",tpad=stop_mode=clone:stop_duration={CTA}"
        vf += (f",{DT}:textfile={txt('cta1', '¿PARTE 2?')}:fontsize=170:fontcolor=white:x=(w-tw)/2:y=700:enable='gte(t,{CLIP:.3f})'"
               f",{DT}:textfile={txt('cta2', 'COMENTA “PARTE 2” Y SÍGUEME')}:fontsize=64:fontcolor=0xFF2A2A:x=(w-tw)/2:y=920:enable='gte(t,{CLIP:.3f})'")
        vf += f",eq=brightness=0:enable='gte(t,{CLIP:.3f})'"
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{CL}/{cid}.mp4", "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out])
    segs.append(out)
    if cid == "c01":
        out = f"{TMP}/card.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s=1080x1920:r=30:d={CARD}", "-vf",
             f"{DT}:textfile={txt('card', 'UNA SEMANA ANTES…')}:fontsize=110:fontcolor=white:x=(w-tw)/2:y=(h-th)/2,fade=in:0:10,fade=out:st={CARD - 0.4}:d=0.4",
             "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", out])
        segs.append(out)
open(f"{TMP}/lista.txt", "w").write("".join(f"file '{s}'\n" for s in segs))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/lista.txt", "-c", "copy", f"{TMP}/video.mp4"])

# ---------- loudnorm + mux ----------
final = f"{HERE}/Mi_Carnal_Mi_Traicion_BEBES_Cap1_FB.mp4"
run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/video.mp4", "-i", f"{TMP}/audio_raw.wav", "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
     "-movflags", "+faststart", final])
print(final)
