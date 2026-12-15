"""Pixel-Art-Baukasten: Szenen in niedriger Auflösung zeichnen, dann scharf hochskalieren.

Szene: 180x320 Pixel, x6 -> 1080x1920
Text:  360x640 Pixel, x3 (Pixel-Schrift Unifont, SIL OFL)
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
    "..HH..", ".HSeH.", "..SS..", ".BBBB.", "BBBBBB", "S.BB.S",
    "..BB..", "..LL..", "..LL..", ".L..L.", ".L..L.", "KK..KK",
]
MENSCH_GEHT = [
    "..HH..", ".HSeH.", "..SS..", ".BBBB.", "BBBBBB", "S.BB.S",
    "..BB..", "..LL..", ".L..L.", "L....L", "L....L", "K....K",
]
POLIZEI = [
    ".CCCC.", "CCCCCC", ".HSeH.", "..SS..", ".PPPP.", "PPPPPP",
    "S.PP.S", "..PP..", "..LL..", ".L..L.", ".L..L.", "KK..KK",
]


_SPRITES = {}
STIMMUNG = "neutral"        # wird vom Renderer je Phase gesetzt: neutral, nachdenklich, geschockt, froh, wuetend
ZEIT = 0.0                  # aktuelle Videozeit (für Parallax-Ebenen), vom Renderer gesetzt


def _mimik(img, augen, skala, stimmung):
    """Augenbrauen und Mund je Stimmung auf das fertige HD-Sprite zeichnen (Kontur-Versatz 1 px)."""
    if stimmung == "neutral" or not augen or skala < 2:
        return img
    d = ImageDraw.Draw(img)
    dunkel, mund_rot = (35, 25, 30, 255), (120, 40, 45, 255)
    for ex, ey in augen:
        cx, cy = 1 + ex * skala + skala // 2, 1 + ey * skala + max(0, skala // 2 - 1)
        mx, my = cx - 1, 1 + (ey + 1) * skala + skala // 2
        if stimmung == "geschockt":
            d.line((cx - 1, cy - 3, cx + 1, cy - 3), fill=dunkel)
            d.rectangle((mx - 1, my - 1, mx, my + 1), fill=mund_rot)
        elif stimmung == "froh":
            d.line((cx - 1, cy - 2, cx + 1, cy - 2), fill=dunkel)
            d.point([(mx - 2, my - 1), (mx - 1, my), (mx, my), (mx + 1, my - 1)], fill=dunkel)
        elif stimmung == "wuetend":
            d.line((cx - 2, cy - 3, cx + 1, cy - 1), fill=dunkel)
            d.line((mx - 2, my, mx + 1, my), fill=mund_rot)
        elif stimmung == "nachdenklich":
            d.line((cx - 1, cy - 3, cx + 1, cy - 2), fill=dunkel)
            d.line((mx - 1, my, mx + 1, my), fill=dunkel)
    return img


def _hd(img, augen, skala):
    """HD-Pixel-Veredelung: Licht von links (Kante hell), Schatten rechts, 1-px-Kontur, Augen mit Glanzpunkt."""
    w, h = img.size
    src = img.load()
    out = img.copy()
    px = out.load()
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if c[3] == 0:
                continue
            rechts_frei = x + 1 >= w or src[x + 1, y][3] == 0
            links_frei = x == 0 or src[x - 1, y][3] == 0
            if rechts_frei and not links_frei:
                px[x, y] = tuple(int(v * 0.72) for v in c[:3]) + (255,)
            elif links_frei and not rechts_frei:
                px[x, y] = tuple(min(255, int(v * 1.12 + 8)) for v in c[:3]) + (255,)
    if skala != 1:
        out = out.resize((w * skala, h * skala), Image.NEAREST)
    a = out.getchannel("A")
    rand = a.filter(ImageFilter.MaxFilter(3))
    kontur = Image.new("RGBA", (out.width + 2, out.height + 2), (0, 0, 0, 0))
    rand_gross = Image.new("L", kontur.size, 0)
    rand_gross.paste(rand, (1, 1))
    rand_gross = rand_gross.filter(ImageFilter.MaxFilter(3))
    kontur.paste((22, 18, 30, 255), (0, 0), rand_gross)
    kontur.alpha_composite(out, (1, 1))
    d = ImageDraw.Draw(kontur)
    for ex, ey in augen:                                   # Auge: 1x2 dunkel + Glanzpunkt
        cx, cy = 1 + ex * skala + skala // 2, 1 + ey * skala + max(0, skala // 2 - 1)
        d.rectangle((cx, cy, cx, cy + 1), fill=(25, 20, 30, 255))
        if skala >= 3:
            d.point((cx, cy), fill=(255, 255, 255, 255))
    return kontur


def sprite(muster, spiegeln=False, palette=None, skala=2, stimmung=None):
    stimmung = stimmung or STIMMUNG
    key = (tuple(muster), spiegeln, tuple(sorted((palette or {}).items())), skala, stimmung)
    if key in _SPRITES:
        return _SPRITES[key]
    pal = dict(PALETTE, **(palette or {}))
    pal.setdefault("e", pal["S"])                          # "e" = Haut mit Auge
    h, w = len(muster), len(muster[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    augen = []
    for y, zeile in enumerate(muster):
        for x, c in enumerate(zeile):
            if c != ".":
                img.putpixel((x, y), pal[c] + (255,))
                if c == "e":
                    augen.append((x, y))
    try:
        img = _hd(img, augen, skala)
        img = _mimik(img, augen, skala, stimmung)
    except Exception:
        if skala != 1:
            img = img.resize((w * skala, h * skala), Image.NEAREST)
    img = img.transpose(Image.FLIP_LEFT_RIGHT) if spiegeln else img
    _SPRITES[key] = img
    return img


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
    _himmel(d, (70, 130, 220), (150, 200, 240), bis=140)  # gerasterter Himmel
    wx = int(t * 4) % 220                        # ziehende Wolken (schnellste Ebene am Himmel)
    for cx in (wx - 40, wx + 60, wx + 150):
        d.rectangle((cx, 40, cx + 26, 46), fill=(250, 250, 255))
        d.rectangle((cx + 6, 36, cx + 20, 40), fill=(250, 250, 255))
        d.rectangle((cx + 2, 46, cx + 24, 47), fill=(215, 225, 240))
    ferne(d, t, 132)                             # Parallax: ferne Skyline, langsamer als die Wolken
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


def ferne(d, t, boden, farbe=(120, 150, 190), fenster=(190, 205, 225)):
    """Ferne Skyline als Parallax-Ebene: driftet langsam (1 px/s), damit die Szene Tiefe bekommt."""
    versatz = int(t * 1.0) % 36
    x = -versatz
    i = 0
    while x < SB + 36:
        hoehe = (18, 30, 24, 38, 22, 34)[i % 6]
        breite = (14, 10, 12, 16)[i % 4]
        d.rectangle((x, boden - hoehe, x + breite, boden), fill=farbe)
        for fy in range(boden - hoehe + 4, boden - 3, 6):
            d.point((x + 3, fy), fill=fenster)
            if breite > 10:
                d.point((x + breite - 4, fy), fill=fenster)
        x += breite + 2
        i += 1


# ---------------------------------------------------------------- wiederverwendbare Bausteine
PAKET = [
    "NNNNOONNNN", "NooooooooN", "NoooOOoooN", "NoooOOoooN", "NoooOOoooN", "NoooooowwN", "NoooooowwN", "NNNNNNNNNN",
]
GESCHENK = [
    "..YY..YY..", "...YYYY...", "RRRRYYRRRR", "RRRRYYRRRR", "rrrrYYrrrr", "RRRRYYRRRR", "RRRRYYRRRR", "rrrrYYrrrr",
]
SCHLUESSEL = [".YYY......", "YY.YY.....", "Y...YYYYYY", "YY.YY..Y.Y", ".YYY...Y.Y"]
APFEL = ["..N.", ".Ng.", "RRwR", "RRRR", "rRRr", ".rr."]
ZETTEL = ["wwwww", "wGGGw", "wwwww", "wGGGw", "wwwww", "wGGww", "wwwww"]
PALETTE.update({"o": (200, 150, 95)})


def figur(s, x, fuss, muster=None, geht=False, skala=3, spiegeln=False, palette=None, t=0.0):
    """Figur mit den Füßen auf Höhe `fuss`; geht=True lässt sie laufen. Gibt (x, oberkante) zurück."""
    m = muster or MENSCH
    if geht and muster is None and int(t * 6) % 2 == 0:
        m = MENSCH_GEHT
    img = sprite(m, spiegeln=spiegeln, palette=palette, skala=skala)
    y = int(fuss - img.height)
    setze(s, img, x, y)
    return int(x), y


def setze(s, img, x, y):
    """alpha_composite, das auch außerhalb des Bildrands funktioniert."""
    s.paste(img, (int(x), int(y)), img)


def wort(d, x, y, text, fill=(255, 255, 255)):
    """Kurzes Wort direkt in der Szene (Schilder)."""
    d.fontmode = "1"
    d.text((x, y), text, font=schrift(16), fill=fill)


def blase(s, x, y, text, fill=(20, 20, 20), versatz=0):
    """Sprechblase mit kurzem Text, Spitze unten links bei (x, y)."""
    d = ImageDraw.Draw(s)
    w = int(d.textlength(text, font=schrift(16))) + 8
    x0 = int(max(2, min(SB - w - 2, x - versatz)))
    d.rectangle((x0, y - 26, x0 + w, y - 6), fill=(255, 255, 255), outline=(20, 20, 24))
    d.polygon(((x + 5, y - 6), (x + 12, y - 6), (x + 5, y)), fill=(255, 255, 255))
    wort(d, x0 + 5, y - 24, text, fill)


_BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
_HIMMEL = {}


def himmel(d, oben, unten, bis=180, ferne_ebene=True):
    """Himmel als Verlauf in 7 Farbstufen mit Bayer-Rasterung (HD-Pixel-Look) + ferne Skyline als Parallax-Ebene."""
    _himmel(d, oben, unten, bis)
    if ferne_ebene and bis >= 160:
        farbe = tuple(int(u * 0.55 + z * 0.45) for u, z in zip(unten, (60, 70, 110)))
        licht = tuple(min(255, int(c * 1.35 + 30)) for c in farbe)
        ferne(d, ZEIT, int(bis * 0.62), farbe, licht)


def _himmel(d, oben, unten, bis=180):
    ziel = getattr(d, "_image", None)
    if ziel is None:
        for y in range(0, bis):
            q = y / bis
            d.line((0, y, SB, y), fill=tuple(int(a + (b - a) * q) for a, b in zip(oben, unten)))
        return
    key = (tuple(oben), tuple(unten), bis)
    if key not in _HIMMEL:
        stufen = 6
        pal = [tuple(int(a + (b - a) * i / stufen) for a, b in zip(oben, unten)) for i in range(stufen + 1)]
        img = Image.new("RGB", (SB, bis))
        px = img.load()
        for y in range(bis):
            t = y / bis * stufen
            for x in range(SB):
                i = int(t + _BAYER[y % 4][x % 4] / 16)
                px[x, y] = pal[max(0, min(stufen, i))]
        _HIMMEL[key] = img
    ziel.paste(_HIMMEL[key], (0, 0))


def haus(d, x0, y0, x1, y1, wand, dach=(120, 60, 50), licht=(250, 230, 150)):
    d.rectangle((x0, y0, x1, y1), fill=wand)
    d.rectangle((x0 - 2, y0 - 5, x1 + 2, y0), fill=dach)
    for fy in range(y0 + 10, y1 - 34, 34):
        for fx in range(x0 + 7, x1 - 16, 24):
            d.rectangle((fx, fy, fx + 13, fy + 18), fill=licht, outline=(60, 50, 50))
            d.line((fx + 6, fy, fx + 6, fy + 18), fill=(60, 50, 50))


def schnee(s, t, anzahl=45):
    d = ImageDraw.Draw(s)
    for i in range(anzahl):
        x = (i * 53 + int(6 * ((i % 5) - 2) * t / 3)) % SB
        y = (i * 37 + int(t * (16 + i % 4 * 6))) % 306
        d.rectangle((x, y, x + i % 2, y + i % 2), fill=(255, 255, 255))


def baum(d, x, fuss, hoehe=110, breite=80):
    """Laubbaum: Stamm bei x, Krone aus Klötzen."""
    d.rectangle((x - 6, fuss - hoehe + 30, x + 6, fuss), fill=(105, 70, 45))
    d.rectangle((x - 6, fuss - hoehe + 30, x - 3, fuss), fill=(80, 52, 34))
    oy, r = fuss - hoehe, breite // 2
    for dx, dy, w, h, c in ((-r, 14, breite, 34, (58, 130, 62)), (-r + 8, 2, breite - 16, 54, (70, 150, 70)),
                            (-r + 18, -8, breite - 36, 30, (86, 168, 80)), (-r + 10, 20, 14, 6, (100, 185, 92)),
                            (6, 6, 16, 6, (110, 195, 100)), (-8, 34, 20, 6, (52, 120, 58))):
        d.rectangle((x + dx, oy + dy, x + dx + w, oy + dy + h), fill=c)


def innenraum(wand=(205, 185, 160), boden=(140, 100, 70), leiste=(110, 80, 60), grund=246):
    s = Image.new("RGBA", (SB, SH), wand + (255,))
    d = ImageDraw.Draw(s)
    heller = tuple(min(255, c + 10) for c in wand)
    for x in range(0, SB, 20):
        d.rectangle((x, 0, x + 9, grund), fill=heller)
    d.rectangle((0, grund, SB, SH), fill=boden)
    for y in range(grund + 8, SH, 14):
        d.line((0, y, SB, y), fill=tuple(int(c * 0.85) for c in boden))
    d.rectangle((0, grund - 4, SB, grund), fill=leiste)
    return s
