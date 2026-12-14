"""HD-Pixel-Effekte für Du hast RECHT (eigener Code, keine fremden Assets).

Arbeitet direkt auf der Pixel-Szene (180x320), damit alles im Pixel-Raster bleibt:
  licht(szene)                 Licht-Pass: Glut um helle Pixel (Fenster, Lampen), Bayer-gerasterte Vignette
  shake(lt)                    Impact-Shake in Szenen-Pixeln (Vorzeichen wechselt pro Frame, klingt über 7 Frames ab)
  effekt(szene, art, lt, seed) Partikel nach dem Urteil: "konfetti" (Legal), "funken" (Illegal),
                               "muenzen" (Bußgeld), "blitz" (Kommt drauf an / Ausnahme)
Alles deterministisch (seed + Zeit), damit Neu-Renders gleich aussehen.
"""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

_BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
_VIG = {}
FPS_FX = 30


def _vignette(w, h):
    if (w, h) not in _VIG:
        m = Image.new("L", (w, h), 0)
        px = m.load()
        for y in range(h):
            for x in range(w):
                dx, dy = (x - w / 2) / (w / 2), (y - h * 0.45) / (h * 0.62)
                r = max(0.0, math.hypot(dx, dy) - 0.68) / 0.5
                px[x, y] = 48 if r + (_BAYER[y % 4][x % 4] / 16 - 0.5) * 0.35 > 0.5 else 0
        _VIG[(w, h)] = m
    return _VIG[(w, h)]


def licht(szene):
    """Glut um helle Lichtquellen + gerasterte Vignette. Gibt RGB zurück."""
    rgb = szene.convert("RGB")
    hell = rgb.convert("L").point(lambda v: 255 if v > 225 else 0)
    if hell.getbbox():
        glut = Image.new("RGB", rgb.size, (255, 214, 140))
        maske = hell.filter(ImageFilter.MaxFilter(5)).point(lambda v: 60 if v else 0)
        rgb = Image.composite(ImageChops.screen(rgb, glut), rgb, maske)
    dunkel = Image.new("RGB", rgb.size, (18, 12, 30))
    return Image.composite(dunkel, rgb, _vignette(*rgb.size))


def shake(lt, staerke=3):
    """Versatz (dx, dy) in Szenen-Pixeln für die ersten 7 Frames nach einem Impact."""
    f = int(lt * FPS_FX)
    if lt < 0 or f >= 7:
        return 0, 0
    a = staerke * (1 - f / 7)
    s = 1 if f % 2 == 0 else -1
    return int(round(s * a)), int(round(-s * a * 0.5))


def _punkt(px, w, h, x, y, farbe, gross=1):
    for oy in range(gross):
        for ox in range(gross):
            xi, yi = int(x) + ox, int(y) + oy
            if 0 <= xi < w and 0 <= yi < h:
                px[xi, yi] = farbe


