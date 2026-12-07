"""Pixel-Art-Baukasten: Szenen in niedriger Auflösung zeichnen, dann scharf hochskalieren.

Szene: 180x320 Pixel, x6 -> 1080x1920
Text:  360x640 Pixel, x3 (Pixel-Schrift Unifont, SIL OFL)
"""
import os

from PIL import Image, ImageDraw, ImageFont

SB, SH, SKAL = 180, 320, 6
TB, TH, TSKAL = 360, 640, 3
HIER = os.path.dirname(os.path.abspath(__file__))
_UNI = os.path.join(HIER, "..", "assets", "fonts", "unifont.otf")

PALETTE = {
    "R": (214, 48, 49), "r": (150, 30, 35), "W": (170, 220, 245), "D": (40, 40, 48), "K": (20, 20, 24),
    "G": (150, 150, 160), "Y": (255, 220, 90), "S": (240, 190, 150), "H": (90, 55, 30), "B": (60, 110, 200),
    "L": (45, 50, 70), "P": (30, 60, 140), "C": (25, 45, 110), "w": (255, 255, 255), "O": (240, 150, 40),
    "N": (120, 80, 50), "g": (90, 170, 80),
}

AUTO = [
    "........rRRRRRRRr.........",
    ".......RRWWWWRWWWWR.......",
    "......RRWWWWWRWWWWWR......",
    ".RRRRRRRRRRRRRRRRRRRRRRR..",
    "RRRRRRRRRRRRRRRRRRRRRRRRRY",
    "RRRRRRRRRRRRRRRRRRRRRRRRRR",
    "rrrDDDrrrrrrrrrrrrrDDDrrrr",
    "..DKKKD...........DKKKD...",
    "..DKGKD...........DKGKD...",
    "...DKD.............DKD....",
]
MENSCH = [
    "..HH..", ".HSSH.", "..SS..", ".BBBB.", "BBBBBB", "S.BB.S",
    "..BB..", "..LL..", "..LL..", ".L..L.", ".L..L.", "KK..KK",
]
MENSCH_GEHT = [
    "..HH..", ".HSSH.", "..SS..", ".BBBB.", "BBBBBB", "S.BB.S",
    "..BB..", "..LL..", ".L..L.", "L....L", "L....L", "K....K",
]
POLIZEI = [
    ".CCCC.", "CCCCCC", ".HSSH.", "..SS..", ".PPPP.", "PPPPPP",
    "S.PP.S", "..PP..", "..LL..", ".L..L.", ".L..L.", "KK..KK",
]


def sprite(muster, spiegeln=False, palette=None, skala=2):
    pal = dict(PALETTE, **(palette or {}))
    h, w = len(muster), len(muster[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, zeile in enumerate(muster):
        for x, c in enumerate(zeile):
            if c != ".":
                img.putpixel((x, y), pal[c] + (255,))
    if skala != 1:
        img = img.resize((w * skala, h * skala), Image.NEAREST)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if spiegeln else img


def schrift(groesse=16):
    return ImageFont.truetype(_UNI, groesse)


def pixeltext(d, xy, text, fill=(255, 255, 255), umriss=(0, 0, 0), groesse=16, fett=True):
    """Pixel-Text ohne Kantenglättung, mit 1-px-Umriss und Fake-Bold."""
    d.fontmode = "1"
    f = schrift(groesse)
    x, y = xy
    if umriss:
        for dx in (-1, 0, 1, 2):
            for dy in (-1, 0, 1):
                d.text((x + dx, y + dy), text, font=f, fill=umriss)
    d.text((x, y), text, font=f, fill=fill)
    if fett:
        d.text((x + 1, y), text, font=f, fill=fill)


def pixeltext_mitte(d, y, text, max_b=330, **kw):
    f = schrift(kw.get("groesse", 16))
    worte, zeilen, z = text.split(), [], ""
    for w in worte:
        probe = (z + " " + w).strip()
        if d.textlength(probe, font=f) + 2 <= max_b:
            z = probe
        else:
            zeilen.append(z)
            z = w
    zeilen.append(z)
    for i, zl in enumerate(zeilen):
        w = d.textlength(zl, font=f) + 1
        pixeltext(d, ((TB - w) / 2, y + i * (f.size + 4)), zl, **kw)
    return y + len(zeilen) * (f.size + 4)


def hoch(szene, text=None):
    """Szene (180x320) und Textebene (360x640) scharf auf 1080x1920 bringen."""
    img = szene.convert("RGB").resize((SB * SKAL, SH * SKAL), Image.NEAREST)
    if text is not None:
        t = text.resize((TB * TSKAL, TH * TSKAL), Image.NEAREST)
        img.paste(t, (0, 0), t)
    return img


def strasse(baeckerei=True, t=0.0):
    """Straßenszene: Himmel, Häuser, Bäckerei, Gehweg, Fahrbahn."""
    s = Image.new("RGBA", (SB, SH), (0, 0, 0, 255))
    d = ImageDraw.Draw(s)
    for y in range(0, 140):                      # Himmel-Verlauf
        c = (90 + y // 3, 150 + y // 4, 230)
        d.line((0, y, SB, y), fill=c)
    wx = int(t * 3) % 220                        # ziehende Wolke
    for cx in (wx - 40, wx + 60):
        d.rectangle((cx, 40, cx + 26, 46), fill=(250, 250, 255))
        d.rectangle((cx + 6, 36, cx + 20, 40), fill=(250, 250, 255))
    # Häuser
    d.rectangle((0, 110, 52, 232), fill=(200, 140, 110))
    d.rectangle((128, 96, 180, 232), fill=(150, 170, 190))
    for hx, fy in ((6, 122), (30, 122), (6, 162), (30, 162), (136, 108), (158, 108), (136, 150), (158, 150)):
        d.rectangle((hx, fy, hx + 14, fy + 20), fill=(250, 230, 150))
        d.rectangle((hx, fy, hx + 14, fy + 20), outline=(60, 50, 50))
    if baeckerei:
        d.rectangle((52, 118, 128, 232), fill=(245, 225, 190))
        for i in range(0, 76, 8):                # Markise rot-weiß
            d.rectangle((52 + i, 162, 56 + i, 174), fill=(214, 48, 49))
            d.rectangle((56 + i, 162, 60 + i, 174), fill=(255, 255, 255))
        d.rectangle((58, 128, 122, 146), fill=(120, 70, 40))
        d.fontmode = "1"
        d.text((62, 129), "BÄCKER", font=schrift(16), fill=(255, 220, 120))
        d.rectangle((58, 180, 92, 228), fill=(170, 220, 245))   # Schaufenster
        d.rectangle((58, 180, 92, 228), outline=(80, 60, 40))
        for bx in (62, 72, 82):                                   # Brötchen
            d.ellipse((bx, 216, bx + 7, 223), fill=(210, 150, 70))
        d.rectangle((100, 184, 120, 232), fill=(110, 70, 40))     # Tür
        d.point((116, 208), fill=(255, 220, 90))
    d.rectangle((0, 232, SB, 262), fill=(185, 185, 190))          # Gehweg
    for x in range(0, SB, 14):
        d.line((x, 232, x, 262), fill=(160, 160, 168))
    d.rectangle((0, 262, SB, 266), fill=(120, 120, 128))          # Bordstein
    d.rectangle((0, 266, SB, 306), fill=(70, 72, 80))             # Fahrbahn
    for x in range(0, SB, 24):
        d.rectangle((x + 4, 285, x + 16, 287), fill=(240, 240, 240))
    d.rectangle((0, 306, SB, SH), fill=(30, 32, 40))
    return s
