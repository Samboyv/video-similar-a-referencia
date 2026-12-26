import os, subprocess, sys, math, random
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import SHOTS

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 24
B = f"{HERE}/build"
os.makedirs(B, exist_ok=True)
ANTON = "/home/user/video-similar-a-referencia/metro/fonts/Anton.ttf"
BEBAS = "/home/user/video-similar-a-referencia/metro/fonts/BebasNeue.ttf"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)[:600]); print(r.stderr[-1500:]); raise SystemExit(1)


def dur_of(s):
    return s["dur"] if "dur" in s else (s["b"] - s["a"]) / s["speed"]


def nframes(s):
    return int(round(dur_of(s) * FPS))


GRADES = {
    "warm": "eq=saturation=1.08:contrast=1.04,colorbalance=rm=0.04:bm=-0.04",
    "cool": "eq=saturation=0.85:contrast=1.08:brightness=-0.04,colorbalance=bs=0.06:bm=0.04",
    "night": "eq=saturation=0.45:contrast=1.12:brightness=-0.14:gamma=0.9,colorbalance=bs=0.28:bm=0.12:rs=-0.12:rm=-0.08",
    "dark": "eq=saturation=0.4:contrast=1.15:brightness=-0.2:gamma=0.85,colorbalance=bs=0.3:bm=0.15:rs=-0.15",
    "dawn": "eq=saturation=0.35:contrast=0.95:brightness=-0.06,colorbalance=bs=0.12:bm=0.06",
}


# ---------- rain overlay (grayscale streaks on black, loops every 2 s) ----------
def make_rain():
    out = f"{B}/rain.mp4"
    if os.path.exists(out): return out
    d = f"{B}/rain_frames"; os.makedirs(d, exist_ok=True)
    random.seed(7)
    drops = [[random.uniform(0, W), random.uniform(0, H), random.uniform(55, 120), random.uniform(60, 140)] for _ in range(420)]
    n = 48
    for f in range(n):
        im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im)
        for x, y, spd, ln in drops:
            k = 1 + int(spd) % 3
            yy = (y + f * H * k / n) % H
            xx = x - 0.12 * (yy - y)
            dr.line([(xx, yy), (xx - ln * 0.12, yy - ln)], fill=int(90 + spd), width=2)
        im.filter(ImageFilter.GaussianBlur(0.8)).save(f"{d}/{f:03d}.png")
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{d}/%03d.png", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out])
    return out


# ---------- text / cards ----------
def text_png(lines, path, size=150, y0=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(ANTON, size)
    hs = [dr.textbbox((0, 0), l, font=f) for l in lines]
    tot = sum(b[3] - b[1] for b in hs) + 30 * (len(lines) - 1)
    y = y0 if y0 is not None else int(H * 0.70 - tot / 2)
    for l, b in zip(lines, hs):
        w = b[2] - b[0]
        dr.text(((W - w) / 2 - b[0], y - b[1]), l, font=f, fill="white", stroke_width=9, stroke_fill="black")
        y += b[3] - b[1] + 30
    im.save(path)


def heart(dr, cx, cy, s, fill):
    pts = []
    for i in range(200):
        t = 2 * math.pi * i / 200
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s, cy - y * s))
    dr.polygon(pts, fill=fill)


