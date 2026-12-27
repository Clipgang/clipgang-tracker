"""FITWISE (gymfakten) – 3D-Renderer: Low-Poly-Coach in 3D-Kulissen, Bilder, animierte Statistiken, Loops.

Bausteine (alles vorgerendert in shorts/assets/fitwise, Quellen in shorts/branding/fitwise3d):
  coach/<anim>/NN.webp   3D-Coach, 15 Animationen à 32 Frames (idle, winken, zeigen, nachdenken, jubeln, kniebeuge,
                         kniebeuge_falsch, liegestuetz, plank, ausfallschritt, hampelmann, dehnen, vorbeugen, gehen, atmen)
  kulissen/<name>.jpg    studio, gym, park, schlafzimmer, kueche (gleiche Kamera wie der Coach)
  icons/<name>.webp      eigene 3D-Icons (Hafer, Apfel, Wasser, Herz, Mond, Uhr, Hantel ...)

Szenen: hook, abstimmung, stempel | zahl | ergebnis, uebung, punkt (eine Karte je Punkt, Icon oder Foto),
statistik (balken | ring | vergleich), studie, ende (Frage + Teaser auf das nächste Video).
Open Loop sichtbar: Chip oben ("Gleich: …") bis zur Auflösung. Alte Aufträge laufen unverändert, bekommen aber
automatisch Kulisse, Coach und passende Icons. Fällt etwas aus, rendert gymfakten_alt.py.

Optionale Auftragsfelder:
  kulisse: studio|gym|park|schlafzimmer|kueche (sonst nach Thema)
  coach: {"hook": "hampelmann", "punkt": "gehen", ...}  Animation je Szenentyp
  uebung: {"animation": "kniebeuge", "titel": "Kniebeuge richtig", "checks": ["Rücken gerade", ...], "wdh": 10}
  statistik: {"art": "balken"|"ring"|"vergleich", "titel": "...", "werte": [{"label": "...", "wert": 7000,
              "einheit": "Schritte"}], "quelle": "...", "nach_punkt": 1}
  bilder: ["haferflocken", "foto:porridge bowl", null]  je Punkt ein Icon-Name oder Foto-Suchbegriff
  loops: {"chip": "Gleich: der Fehler, den fast alle machen", "chip_bis": "punkt:2"}
  teaser: "Morgen: warum Dehnen vorm Training nichts bringt"
  sprechen.uebung / sprechen.statistik: Sprechtext dieser Szenen

Aufruf: python -m shorts.kanaele.gymfakten auftrag.json ausgabe.mp4
"""
import json
import math
import os
import random
import re
import sys
import tempfile
import zlib

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from shorts.engine import audio
from shorts.engine.video import (B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic, font, pille,
                                 skaliert_einfuegen, text_mitte)
from shorts.kanaele.gymfakten_alt import (_format, _mit_einheit, _pille, _richtig, _sprechtexte as _alt_texte,
                                          _titel, _zahl_text)

HIER = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HIER, "..", "assets", "fitwise")
LIME = (0, 229, 255)
ROT = (255, 64, 88)
GRUEN = (57, 255, 140)
GELB = (255, 210, 63)
UNTEN_MAX = 880          # bis hier darf Bildtext reichen; ab 890 laufen die Untertitel (dopamin ut_y 905)
T = {"hook": 2.4, "abstimmung": 2.6, "stempel": 2.0, "zahl": 3.0, "ergebnis": 2.8, "punkt": 3.2, "studie": 3.4,
     "ende": 3.2, "uebung": 5.0, "statistik": 4.4}
FALSCH_DAUER = 2.6
ZYKLUS = {"idle": 2.4, "winken": 1.2, "zeigen": 2.0, "nachdenken": 3.0, "jubeln": 0.9, "kniebeuge": 2.0,
          "kniebeuge_falsch": 2.0, "liegestuetz_falsch": 1.8, "liegestuetz": 1.8, "plank": 3.0, "ausfallschritt": 2.2, "ausfallschritt_falsch": 2.2, "hampelmann": 1.0,
          "dehnen": 3.2, "vorbeugen": 3.0, "gehen": 1.1, "atmen": 4.0}

# Thema -> Kulisse / Icon (Wortanfänge, klein)
KULISSE_WOERTER = [
    ("schlafzimmer", ("schlaf", "einschlaf", "müde", "nacht", "abend", "bett", "aufwach", "wecker")),
    ("kueche", ("frühstück", "essen", "eiweiß", "protein", "ernähr", "kalorie", "zucker", "koch", "rezept", "snack",
                "hafer", "obst", "gemüse", "kreatin", "wasser", "trink", "kaffee", "mahlzeit", "vitamin")),
    ("park", ("schritt", "gehen", "spazier", "lauf", "jogg", "herz", "draußen", "frische luft", "zügig", "ausdauer",
              "atem", "stress")),
    ("gym", ("training", "kraft", "muskel", "kniebeuge", "liegestütz", "übung", "gym", "hantel", "satz", "wiederhol",
             "verletz", "aufwärm", "dehn")),
]
ICON_WOERTER = [
    ("haferflocken", ("hafer", "müsli", "porridge", "frühstück", "vollkorn")), ("apfel", ("apfel", "obst", "beere")),
    ("banane", ("banane",)), ("shake", ("protein", "eiweiß", "shake")), ("ei", ("ei ", "eier ")),
    ("wasser", ("wasser", "trink", "durst", "glas")), ("joghurt", ("joghurt", "milch", "quark")),
    ("kaffee", ("kaffee", "koffein", "espresso")), ("zucker", ("zucker", "süß")), ("nuesse", ("nüsse", "nuss", "mandel")),
    ("brokkoli", ("gemüse", "brokkoli", "salat")), ("karotte", ("karotte", "möhre")),
    ("steak", ("fleisch", "steak", "hähnchen", "fisch")), ("dose", ("kreatin", "supplement", "pulver", "präparat")),
    ("mond", ("schlaf", "einschlaf", "nacht", "abend")), ("bett", ("bett", "liegen")),
    ("handy", ("handy", "bildschirm", "display", "scroll", "app", "liste", "notier", "aufschreib", "to-do")),
    ("uhr", ("minute", "sekunde", "zeit", "uhr", "morgens", "täglich", "pause", "stunde")),
    ("waage", ("abnehm", "kilo", "waage", "körperfett", "gewicht verlier")),
    ("schuh", ("schritt", "geh", "lauf", "jogg", "spazier", "zügig")), ("treppe", ("treppe", "stufe", "aufzug")),
    ("herz", ("herz", "puls", "blutdruck", "kreislauf")), ("gehirn", ("gehirn", "kopf", "konzentr", "stress", "gedächt", "denk", "atem", "atm")),
    ("flamme", ("kalorie", "verbrenn", "fett", "stoffwechsel")), ("blitz", ("energie", "power", "schnell", "explosiv")),
    ("thermometer", ("kalt", "kälte", "warm", "temperatur", "fieber")), ("stuhl", ("sitz", "stuhl", "büro", "schreibtisch")),
    ("hantel", ("hantel", "gewicht", "kraft", "muskel", "training", "satz", "wiederhol", "kniebeuge", "liegestütz")),
    ("kettlebell", ("kettlebell", "schwung")), ("bett", ("erhol", "regener")),
]


