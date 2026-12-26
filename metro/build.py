#!/usr/bin/env python3
"""Monta 'El último metro - Parte 1' (1080x1920, 60 s) a partir de assets/."""
import os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
A = f"{ROOT}/assets"
B = f"{ROOT}/build"
os.makedirs(B, exist_ok=True)
W, H, FPS = 1080, 1920, 30
TOTAL = 60.0
ANTON = f"{ROOT}/fonts/Anton.ttf"
BEBAS = f"{ROOT}/fonts/BebasNeue.ttf"
RED = (229, 32, 38)
WHITE = (245, 245, 245)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit(1)


# ---------------------------------------------------------------- imágenes base
def base(name, xc=0.5, out=None):
    """Recorta a 9:16 alrededor de xc y escala a 2x (2160x3840) para un zoom suave."""
    im = Image.open(f"{A}/{name}").convert("RGB")
    w, h = im.size
    if w / h > 9 / 16:
        cw = int(h * 9 / 16)
        x0 = int(min(max(xc * w - cw / 2, 0), w - cw))
        im = im.crop((x0, 0, x0 + cw, h))
    im = im.resize((W * 2, H * 2), Image.LANCZOS)
    p = f"{B}/{out or name.split('.')[0]}.png"
    im.save(p)
    return p


# ---------------------------------------------------------------- textos (PNG transparentes)
def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def glow_text(img, xy, text, font, fill, glow=None, anchor="mm", stroke=0):
    if glow:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text(xy, text, font=font, fill=glow + (255,), anchor=anchor, stroke_width=6, stroke_fill=glow + (255,))
        g = g.filter(ImageFilter.GaussianBlur(18))
        img.alpha_composite(g)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 5), text, font=font, fill=(0, 0, 0, 200), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill + (255,), anchor=anchor,
                             stroke_width=stroke, stroke_fill=(0, 0, 0, 255))


def save(img, name):
    p = f"{B}/txt_{name}.png"
    img.save(p)
    return p


