"""Stil "Metro Low Poly, Flat Glow" für Fitness- und Gesundheitsvideos.

- Hintergrund: Low-Poly-Dreiecksnetz (dunkles Navy bis Violett), Dreiecke atmen leicht
- Neon-Glow: Linien und Flächen auf eigener Ebene, weichgezeichnet und additiv drübergelegt
- Athlet: flache Low-Poly-Figur mit Glow-Kontur, macht Kniebeugen (Squat-Zyklus)
"""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

B, H = 1080, 1920
CYAN = (0, 229, 255)
MAGENTA = (255, 61, 196)
NEON_GRUEN = (57, 255, 140)
NEON_ROT = (255, 64, 88)


class Netz:
    def __init__(self, seed=4, spalten=7, zeilen=12, oben=(11, 16, 38), unten=(30, 12, 62)):
        rnd = random.Random(seed)
        dx, dy = B / spalten, H / zeilen
        pkt = [[(c * dx + (rnd.uniform(-0.35, 0.35) * dx if 0 < c < spalten else 0),
                 r * dy + (rnd.uniform(-0.35, 0.35) * dy if 0 < r < zeilen else 0))
                for c in range(spalten + 1)] for r in range(zeilen + 1)]
        self.dreiecke = []
        for r in range(zeilen):
            for c in range(spalten):
                a, b_, c_, d = pkt[r][c], pkt[r][c + 1], pkt[r + 1][c], pkt[r + 1][c + 1]
                for tri in ((a, b_, d), (a, d, c_)) if (r + c) % 2 else ((a, b_, c_), (b_, d, c_)):
                    cy = sum(p[1] for p in tri) / 3 / H
                    basis = tuple(int(o + (u - o) * cy) for o, u in zip(oben, unten))
                    self.dreiecke.append((tri, basis, rnd.uniform(0, 6.28), rnd.uniform(-10, 14)))

    def bild(self, t):
        img = Image.new("RGB", (B, H))
        d = ImageDraw.Draw(img)
        for tri, basis, phase, hell in self.dreiecke:
            k = hell + 6 * math.sin(t * 0.8 + phase)
            farbe = tuple(max(0, min(255, int(v + k))) for v in basis)
            d.polygon(tri, fill=farbe)
            d.line(tri + (tri[0],), fill=tuple(min(255, v + 18) for v in farbe), width=1)
        return img


def glow(img, ebene, radius=18, staerke=2):
    """Neon-Glow: Ebene weichzeichnen und additiv auf das Bild legen (halbe Auflösung = schnell)."""
    klein = ebene.resize((B // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(radius // 2))
    weich = klein.resize((B, H), Image.BILINEAR)
    out = img
    for _ in range(staerke):
        out = ImageChops.add(out, weich)
    return ImageChops.add(out, ebene)


def _seg(p, laenge, winkel):
    return (p[0] + laenge * math.cos(winkel), p[1] + laenge * math.sin(winkel))


def _glied(d, a, b, breite, farbe):
    """Ein Körperteil als flaches Vieleck (Low-Poly-Trapez)."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
    ox, oy = math.cos(ang) * breite / 2, math.sin(ang) * breite / 2
    ox2, oy2 = ox * 0.75, oy * 0.75
    d.polygon([(a[0] + ox, a[1] + oy), (b[0] + ox2, b[1] + oy2), (b[0] - ox2, b[1] - oy2), (a[0] - ox, a[1] - oy)],
              fill=farbe)


def athlet(cx, boden, tiefe, farbe=CYAN, skala=1.0):
    """Gibt (Flächen-Ebene, Glow-Ebene) einer Figur in Kniebeuge zurück. tiefe: 0 = stehend, 1 = tief."""
    s = skala
    flaeche = Image.new("RGB", (B, H))
    leucht = Image.new("RGB", (B, H))
    df, dl = ImageDraw.Draw(flaeche), ImageDraw.Draw(leucht)
    oberschenkel, unterschenkel, rumpf = 150 * s, 150 * s, 220 * s
    knie_w = -math.pi / 2 + 0.15 + tiefe * 1.25        # Unterschenkel kippt nach vorn
    fuss = (cx + 20 * s, boden)
    knie = _seg(fuss, unterschenkel, knie_w)
    huefte = _seg(knie, oberschenkel, -math.pi / 2 - 0.15 - tiefe * 1.45 + math.pi * 0)
    huefte = (huefte[0] - tiefe * 120 * s, huefte[1])
    rumpf_w = -math.pi / 2 + tiefe * 0.55
    schulter = _seg(huefte, rumpf, rumpf_w)
    kopf = _seg(schulter, 70 * s, rumpf_w)
    hand = (schulter[0] + 150 * s, schulter[1] + 10 * s * tiefe)   # Arme nach vorn
    dunkel = tuple(int(v * 0.45) for v in farbe)
    mittel = tuple(int(v * 0.7) for v in farbe)
    for d, f1, f2, f3 in ((df, dunkel, mittel, farbe), (dl, farbe, farbe, farbe)):
        if d is dl:
            continue
        _glied(d, fuss, knie, 46 * s, f1)
        _glied(d, knie, huefte, 58 * s, f2)
        _glied(d, huefte, schulter, 86 * s, f2)
        _glied(d, schulter, hand, 34 * s, f1)
        r = 42 * s
        d.polygon([(kopf[0] + r * math.cos(k * math.pi / 3), kopf[1] + r * math.sin(k * math.pi / 3))
                   for k in range(6)], fill=f3)
        d.polygon([(fuss[0] - 30 * s, boden), (fuss[0] + 50 * s, boden), (fuss[0] + 40 * s, boden - 18 * s),
                   (fuss[0] - 20 * s, boden - 18 * s)], fill=f1)
    # Glow-Kontur: Skelettlinien
    for a, b_ in ((fuss, knie), (knie, huefte), (huefte, schulter), (schulter, hand)):
        dl.line((a, b_), fill=farbe, width=int(10 * s))
    dl.ellipse((kopf[0] - 44 * s, kopf[1] - 44 * s, kopf[0] + 44 * s, kopf[1] + 44 * s), outline=farbe,
               width=int(8 * s))
    dl.line(((cx - 260 * s, boden + 4), (cx + 280 * s, boden + 4)), fill=farbe, width=int(6 * s))  # Boden
    return flaeche, leucht