# ---------------------------------------------------------------------------------------------- Assets
_CACHE = {}


def _meta():
    if "meta" not in _CACHE:
        with open(os.path.join(ASSETS, "coach", "meta.json"), encoding="utf-8") as f:
            _CACHE["meta"] = json.load(f)
    return _CACHE["meta"]


def _coach_frame(anim, i, skala):
    key = ("c", anim, i, round(skala, 3))
    if key not in _CACHE:
        im = Image.open(os.path.join(ASSETS, "coach", anim, f"{i:02d}.webp")).convert("RGBA")
        if abs(skala - 1) > 0.01:
            im = im.resize((max(1, int(im.width * skala)), max(1, int(im.height * skala))), Image.BILINEAR)
        _CACHE[key] = im
    return _CACHE[key]


def _coach(img, anim, t, ax, ay, groesse=1.0, rot_blink=False):
    """Coach-Animation einsetzen. groesse 1.0 = 'normal' (~730 px hoch), ax/ay = Bodenpunkt unter dem Coach."""
    m = _meta()
    if anim not in m["anims"]:
        anim = "idle"
    info = m["anims"][anim]
    n = info["frames"]
    skala = groesse / m["skala_render"]
    pos = (t / ZYKLUS.get(anim, 2.0)) % 1.0 * n
    i0 = int(pos) % n
    fr = _coach_frame(anim, i0, skala)
    w = pos - int(pos)
    if ZYKLUS.get(anim, 2.0) > 1.6 and w > 0.15:          # langsame Zyklen weich überblenden
        fr = Image.blend(fr, _coach_frame(anim, (i0 + 1) % n, skala), w)
    x = int(ax - info["anker"][0] * skala)
    y = int(ay - info["anker"][1] * skala)
    img.paste(fr, (x, y), fr)


def _icon(name, groesse):
    key = ("i", name, groesse)
    if key not in _CACHE:
        p = os.path.join(ASSETS, "icons", name + ".webp")
        if not os.path.exists(p):
            _CACHE[key] = None
        else:
            im = Image.open(p).convert("RGBA")
            im.thumbnail((groesse, groesse), Image.LANCZOS)
            _CACHE[key] = im
    return _CACHE[key]


def _glow(icon, farbe=LIME, r=18):
    """Weicher Leuchtrand hinter einem Icon (einmal gerechnet, gecacht)."""
    key = ("g", id(icon), farbe)
    if key not in _CACHE:
        pad = r * 2
        a = Image.new("L", (icon.width + 2 * pad, icon.height + 2 * pad), 0)
        a.paste(icon.getchannel("A"), (pad, pad))
        a = a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * 1.6)))
        g = Image.new("RGBA", a.size, farbe + (0,))
        g.putalpha(a)
        g.alpha_composite(icon, (pad, pad))
        _CACHE[key] = g
    return _CACHE[key]


def _kulisse(name):
    key = ("k", name)
    if key not in _CACHE:
        p = os.path.join(ASSETS, "kulissen", name + ".jpg")
        if not os.path.exists(p):
            p = os.path.join(ASSETS, "kulissen", "studio.jpg")
        bild = Image.open(p).convert("RGB")
        gross = bild.resize((int(B * 1.05), int(H * 1.05)), Image.BICUBIC)
        # Lesefassung: oben abgedunkelt (Text), unten frei (Coach)
        verlauf = Image.new("L", (1, H))
        for y in range(H):
            verlauf.putpixel((0, y), int(185 * (1 - clamp((y - 820) / 360)) if y > 820 else 185))
        dunkel = Image.composite(Image.new("RGB", bild.size, (8, 8, 24)), bild, verlauf.resize((B, H)))
        dunkel = dunkel.resize(gross.size, Image.BICUBIC)
        leicht = Image.composite(Image.new("RGB", bild.size, (8, 8, 24)), bild,
                                 verlauf.point(lambda v: int(v * 0.55)).resize((B, H)))
        _CACHE[key] = {"normal": leicht.resize(gross.size, Image.BICUBIC), "dunkel": dunkel}
    return _CACHE[key]


def _hintergrund(name, t, dauer, dunkel=False):
    k = _kulisse(name)["dunkel" if dunkel else "normal"]
    dx = int((k.width - B) * (0.5 + 0.5 * math.sin(t / max(dauer, 1) * math.pi - math.pi / 2)))
    dy = int((k.height - H) * 0.6)
    return k.crop((dx, dy, dx + B, dy + H))


def _treffer(text, woerter):
    """Zählt Wortanfänge (\bstamm), damit z. B. 'Weihnachtsmarkt' nicht als 'nacht' zählt."""
    return sum(len(re.findall(r"(?<![a-zäöüß])" + re.escape(w), text)) for w in woerter)


def _thema_kulisse(a):
    if a.get("kulisse"):
        return a["kulisse"]
    if a.get("uebung"):
        return "gym"
    text = " ".join([str(a.get(k, "")) for k in ("frage", "behauptung", "hook", "reihe")] + list(a.get("punkte", [])))
    z = a.get("zahl") or {}
    text = (text + " " + str(z.get("label", "")) + " " + str(z.get("einheit", ""))).lower()
    beste, punkte = "studio", 0
    for name, woerter in KULISSE_WOERTER:
        n = _treffer(text, woerter)
        if n > punkte:
            beste, punkte = name, n
    return beste


def _icon_fuer(text, ausser=()):
    t = " " + text.lower() + " "
    beste, punkte = None, 0
    for name, woerter in ICON_WOERTER:
        if name in ausser:
            continue
        n = _treffer(t, woerter)
        if n > punkte:
            beste, punkte = name, n
    return beste


# ---------------------------------------------------------------------------------------------- Effekte
class Partikel:
    def __init__(self, art, t0, seed, n=70, cx=B / 2, cy=760):
        r = random.Random(seed)
        self.art, self.t0 = art, t0
        farben = [LIME, GELB, (255, 61, 196), GRUEN, (255, 255, 255)] if art == "konfetti" else \
            [(255, 230, 120), (255, 255, 255), LIME] if art == "funken" else [ROT, (255, 140, 140)]
        self.p = []
        for _ in range(n):
            a = r.uniform(0, 2 * math.pi)
            v = r.uniform(400, 1300) if art == "konfetti" else r.uniform(250, 800)
            self.p.append((cx, cy, math.cos(a) * v, math.sin(a) * v - (600 if art == "konfetti" else 200),
                           r.choice(farben), r.uniform(8, 18), r.uniform(0, 6)))

    def zeichne(self, d, t):
        dt = t - self.t0
        if dt < 0 or dt > 1.6:
            return
        g = 1500 if self.art == "konfetti" else 900
        al = int(255 * (1 - clamp((dt - 0.9) / 0.7)))
        for x, y, vx, vy, f, s, ph in self.p:
            px, py = x + vx * dt * 0.75, y + vy * dt * 0.75 + 0.5 * g * dt * dt
            if self.art == "konfetti":
                w = s * (0.4 + 0.6 * abs(math.sin(ph + dt * 9)))
                d.rectangle((px - w / 2, py - s / 3, px + w / 2, py + s / 3), fill=f + (al,))
            else:
                d.ellipse((px - s / 3, py - s / 3, px + s / 3, py + s / 3), fill=f + (al,))