def card_png(kind, path):
    if kind == "titulo":
        bg = Image.open(f"{B}/fz_C_11.00.png").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(14))
        bg = Image.eval(bg, lambda v: int(v * 0.45))
    else:
        bg = Image.new("RGB", (W, H), (0, 0, 0))
    dr = ImageDraw.Draw(bg)

    def center(txt, font, y, fill, stroke=0):
        b = dr.textbbox((0, 0), txt, font=font)
        dr.text(((W - (b[2] - b[0])) / 2 - b[0], y - b[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill="black")
        return b[3] - b[1]

    if kind == "tres":
        center("TRES DÍAS ANTES...", ImageFont.truetype(BEBAS, 140), 880, (235, 235, 235))
    elif kind == "titulo":
        center("CORAZÓN", ImageFont.truetype(ANTON, 200), 700, (255, 255, 255), 6)
        center("DE BIBERÓN", ImageFont.truetype(ANTON, 160), 950, (225, 30, 50), 6)
        heart(dr, W / 2, 1270, 4.2, (225, 30, 50))
    elif kind == "continuara":
        center("CONTINUARÁ...", ImageFont.truetype(ANTON, 170), 860, (255, 255, 255))
    elif kind == "cta":
        center("¿QUIERES LA", ImageFont.truetype(ANTON, 140), 620, (255, 255, 255))
        center("PARTE 2?", ImageFont.truetype(ANTON, 200), 800, (225, 30, 50))
        f = ImageFont.truetype(ANTON, 110)
        txt = "COMENTA"; b = dr.textbbox((0, 0), txt, font=f)
        tw = b[2] - b[0]; gap = 40; hw = 110; total = tw + gap + hw
        x0 = (W - total) / 2
        dr.text((x0 - b[0], 1120 - b[1]), txt, font=f, fill="white")
        heart(dr, x0 + tw + gap + hw / 2, 1120 + (b[3] - b[1]) / 2, 3.4, (225, 30, 50))
        center("Y LA SUBO", ImageFont.truetype(ANTON, 110), 1290, (255, 255, 255))
    bg.save(path)


# ---------- base material ----------
def freeze_png(src, t):
    tag = "C" if "cap1" in src else "E"
    p = f"{B}/fz_{tag}_{t:.2f}.png"
    if not os.path.exists(p):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", src, "-frames:v", "1", p])
    return p


def slow_base(s):
    tag = "C" if "cap1" in s["src"] else "E"
    p = f"{B}/slow_{tag}_{s['a']:.2f}_{s['b']:.2f}_{s['speed']:.2f}.mp4"
    if os.path.exists(p): return p
    f = 1 / s["speed"]
    vf = f"setpts={f:.4f}*(PTS-STARTPTS)"
    if f > 1.01:
        vf += f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    else:
        vf += f",fps={FPS}"
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a']}", "-t", f"{s['b'] - s['a']:.3f}", "-i", s["src"], "-an",
         "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", p])
    return p


def fit(flip=False):
    # source 768x1344 -> fill 1080x1920, upscale x2 for smooth zoompan
    return ("hflip," if flip else "") + f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W * 2}:{H * 2}"


def zoom(s, n):
    z0, z1 = s.get("z", (1.0, 1.0))
    fx, fy = s.get("fx", 0.5), s.get("fy", 0.5)
    # smooth ease-in-out
    e = f"(0.5-0.5*cos(PI*on/{max(n - 1, 1)}))"
    z = f"{z0}+({z1}-{z0})*{e}"
    return (f"zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d=1:s={W}x{H}:fps={FPS}")


def post(s, n):
    vf = [GRADES[s.get("grade", "warm")]]
    fl = s.get("flashes", [])
    for t in fl:
        vf.append(f"eq=brightness=0.45:contrast=0.75:saturation=0.3:enable='between(t,{t},{t + 0.09})+between(t,{t + 0.16},{t + 0.22})'")
    if s.get("shake"):
        vf.append(f"crop={W - 60}:{H - 100}:30+22*sin(t*41):50+26*sin(t*33),scale={W}:{H}")
    vf.append("vignette=angle=PI/4.2")
    return ",".join(vf)