def t_parte1():
    im = canvas(); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(BEBAS, 64)
    glow_text(im, (W // 2, 300), "PARTE 1", f, RED)
    tw = f.getlength("PARTE 1")
    for sx in (-1, 1):
        x1 = W // 2 + sx * (tw / 2 + 30); x2 = W // 2 + sx * (tw / 2 + 160)
        d.line((x1, 300, x2, 300), fill=RED + (255,), width=5)
    return save(im, "parte1")


def t_hook():
    im = canvas()
    glow_text(im, (W // 2, 1180), "EL ALTAVOZ DEL METRO DICE:", ImageFont.truetype(BEBAS, 78), WHITE)
    fb = ImageFont.truetype(ANTON, 122)
    glow_text(im, (W // 2, 1320), "ESTE TREN", fb, RED, glow=(200, 0, 0))
    glow_text(im, (W // 2, 1465), "NO SE DETENDRÁ", fb, RED, glow=(200, 0, 0))
    return save(im, "hook")


def t_clock():
    im = canvas()
    glow_text(im, (W // 2, 1240), "02:40", ImageFont.truetype(ANTON, 230), (255, 60, 50), glow=(255, 0, 0))
    glow_text(im, (W // 2, 1420), "ÚLTIMO METRO", ImageFont.truetype(BEBAS, 70), WHITE)
    return save(im, "clock")


def t_announce(lines, name, y=1250):
    im = canvas()
    f = ImageFont.truetype(ANTON, 104)
    for i, l in enumerate(lines):
        glow_text(im, (W // 2, y + i * 135), l, f, WHITE, glow=(190, 0, 0))
    return save(im, name)


def card(text_lines, name, y=1180, badge=None):
    """Tarjeta oscura con acento rojo, para las reglas."""
    im = canvas(); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(BEBAS, 84)
    lh = 92
    hbox = 70 + lh * len(text_lines)
    x0, x1 = 90, W - 90
    d.rounded_rectangle((x0, y, x1, y + hbox), 22, fill=(8, 8, 10, 215), outline=RED + (255,), width=4)
    d.rectangle((x0 + 4, y + 24, x0 + 16, y + hbox - 24), fill=RED + (255,))
    tx = x0 + 60
    if badge:
        fb = ImageFont.truetype(ANTON, 96)
        d.text((tx, y + hbox / 2), badge, font=fb, fill=RED + (255,), anchor="lm")
        tx += 95
    for i, l in enumerate(text_lines):
        d.text((tx, y + 35 + lh * i + lh / 2), l, font=f, fill=WHITE + (255,), anchor="lm")
    return save(im, name)


def t_rules_header():
    im = canvas(); d = ImageDraw.Draw(im)
    glow_text(im, (W // 2, 1020), "SIGAN 3 REGLAS", ImageFont.truetype(ANTON, 96), RED, glow=(200, 0, 0))
    return save(im, "reglas_head")


def option(letter, lines, y, name, active=True):
    im = canvas(); d = ImageDraw.Draw(im)
    x0, x1 = 80, W - 80
    hbox = 60 + 80 * len(lines)
    d.rounded_rectangle((x0, y, x1, y + hbox), 30, fill=(10, 10, 12, 225), outline=WHITE + (255,), width=4)
    cx, cy, r = x0 + 85, y + hbox / 2, 50
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,))
    d.text((cx, cy + 2), letter, font=ImageFont.truetype(ANTON, 70), fill=WHITE + (255,), anchor="mm")
    f = ImageFont.truetype(BEBAS, 74)
    for i, l in enumerate(lines):
        d.text((x0 + 170, y + 30 + 80 * i + 40), l, font=f, fill=WHITE + (255,), anchor="lm")
    return save(im, name)


def t_question():
    im = canvas()
    glow_text(im, (W // 2, 820), "¿QUÉ HACES?", ImageFont.truetype(ANTON, 140), WHITE, glow=(200, 0, 0))
    return save(im, "pregunta")


def t_cta():
    im = canvas()
    glow_text(im, (W // 2, 760), "COMENTA  A  o  B", ImageFont.truetype(ANTON, 110), RED, glow=(200, 0, 0))
    glow_text(im, (W // 2, 880), "LO MÁS VOTADO PASA EN LA PARTE 2", ImageFont.truetype(BEBAS, 66), WHITE)
    return save(im, "cta")


def t_follow():
    im = canvas()
    glow_text(im, (W // 2, 1560), "SÍGUEME PARA VERLO", ImageFont.truetype(BEBAS, 76), WHITE, glow=(150, 0, 0))
    return save(im, "follow")


def t_small(text, name, y=1500):
    im = canvas()
    glow_text(im, (W // 2, y), text, ImageFont.truetype(BEBAS, 74), WHITE)
    return save(im, name)


# ---------------------------------------------------------------- escenas
# Cada escena: imagen, duración, movimiento, textos [(png, ini, fin)] en tiempo local.
def scene_clip(idx, img, dur, move="in", texts=(), fade_in=0.0, fade_out=0.0, flicker=None, tint=None):
    n = int(round(dur * FPS))
    z0, z1 = {"in": (1.0, 1.12), "out": (1.12, 1.0), "push": (1.0, 1.2), "still": (1.03, 1.06)}.get(move, (1.0, 1.1))
    # pan horizontal opcional
    xexpr = "iw/2-(iw/zoom/2)"
    if move == "panl":
        z0 = z1 = 1.15; xexpr = f"(iw-iw/zoom)*(1-on/{n})"
    if move == "panr":
        z0 = z1 = 1.15; xexpr = f"(iw-iw/zoom)*(on/{n})"
    zexpr = f"{z0}+({z1}-{z0})*on/{n}"
    vf = [f"zoompan=z='{zexpr}':x='{xexpr}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"]
    # grade: más contraste, frío, viñeta y grano
    vf.append("eq=contrast=1.12:saturation=0.9:brightness=-0.02")
    if tint == "red":
        vf.append("colorbalance=rs=0.12:gs=-0.05:bs=-0.05")
    vf.append("vignette=PI/4.2")
    vf.append("noise=alls=9:allf=t")
    if flicker:
        a, b = flicker
        vf.append(f"eq=brightness='if(between(t,{a},{b}),-0.45*gt(sin(t*55),0.2),0)':eval=frame")
    chain = ",".join(vf)
    inputs = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur}", "-i", img]
    fc = f"[0:v]{chain},format=rgba[v0]"
    last = "v0"
    for i, (png, s, e) in enumerate(texts):
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur}", "-i", png]
        # pequeño "pop": fundido de 0.15 s
        fc += f";[{i+1}:v]format=rgba,fade=in:st={s}:d=0.15:alpha=1[t{i}]"
        fc += f";[{last}][t{i}]overlay=0:0:enable='between(t,{s},{e})'[v{i+1}]"
        last = f"v{i+1}"
    post = []
    if fade_in:
        post.append(f"fade=in:st=0:d={fade_in}")
    if fade_out:
        post.append(f"fade=out:st={dur-fade_out}:d={fade_out}")
    post.append("format=yuv420p")
    fc += f";[{last}]{','.join(post)}[out]"
    out = f"{B}/clip_{idx:02d}.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[out]",
         "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS), out])
    return out, n


def main():
    img = {
        "vagon": base("s01_vagon.png", 0.5),
        "vagon_l": base("s01_vagon.png", 0.22, "vagon_l"),
        "desp": base("s02_despierta.png", 0.31),
        "alt": base("s03_altavoz.png", 0.5),
        "mano": base("s04_mano.jpg"),
        "puerta": base("s05_puerta.jpg"),
        "hombre": base("s06_hombre.jpg"),
        "asiento": base("s07_asiento.jpg"),
        "figura": base("s08_figura.jpg"),
        "estacion": base("s09_estacion.jpg"),
        "ojos": base("s10_ojos.jpg"),
    }
    T = dict(
        parte1=t_parte1(), hook=t_hook(), clock=t_clock(),
        anun=t_announce(['"ESTE TREN', 'NO SE DETENDRÁ"'], "anun"),
        head=t_rules_header(),
        r1=card(["NO MIRES POR", "LAS VENTANAS"], "r1", badge="1"),
        r2=card(["NO TE CAMBIES", "DE VAGÓN"], "r2", badge="2"),
        r3=card(["SI ALGUIEN SE SIENTA", "A TU LADO, NO LO", "MIRES A LA CARA"], "r3", badge="3"),
        tierra=t_small("HUELE A TIERRA MOJADA...", "tierra", 1480),
        nombre=t_announce(["SUSURRA", "TU NOMBRE"], "nombre", 1250),
        prox=t_announce(['"PRÓXIMA ESTACIÓN:', 'LA TUYA"'], "prox"),
        q=t_question(),
        oa=option("A", ["CIERRAS LOS OJOS", "Y FINGES DORMIR"], 1030, "oa"),
        ob=option("B", ["CORRES AL PRIMER VAGÓN", "(ROMPES LA REGLA 2)"], 1280, "ob"),
        cta=t_cta(), follow=t_follow(),
    )
    # Línea de tiempo final (s). La voz está desplazada con pausas (ver audio()).
    scenes = [
        # img, dur, move, texts(local), fade_in, fade_out, flicker, tint
        ("vagon", 3.8, "push", [(T["parte1"], 0, 3.8), (T["hook"], 0, 3.8)], 0.3, 0, None, None),
        ("desp", 3.6, "in", [(T["clock"], 2.2, 3.6)], 0, 0, None, None),
        ("alt", 4.6, "push", [(T["anun"], 1.4, 3.3), (T["head"], 3.3, 4.6)], 0, 0, (0.0, 0.5), "red"),
        ("mano", 3.3, "in", [(T["head"], 0, 3.3), (T["r1"], 0.8, 3.3)], 0, 0, None, None),
        ("puerta", 2.2, "push", [(T["head"], 0, 2.2), (T["r2"], 0.1, 2.2)], 0, 0, None, "red"),
        ("vagon_l", 5.1, "panr", [(T["head"], 0, 5.1), (T["r3"], 0.1, 5.1)], 0, 0.4, None, None),
        ("hombre", 5.7, "push", [], 0.3, 0, (4.6, 5.7), None),
        ("asiento", 3.4, "in", [], 0, 0, (0.0, 0.35), None),
        ("figura", 7.2, "push", [(T["tierra"], 3.7, 5.4), (T["nombre"], 5.4, 7.2)], 0, 0.3, None, None),
        ("alt", 2.3, "out", [], 0.2, 0, (0.0, 0.4), "red"),
        ("estacion", 3.4, "push", [(T["prox"], 0.1, 3.4)], 0, 0, None, "red"),
        ("ojos", 4.0, "in", [(T["q"], 0, 1.2), (T["oa"], 1.2, 4.0)], 0, 0, None, None),
        ("puerta", 3.4, "push", [(T["oa"], 0, 3.4), (T["ob"], 0.2, 3.4)], 0, 0, None, "red"),
        ("vagon", 8.0, "still", [(T["cta"], 0, 8.0), (T["oa"], 0, 8.0), (T["ob"], 0, 8.0), (T["follow"], 3.6, 8.0)], 0, 0.6, None, "red"),
    ]
    tot = sum(s[1] for s in scenes)
    print("duración vídeo:", tot)
    clips = []
    for i, (k, dur, mv, tx, fi, fo, fl, tint) in enumerate(scenes):
        clips.append(scene_clip(i, img[k], dur, mv, tx, fi, fo, fl, tint)[0])
        print("clip", i, k, "ok")
    with open(f"{B}/list.txt", "w") as f:
        for c in clips:
            f.write(f"file '{c}'\n")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/video.mp4"])
    audio()
    out = f"{ROOT}/el_ultimo_metro_parte1.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{B}/video.mp4", "-i", f"{B}/mix.wav", "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), "-movflags", "+faststart", out])
    print("listo:", out)


# ---------------------------------------------------------------- audio
def audio():
    # Segmentos de la voz original (s) y desplazamiento aplicado -> pausas dramáticas.
    segs = [(0.0, 10.95, 1.2), (10.95, 19.55, 1.8), (19.55, 27.9, 2.8),
            (27.9, 34.8, 3.8), (34.8, 38.85, 4.6), (38.85, 50.95, 5.8)]
    inputs = ["-i", f"{A}/voz.mp3"]
    fc = []
    labels = []
    for i, (s, e, sh) in enumerate(segs):
        d = int((s + sh) * 1000)
        fc.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={e-s-0.03}:d=0.03,adelay={d}|{d}[v{i}]")
        labels.append(f"[v{i}]")
    fc.append(f"{''.join(labels)}amix=inputs={len(segs)}:normalize=0,"
              "highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=1.6[voice]")
    # Ambiente: drone grave + rumor de tren (ruido marrón filtrado) con traqueteo lento
    fc.append(f"sine=f=49:d={TOTAL}[s1];sine=f=73.5:d={TOTAL}[s2];[s1][s2]amix=inputs=2,volume=0.35,"
              "tremolo=f=0.15:d=0.5[drone]")
    fc.append(f"anoisesrc=c=brown:d={TOTAL}:a=0.5,lowpass=f=260,tremolo=f=1.6:d=0.35,volume=0.55[rumble]")
    # Alerta de altavoz (2 tonos) al inicio, y "crujido" de altavoz en 7.6 s y 39.6 s
    fc.append("sine=f=880:d=0.18,afade=out:st=0.12:d=0.06[b1];sine=f=1318:d=0.35,afade=out:st=0.2:d=0.15[b2];"
              "[b1]adelay=150|150[b1d];[b2]adelay=380|380[b2d];[b1d][b2d]amix=inputs=2:normalize=0,volume=0.5,"
              "aecho=0.8:0.5:120:0.3[chime]")
    for j, t in enumerate((7.45, 39.5)):
        ms = int(t * 1000)
        fc.append(f"anoisesrc=c=white:d=0.6:a=0.6,bandpass=f=2500:w=1800,tremolo=f=28:d=0.9,"
                  f"afade=in:d=0.05,afade=out:st=0.35:d=0.25,volume=0.35,adelay={ms}|{ms}[cr{j}]")
    # Golpe grave (sting) en momentos clave: luces parpadean, se sienta, próxima estación, pregunta
    for j, t in enumerate((27.3, 34.1, 41.2, 44.6)):
        ms = int(t * 1000)
        fc.append(f"sine=f=42:d=1.6,afade=out:st=0.1:d=1.5,volume=1.4,adelay={ms}|{ms}[st{j}]")
    # Chirrido metálico de frenos en el paso a la estación
    fc.append("sine=f=2100:d=1.4,vibrato=f=7:d=0.4,afade=in:d=0.3,afade=out:st=0.8:d=0.6,volume=0.06,adelay=41200|41200[brk]")
    fc.append("[drone][rumble][chime][cr0][cr1][st0][st1][st2][st3][brk]amix=inputs=10:normalize=0,"
              f"apad,atrim=0:{TOTAL},afade=in:d=0.4,afade=out:st={TOTAL-1.5}:d=1.5,volume=0.8[amb]")
    fc.append("[voice]asplit[voice1][voice2]")
    fc.append("[amb][voice1]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[ambd]")
    fc.append(f"[ambd][voice2]amix=inputs=2:normalize=0,apad,atrim=0:{TOTAL},alimiter=limit=0.9,"
              "aformat=sample_rates=48000:channel_layouts=stereo[mix]")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[mix]", f"{B}/mix.wav"])
    print("audio ok")


if __name__ == "__main__":
    main()