def _staub(d, t, seed=3, n=22, farbe=(255, 255, 255)):
    """Schwebende Lichtpunkte vor der Kulisse (immer etwas Bewegung)."""
    r = random.Random(seed)
    for _ in range(n):
        x0, y0, v, s, ph = r.uniform(0, B), r.uniform(0, H), r.uniform(18, 60), r.uniform(2, 6), r.uniform(0, 6)
        y = (y0 - v * t) % H
        x = x0 + 18 * math.sin(t * 0.7 + ph)
        al = int(70 + 60 * math.sin(t * 2 + ph))
        d.ellipse((x - s, y - s, x + s, y + s), fill=farbe + (max(0, al),))


def _shake(img, lt, staerke=16):
    if lt < 0 or lt > 0.35:
        return img
    k = math.exp(-lt * 10)
    return ImageChops.offset(img, int(staerke * k * math.sin(lt * 80)), int(staerke * 0.6 * k * math.cos(lt * 63)))


def _blitz(img, lt, farbe):
    if 0 <= lt < 0.22:
        return Image.blend(img, Image.new("RGB", img.size, farbe), 0.45 * (1 - lt / 0.22))
    return img


def _sfx(spur, name, zeit, gain=0.8, fallback=None):
    try:
        k = audio.sfx(name)
        if k:
            spur.setze(max(0.0, zeit - k[1]), k[0], gain)
            return
    except Exception:
        pass
    if fallback is not None:
        spur.setze(max(0.0, zeit), fallback(), gain)


# ---------------------------------------------------------------------------------------------- Zeichnen
def _umbruch(d, text, f, max_b):
    zeilen, z = [], ""
    for w in text.split():
        probe = (z + " " + w).strip()
        if d.textlength(probe, font=f) <= max_b:
            z = probe
        else:
            if z:
                zeilen.append(z)
            z = w
    if z:
        zeilen.append(z)
    return zeilen


def _passend(d, text, max_b, max_zeilen, start=72, minimum=40, gewicht="black"):
    g = start
    while g > minimum:
        f = font(gewicht, g)
        z = _umbruch(d, text, f, max_b)
        if len(z) <= max_zeilen and all(d.textlength(x, font=f) <= max_b for x in z):
            return f, z
        g -= 4
    f = font(gewicht, minimum)
    return f, _umbruch(d, text, f, max_b)


def _karte(d, box, farbe=LIME, al=215):
    d.rounded_rectangle(box, radius=36, fill=(14, 12, 34, al), outline=farbe + (255,), width=4)


def _kopf(d, t, a, chip, chip_an):
    f = font("black", 40)
    txt = "FITWISE"
    w = d.textlength(txt, font=f)
    x = B / 2 - w / 2
    d.rounded_rectangle((x - 78, 166, x - 30, 176), radius=4, fill=LIME)
    d.rounded_rectangle((x - 84, 154, x - 72, 188), radius=4, fill=LIME)
    d.rounded_rectangle((x - 36, 154, x - 24, 188), radius=4, fill=LIME)
    d.text((x, 148), txt, font=f, fill=LIME, stroke_width=3, stroke_fill=(0, 0, 0))
    if a.get("tag"):                                       # 30-Tage-Challenge: "TAG 4/30" + Fortschritt
        tg = f"TAG {a['tag']}/{a.get('tage', 30)}"
        ft = font("black", 34)
        w2 = d.textlength(tg, font=ft)
        d.rounded_rectangle((900 - w2 / 2 - 22, 146, 900 + w2 / 2 + 22, 196), radius=25, fill=(255, 61, 196, 240))
        d.text((900 - w2 / 2, 151), tg, font=ft, fill=(255, 255, 255))
        anteil = min(1, int(a["tag"]) / int(a.get("tage", 30)))
        d.rounded_rectangle((790, 204, 1010, 214), radius=5, fill=(40, 40, 70, 220))
        d.rounded_rectangle((790, 204, 790 + 220 * anteil, 214), radius=5, fill=(255, 61, 196, 255))
    if chip and chip_an > 0:
        al = int(255 * chip_an)
        fc = font("bold", 34)
        tw = d.textlength(chip, font=fc)
        while tw > 820 and fc.size > 24:
            fc = font("bold", fc.size - 2)
            tw = d.textlength(chip, font=fc)
        x0 = B / 2 - tw / 2 - 30
        d.rounded_rectangle((x0 - 18, 214, B / 2 + tw / 2 + 30, 268), radius=27, fill=(255, 210, 63, int(al * 0.95)))
        puls = 6 + 3 * math.sin(t * 8)
        d.ellipse((x0 + 4 - puls, 241 - puls, x0 + 4 + puls, 241 + puls), fill=(230, 40, 70, al))
        d.text((x0 + 22, 220), chip, font=fc, fill=(20, 16, 40, al))


def _punkt_karte(img, d, a, idx, lt, n, bild):
    """Ein Punkt als eigene Karte: Fortschritt oben, Bild/Icon, Text. Gleitet von rechts herein."""
    rein = ease_out_cubic(clamp(lt / 0.32))
    dx = int(220 * (1 - rein))
    # Fortschritt 1-2-3
    for j in range(n):
        cx = B / 2 + (j - (n - 1) / 2) * 90
        aktiv = j == idx
        r_ = 30 if aktiv else 22
        d.ellipse((cx - r_, 322 - r_, cx + r_, 322 + r_), fill=(LIME if j <= idx else (60, 60, 90)) + (255,))
        fz = font("black", 34 if aktiv else 26)
        d.text((cx - d.textlength(str(j + 1), font=fz) / 2, 322 - fz.size * 0.62), str(j + 1), font=fz,
               fill=(10, 10, 20))
    text = a["punkte"][idx]
    # Platz bis UNTEN_MAX (darunter laufen die Untertitel): Schrift notfalls kleiner, damit sich nichts überdeckt
    platz = UNTEN_MAX - 40 - ((380 + bild.height + 34) if bild is not None else 470)
    start = 64
    while True:
        f, zeilen = _passend(d, text, 800, 3, start=start, minimum=34)
        if len(zeilen) * f.size * 1.18 <= platz or start <= 36:
            break
        start -= 4
    h_text = len(zeilen) * f.size * 1.18
    y_bild = 380
    if bild is not None:
        oben = 380
        bh = bild.height
        y_text = oben + bh + 34
    else:
        y_text = 470
    unten = y_text + h_text + 40
    _karte(d, (90 + dx, 368, 990 + dx, max(unten, 600)), al=int(200 * rein))
    if bild is not None:
        p = ease_out_back(clamp((lt - 0.12) / 0.4))
        bob = 8 * math.sin(lt * 3)
        skaliert_einfuegen(img, bild, B / 2 + dx, y_bild + bild.height / 2 + bob, max(0.01, p))
        d = ImageDraw.Draw(img, "RGBA")
    al = int(255 * clamp((lt - 0.15) / 0.25))
    for zi, zl in enumerate(zeilen):
        w = d.textlength(zl, font=f)
        d.text((B / 2 - w / 2 + dx, y_text + zi * f.size * 1.18), zl, font=f, fill=(255, 255, 255, al),
               stroke_width=4, stroke_fill=(0, 0, 0, al))
    return d


