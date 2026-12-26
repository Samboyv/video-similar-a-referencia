# Timeline of the film "Corazón de Biberón" (vertical 9:16, no narrator).
# Segments of the source clips (seconds):
C = "/home/user/video-similar-a-referencia/telenovela/assets/cap1_raw.mp4"   # fountain / ball / Santiago
E = "/home/user/video-similar-a-referencia/telenovela/assets/ep1_raw.mp4"    # suitcase / Mateo crying / return / hug
Ca, Cb, Cc, Cd = (C, 0.05, 2.85), (C, 3.0, 7.85), (C, 8.0, 11.95), (C, 12.1, 15.0)
Ea, Eb, Ec, Ed = (E, 0.05, 2.85), (E, 3.0, 7.8), (E, 7.95, 11.5), (E, 11.65, 15.0)


def clip(seg, speed=1.0, a=None, b=None, **k):
    src, s0, s1 = seg
    return dict(kind="clip", src=src, a=a if a is not None else s0, b=b if b is not None else s1, speed=speed, **k)


def freeze(src, t, dur, **k):
    return dict(kind="freeze", src=src, t=t, dur=dur, **k)


SHOTS = [
    # ---------- COLD OPEN ----------
    clip(Ea, 0.45, grade="night", rain=0.55, z=(1.0, 1.08), amb=[("rain", 0.9)],
         ev=[(0.0, "music", "tension", 11.5, 0.5), (0.4, "sfx", "thunder", 0.8)]),
    clip(Eb, 0.55, b=6.0, grade="night", rain=0.45, z=(1.05, 1.22), fy=0.3, flashes=[1.0, 1.12], amb=[("rain", 0.9)],
         ev=[(1.0, "sfx", "thunder", 1.0), (1.05, "line", "l01")]),
    dict(kind="black", dur=1.2, amb=[("rain", 0.4)]),
    dict(kind="card", dur=4.0, card="tres", ev=[(0.2, "music", "musicbox", 4.4, 0.55)]),
    dict(kind="card", dur=4.5, card="titulo", ev=[(0.0, "sfx", "shimmer", 0.6)]),
    # ---------- THE MEETING ----------
    clip(Ca, 0.5, grade="warm", z=(1.0, 1.06), amb=[("fountain", 0.5), ("birds", 0.6)],
         ev=[(2.4, "line", "l02"), (3.0, "sfx", "bounce", 0.7), (3.5, "sfx", "bounce", 0.45), (3.9, "sfx", "bounce", 0.25)]),
    clip(Cb, 0.6, grade="warm", z=(1.0, 1.1), fy=0.45, amb=[("fountain", 0.5), ("birds", 0.5)],
         ev=[(3.0, "music", "romance", 25.5, 0.45), (4.8, "line", "l03")]),
    clip(Cc, 0.5, grade="warm", z=(1.0, 1.08), amb=[("fountain", 0.45), ("birds", 0.4)],
         ev=[(0.5, "line", "l04"), (2.9, "line", "l05"), (4.6, "line", "l06")]),
    freeze(C, 11.0, 6.0, grade="warm", z=(1.05, 1.18), fy=0.5, amb=[("fountain", 0.45), ("birds", 0.4)],
           ev=[(0.5, "line", "l07"), (2.4, "line", "l08")]),
    clip(Cd, 0.5, grade="cool", z=(1.0, 1.12), fy=0.35, amb=[("fountain", 0.35)],
         ev=[(0.0, "music", "cello", 10.6, 0.6), (1.4, "line", "l09")]),
    freeze(C, 14.6, 5.5, grade="cool", z=(1.25, 1.5), fy=0.3, text=["¿Y ÉL", "QUIÉN ES?"],
           ev=[(0.2, "sfx", "hit", 0.8)]),
    # ---------- BEST FRIENDS ----------
    dict(kind="split", dur=8.0, top=(C, 6.6, True), bot=(C, 13.2, False), grade="warm",
         amb=[("room", 0.4)], ev=[(0.0, "music", "pizz", 8.0, 0.5), (0.5, "line", "l10"), (4.3, "line", "l11")]),
    clip(Cc, 0.6, flip=True, grade="warm", z=(1.12, 1.2), amb=[("fountain", 0.35)],
         ev=[(0.0, "music", "romance2", 6.6, 0.35), (1.0, "line", "l12")]),
    clip(Cd, 0.4, grade="warm", z=(1.3, 1.45), fy=0.28, amb=[("fountain", 0.3)],
         ev=[(0.0, "sfx", "stinger", 0.6), (1.2, "line", "l13")]),
    freeze(C, 8.6, 5.0, grade="warm", z=(1.6, 1.75), fx=0.15, fy=0.4, amb=[("fountain", 0.3)],
           ev=[(0.5, "line", "l14")]),
    clip(Eb, 0.5, b=5.6, grade="warm", z=(1.05, 1.2), fy=0.3, amb=[("room", 0.4)],
         ev=[(0.0, "music", "sadviolin", 5.4, 0.55), (1.8, "line", "l15"), (3.6, "sfx", "drop", 0.5)]),
    # ---------- NIGHT SECRET ----------
    freeze(C, 13.6, 6.0, grade="dark", z=(1.3, 1.42), fy=0.3, amb=[("crickets", 0.6), ("clock", 0.6)],
           ev=[(0.0, "music", "drone", 10.0, 0.55), (1.0, "line", "l16")]),
    freeze(C, 9.4, 5.5, grade="dark", z=(1.55, 1.65), fx=0.15, fy=0.4, text=["¿A DÓNDE", "SE VAN?"],
           amb=[("crickets", 0.6), ("clock", 0.6)], ev=[(0.7, "line", "l17"), (2.6, "sfx", "hit", 0.8), (3.2, "sfx", "thunder_far", 0.6)]),
    clip(Eb, 0.5, grade="night", rain=0.3, z=(1.0, 1.15), fy=0.3, flashes=[1.6], amb=[("rain_window", 0.7)],
         ev=[(0.0, "music", "piano", 9.8, 0.55), (1.6, "sfx", "thunder", 0.6), (2.4, "line", "l18"), (5.0, "line", "l19")]),
    # ---------- DAWN: THE GOODBYE ----------
    clip(Ea, 0.5, grade="dawn", z=(1.0, 1.07), amb=[("rain_soft", 0.6)],
         ev=[(0.0, "music", "musicbox_sad", 11.3, 0.4), (0.8, "sfx", "paper", 0.6), (2.6, "line", "l20")]),
    freeze(E, 2.7, 6.5, grade="dawn", z=(1.0, 1.12), fy=0.6, amb=[("rain_soft", 0.6)],
           ev=[(0.5, "line", "l21"), (2.6, "line", "l22")]),
    freeze(C, 13.6, 3.6, grade="night", rain=0.5, z=(1.2, 1.3), fy=0.3, amb=[("rain", 0.8)],
           ev=[(0.0, "music", "swell_dark", 7.2, 0.55), (1.0, "line", "l23")]),
    freeze(E, 1.5, 3.6, grade="night", rain=0.5, z=(1.1, 1.2), fy=0.6, flashes=[2.3], amb=[("rain", 0.8)],
           ev=[(1.0, "line", "l24"), (2.3, "sfx", "thunder", 0.9)]),
    clip(Eb, 0.5, a=5.4, grade="night", rain=0.55, z=(1.0, 1.35), fy=0.3, shake=True, flashes=[0.8], amb=[("rain", 1.0)],
         ev=[(0.0, "sfx", "splash", 0.8), (0.8, "sfx", "thunder", 1.0), (0.85, "line", "l01")]),
    dict(kind="black", dur=1.2, amb=[("rain", 0.5)]),
    clip(Eb, 0.3, a=6.0, grade="dawn", z=(1.15, 1.3), fy=0.35, amb=[("rain_soft", 0.6)],
         ev=[(0.3, "sfx", "paper", 0.7), (0.5, "music", "musicbox", 5.0, 0.45), (2.2, "line", "l25")]),
    # ---------- THE TWIST ----------
    clip(Ec, 0.6, grade="warm", z=(1.0, 1.1), amb=[("room", 0.4)],
         ev=[(0.0, "music", "swell", 16.0, 0.6), (0.3, "line", "l26")]),
    clip(Ed, 0.45, grade="warm", z=(1.0, 1.12), amb=[("room", 0.4)], ev=[(1.2, "line", "l27")]),
    freeze(E, 14.8, 5.0, grade="warm", z=(1.1, 1.2), fy=0.5, amb=[("room", 0.4)]),
    # ---------- CLIFFHANGER ----------
    freeze(C, 14.0, 8.0, grade="dark", rain=0.5, z=(1.2, 1.55), fy=0.3, flashes=[5.0], amb=[("rain", 0.9)],
           ev=[(0.0, "sfx", "thunder_far", 0.6), (0.2, "music", "drone", 4.8, 0.6), (1.3, "line", "l28"),
               (5.0, "sfx", "thunder", 1.0), (5.0, "sfx", "hit", 1.0)]),
    dict(kind="card", dur=4.5, card="continuara", amb=[("rain", 0.35)]),
    dict(kind="card", dur=6.0, card="cta", ev=[(0.0, "music", "musicbox", 6.0, 0.45)]),
]