def effekt(szene, art, lt, seed=0, dauer=2.2):
    """Partikel-Effekt zur Zeit lt (Sekunden seit Auslöser) in die Szene malen."""
    if lt < 0 or lt > dauer:
        return szene
    s = szene.convert("RGB")
    px = s.load()
    w, h = s.size
    rnd = random.Random(seed * 7919 + hash(art) % 1000)
    if art == "konfetti":
        farben = [(255, 210, 63), (60, 180, 90), (90, 170, 255), (240, 90, 160), (255, 255, 255)]
        for _ in range(70):
            x0, vx = rnd.uniform(0, w), rnd.uniform(-25, 25)
            vy0, g = rnd.uniform(-140, -60), 160
            y = 150 + vy0 * lt + 0.5 * g * lt * lt
            x = x0 + vx * lt + 4 * math.sin(lt * 9 + x0)
            _punkt(px, w, h, x, y, rnd.choice(farben), 2 if rnd.random() < 0.4 else 1)
    elif art == "funken":
        for _ in range(48):
            ang, v = rnd.uniform(0, 2 * math.pi), rnd.uniform(40, 120)
            p = lt / 0.8
            if p > 1:
                break
            x, y = 90 + math.cos(ang) * v * lt, 120 + math.sin(ang) * v * lt + 40 * lt * lt
            farbe = (255, 240, 180) if p < 0.3 else (255, 150, 60) if p < 0.6 else (200, 60, 40)
            _punkt(px, w, h, x, y, farbe)
    elif art == "muenzen":
        for i in range(16):
            x0 = rnd.uniform(20, w - 20)
            start = i * 0.07
            t = lt - start
            if t < 0:
                continue
            y = -6 + 0.5 * 420 * t * t
            boden = rnd.uniform(240, 300)
            if y > boden:
                y = boden - abs(math.sin((t - math.sqrt(2 * (boden + 6) / 420)) * 12)) * 6 * math.exp(-t * 3)
            breite = 3 if int((lt + i) * 10) % 4 else 1          # Münze dreht sich
            for oy in range(4):
                for ox in range(breite):
                    _punkt(px, w, h, x0 + ox - breite // 2, y + oy, (255, 200, 40) if oy else (255, 245, 170))
            _punkt(px, w, h, x0 + breite // 2, y + 3, (170, 110, 20))
    elif art == "blitz":
        if lt < 0.12:                                             # kurzer heller Blitz
            s = Image.blend(s, Image.new("RGB", s.size, (255, 250, 220)), 0.55 * (1 - lt / 0.12))
            px = s.load()
        sk = 1 + int(2 * min(1, lt / 0.2))                         # Ausrufezeichen poppt auf
        for cx in (30, 150):
            for yy in range(0, 7 * sk):
                _punkt(px, w, h, cx, 30 + yy, (255, 210, 63), sk)
            _punkt(px, w, h, cx, 30 + 9 * sk, (255, 210, 63), sk)
    elif art == "hammer":
        _hammer(s, lt)
    return s


def _hammer(s, lt):
    """Pixel-Gerichtshammer rechts oben: holt aus, schlägt bei 0,12 s auf den Block, Schlaglinien, nach 1,4 s weg."""
    if lt > 1.4:
        return
    d = ImageDraw.Draw(s)
    bx, by = 150, 96                                     # Schlagblock
    d.rectangle((bx - 12, by, bx + 12, by + 5), fill=(92, 56, 30))
    d.rectangle((bx - 12, by, bx + 12, by + 1), fill=(140, 92, 52))
    oben = lt < 0.12
    if oben:                                             # ausgeholt: schräg nach oben
        d.line((bx + 14, by - 6, bx + 2, by - 26), fill=(120, 74, 40), width=2)
        d.rectangle((bx - 6, by - 34, bx + 8, by - 24), fill=(150, 95, 50))
        d.rectangle((bx - 6, by - 34, bx + 8, by - 32), fill=(196, 140, 80))
    else:                                                # aufgeschlagen: Kopf liegt auf dem Block
        d.line((bx + 4, by - 6, bx + 24, by - 9), fill=(120, 74, 40), width=2)
        d.rectangle((bx - 9, by - 11, bx + 5, by - 1), fill=(150, 95, 50))
        d.rectangle((bx - 9, by - 11, bx + 5, by - 9), fill=(196, 140, 80))
        if lt < 0.5:                                     # Schlaglinien
            for dx, dy in ((-16, -14), (-18, -4), (12, -16)):
                d.line((bx + dx, by + dy, bx + dx * 1.4, by + dy * 1.4), fill=(255, 240, 180))


def art_fuer(urteil, texte=""):
    """Welcher Effekt passt zum Urteil? Bußgeld/Euro im Text = Münzen."""
    u = (urteil or "").strip().upper()
    if u.startswith("ILLEGAL"):
        return ["hammer", "funken", "muenzen"] if ("€" in texte or "euro" in texte.lower() or "bußgeld" in texte.lower()) else ["hammer", "funken"]
    if u.startswith("LEGAL") or u.startswith("WAHR"):
        return ["hammer", "konfetti"]
    return ["hammer", "blitz"]