def _foto_karte(pfad, max_b=640, max_h=380):
    key = ("f", pfad)
    if key not in _CACHE:
        im = Image.open(pfad).convert("RGB")
        s = max(max_b / im.width, max_h / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        l, o = (im.width - max_b) // 2, (im.height - max_h) // 2
        im = im.crop((l, o, l + max_b, o + max_h))
        rahmen = Image.new("RGBA", (max_b + 20, max_h + 20), (0, 0, 0, 0))
        m = Image.new("L", rahmen.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, rahmen.width - 1, rahmen.height - 1), radius=34, fill=255)
        weiss = Image.new("RGBA", rahmen.size, (255, 255, 255, 255))
        rahmen.paste(weiss, (0, 0), m)
        mi = Image.new("L", im.size, 0)
        ImageDraw.Draw(mi).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=26, fill=255)
        rahmen.paste(im, (10, 10), mi)
        _CACHE[key] = rahmen.rotate(-2.5, expand=True, resample=Image.BICUBIC)
    return _CACHE[key]


def _statistik(img, d, s, lt):
    art = s.get("art", "balken")
    werte = s.get("werte", [])[:4]
    f_t, z_t = _passend(d, s.get("titel", ""), 900, 2, start=60, minimum=40)
    y = 300
    for zl in z_t:
        d.text((B / 2 - d.textlength(zl, font=f_t) / 2, y), zl, font=f_t, fill=(255, 255, 255), stroke_width=4,
               stroke_fill=(0, 0, 0))
        y += f_t.size * 1.15
    y0 = y + 30
    farben = [LIME, (255, 61, 196), GELB, GRUEN]
    if art == "ring" and werte:
        w = werte[0]
        p = ease_out_cubic(clamp((lt - 0.3) / 1.4))
        cx, cy, r_ = B / 2, y0 + 230, 200
        d.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), outline=(60, 60, 90, 255), width=34)
        d.arc((cx - r_, cy - r_, cx + r_, cy + r_), -90, -90 + 360 * min(1, w["wert"] / 100) * p, fill=LIME + (255,),
              width=34)
        txt = _zahl_text(round(w["wert"] * p)) + "%"
        fz = font("black", 120)
        d.text((cx - d.textlength(txt, font=fz) / 2, cy - 78), txt, font=fz, fill=(255, 255, 255), stroke_width=5,
               stroke_fill=(0, 0, 0))
        fl, zl = _passend(d, w.get("label", ""), 860, 2, start=50, minimum=34, gewicht="bold")
        for i, z in enumerate(zl):
            d.text((cx - d.textlength(z, font=fl) / 2, cy + r_ + 34 + i * fl.size * 1.15), z, font=fl,
                   fill=(255, 255, 255, int(255 * clamp((lt - 1.2) / 0.3))), stroke_width=3, stroke_fill=(0, 0, 0))
    elif art == "vergleich" and len(werte) >= 2:
        for j, w in enumerate(werte[:2]):
            p = ease_out_cubic(clamp((lt - 0.3 - j * 0.6) / 1.0))
            cx = B / 2 + (-230 if j == 0 else 230)
            ziel = _mit_einheit(w["wert"], "")
            akt = _zahl_text(int(round(w["wert"] * p)) if float(w["wert"]).is_integer() else round(w["wert"] * p, 1))
            g = 120
            while d.textlength(ziel, font=font("black", g)) > 420 and g > 56:
                g -= 8
            fz = font("black", g)
            d.rounded_rectangle((cx - 220, y0 + 20, cx + 220, y0 + 470), radius=36,
                                fill=(14, 12, 34, 215), outline=farbe_v(j) + (255,), width=5)
            d.text((cx - d.textlength(akt, font=fz) / 2, y0 + 110), akt, font=fz, fill=farbe_v(j), stroke_width=5,
                   stroke_fill=(0, 0, 0))
            fe = font("bold", 40)
            d.text((cx - d.textlength(w.get("einheit", ""), font=fe) / 2, y0 + 120 + g), w.get("einheit", ""), font=fe,
                   fill=(230, 230, 240))
            fl, zl = _passend(d, w.get("label", ""), 400, 3, start=44, minimum=30, gewicht="bold")
            for i, z in enumerate(zl):
                d.text((cx - d.textlength(z, font=fl) / 2, y0 + 260 + g * 0.3 + i * fl.size * 1.15), z, font=fl,
                       fill=(255, 255, 255))
        fv = font("black", 70)
        puls = 1 + 0.1 * math.sin(lt * 8)
        d.ellipse((B / 2 - 56 * puls, y0 + 190 - 56 * puls, B / 2 + 56 * puls, y0 + 190 + 56 * puls), fill=GELB + (255,))
        d.text((B / 2 - d.textlength("VS", font=fv) / 2, y0 + 150), "VS", font=fv, fill=(20, 16, 40))
    else:                                                              # Balken (horizontal)
        mx = max((w["wert"] for w in werte), default=1) or 1
        for j, w in enumerate(werte):
            p = ease_out_cubic(clamp((lt - 0.25 - j * 0.35) / 0.9))
            yy = y0 + 10 + j * (150 if len(werte) < 4 else 125)
            fl = font("bold", 46)
            lab = w.get("label", "")
            while d.textlength(lab, font=fl) > 860 and fl.size > 26:
                fl = font("bold", fl.size - 2)
            d.text((100, yy), lab, font=fl, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
            bl = 620 * (w["wert"] / mx) * p
            d.rounded_rectangle((100, yy + 58, 100 + 620, yy + 122), radius=32, fill=(50, 50, 80, 200))
            if bl > 10:
                d.rounded_rectangle((100, yy + 58, 100 + max(bl, 64), yy + 122), radius=32, fill=farben[j % 4] + (255,))
            wert = w["wert"] * p
            txt = _zahl_text(int(round(wert)) if float(w["wert"]).is_integer() else round(wert, 1))
            if w.get("einheit"):
                txt += " " + w["einheit"]
            fz = font("black", 54)
            d.text((100 + max(bl, 64) + 18, yy + 60), txt, font=fz, fill=(255, 255, 255), stroke_width=4,
                   stroke_fill=(0, 0, 0))
    if s.get("quelle"):
        y_q = {"vergleich": y0 + 490, "ring": y0 + 560}.get(art, y0 + 10 + len(werte) * (150 if len(werte) < 4 else 125) + 10)
        fq = font("bold", 28)
        q = "Quelle: " + s["quelle"]
        while d.textlength(q, font=fq) > 900 and fq.size > 20:
            fq = font("bold", fq.size - 2)
        d.text((B / 2 - d.textlength(q, font=fq) / 2, min(y_q, 860)), q, font=fq, fill=(200, 200, 215), stroke_width=2,
               stroke_fill=(0, 0, 0))


def farbe_v(j):
    return (255, 90, 110) if j == 0 else GRUEN


# ---------------------------------------------------------------------------------------------- Ablauf
def _plan(a):
    f = _format(a)
    plan = [("hook", T["hook"], None)]
    if f == "zahl":
        plan.append(("zahl", T["zahl"], None))
    elif f == "rechnung":
        plan += [("abstimmung", T["abstimmung"], None), ("ergebnis", T["ergebnis"], None)]
    elif f != "erklaert":
        plan += [("abstimmung", T["abstimmung"], None), ("stempel", T["stempel"], None)]
    if a.get("uebung"):
        plan.append(("uebung", T["uebung"] + (FALSCH_DAUER if a["uebung"].get("falsch") else 0), None))
    stat = a.get("statistik")
    nach = int(stat.get("nach_punkt", 1)) if stat else -1
    punkte = a["punkte"][:4]
    for i in range(len(punkte)):
        plan.append(("punkt", T["punkt"], i))
        if stat and i + 1 == nach:
            plan.append(("statistik", T["statistik"], None))
    if stat and nach >= len(punkte):
        plan.append(("statistik", T["statistik"], None))
    if a.get("studie"):
        plan.append(("studie", T["studie"], None))
    plan.append(("ende", T["ende"], None))
    return plan


def sprechtexte(a, plan=None):
    """Sprechtexte je Szene (gleiche Logik wie bisher, plus uebung/statistik aus 'sprechen')."""
    plan = plan or _plan(a)
    alt_plan = [p for p in plan if p[0] not in ("uebung", "statistik")]
    alt = iter(_alt_texte(a, alt_plan))
    sp = a.get("sprechen", {})
    out = []
    for typ, _, idx in plan:
        if typ in ("uebung", "statistik"):
            out.append(sp.get(typ) or None)
        else:
            out.append(next(alt))
    if sp.get("teaser") and out:
        out[-1] = (out[-1] or "").rstrip() + " " + sp["teaser"]
    return out


def _coach_anim(a, typ, idx):
    eigen = (a.get("coach") or {}).get(typ)
    if eigen:
        return eigen
    ueb = (a.get("uebung") or {}).get("animation")
    if typ == "hook":
        return ueb or "winken"
    if typ == "abstimmung":
        return "nachdenken"
    if typ in ("stempel", "ergebnis", "zahl"):
        return "zeigen" if str(a.get("urteil", "")).lower() == "mythos" else "jubeln"
    if typ == "uebung":
        return ueb or "kniebeuge"
    if typ == "punkt":
        if ueb:
            return ueb
        k = _thema_kulisse(a)
        if k == "park":
            return "gehen"
        if k == "schlafzimmer":
            return "atmen"
        return ("zeigen", "idle", "zeigen", "idle")[idx % 4]
    if typ == "statistik":
        return "jubeln"
    if typ == "studie":
        return "nachdenken"
    return "winken"


def _bilder(a, nachweise):
    """Je Punkt ein Bild: Icon-Name, 'foto:suchbegriff' (Wikimedia/Pexels, Nachweis in die Beschreibung) oder auto."""
    vorgabe = a.get("bilder") or []
    out, benutzt = [], []
    for i, p in enumerate(a["punkte"][:4]):
        v = vorgabe[i] if i < len(vorgabe) else None
        bild = None
        if isinstance(v, str) and v.startswith("foto:"):
            try:
                from shorts.engine import quellen
                pfad, nachweis = quellen.bild(v[5:].strip())
                if pfad:
                    bild = _foto_karte(pfad)
                    if nachweis and nachweis not in nachweise:
                        nachweise.append(nachweis)
            except Exception as e:
                print("Foto fehlgeschlagen:", e)
            v = None
        if bild is None:
            name = v if isinstance(v, str) else _icon_fuer(p + " " + (a.get("sprechen", {}).get("punkte") or [""] * 9)[i],
                                                         ausser=benutzt[-1:])
            if name:
                ic = _icon(name, 210)
                if ic is not None:
                    bild = _glow(ic)
                    benutzt.append(name)
        out.append(bild)
    return out


def _chip_ende(a, plan, starts):
    lo = a.get("loops") or {}
    if not lo.get("chip"):
        return None, None
    bis = lo.get("chip_bis")
    letzter = max((i for i, p in enumerate(plan) if p[0] == "punkt"), default=len(plan) - 2)
    ziel = letzter
    if isinstance(bis, str) and ":" in bis:
        typ, n = bis.split(":", 1)
        for i, p in enumerate(plan):
            if p[0] == typ and str(p[2]) == n.strip():
                ziel = i
    elif isinstance(bis, str):
        ziel = next((i for i, p in enumerate(plan) if p[0] == bis), letzter)
    return lo["chip"], starts[ziel]


def _render(a, ausgabe, variante=None):
    from shorts.engine import stimme
    plan = _plan(a)
    texte = sprechtexte(a, plan)
    stimmen = stimme.fuer_szenen(texte, variante or a.get("stimme", "keine"), "gymfakten")
    plan = [(typ, max(dd, len(st) / audio.SR + 0.55) if st is not None else dd, idx)
            for (typ, dd, idx), st in zip(plan, stimmen)]
    dauer = sum(p[1] for p in plan)
    etikett, farbe = _pille(a)
    fmt = _format(a)
    richtig = _richtig(a) if fmt == "rechnung" else None
    kulisse = _thema_kulisse(a)
    nachweise = []
    bilder = _bilder(a, nachweise)
    hook_icon = _icon_fuer(_titel(a) + " " + " ".join(a["punkte"]))
    hook_icon = _glow(_icon(hook_icon, 220)) if hook_icon and _icon(hook_icon, 220) else None
    seed = zlib.crc32(json.dumps(a, sort_keys=True, ensure_ascii=False).encode()) % 1000
    mythos = str(a.get("urteil", "")).lower() == "mythos"

    spur = audio.Spur(dauer)
    t0 = 0.0
    starts = []
    partikel = []
    for (typ, dd, i), st, txt in zip(plan, stimmen, texte):
        starts.append(t0)
        if st is not None:
            spur.stimme(t0 + (0.3 if typ == "stempel" else 0.15), st, txt)
        if typ in ("hook", "studie", "ende"):
            spur.setze(t0 + 0.03, audio.pop(), 0.9)
        if typ == "punkt":
            spur.setze(t0 + 0.03, audio.pop(), 0.8)
            if bilder[i] is not None:
                _sfx(spur, "pop", t0 + 0.3, 0.5)
        if typ == "abstimmung":
            spur.setze(t0 + 0.5, audio.tick(), 1.0)
            spur.setze(t0 + 1.5, audio.tick(), 1.0)
            try:
                spur.setze(t0 + dd - 0.8, audio.riser(0.8), 0.5)
            except Exception:
                pass
        if typ == "stempel":
            spur.setze(t0 + 0.12, audio.wumms(), 1.0)
            _sfx(spur, "falsch" if mythos else "konfetti", t0 + 0.2, 0.6)
            partikel.append(Partikel("funken" if mythos else "konfetti", t0 + 0.15, seed))
        if typ == "zahl":
            spur.setze(t0 + 0.3, audio.zaehlen(1.1), 0.8)
            spur.setze(t0 + 1.4, audio.wumms(), 1.0)
            partikel.append(Partikel("konfetti", t0 + 1.4, seed + 1))
        if typ == "ergebnis":
            spur.setze(t0 + 0.12, audio.wumms(), 1.0)
            spur.setze(t0 + 0.2, audio.kaching(), 0.6)
            partikel.append(Partikel("konfetti", t0 + 0.15, seed + 2))
        if typ == "uebung":
            v = FALSCH_DAUER if a["uebung"].get("falsch") else 0
            if v:
                _sfx(spur, "falsch", t0 + 0.5, 0.6)
                spur.setze(t0 + v - 0.28, audio.whoosh(), 0.6)
            for j in range(len(a["uebung"].get("checks", [])[:3])):
                _sfx(spur, "richtig", t0 + v + 0.8 + j * 1.1, 0.55, audio.ding)
        if typ == "statistik":
            spur.setze(t0 + 0.3, audio.zaehlen(1.2), 0.6)
            _sfx(spur, "reveal", t0 + 1.5, 0.7, audio.ding)
        if t0 > 0 and typ not in ("stempel", "ergebnis"):
            spur.setze(t0 - 0.28, audio.whoosh(), 0.6)
        t0 += dd
    chip, chip_bis = _chip_ende(a, plan, starts)

    r = Render(ausgabe, dauer)
    r.untertitel(True)
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        k = max(j for j, st in enumerate(starts) if st <= t)
        typ, dd, idx = plan[k]
        lt = t - starts[k]
        textlastig = typ in ("punkt", "statistik", "studie", "uebung")
        img = _hintergrund(kulisse, t, dauer, dunkel=textlastig or typ in ("abstimmung", "stempel", "zahl", "ergebnis"))
        d = ImageDraw.Draw(img, "RGBA")
        _staub(d, t, seed=seed)

        # Coach
        anim = _coach_anim(a, typ, idx)
        if typ in ("punkt",):
            _coach(img, anim, t, 740, 1660, 0.68)
        elif typ in ("statistik", "studie"):
            _coach(img, anim, t, 830, 1690, 0.55)
        elif typ == "uebung":
            fa = (a["uebung"].get("falsch") and lt < FALSCH_DAUER)
            _coach(img, a["uebung"]["falsch"] if fa else anim, t, 560, 1660, 0.95)
        else:
            _coach(img, anim, t, 540, 1640, 0.88)
        d = ImageDraw.Draw(img, "RGBA")

        chip_an = 0.0
        if chip and t >= 0.9 and (chip_bis is None or t < chip_bis + 0.4):
            chip_an = clamp((t - 0.9) / 0.25) * (1 - clamp((t - chip_bis) / 0.4) if chip_bis and t > chip_bis else 1)
        _kopf(d, t, a, chip, chip_an)

        if typ == "hook":
            p = ease_out_back(lt / 0.45)
            eb = Image.new("RGBA", (B, 640), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            f, zeilen = _passend(de, _titel(a), 960, 4, start=108, minimum=56)
            while 380 + len(zeilen) * f.size * 1.12 > UNTEN_MAX and f.size > 56:
                f, zeilen = _passend(de, _titel(a), 960, 4, start=f.size - 6, minimum=56)
            yy = 30
            for zl in zeilen:
                w = de.textlength(zl, font=f)
                de.text((B / 2 - w / 2, yy), zl, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
                yy += f.size * 1.12
            skaliert_einfuegen(img, eb, B / 2, 670, max(0.01, p))
            d = ImageDraw.Draw(img, "RGBA")
            hook_pille = {"erklaert": a.get("reihe", "ERKLÄRT").upper(), "zahl": "DIE ZAHL DES TAGES",
                          "rechnung": "SCHÄTZ MAL!"}.get(fmt, "MYTHOS ODER FAKT?")
            if lt > 0.6:
                al = int(255 * clamp((lt - 0.6) / 0.25))
                pille(d, B / 2, 318, hook_pille, font("black", 46), LIME + (al,), text_fill=(8, 12, 30, al))
            if hook_icon is not None and lt > 0.35:
                pi = ease_out_back(clamp((lt - 0.35) / 0.4))
                skaliert_einfuegen(img, hook_icon, 860, 1080 + 10 * math.sin(t * 3), max(0.01, pi * 0.8))

        elif typ == "abstimmung" and fmt == "rechnung":
            f, zl = _passend(d, _titel(a), 920, 2, start=64, minimum=44)
            for i, z in enumerate(zl):
                d.text((B / 2 - d.textlength(z, font=f) / 2, 300 + i * f.size * 1.12), z, font=f, fill=(255, 255, 255),
                       stroke_width=5, stroke_fill=(0, 0, 0))
            for j, opt in enumerate(a["optionen"][:3]):
                puls = 1 + 0.05 * math.sin((lt * 2 + j * 0.7) * math.pi * 2)
                c = (ROT, (255, 150, 30), (120, 90, 255))[j]
                _knopf(img, B / 2, 520 + j * 135, opt, c, puls, breite=620, hoehe=110, groesse=54)
            d = ImageDraw.Draw(img, "RGBA")

        elif typ == "abstimmung":
            f, zl = _passend(d, a["behauptung"], 920, 3, start=70, minimum=46)
            for i, z in enumerate(zl):
                d.text((B / 2 - d.textlength(z, font=f) / 2, 300 + i * f.size * 1.12), z, font=f, fill=(255, 255, 255),
                       stroke_width=5, stroke_fill=(0, 0, 0))
            for j, (lab, c) in enumerate([("MYTHOS", ROT), ("FAKT", GRUEN)]):
                puls = 1 + 0.06 * math.sin((lt * 2 + j) * math.pi * 2)
                _knopf(img, B / 2 + (-215 if j == 0 else 215), 700, lab, c, puls, breite=380, hoehe=150, groesse=60)
            d = ImageDraw.Draw(img, "RGBA")
            # Countdown-Balken (Spannung bis zur Auflösung)
            anteil = 1 - clamp(lt / max(dd, 0.1))
            d.rounded_rectangle((240, 820, 840, 840), radius=10, fill=(40, 40, 70, 220))
            d.rounded_rectangle((240, 820, 240 + 600 * anteil, 840), radius=10, fill=GELB + (255,))

        elif typ == "stempel":
            f, zl = _passend(d, a["behauptung"], 920, 2, start=60, minimum=42)
            for i, z in enumerate(zl):
                d.text((B / 2 - d.textlength(z, font=f) / 2, 300 + i * f.size * 1.12), z, font=f, fill=(255, 255, 255),
                       stroke_width=5, stroke_fill=(0, 0, 0))
            p = clamp(lt / 0.18)
            skala = 2.4 - 1.4 * ease_out_cubic(p)
            st_ = Image.new("RGBA", (840, 260), (0, 0, 0, 0))
            ds = ImageDraw.Draw(st_)
            ds.rounded_rectangle((0, 0, 840, 260), radius=30, fill=(14, 12, 34, 200), outline=farbe, width=18)
            fs = font("black", 150)
            ds.text((420 - ds.textlength(a["urteil"].upper(), font=fs) / 2, 40), a["urteil"].upper(), font=fs, fill=farbe)
            st_ = st_.rotate(-8, expand=True, resample=Image.BICUBIC)
            skaliert_einfuegen(img, st_, B / 2, 650, skala, alpha=clamp(p * 2))
            d = ImageDraw.Draw(img, "RGBA")

        elif typ == "ergebnis":
            e = a["ergebnis"]
            f, zl = _passend(d, _titel(a), 920, 2, start=56, minimum=40)
            for i, z in enumerate(zl):
                d.text((B / 2 - d.textlength(z, font=f) / 2, 300 + i * f.size * 1.12), z, font=f, fill=(255, 255, 255),
                       stroke_width=4, stroke_fill=(0, 0, 0))
            p = clamp(lt / 0.18)
            eb = Image.new("RGBA", (B, 240), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            g = 170
            while de.textlength(etikett, font=font("black", g)) > 920 and g > 80:
                g -= 10
            de.text((B / 2 - de.textlength(etikett, font=font("black", g)) / 2, 20), etikett, font=font("black", g),
                    fill=GRUEN, stroke_width=6, stroke_fill=(0, 0, 0))
            skaliert_einfuegen(img, eb, B / 2, 560, 2.0 - ease_out_cubic(p), alpha=clamp(p * 2))
            d = ImageDraw.Draw(img, "RGBA")
            if lt > 0.3 and e.get("text"):
                fe, ze = _passend(d, e["text"], 900, 2, start=46, minimum=32, gewicht="bold")
                for i, z in enumerate(ze):
                    d.text((B / 2 - d.textlength(z, font=fe) / 2, 700 + i * fe.size * 1.15), z, font=fe,
                           fill=(255, 255, 255, int(255 * clamp((lt - 0.3) / 0.3))), stroke_width=3,
                           stroke_fill=(0, 0, 0))

        elif typ == "zahl":
            z = a["zahl"]
            f, zl = _passend(d, _titel(a), 920, 2, start=60, minimum=42)
            for i, zz in enumerate(zl):
                d.text((B / 2 - d.textlength(zz, font=f) / 2, 300 + i * f.size * 1.12), zz, font=f,
                       fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
            p = ease_out_cubic(clamp((lt - 0.3) / 1.1))
            anzeige = _zahl_text(int(round(z["wert"] * p)) if float(z["wert"]).is_integer() else round(z["wert"] * p, 1))
            einheit = z.get("einheit", "")
            kurz = len(einheit) <= 2
            anhang = (" " + einheit) if kurz and einheit else ""
            haupt = z.get("vorzeichen", "") + anzeige + anhang
            ziel = z.get("vorzeichen", "") + _zahl_text(z["wert"]) + anhang
            puls = 1 + 0.12 * (1 - ease_out_cubic(clamp((lt - 1.4) / 0.35))) if lt > 1.4 else 1
            eb = Image.new("RGBA", (B, 280), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            g = 220
            while de.textlength(ziel, font=font("black", g)) > 900 and g > 100:
                g -= 10
            de.text((B / 2 - de.textlength(haupt, font=font("black", g)) / 2, 20), haupt, font=font("black", g),
                    fill=LIME, stroke_width=6, stroke_fill=(0, 0, 0))
            skaliert_einfuegen(img, eb, B / 2, 590, puls)
            d = ImageDraw.Draw(img, "RGBA")
            yb = 720
            if einheit and not kurz:
                d.text((B / 2 - d.textlength(einheit, font=font("black", 70)) / 2, 700), einheit, font=font("black", 70),
                       fill=LIME, stroke_width=4, stroke_fill=(0, 0, 0))
                yb = 790
            if lt > 1.4 and z.get("label"):
                al = int(255 * clamp((lt - 1.4) / 0.3))
                fl, zl = _passend(d, z["label"], 900, 2, start=46, minimum=30, gewicht="bold")
                yb = min(yb, UNTEN_MAX - len(zl) * fl.size * 1.15)
                for i, zz in enumerate(zl):
                    d.text((B / 2 - d.textlength(zz, font=fl) / 2, yb + i * fl.size * 1.15), zz, font=fl,
                           fill=(255, 255, 255, al), stroke_width=3, stroke_fill=(0, 0, 0))

        elif typ == "uebung":
            u = a["uebung"]
            v = FALSCH_DAUER if u.get("falsch") else 0
            if lt < v:
                pille(d, B / 2, 330, "SO NICHT!", font("black", 60), ROT + (255,), text_fill=(255, 255, 255))
                for j, c in enumerate(([u["fehler"]] if isinstance(u.get("fehler"), str) else u.get("fehler", []))[:3]):
                    tj = 0.4 + j * 0.6
                    if lt < tj:
                        continue
                    p = ease_out_back(clamp((lt - tj) / 0.3))
                    fc, zc = _passend(d, c, 700, 1, start=50, minimum=34, gewicht="bold")
                    w = d.textlength(zc[0], font=fc)
                    eb = Image.new("RGBA", (int(w + 130), 100), (0, 0, 0, 0))
                    de = ImageDraw.Draw(eb)
                    de.rounded_rectangle((0, 0, eb.width - 1, 96), radius=48, fill=(14, 12, 34, 220), outline=ROT + (255,), width=4)
                    de.line([(32, 30), (70, 68)], fill=ROT, width=10)
                    de.line([(70, 30), (32, 68)], fill=ROT, width=10)
                    de.text((96, 48 - fc.size * 0.62), zc[0], font=fc, fill=(255, 255, 255))
                    skaliert_einfuegen(img, eb, B / 2, 430 + j * 120 + 48, max(0.01, p))
                    d = ImageDraw.Draw(img, "RGBA")
                lt_u = None
            else:
                lt_u = lt - v
            if lt_u is not None:
                pille(d, B / 2, 330, u.get("titel", "SO GEHT'S").upper(), font("black", 52), LIME + (255,),
                      text_fill=(8, 12, 30))
                for j, c in enumerate(u.get("checks", [])[:3]):
                    tj = 0.8 + j * 1.1
                    if lt_u < tj:
                        continue
                    p = ease_out_back(clamp((lt_u - tj) / 0.35))
                    fc, zc = _passend(d, c, 700, 1, start=50, minimum=34, gewicht="bold")
                    w = d.textlength(zc[0], font=fc)
                    eb = Image.new("RGBA", (int(w + 130), 100), (0, 0, 0, 0))
                    de = ImageDraw.Draw(eb)
                    de.rounded_rectangle((0, 0, eb.width - 1, 96), radius=48, fill=(14, 12, 34, 220),
                                         outline=GRUEN + (255,), width=4)
                    de.line([(30, 50), (46, 68), (76, 30)], fill=GRUEN, width=10)
                    de.text((96, 48 - fc.size * 0.62), zc[0], font=fc, fill=(255, 255, 255))
                    skaliert_einfuegen(img, eb, B / 2, 430 + j * 120 + 48, max(0.01, p))
                    d = ImageDraw.Draw(img, "RGBA")
                # Wiederholungs-Ring oder Timer
                if u.get("sekunden"):
                    gesamt = int(u["sekunden"])
                    stand = max(0, gesamt - int(lt_u / max(0.1, dd - v) * gesamt))
                    anteil, txt, unter = stand / max(gesamt, 1), f"{stand} s", "Timer"
                else:
                    gesamt = int(u.get("wdh", 10))
                    stand = min(gesamt, int(lt_u / ZYKLUS.get(_coach_anim(a, "uebung", 0), 2.0)) + 1)
                    anteil, txt, unter = stand / max(gesamt, 1), f"{stand}/{gesamt}", "Wdh."
                cx, cy, r_ = 160, 1180, 92
                d.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), fill=(14, 12, 34, 200), outline=(60, 60, 90, 255), width=16)
                d.arc((cx - r_, cy - r_, cx + r_, cy + r_), -90, -90 + 360 * anteil, fill=LIME + (255,), width=16)
                fz = font("black", 52 if len(txt) < 5 else 44)
                d.text((cx - d.textlength(txt, font=fz) / 2, cy - 34), txt, font=fz, fill=(255, 255, 255))
                fw = font("bold", 32)
                d.text((cx - d.textlength(unter, font=fw) / 2, cy + r_ + 14), unter, font=fw, fill=(200, 200, 230),
                       stroke_width=2, stroke_fill=(0, 0, 0))

        elif typ == "punkt":
            d = _punkt_karte(img, d, a, idx, lt, len(a["punkte"][:4]), bilder[idx])

        elif typ == "statistik":
            p = ease_out_cubic(clamp(lt / 0.3))
            _statistik(img, d, a["statistik"], lt)
            if p < 1:
                img = Image.blend(_hintergrund(kulisse, t, dauer, True), img, p)
                d = ImageDraw.Draw(img, "RGBA")

        elif typ == "studie":
            p = ease_out_back(lt / 0.4)
            karte = Image.new("RGBA", (900, 520), (0, 0, 0, 0))
            dk = ImageDraw.Draw(karte)
            dk.rounded_rectangle((0, 0, 900, 520), radius=40, fill=(245, 245, 240))
            dk.rounded_rectangle((50, 46, 260, 106), radius=30, fill=(10, 10, 12))
            dk.text((80, 54), "STUDIE", font=font("black", 38), fill=LIME)
            gq = 38
            while dk.textlength(a["studie"]["quelle"], font=font("bold", gq)) > 800 and gq > 22:
                gq -= 2
            dk.text((50, 130), a["studie"]["quelle"], font=font("bold", gq), fill=(90, 90, 90))
            f, zl = _passend(dk, a["studie"]["aussage"], 800, 4, start=56, minimum=36)
            for zi, z in enumerate(zl):
                dk.text((50, 200 + zi * f.size * 1.2), z, font=f, fill=(15, 15, 15))
            skaliert_einfuegen(img, karte, B / 2, 590, max(0.01, p))
            d = ImageDraw.Draw(img, "RGBA")

        elif typ == "ende":
            p = ease_out_back(lt / 0.45)
            eb = Image.new("RGBA", (B, 640), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            f, zl = _passend(de, a.get("ende", "Welchen Mythos soll ich als Nächstes checken?"), 940, 3, start=90,
                             minimum=56)
            yy = 30
            for z in zl:
                de.text((B / 2 - de.textlength(z, font=f) / 2, yy), z, font=f, fill=(255, 255, 255), stroke_width=7,
                        stroke_fill=(0, 0, 0))
                yy += f.size * 1.12
            fk = font("bold", 50)
            de.text((B / 2 - de.textlength("Schreib's in die Kommentare", font=fk) / 2, yy + 26),
                    "Schreib's in die Kommentare", font=fk, fill=LIME, stroke_width=4, stroke_fill=(0, 0, 0))
            skaliert_einfuegen(img, eb, B / 2, 560, max(0.01, p))
            d = ImageDraw.Draw(img, "RGBA")
            if a.get("teaser") and lt > 0.5:
                pt = ease_out_back(clamp((lt - 0.5) / 0.4))
                ft = font("black", 40)
                txt = a["teaser"]
                while d.textlength(txt, font=ft) > 860 and ft.size > 26:
                    ft = font("black", ft.size - 2)
                eb2 = Image.new("RGBA", (int(d.textlength(txt, font=ft) + 80), 90), (0, 0, 0, 0))
                ImageDraw.Draw(eb2).rounded_rectangle((0, 0, eb2.width - 1, 89), radius=45, fill=GELB + (255,))
                ImageDraw.Draw(eb2).text((40, 45 - ft.size * 0.62), txt, font=ft, fill=(20, 16, 40))
                skaliert_einfuegen(img, eb2, B / 2, 330, max(0.01, pt))
                d = ImageDraw.Draw(img, "RGBA")

        for pa in partikel:
            pa.zeichne(d, t)
        if typ == "stempel":
            img = _shake(img, lt - 0.12)
            img = _blitz(img, lt - 0.12, ROT if mythos else (255, 255, 255))
        if typ in ("ergebnis",):
            img = _shake(img, lt - 0.12, 10)
        r.frame(img)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        stile = ["trap", "house", "pop"]
        spur.schreibe(w.name, musik_seed=a.get("musik_seed", seed), musik_gain=0.33,
                      stil=a.get("musik_stil", stile[seed % len(stile)]))
        r.fertig(w.name)
    with open(ausgabe + ".sprechtext.txt", "w", encoding="utf-8") as f:
        f.write(" ".join(stimme.sprechbar(t) for t, st in zip(texte, stimmen) if st is not None))
    with open(ausgabe + ".nachweise.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(nachweise))
    return ausgabe


def _knopf(img, cx, cy, text, farbe, skala=1.0, breite=380, hoehe=170, groesse=64, text_farbe="white"):
    bt = Image.new("RGBA", (breite, hoehe), (0, 0, 0, 0))
    db = ImageDraw.Draw(bt)
    db.rounded_rectangle((0, 0, breite, hoehe), radius=40, fill=farbe)
    f = font("black", groesse)
    while db.textlength(text, font=f) > breite - 50 and groesse > 30:
        groesse -= 4
        f = font("black", groesse)
    db.text((breite / 2 - db.textlength(text, font=f) / 2, hoehe / 2 - groesse * 0.62), text, font=f, fill=text_farbe)
    skaliert_einfuegen(img, bt, cx, cy, skala)


def render(a, ausgabe, variante=None):
    if a.get("format") == "lang":              # 16:9, 6-10 Minuten (kanaele/lang.py)
        from shorts.kanaele import lang
        return lang.render(a, ausgabe, variante)
    if os.environ.get("FITWISE_ALT") != "1":
        try:
            return _render(a, ausgabe, variante)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print("3D-Renderer fehlgeschlagen, nutze alten Renderer:", e)
    from shorts.kanaele import gymfakten_alt
    return gymfakten_alt.render(a, ausgabe, variante)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
