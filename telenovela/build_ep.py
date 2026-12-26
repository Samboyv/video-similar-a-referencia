#!/usr/bin/env python3
"""Edita un capítulo de 'Corazón de Biberón': gancho + voz + cliffhanger + tarjeta final.
Uso: python3 build_ep.py  (lee assets/, escribe capitulo1.mp4)"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
A, B = f"{ROOT}/assets", f"{ROOT}/build"
os.makedirs(B, exist_ok=True)
W, H, FPS = 1080, 1920, 30
ANTON = "/home/user/video-similar-a-referencia/metro/fonts/Anton.ttf"
BEBAS = "/home/user/video-similar-a-referencia/metro/fonts/BebasNeue.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
GOLD, WHITE, RED = (242, 196, 92), (250, 246, 240), (226, 28, 52)

import json, sys
EP = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else dict(num=1, titulo="LA MALETA", hook=["ELLA SE IBA", "PARA SIEMPRE"],
          pregunta=["¿QUÉ DECÍA", "LA CARTA?"], clip=f"{A}/ep1_raw.mp4", own_voice=False)
EP["clip"] = EP["clip"].replace("{A}", A)
VID = 15.0          # duración del clip de Canva
FREEZE = 6.0        # congelado final con el cliffhanger
TOTAL = VID + FREEZE


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); raise SystemExit(1)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).strip())


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def txt(im, xy, s, font, fill, glow=None, anchor="mm"):
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text(xy, s, font=font, fill=glow + (255,), anchor=anchor, stroke_width=8, stroke_fill=glow + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), s, font=font, fill=(0, 0, 0, 220), anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text(xy, s, font=font, fill=fill + (255,), anchor=anchor, stroke_width=3, stroke_fill=(30, 10, 5, 255))


def heart(d, cx, cy, s, fill):
    r = s * 0.3
    d.ellipse((cx - 2 * r, cy - r, cx, cy + r), fill=fill)
    d.ellipse((cx, cy - r, cx + 2 * r, cy + r), fill=fill)
    d.polygon([(cx - 2 * r + 2, cy + r * 0.25), (cx + 2 * r - 2, cy + r * 0.25), (cx, cy + 2.1 * r)], fill=fill)


def serie_tag(im, y=250):
    txt(im, (W // 2, y), "CORAZÓN DE BIBERÓN", ImageFont.truetype(SERIF, 62), GOLD, glow=(120, 60, 0))
    txt(im, (W // 2, y + 80), f"CAPÍTULO {EP['num']} · {EP['titulo']}", ImageFont.truetype(BEBAS, 58), WHITE)


def png_hook():
    im = canvas(); serie_tag(im)
    f = ImageFont.truetype(ANTON, 150)
    for i, l in enumerate(EP["hook"]):
        txt(im, (W // 2, 1180 + i * 175), l, f, WHITE, glow=(170, 0, 20))
    d = ImageDraw.Draw(im); heart(d, W // 2, 1560, 110, RED + (255,))
    p = f"{B}/hook.png"; im.save(p); return p


def png_question():
    im = canvas()
    size = 150
    while max(ImageFont.truetype(ANTON, size).getlength(l) for l in EP["pregunta"]) > 940:
        size -= 4
    f = ImageFont.truetype(ANTON, size)
    for i, l in enumerate(EP["pregunta"]):
        txt(im, (W // 2, 760 + i * 175), l, f, GOLD, glow=(150, 70, 0))
    p = f"{B}/pregunta.png"; im.save(p); return p


def png_cta():
    im = canvas(); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 150, W - 150, 1220, 1420
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(15, 5, 8, 220), outline=GOLD + (255,), width=5)
    txt(im, (W // 2 - 50, (y0 + y1) // 2), f"¿PARTE {EP['num'] + 1}?", ImageFont.truetype(ANTON, 110), WHITE)
    heart(ImageDraw.Draw(im), W // 2 + 255, (y0 + y1) // 2 - 10, 120, RED + (255,))
    fb = ImageFont.truetype(BEBAS, 82)
    a, b = "COMENTA", "Y TE LA SUBO"
    wa, wb, gap = fb.getlength(a), fb.getlength(b), 90
    x = W / 2 - (wa + gap + wb) / 2
    txt(im, (x, 1510), a, fb, WHITE, glow=(120, 0, 10), anchor="lm")
    heart(ImageDraw.Draw(im), x + wa + gap / 2, 1500, 60, RED + (255,))
    txt(im, (x + wa + gap, 1510), b, fb, WHITE, glow=(120, 0, 10), anchor="lm")
    p = f"{B}/cta.png"; im.save(p); return p


def video():
    hook, q, cta = png_hook(), png_question(), png_cta()
    # Clip a 1080x1920 + congelado final con zoom lento y oscurecido
    fc = (
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,"
        f"trim=0:{VID},setpts=PTS-STARTPTS,split[v][vl];"
        f"[vl]trim=start={VID - 0.05},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={FREEZE},"
        f"trim=0:{FREEZE},setpts=PTS-STARTPTS,"
        f"zoompan=z='1+0.12*on/({FREEZE}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
        f"eq=brightness=-0.12:saturation=0.75,vignette=PI/3.5[fr];"
        f"[v][fr]concat=n=2:v=1:a=0,format=rgba[base];"
        f"[1:v]format=rgba,fade=in:st=0:d=0.15:alpha=1[h];"
        f"[2:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,setpts=PTS+{VID + 0.4}/TB[q];"
        f"[3:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,setpts=PTS+{VID + 2.4}/TB[c];"
        f"[base][h]overlay=enable='between(t,0,2.6)'[o1];"
        f"[o1][q]overlay=enable='gte(t,{VID + 0.4})':eof_action=pass[o2];"
        f"[o2][c]overlay=enable='gte(t,{VID + 2.4})':eof_action=pass,"
        f"fade=out:st={TOTAL - 0.4}:d=0.4,format=yuv420p[out]"
    )
    run(["ffmpeg", "-y", "-v", "error", "-i", EP["clip"],
         "-loop", "1", "-t", str(TOTAL), "-i", hook,
         "-loop", "1", "-t", str(TOTAL), "-i", q,
         "-loop", "1", "-t", str(TOTAL), "-i", cta,
         "-filter_complex", fc, "-map", "[out]", "-t", str(TOTAL),
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS), f"{B}/video.mp4"])


def audio_own():
    """La voz ya viene en el clip: se extiende con acorde y golpe final."""
    fc = [f"[0:a]atrim=0:{VID},asetpts=PTS-STARTPTS,afade=out:st={VID - 0.8}:d=0.8,apad=whole_dur={TOTAL}[mus]"]
    chord = "+".join([f"0.25*sin(2*PI*{f}*t)*(1+0.004*sin(2*PI*5*t))" for f in (110, 130.8, 164.8, 220)])
    fc.append(f"aevalsrc='{chord}':d={FREEZE}:s=48000,lowpass=f=1800,afade=in:d=0.8,afade=out:st={FREEZE - 1}:d=1,"
              f"volume=0.35,adelay={int((VID - 0.6) * 1000)}|{int((VID - 0.6) * 1000)}[pad]")
    for j, (t, f, d) in enumerate([(VID + 1.5, 98, 0.35), (VID + 1.95, 98, 0.35), (VID + 2.4, 73.4, 1.6)]):
        hit = "+".join([f"0.5*sin(2*PI*{f * k}*t)*exp(-3*t)" for k in (1, 2, 3)])
        fc.append(f"aevalsrc='{hit}':d={d}:s=48000,afade=out:st={d - 0.1}:d=0.1,volume=0.9,"
                  f"adelay={int(t * 1000)}|{int(t * 1000)}[h{j}]")
    fc.append(f"[mus][pad][h0][h1][h2]amix=inputs=5:normalize=0,apad,atrim=0:{TOTAL},afade=out:st={TOTAL - 0.5}:d=0.5,"
              "aformat=sample_rates=48000:channel_layouts=stereo[mix]")
    run(["ffmpeg", "-y", "-v", "error", "-i", EP["clip"], "-filter_complex", ";".join(fc), "-map", "[mix]", f"{B}/mix.wav"])


def audio():
    # Voz: tramos de voz.mp3 (narración) + voz_cliff.mp3 (cliffhanger)
    segs = [(0.0, 2.65, 0.3), (2.7, 4.75, 3.7), (4.9, 7.85, 8.3)]  # (ini, fin, colocar en t)
    cliff_at = 11.8
    fc = []
    lab = []
    for i, (s, e, t) in enumerate(segs):
        ms = int(t * 1000)
        fc.append(f"[1:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=out:st={e - s - 0.05}:d=0.05,adelay={ms}|{ms}[n{i}]")
        lab.append(f"[n{i}]")
    ms = int(cliff_at * 1000)
    fc.append(f"[2:a]atrim=0.05,asetpts=PTS-STARTPTS,adelay={ms}|{ms}[nc]"); lab.append("[nc]")
    fc.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,highpass=f=70,"
              "acompressor=threshold=-18dB:ratio=3:attack=5:release=120,volume=1.5,asplit[vo][vosc]")
    # Música del clip; se extiende con un acorde de cuerdas sintetizado y golpe final "tan-tan-taaan"
    fc.append(f"[0:a]atrim=0:{VID},asetpts=PTS-STARTPTS,afade=out:st={VID - 1.2}:d=1.2,apad=whole_dur={TOTAL}[mus]")
    chord = "+".join([f"0.25*sin(2*PI*{f}*t)*(1+0.004*sin(2*PI*5*t))" for f in (110, 130.8, 164.8, 220)])
    fc.append(f"aevalsrc='{chord}':d={FREEZE}:s=48000,lowpass=f=1800,afade=in:d=0.8,afade=out:st={FREEZE - 1}:d=1,"
              f"volume=0.35,adelay={int((VID - 0.6) * 1000)}|{int((VID - 0.6) * 1000)}[pad]")
    for j, (t, f, d) in enumerate([(VID + 3.3, 98, 0.35), (VID + 3.75, 98, 0.35), (VID + 4.2, 73.4, 1.6)]):
        hit = "+".join([f"0.5*sin(2*PI*{f * k}*t)*exp(-3*t)" for k in (1, 2, 3)])
        fc.append(f"aevalsrc='{hit}':d={d}:s=48000,afade=out:st={d - 0.1}:d=0.1,volume=0.9,"
                  f"adelay={int(t * 1000)}|{int(t * 1000)}[h{j}]")
    fc.append(f"[mus][pad][h0][h1][h2]amix=inputs=5:normalize=0,apad,atrim=0:{TOTAL}[bed]")
    fc.append("[bed][vosc]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[bedd]")
    fc.append(f"[bedd][vo]amix=inputs=2:normalize=0,apad,atrim=0:{TOTAL},afade=out:st={TOTAL - 0.5}:d=0.5,"
              "aformat=sample_rates=48000:channel_layouts=stereo[mix]")
    run(["ffmpeg", "-y", "-v", "error", "-i", EP["clip"], "-i", f"{A}/voz.mp3", "-i", f"{A}/voz_cliff.mp3",
         "-filter_complex", ";".join(fc), "-map", "[mix]", f"{B}/mix.wav"])


if __name__ == "__main__":
    print("clip:", dur(EP["clip"]))
    video(); audio_own() if EP.get("own_voice") else audio()
    out = f"{ROOT}/capitulo{EP['num']}_corazon_de_biberon.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{B}/video.mp4", "-i", f"{B}/mix.wav", "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k",
         "-t", str(TOTAL), "-movflags", "+faststart", out])
    print("listo:", out)