def render(i, s):
    out = f"{B}/shot_{i:02d}.mp4"
    if os.path.exists(out): return out
    n = nframes(s)
    k = s["kind"]
    inputs, fc = [], []
    if k in ("black", "card"):
        if k == "black":
            inputs = ["-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}"]
            fc.append("[0:v]null[v]")
        else:
            p = f"{B}/card_{s['card']}.png"; card_png(s["card"], p)
            inputs = ["-loop", "1", "-framerate", str(FPS), "-i", p]
            fd = 0.6
            fc.append(f"[0:v]scale={W * 2}:{H * 2},zoompan=z='1+0.04*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS},"
                      f"fade=in:st=0:d={fd},fade=out:st={n / FPS - fd:.3f}:d={fd}[v]")
    elif k == "split":
        top = freeze_png(s["top"][0], s["top"][1]); bot = freeze_png(s["bot"][0], s["bot"][1])
        inputs = ["-loop", "1", "-framerate", str(FPS), "-i", top, "-loop", "1", "-framerate", str(FPS), "-i", bot]
        hh = H // 2
        fc.append(f"[0:v]{'hflip,' if s['top'][2] else ''}scale={W * 2}:-2,crop={W * 2}:{hh * 2}:0:ih*0.12,"
                  f"zoompan=z='1+0.06*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{hh}:fps={FPS}[t]")
        fc.append(f"[1:v]{'hflip,' if s['bot'][2] else ''}scale={W * 2}:-2,crop={W * 2}:{hh * 2}:0:ih*0.12,"
                  f"zoompan=z='1.06-0.06*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{hh}:fps={FPS}[b]")
        fc.append(f"[t][b]vstack,drawbox=x=0:y={hh - 4}:w={W}:h=8:color=white@0.9:t=fill,{post(s, n)}[v]")
    else:
        if k == "clip":
            inputs = ["-i", slow_base(s)]
        else:
            inputs = ["-loop", "1", "-framerate", str(FPS), "-i", freeze_png(s["src"], s["t"])]
        pad = "tpad=stop_mode=clone:stop_duration=1," if k == "clip" else ""
        fc.append(f"[0:v]{pad}{fit(s.get('flip'))},{zoom(s, n)},{post(s, n)}[v]")
    last = "v"
    idx = len([x for x in inputs if x == "-i"])
    if s.get("rain"):
        inputs += ["-stream_loop", "-1", "-i", make_rain()]
        fc.append(f"[{idx}:v]format=gray,split[a1][a2];[a1]lutyuv=y=235,format=yuva420p[w];[w][a2]alphamerge,colorchannelmixer=aa={s['rain']}[ra];"
                  f"[{last}][ra]overlay=0:0:shortest=1[vr]")
        last = "vr"; idx += 1
    if s.get("text"):
        p = f"{B}/txt_{i:02d}.png"; text_png(s["text"], p)
        inputs += ["-loop", "1", "-framerate", str(FPS), "-i", p]
        fc.append(f"[{idx}:v]format=rgba,fade=in:st=0.5:d=0.3:alpha=1[tx];[{last}][tx]overlay=0:0:shortest=0[vt]")
        last = "vt"; idx += 1
    fc.append(f"[{last}]noise=alls=5:allf=t,format=yuv420p,trim=end_frame={n},setpts=PTS-STARTPTS[out]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-frames:v", str(n),
         "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out + ".tmp.mp4"])
    os.replace(out + ".tmp.mp4", out)
    print("shot", i, k, f"{n / FPS:.2f}s", flush=True)
    return out


if __name__ == "__main__":
    make_rain()
    freeze_png("/home/user/video-similar-a-referencia/telenovela/assets/cap1_raw.mp4", 11.0)
    only = [int(x) for x in sys.argv[1:]]
    # pre-render slow-motion bases in parallel (the slow part)
    clips = [s for s in SHOTS if s["kind"] == "clip"]
    with ThreadPoolExecutor(4) as ex: list(ex.map(slow_base, clips))
    with ThreadPoolExecutor(4) as ex:
        outs = list(ex.map(lambda a: render(*a), [(i + 1, s) for i, s in enumerate(SHOTS) if not only or i + 1 in only]))
    if not only:
        with open(f"{B}/list.txt", "w") as f:
            for i in range(len(SHOTS)): f.write(f"file 'shot_{i + 1:02d}.mp4'\n")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/video.mp4"])
        print("video ok")
