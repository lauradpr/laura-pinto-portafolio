#!/usr/bin/env python3
"""Plantilla de stories NYS Inmobiliarios - "Galeria flotante".

Crea un video vertical 1080x1920 (Reels, TikTok, Shorts, Facebook, WhatsApp) con:
 - el video horizontal de la propiedad completo, flotando con movimiento 3D,
 - nombre y descripcion de cada espacio, contador y etiquetas con los datos,
 - boton con el telefono y un cierre con precio e iconos 3D,
 - todo en Poppins y dentro de la zona segura de las redes.

Uso:
    python3 crear_story.py propiedades/marly.json

Requisitos: Python 3 con Pillow y numpy, y ffmpeg instalado.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
def ruta(p, base=AQUI): return p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))

if len(sys.argv) < 2: sys.exit(__doc__)
CFG_PATH = sys.argv[1]; CFG = json.load(open(CFG_PATH, encoding="utf-8")); CFG_DIR = os.path.dirname(os.path.abspath(CFG_PATH))
PROP = CFG["propiedad"]; ROOMS = [(r["titulo"], r["descripcion"]) for r in CFG["espacios"]]
SHOTS = [(t["inicio"], t["duracion_tiempos"] * 0.6, t["espacio"]) for t in CFG["tomas"]]  # 1 tiempo = 0,6 s (100 BPM)
IN = ruta(CFG["video"], CFG_DIR); OUT = ruta(CFG["salida"], CFG_DIR)
MUSIC = ruta(CFG.get("musica", "recursos/musica-lounge.wav"))
CROP = CFG.get("recorte_ffmpeg", "")  # ej. "crop=1080:606:0:657" si el video viene dentro de un marco vertical
LOGO_H = ruta(CFG.get("logo", "../img/nys-logo-horizontal.png"))

W, H, FPS = 1080, 1920, 30
P = lambda w, s: ImageFont.truetype(ruta(f"fuentes/Poppins-{w}.ttf"), s)
BG = (244, 239, 232, 255); INK = (28, 24, 22, 255); GREY = (128, 120, 112, 255)
RED = (200, 16, 46, 255); LINE = (222, 214, 204, 255); WHITE = (255, 255, 255, 255)

def spaced(d, xy, text, f, sp, fill, anchor="l"):
    ws = [d.textlength(c, font=f) for c in text]; tw = sum(ws) + sp * (len(text) - 1); x, y = xy
    if anchor == "c": x -= tw / 2
    for c, w in zip(text, ws): d.text((x, y), c, font=f, fill=fill); x += w + sp

def logo_alpha(path):
    a = np.array(Image.open(path).convert("RGB")).astype(float); al = np.clip((255 - a.min(2)) * 1.3, 0, 255)
    rgb = np.clip(255 - (255 - a) * 255 / np.maximum(al[..., None], 1), 0, 255)
    return Image.fromarray(np.dstack([rgb, al]).astype("uint8"), "RGBA")
logo = logo_alpha(LOGO_H)
def lw(im, w): return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

# ---------------- fondo fijo ----------------
VX, VY, VW, VH = 60, 520, 960, 540; VCX, VCY = VX + VW / 2, VY + VH / 2
bg = Image.new("RGBA", (W, H), BG); d = ImageDraw.Draw(bg)
bg.alpha_composite(lw(logo, 280), (60, 236))
d.rounded_rectangle([W - 300, 226, W - 60, 282], 28, fill=RED); spaced(d, (W - 180, 235), PROP["etiqueta"], P("SemiBold", 23), 3, WHITE, "c")
d.text((60, 375), PROP["titulo"], font=P("SemiBold", 60), fill=INK, anchor="ls")
d.text((60, 425), PROP["subtitulo"], font=P("Regular", 31), fill=GREY, anchor="ls")
x = VX; f = P("Medium", 28)
for t in PROP["etiquetas"]:
    w = d.textlength(t, font=f) + 52; d.rounded_rectangle([x, 1270, x + w, 1330], 30, outline=LINE, width=2)
    d.text((x + w / 2, 1310), t, font=f, fill=INK, anchor="ms"); x += w + 14
CTY = 1375
d.rounded_rectangle([60, CTY, 1020, CTY + 108], 54, fill=RED)
d.text((W / 2, CTY + 42), "AGENDA TU VISITA", font=P("Medium", 22), fill=(255, 255, 255, 225), anchor="ms")
d.text((W / 2, CTY + 90), PROP["telefono"], font=P("SemiBold", 44), fill=WHITE, anchor="ms")
bg = bg.convert("RGB")

NR = len(ROOMS); RL_Y = 440
def room_layer(i):
    im = Image.new("RGBA", (W, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((VX, 50), f"{i+1:02d}", font=P("SemiBold", 28), fill=RED, anchor="ls")
    d.line([(VX + 50, 40), (VX + 130, 40)], fill=LINE, width=2)
    d.text((VX + 145, 50), f"{NR:02d}", font=P("Regular", 28), fill=GREY, anchor="ls")
    d.text((VX, 1160 - RL_Y), ROOMS[i][0], font=P("SemiBold", 60), fill=INK, anchor="ls")
    d.line([(VX, 1187 - RL_Y), (VX + 80, 1187 - RL_Y)], fill=RED, width=5)
    d.text((VX, 1235 - RL_Y), ROOMS[i][1], font=P("Regular", 32), fill=GREY, anchor="ls")
    return im
rooms = [room_layer(i) for i in range(NR)]

# ---------------- cierre ----------------
endb = Image.new("RGBA", (W, H), BG); d = ImageDraw.Draw(endb); cx = W / 2
L2 = lw(logo, 400); endb.alpha_composite(L2, (int(cx - L2.width / 2), 250))
d.text((cx, 470), PROP["titulo"], font=P("SemiBold", 62), fill=INK, anchor="ms")
d.text((cx, 522), PROP["subtitulo_cierre"], font=P("Regular", 32), fill=GREY, anchor="ms")
d.line([(cx - 40, 575), (cx + 40, 575)], fill=RED, width=5)
spaced(d, (cx, 610), PROP["etiqueta_precio"], P("Medium", 26), 6, GREY, "c")
d.text((cx, 765), PROP["precio"], font=P("SemiBold", 124 if len(PROP["precio"]) <= 10 else 104), fill=INK, anchor="ms")
FEATS = CFG["caracteristicas"]; NF = len(FEATS); FX0 = 150; colw = 780 / NF
feats, icons = [], []
for ft in FEATS:
    im = Image.new("RGBA", (int(colw), 130), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.text((colw / 2, 60), ft["valor"], font=P("SemiBold", 52), fill=INK, anchor="ms")
    dd.text((colw / 2, 100), ft["texto"], font=P("Regular", 24), fill=GREY, anchor="ms")
    feats.append(im); icons.append(Image.open(ruta(f"recursos/icono-{ft['icono']}.png")))
cta = Image.new("RGBA", (700, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(cta)
dd.rounded_rectangle([10, 5, 690, 165], 80, fill=RED)
dd.text((350, 64), "AGENDA TU VISITA", font=P("Medium", 26), fill=(255, 255, 255, 230), anchor="ms")
dd.text((350, 132), PROP["telefono"], font=P("SemiBold", 62), fill=WHITE, anchor="ms")

# ---------------- render ----------------
GRADE = CFG.get("color", "eq=contrast=1.08:gamma=1.12:saturation=1.18:brightness=0.025,colorbalance=rs=0.03:bs=-0.04:rm=0.05:gm=-0.02:bm=-0.04:rh=0.03:gh=-0.01:bh=-0.03,unsharp=5:5:0.4")
TC = sum(s[1] for s in SHOTS); TE = 6.0; TOTAL = TC + TE
pre = (CROP + ",") if CROP else ""
parts = ";".join(f"[0:v]trim={s}:{s+d},setpts=PTS-STARTPTS,{pre}scale={VW}:{VH}:flags=lanczos[s{i}]" for i, (s, d, _) in enumerate(SHOTS))
fc = parts + ";" + "".join(f"[s{i}]" for i in range(len(SHOTS))) + f"concat=n={len(SHOTS)}:v=1:a=0,{GRADE},fps={FPS},format=rgb24[o]"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-filter_complex", fc, "-map", "[o]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-stream_loop", "-1", "-i", MUSIC, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", f"afade=out:st={TOTAL-1.5}:d=1.5", "-t", str(TOTAL),
                        "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
vmask = Image.new("L", (VW, VH), 0); ImageDraw.Draw(vmask).rounded_rectangle([0, 0, VW - 1, VH - 1], 32, fill=255)
def coeffs(dst, src):
    A, B = [], []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); B.append(X); A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B.append(Y)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()
def corners(ay, ax, sc, dy, f=2400):
    out = []
    for (px, py) in [(-VW / 2, -VH / 2), (VW / 2, -VH / 2), (VW / 2, VH / 2), (-VW / 2, VH / 2)]:
        px *= sc; py *= sc; x1 = px * math.cos(ay); z1 = px * math.sin(ay)
        y2 = py * math.cos(ax) - z1 * math.sin(ax); z2 = py * math.sin(ax) + z1 * math.cos(ax); k = f / (f + z2)
        out.append((VCX + x1 * k, VCY + dy + y2 * k))
    return out
ease = lambda e: 1 - (1 - max(0, min(1, e))) ** 3
def back(e, s=1.7):
    e = max(0, min(1, e)) - 1; return 1 + (s + 1) * e ** 3 + s * e ** 2
starts = np.concatenate([[0], np.cumsum([s[1] for s in SHOTS])])
changes = [(starts[i], SHOTS[i][2]) for i in range(len(SHOTS)) if i == 0 or SHOTS[i][2] != SHOTS[i - 1][2]]
def room_at(t):
    cur = changes[0]; nxt = TC
    for k, rc in enumerate(changes):
        if t >= rc[0]: cur = rc; nxt = changes[k + 1][0] if k + 1 < len(changes) else TC
    return cur[1], t - cur[0], nxt - t
fb = VW * VH * 3; vid = None
for n in range(int(round(TC * FPS))):
    t = n / FPS; raw = dec.stdout.read(fb)
    if len(raw) == fb: vid = Image.frombytes("RGB", (VW, VH), raw)
    v = vid.convert("RGBA"); v.putalpha(vmask)
    e = ease(t / 1.1)
    ay = math.radians(-34 * (1 - e) + 2.6 * math.sin(2 * math.pi * t / 4.0)); ax = math.radians(9 * (1 - e) + 1.4 * math.sin(2 * math.pi * t / 5.0 + 1))
    for tc in starts[1:-1]:
        if t > tc: ay += math.radians(6 * math.exp(-(t - tc) * 4.5) * math.sin((t - tc) * 11))
    ex = max(0, (t - (TC - 0.55)) / 0.55) ** 2
    ay += math.radians(45 * ex); sc = 0.86 + 0.14 * e - 0.08 * ex; dy = 80 * (1 - e) + 40 * ex; op = e * (1 - ex)
    wv = v.transform((W, H), Image.PERSPECTIVE, coeffs(corners(ay, ax, sc, dy), [(0, 0), (VW, 0), (VW, VH), (0, VH)]), Image.BICUBIC)
    al = wv.getchannel("A"); sm = al.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((W, H))
    sh = Image.new("RGBA", (W, H), (70, 48, 35, 0)); sh.putalpha(sm.point(lambda q: int(q * 0.42 * op)))
    fr = bg.convert("RGBA"); fr.alpha_composite(sh, (0, int(28 + 30 * (1 - e))))
    if op < 1: wv.putalpha(al.point(lambda q: int(q * op)))
    fr.alpha_composite(wv)
    r, lt, rem = room_at(t)
    a = min(1, max(0, (lt - 0.15) / 0.35)) * min(1, max(0, rem / 0.25)) * (1 - ex)
    if a > 0:
        rl = rooms[r].copy(); rl.putalpha(rl.getchannel("A").point(lambda q: int(q * a)))
        fr.alpha_composite(rl, (0, int(RL_Y + 16 * (1 - min(1, max(0, (lt - 0.15) / 0.35))))))
    enc.stdin.write(fr.convert("RGB").tobytes())
dec.stdout.close()
IY, FY, CTAY = 850, 1065, 1340
for n in range(int(TE * FPS)):
    t = n / FPS; fr = endb.copy()
    for k in range(NF):
        st = 0.35 + k * 0.14
        if t < st: continue
        p = back((t - st) / 0.55); sz = max(2, int(185 * p)); fl = 6 * math.sin(2 * math.pi * (t - st) / 2.4 + k)
        im = icons[k].resize((sz, sz), Image.LANCZOS)
        fr.alpha_composite(im, (int(FX0 + colw * (k + 0.5) - sz / 2), int(IY + 95 - sz / 2 + fl - 30 * (1 - min(1, p)))))
        fa = min(1, max(0, (t - st - 0.2) / 0.35)); ft = feats[k].copy(); ft.putalpha(ft.getchannel("A").point(lambda q: int(q * fa)))
        fr.alpha_composite(ft, (int(FX0 + colw * k), FY))
    if t > 1.1:
        s2 = max(0.01, back((t - 1.1) / 0.5, 1.2)); ci = cta.resize((max(2, int(700 * s2)), max(2, int(170 * s2))), Image.LANCZOS)
        fr.alpha_composite(ci, (int(540 - ci.width / 2), int(CTAY - ci.height / 2)))
    out = fr.convert("RGB")
    if t < 0.4: out = Image.blend(Image.new("RGB", (W, H), BG[:3]), out, t / 0.4)
    if t > TE - 0.8: out = Image.blend(out, Image.new("RGB", (W, H), BG[:3]), (t - (TE - 0.8)) / 0.8)
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait()
print(f"Listo: {OUT} ({TOTAL:.1f} s)")
