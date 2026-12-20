"""Rate MAL: Professor Clever stellt 5 Fragen (leicht bis unmöglich) an der Tafel.

Look: Klassenzimmer, grüne Kreidetafel, handgezeichneter Strichmännchen-Professor mit Doktorhut,
Fliege und Schild "PROF. CLEVER". Jedes Video beginnt mit seinem Spruch (INTRO). Er spricht (Qwen-Stimme), sein Text steht zusätzlich in einer
Sprechblase (viele schauen ohne Ton). Erkennungs-Jingle, Kreide- und Marimba-Sounds.

Ablauf pro Stufe: Ansage (Professor zeigt auf die Tafel) -> 3-Sekunden-Countdown (er überlegt,
tippt mit dem Fuß) -> Antwort wird mit Kreide an die Tafel geschrieben, er jubelt und sagt sie.

Aufruf: python -m shorts.kanaele.quizgang auftrag.json ausgabe.mp4 [stimme]
"""
import json
import math
import re
import sys
import tempfile
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from shorts.engine import audio
from shorts.engine.stickman import professor
from shorts.engine.video import (B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic, font,
                                 kennzeichen, skaliert_einfuegen)

STUFEN = [("LEICHT", (134, 239, 172)), ("MITTEL", (253, 224, 71)), ("SCHWER", (253, 186, 116)),
          ("EXPERTE", (252, 165, 165)), ("UNMÖGLICH", (216, 180, 254))]
STUFE_WORT = ["eins", "zwei", "drei", "vier", "fünf"]
ANSAGE = ["Stufe eins, ganz leicht. {frage}", "Stufe zwei, mittel.", "Stufe drei, jetzt wird es schwer.",
          "Stufe vier, nur für Experten.", "Und jetzt Stufe fünf, fast unmöglich!"]
AUFLOESUNG = ["Richtig ist {a}.", "Die Lösung: {a}!", "Gesucht war {a}.",
              "Die Antwort lautet {a}. Respekt, wenn du das wusstest!",
              "{a}! Wer das wusste, ist richtig clever."]
AUFLOESUNG_FAKT = ["Richtig: {a}.", "Die Lösung: {a}!", "Gesucht war: {a}.", "Die Antwort lautet: {a}.", "{a}!"]
INTRO = "Professor Clever hier!"   # kurz halten: schnell zur ersten Frage (Bres Wunsch 08.12.2026)
HOOK_STANDARD = "Fünf Fragen, schaffst du alle?"
ENDE_STANDARD = "Na, wie viele hattest du? Schreib es in die Kommentare!"

TAFEL = (52, 290, 1028, 990)          # Innenfläche der Tafel
PROF_X, PROF_FUSS, PROF_S = 872, 1500, 1.2
T_TIMER = 2.1
TICK = 0.7            # Countdown 3-2-1 im 0,7-s-Takt (schneller, hält die Spannung)
ZIEL_DAUER = 40.0     # Bre: max. 45 s; Messung liegt ca. 5 s über der Planung
EMOJI_START, EMOJI_TAKT = 0.35, 0.3


# ---------- Sprechtexte ----------
def _sprech_antwort(a):
    from num2words import num2words
    a = a.replace("%", " Prozent").replace("  ", " ")
    a = re.sub(r"(\d+)\.(\d{3})", r"\1\2", a)   # 1.000 -> 1000
    a = re.sub(r"\d+,\d+", lambda m: num2words(float(m.group().replace(",", ".")), lang="de"), a)
    return re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="de"), a)


def sprechtexte(auftrag):
    """Alle gesprochenen Sätze: hook, 5 Ansagen, 5 Auflösungen, ende (ausformuliert, ohne Ziffern)."""
    sp = auftrag.get("sprechen", {})
    fr = auftrag["fragen"][:5]
    ansagen = sp.get("ansagen") or [
        (("Stufe eins. " if i == 0 else "Stufe fünf! " if i == 4 else "") + q["frage"]) if q.get("frage")
        else ANSAGE[i].format(frage=auftrag["frage"]) for i, q in enumerate(fr)]
    # Mit "fakt" lernt man etwas dazu: kurze Auflösung + ein Satz Wissen statt Lob
    loes = sp.get("antworten") or [
        (_sprech_antwort(q["antwort"]) + "! " + q["fakt"]) if q.get("fakt")
        else AUFLOESUNG[i].format(a=_sprech_antwort(q["antwort"])) for i, q in enumerate(fr)]
    loes = [x[:1].upper() + x[1:] for x in loes]
    return {"hook": INTRO + " " + sp.get("hook", HOOK_STANDARD), "ansagen": ansagen, "antworten": loes,
            "ende": sp.get("ende", ENDE_STANDARD)}


# ---------- Kreide und Tafel ----------
_KORN = None


def _korn():
    global _KORN
    if _KORN is None:
        rng = np.random.default_rng(4)
        a = rng.uniform(0.55, 1.0, (2000, 2600))
        a[rng.random((2000, 2600)) < 0.06] = 0.15
        _KORN = Image.fromarray((a * 255).astype(np.uint8), "L")
    return _KORN


_kreide_cache = {}


def kreide(text, groesse, farbe=(245, 245, 240), max_b=880, art="hand"):
    """Text als Kreide-Schrift (umgebrochen, zentriert) -> RGBA-Bild."""
    key = (text, groesse, farbe, max_b, art)
    if key in _kreide_cache:
        return _kreide_cache[key]
    f = font(art, groesse)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    while True:
        zeilen, z = [], ""
        for w in text.split():
            t = (z + " " + w).strip()
            if tmp.textlength(t, font=f) <= max_b or not z:
                z = t
            else:
                zeilen.append(z)
                z = w
        zeilen.append(z)
        breit = max(tmp.textlength(z, font=f) for z in zeilen)
        if breit <= max_b or groesse <= 34:
            break
        groesse -= 4
        f = font(art, groesse)
    zh = int(f.size * 1.15)
    w, h = int(breit) + 20, zh * len(zeilen) + 20
    maske = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(maske)
    for i, z in enumerate(zeilen):
        dm.text(((w - tmp.textlength(z, font=f)) / 2, 6 + i * zh), z, font=f, fill=255)
    ox, oy = zlib.crc32(text.encode()) % max(1, 2600 - w), zlib.crc32(text[::-1].encode()) % max(1, 2000 - h)
    korn = _korn().crop((ox, oy, ox + w, oy + h))
    maske = Image.composite(korn, Image.new("L", (w, h), 0), maske).filter(ImageFilter.GaussianBlur(0.6))
    img = Image.new("RGBA", (w, h), farbe + (0,))
    img.putalpha(maske)
    _kreide_cache[key] = img
    return img


def _hintergrund():
    """Klassenzimmer im neuen Tafel-Look (Vorlage shorts/branding/stiltest/clever_neu.png, Bre 14.12.2026):
    Wandpaneele mit Lichteinfall, unscharfes Bücherregal (Raumtiefe), Tafel mit Schatten, Schiefer-Struktur,
    Wischspuren und Vignette. Layout (TAFEL, Texte, Professor) bleibt unverändert. Fallback: alter Look."""
    try:
        return _hintergrund_neu()
    except Exception as e:
        print("Neuer Tafel-Look fehlgeschlagen, alter Look:", e)
        return _hintergrund_alt()


def _hintergrund_neu():
    rng = np.random.default_rng(4)
    img = Image.new("RGB", (B, H))
    d = ImageDraw.Draw(img)
    for y in range(H):   # warme Wand
        k = y / H
        d.line([(0, y), (B, y)], fill=(int(236 - 30 * k), int(218 - 36 * k), int(184 - 40 * k)))
    for x in range(0, B, 46):   # Wandpaneele
        d.line([(x, 0), (x, H)], fill=(222, 202, 166), width=6)
    licht = Image.new("L", (B, H), 0)   # Lichteinfall vom Fenster
    ImageDraw.Draw(licht).polygon([(930, 330), (1080, 330), (420, 1700), (-200, 1700)], fill=70)
    licht = licht.filter(ImageFilter.GaussianBlur(60))
    img = Image.composite(Image.new("RGB", (B, H), (255, 240, 200)), img, licht)
    regal = Image.new("RGBA", (B, H), (0, 0, 0, 0))   # Bücherregal links unten, unscharf
    rd = ImageDraw.Draw(regal)
    rd.rectangle((-20, 1080, 230, 1440), fill=(120, 78, 50, 255))
    farben = [(180, 60, 50), (60, 100, 150), (210, 170, 70), (70, 130, 90), (140, 90, 150)]
    for sy in (1080, 1200, 1320):
        x = 0
        while x < 220:
            bw = int(rng.integers(18, 34))
            bh = int(rng.integers(80, 110))
            rd.rectangle((x, sy + 115 - bh, x + bw - 3, sy + 112), fill=farben[int(rng.integers(5))] + (255,))
            x += bw
        rd.rectangle((-20, sy + 112, 230, sy + 120), fill=(90, 56, 36, 255))
    img.paste(regal.filter(ImageFilter.GaussianBlur(5)), (0, 0), regal.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1430, B, H), fill=(150, 98, 62))    # Holzboden
    for y in range(1440, H, 38):
        d.line([(0, y), (B, y)], fill=(128, 82, 52), width=4)
    d.rectangle((0, 1420, B, 1434), fill=(110, 70, 44))
    x0, y0, x1, y1 = TAFEL
    d.rounded_rectangle((x0 - 32, y0 - 16, x1 + 40, y1 + 50), radius=18, fill=(70, 50, 36))   # Schatten
    d.rounded_rectangle((x0 - 26, y0 - 26, x1 + 26, y1 + 26), radius=18, fill=(128, 84, 52))
    tw, th = x1 - x0, y1 - y0
    tafel = Image.new("RGB", (tw, th), (38, 74, 56))
    noise = Image.effect_noise((tw // 4, th // 4), 40).resize((tw, th), Image.BICUBIC)
    tafel = Image.blend(tafel, Image.merge("RGB", [noise.point(lambda v: v * .35 + 20)] * 3), .18)
    wisch = Image.new("L", (tw, th), 0)
    dw = ImageDraw.Draw(wisch)
    for _ in range(9):
        cx, cy = rng.uniform(0, tw), rng.uniform(0, th)
        dw.ellipse((cx - 260, cy - 40, cx + 260, cy + 40), fill=int(rng.integers(18, 34)))
    tafel = Image.composite(Image.new("RGB", (tw, th), (210, 225, 215)), tafel, wisch.filter(ImageFilter.GaussianBlur(40)))
    vig = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(vig).rectangle((0, 0, tw, th), outline=110, width=60)
    tafel = Image.composite(Image.new("RGB", (tw, th), (16, 34, 26)), tafel, vig.filter(ImageFilter.GaussianBlur(50)))
    img.paste(tafel, (x0, y0))
    d = ImageDraw.Draw(img)
    d.rectangle((x0 - 30, y1 + 22, x1 + 30, y1 + 42), fill=(110, 72, 44))   # Kreideablage
    d.rounded_rectangle((180, y1 + 10, 240, y1 + 24), radius=6, fill=(245, 245, 240))
    d.rounded_rectangle((268, y1 + 12, 306, y1 + 24), radius=6, fill=(250, 214, 90))
    schild = _banner(BANNER_TEXT)
    img.paste(schild, ((B - schild.width) // 2, 104), schild)
    return img


def _hintergrund_alt():
    img = Image.new("RGB", (B, H))
    d = ImageDraw.Draw(img)
    for y in range(H):   # warme Klassenzimmer-Wand
        k = y / H
        d.line([(0, y), (B, y)], fill=(int(238 - 20 * k), int(224 - 26 * k), int(196 - 30 * k)))
    d.rectangle((0, 1430, B, H), fill=(150, 104, 62))    # Holzboden
    for y in range(1440, H, 46):
        d.line([(0, y), (B, y)], fill=(126, 86, 50), width=3)
    x0, y0, x1, y1 = TAFEL
    d.rounded_rectangle((x0 - 26, y0 - 26, x1 + 26, y1 + 26), radius=18, fill=(122, 76, 38))
    d.rounded_rectangle((x0 - 26, y0 - 26, x1 + 26, y1 + 26), radius=18, outline=(92, 56, 28), width=5)
    d.rectangle((x0, y0, x1, y1), fill=(44, 74, 58))
    # Wischspuren auf der Tafel
    rng = np.random.default_rng(9)
    wisch = Image.new("L", (x1 - x0, y1 - y0), 0)
    dw = ImageDraw.Draw(wisch)
    for _ in range(14):
        cx, cy = rng.uniform(0, x1 - x0), rng.uniform(0, y1 - y0)
        dw.ellipse((cx - 200, cy - 40, cx + 200, cy + 40), fill=int(rng.uniform(8, 20)))
    wisch = wisch.filter(ImageFilter.GaussianBlur(30))
    img.paste((230, 240, 235), (x0, y0), wisch)
    # Kreideablage mit Kreidestücken
    d.rectangle((x0 - 30, y1 + 22, x1 + 30, y1 + 42), fill=(102, 62, 30))
    d.rounded_rectangle((180, y1 + 10, 240, y1 + 24), radius=6, fill=(245, 245, 240))
    d.rounded_rectangle((268, y1 + 12, 306, y1 + 24), radius=6, fill=(253, 224, 71))
    schild = _banner(BANNER_TEXT)
    img.paste(schild, ((B - schild.width) // 2, 104), schild)
    return img


BANNER_TEXT = "Wissen to go"


def _banner(text):
    """Kleines Papierschild über der Tafel (Kanal-Slogan), im Stil der Zettel auf der Tafel."""
    f = font("marker", 62)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = int(tmp.textlength(text.upper(), font=f))
    becher = 70                                   # gezeichneter Kaffeebecher links
    w, h = tw + becher + 90, 112
    img = Image.new("RGBA", (w, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((4, 12, w - 4, h + 12), fill=(255, 251, 235), outline=(122, 76, 38), width=4)
    # Kaffeebecher
    bx, by = 34, 38
    d.polygon([(bx, by), (bx + 44, by), (bx + 38, by + 54), (bx + 6, by + 54)], fill=(200, 60, 50))
    d.rectangle((bx - 3, by - 8, bx + 47, by), fill=(60, 40, 30))
    d.rectangle((bx + 6, by + 18, bx + 38, by + 30), fill=(255, 251, 235))
    for k, x in enumerate((bx + 12, bx + 26)):     # Dampf
        d.arc((x - 6, by - 34, x + 6, by - 14), 90 if k else 270, 270 if k else 90, fill=(122, 76, 38), width=3)
    d.text((becher + 50, 12 + h / 2 - f.size * 0.62), text.upper(), font=f, fill=(30, 30, 40))
    for x in (24, w - 104):                        # Klebestreifen
        d.rectangle((x, 0, x + 80, 28), fill=(250, 240, 200, 210))
    return img.rotate(1.2, expand=True, resample=Image.BICUBIC)


_VIS_Y = 668
VIS_MAX = (780, 235)   # Platz für Bilder und Grafiken auf der Tafel


def _foto(v, nachweise):
    """Stockfoto (Pexels/Wikimedia Commons) als Polaroid mit Klebestreifen."""
    from shorts.engine import quellen
    pfad, nachweis = quellen.bild(v["suche"])
    if not pfad:
        return _visual({"typ": "text", "text": v.get("ersatz", v["suche"])}, nachweise)
    if nachweis and nachweis not in nachweise:
        nachweise.append(nachweis)
    foto = Image.open(pfad).convert("RGB")
    zw, zh = 480, 250
    q = max(zw / foto.width, zh / foto.height)
    foto = foto.resize((int(foto.width * q) + 1, int(foto.height * q) + 1), Image.LANCZOS)
    l, o = (foto.width - zw) // 2, (foto.height - zh) // 2
    foto = foto.crop((l, o, l + zw, o + zh))
    img = Image.new("RGBA", (zw + 28, zh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 8, zw + 28, zh + 40), fill=(252, 250, 244))
    img.paste(foto, (14, 20))
    d.rectangle((zw // 2 - 50, 0, zw // 2 + 90, 30), fill=(250, 240, 200, 210))
    return img.rotate(1.8, expand=True, resample=Image.BICUBIC)


def _kreis(v):
    """Kreisdiagramm in Kreide. werte: [[Name, Anteil], ...]; ohne Werte nur ein Fragezeichen-Kreis."""
    werte = v.get("werte", [])
    w, h = (760 if werte else 300), 285
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, r = 150, 142, 132
    werte = v.get("werte", [])
    farben = [(253, 224, 71), (134, 239, 172), (147, 197, 253), (252, 165, 165), (216, 180, 254)]
    summe = sum(x[1] for x in werte) or 1
    start = -90
    for k, (name, anteil) in enumerate(werte):
        ende = start + 360 * anteil / max(summe, 100 if v.get("prozent", True) else summe)
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start, ende, fill=farben[k % 5] + (215,))
        start = ende
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(245, 245, 240, 230), width=7)
    if not werte:
        f = font("marker", 120)
        d.text((cx - d.textlength("?", font=f) / 2, cy - 85), "?", font=f, fill=(245, 245, 240))
    y = 142 - 52 * len(werte) / 2
    for k, (name, anteil) in enumerate(werte):
        d.rounded_rectangle((320, y + 8, 352, y + 40), radius=6, fill=farben[k % 5] + (230,))
        f = font("hand", 44)
        txt = f"{name} {anteil:g} %".replace(".", ",") if v.get("prozent", True) else f"{name} {anteil:g}"
        d.text((366, y), txt, font=f, fill=(245, 245, 240))
        y += 52
    return img


def _balken(v):
    """Balkendiagramm in Kreide. werte: [[Name, Zahl], ...], optional einheit."""
    werte = v["werte"][:4]
    w, h = 760, 285
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    groesst = max(x[1] for x in werte) or 1
    f, fz = font("hand", 40), font("marker", 40)
    farben = [(253, 224, 71), (134, 239, 172), (147, 197, 253), (252, 165, 165), (216, 180, 254)]
    zeile = (h - 20) / len(werte)
    for k, (name, zahl) in enumerate(werte):
        y = 10 + k * zeile
        d.text((0, y + zeile / 2 - 26), name, font=f, fill=(245, 245, 240))
        lang = (w - 440) * zahl / groesst
        d.rounded_rectangle((230, y + zeile * 0.2, 230 + lang, y + zeile * 0.8), radius=10, fill=farben[k % 5] + (215,))
        txt = f"{zahl:g} {v.get('einheit', '')}".replace(".", ",").strip()
        d.text((245 + lang, y + zeile / 2 - 28), txt, font=fz, fill=(245, 245, 240))
    return img


_EMOJI_FONT = None


def _emoji_liste(text):
    """Emoji-String in einzelne Emojis zerlegen (Variantenselektor U+FE0F und Joiner bleiben dran)."""
    teile = []
    for ch in text:
        if teile and (ch in "️‍" or teile[-1].endswith("‍") or 0x1F3FB <= ord(ch) <= 0x1F3FF):
            teile[-1] += ch
        elif ch.strip():
            teile.append(ch)
    return teile


def _emoji_bild(e, groesse=150):
    """Ein Emoji als Bild (Noto Color Emoji, SIL OFL; Bitmap-Font gibt es nur in Größe 109)."""
    global _EMOJI_FONT
    import os
    from PIL import ImageFont
    if _EMOJI_FONT is None:
        _EMOJI_FONT = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "..", "assets", "fonts",
                                                      "NotoColorEmoji.ttf"), 109)
    img = Image.new("RGBA", (180, 160), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((10, 10), e.replace("️", ""), font=_EMOJI_FONT, embedded_color=True)
    bb = img.getbbox()
    if not bb:
        return None
    img = img.crop(bb)
    q = groesse / max(img.width, img.height)
    return img.resize((int(img.width * q), int(img.height * q)), Image.LANCZOS)


def _emoji_zettel(v):
    """Zettel an der Tafel + einzelne Emoji-Bilder mit Position (für das Nacheinander-Aufploppen)."""
    emojis = [b for b in (_emoji_bild(e) for e in _emoji_liste(v["emoji"])[:4]) if b is not None]
    if not emojis:
        return None
    abstand = 175
    w = abstand * len(emojis) + 80
    zettel = Image.new("RGBA", (w, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(zettel, "RGBA")
    d.rectangle((6, 16, w - 6, 224), fill=(255, 251, 235))
    for x in (30, w - 110):
        d.rectangle((x, 0, x + 80, 34), fill=(250, 240, 200, 200))
    pos = [(-w / 2 + 40 + abstand * (k + 0.5), 10) for k in range(len(emojis))]   # relativ zur Zettelmitte
    return zettel, emojis, pos


def _entweder_oder(v, antwort=None):
    """Zwei Karteikarten mit "ODER?" dazwischen. Mit antwort: richtige Karte grün umkreist, andere durchgestrichen."""
    w, h = 780, 235
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    kw, kh = 280, 170
    richtig = None
    if antwort is not None:
        a = antwort.lower()
        treffer = [i for i, s in enumerate((v["links"], v["rechts"])) if s.lower() in a]
        richtig = treffer[0] if len(treffer) == 1 else None
    for i, txt in enumerate((v["links"], v["rechts"])):
        x0 = 20 if i == 0 else w - 20 - kw
        y0 = (h - kh) // 2
        karte = Image.new("RGBA", (kw, kh), (0, 0, 0, 0))
        dk = ImageDraw.Draw(karte)
        dk.rectangle((0, 0, kw - 1, kh - 1), fill=(255, 251, 235))
        dk.line((0, 44, kw, 44), fill=(240, 120, 120), width=3)
        for y in range(76, kh, 30):
            dk.line((0, y, kw, y), fill=(170, 200, 230), width=2)
        g = 60
        while g > 28:
            f = font("marker", g)
            worte = txt.split()
            zeilen = [txt] if dk.textlength(txt, font=f) <= kw - 30 else [" ".join(worte[:len(worte) // 2 or 1]),
                                                                           " ".join(worte[len(worte) // 2 or 1:])]
            if all(dk.textlength(z, font=f) <= kw - 30 for z in zeilen if z) and len(zeilen) * g * 1.1 < kh - 20:
                break
            g -= 4
        zeilen = [z for z in zeilen if z]
        zh = g * 1.1
        for k, z in enumerate(zeilen):
            dk.text(((kw - dk.textlength(z, font=f)) / 2, (kh - zh * len(zeilen)) / 2 + k * zh - g * 0.1), z,
                    font=f, fill=(30, 30, 40))
        karte = karte.rotate(2.5 if i == 0 else -2.5, expand=True, resample=Image.BICUBIC)
        img.paste(karte, (x0 - 4, y0 - 6), karte)
        if richtig is not None:
            if i == richtig:
                for k in range(3):
                    d.ellipse((x0 - 14 + k, y0 - 22 + k, x0 + kw + 14 - k, y0 + kh + 22 - k),
                              outline=(134, 239, 172, 245), width=5)
            else:
                d.line((x0 + 10, y0 + kh - 10, x0 + kw - 10, y0 + 10), fill=(252, 120, 120, 245), width=12)
                d.line((x0 + 10, y0 + 10, x0 + kw - 10, y0 + kh - 10), fill=(252, 120, 120, 245), width=12)
    f = font("marker", 40)
    d.text((w / 2 - d.textlength("ODER?", font=f) / 2, h / 2 - 28), "ODER?", font=f, fill=(245, 245, 240))
    return img


def _antwort_kreide(text):
    """Antwort in Kreide, möglichst einzeilig (lange Antworten kleiner statt über die Grafik umbrechen)."""
    for g, mb in ((80, 640), (66, 700), (56, 760), (48, 800)):
        k = kreide(text, g, (255, 255, 255), max_b=mb, art="marker")
        if k.height < g * 1.9:
            return k
    return k


def _zahl_aus(text):
    m = re.search(r"\d[\d.]*(?:,\d+)?", text or "")
    return float(m.group(0).replace(".", "").replace(",", ".")) if m else None


def _zahlenstrahl(v, wert=None, zeiger=None):
    """Kreide-Zahlengerade von v["von"] bis v["bis"]. zeiger (0..1) = wandernder Fragezeichen-Pfeil,
    wert = gelber Kreidepfeil auf dem richtigen Wert (nach der Auflösung)."""
    w, h = 800, 250
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    x0, x1, y = 50, w - 50, 150
    von, bis = float(v["von"]), float(v["bis"])
    d.line((x0, y, x1, y), fill=(245, 245, 240), width=8)
    ft = font("marker", 46)
    n = 5
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        d.line((x, y - 18, x, y + 18), fill=(245, 245, 240), width=6)
        zahl = von + (bis - von) * k / n
        txt = f"{zahl:g}".replace(".", ",") + (" " + v["einheit"] if v.get("einheit") and k in (0, n) else "")
        d.text((x - d.textlength(txt, font=ft) / 2, y + 28), txt, font=ft, fill=(245, 245, 240))

    def pfeil(p, farbe, text):
        x = x0 + (x1 - x0) * clamp(p)
        d.polygon([(x, y - 14), (x - 22, y - 62), (x + 22, y - 62)], fill=farbe)
        fm = font("marker", 56)
        d.text((x - d.textlength(text, font=fm) / 2, y - 118), text, font=fm, fill=farbe)
    if zeiger is not None:
        pfeil(zeiger, (245, 245, 240, 255), "?")
    if wert is not None:
        pfeil((wert - von) / (bis - von), (253, 224, 71, 255), f"{wert:g}".replace(".", ","))
    return img


def _visual(v, nachweise=None):
    nachweise = nachweise if nachweise is not None else []
    if v["typ"] == "entweder_oder" and v.get("links") and v.get("rechts"):
        return _entweder_oder(v)
    if v["typ"] == "emoji" and v.get("emoji"):
        ez = _emoji_zettel(v)
        if ez:
            zettel, emojis, pos = ez
            voll = zettel.copy()
            for e, (x, y) in zip(emojis, pos):
                voll.paste(e, (int(zettel.width / 2 + x - e.width / 2), int(zettel.height / 2 + y - e.height / 2)), e)
            return voll
    if v["typ"] == "zahlenstrahl" and v.get("von") is not None and v.get("bis") is not None:
        return _zahlenstrahl(v)
    if v["typ"] == "kennzeichen":
        k = kennzeichen(v["text"])
        return k.resize((int(k.width * 0.86), int(k.height * 0.86)))
    if v["typ"] in ("bild", "kreis", "balken"):
        img = {"bild": lambda: _foto(v, nachweise), "kreis": lambda: _kreis(v), "balken": lambda: _balken(v)}[v["typ"]]()
        q = min(1.0, VIS_MAX[0] / img.width, VIS_MAX[1] / img.height)
        return img.resize((int(img.width * q), int(img.height * q)), Image.LANCZOS) if q < 1 else img
    # Text als Zettel, der an die Tafel geklebt ist
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    g = 110
    f = font("marker", g)
    while tmp.textlength(v["text"], font=f) > 740 and g > 50:
        g -= 6
        f = font("marker", g)
    w = int(tmp.textlength(v["text"], font=f)) + 110
    img = Image.new("RGBA", (w, 214), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((6, 16, w - 6, 208), fill=(255, 251, 235))
    d.text((55, 112 - g * 0.72), v["text"], font=f, fill=(30, 30, 40))
    for x in (30, w - 110):   # Klebestreifen
        d.rectangle((x, 0, x + 80, 34), fill=(250, 240, 200, 200))
    return img.rotate(-1.5, expand=True, resample=Image.BICUBIC)


def _blase(img, text, kopf, a, skala):
    """Sprechblase links unten neben dem Professor, Zipfel zeigt auf seinen Kopf."""
    if a <= 0.01:
        return
    f = font("hand", 54)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))

    def umbruch(f):
        zeilen, z = [], ""
        for w in text.split():
            t = (z + " " + w).strip()
            if tmp.textlength(t, font=f) <= 500 or not z:
                z = t
            else:
                zeilen.append(z)
                z = w
        return zeilen + [z]
    zeilen = umbruch(f)
    if len(zeilen) > 4:
        f = font("hand", 44)
        zeilen = umbruch(f)
    zh = int(f.size * 1.12)
    bw = int(max(tmp.textlength(z, font=f) for z in zeilen)) + 70
    bh = zh * len(zeilen) + 46
    oy = 1000
    ebene = Image.new("RGBA", (B, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(ebene)
    bx, by = 30, 1040 - oy
    # Zipfel: von der rechten Blasenkante zum Kopf
    spitze = (kopf[0] - 100, kopf[1] + 24 - oy)
    basis = [(bx + bw - 10, by + 34), (bx + bw - 10, by + 96)]
    d.polygon([basis[0], spitze, basis[1]], fill=(255, 255, 255), outline=(34, 30, 38))
    d.line([basis[0], spitze, basis[1]], fill=(34, 30, 38), width=6, joint="curve")
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=36, fill=(255, 255, 255), outline=(34, 30, 38), width=6)
    d.polygon([(basis[0][0] - 4, basis[0][1] + 6), (spitze[0] - 14, spitze[1] + 2),
               (basis[1][0] - 4, basis[1][1] - 6)], fill=(255, 255, 255))
    for i, zl in enumerate(zeilen):
        d.text((bx + (bw - tmp.textlength(zl, font=f)) / 2, by + 18 + i * zh), zl, font=f, fill=(34, 30, 38))
    if skala < 0.999:   # kleines Aufploppen aus Richtung Professor
        ebene = ebene.resize((int(B * skala), int(500 * skala)))
        x, y = int(spitze[0] * (1 - skala)), int(oy + spitze[1] * (1 - skala))
    else:
        x, y = 0, oy
    if a < 1:
        ebene.putalpha(ebene.getchannel("A").point(lambda v: int(v * a)))
    img.paste(ebene, (x, y), ebene)


def _einblenden(img, bild, cx, cy, fortschritt, alpha=1.0):
    """Kreide-Text von links nach rechts "schreiben"."""
    if fortschritt <= 0:
        return
    w = int(bild.width * clamp(fortschritt))
    if w <= 0:
        return
    teil = bild.crop((0, 0, w, bild.height))
    if alpha < 1:
        teil.putalpha(teil.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(teil, (int(cx - bild.width / 2), int(cy - bild.height / 2)), teil)


# ---------- Zeitplan ----------
def _stille_weg(st, schwelle=0.012, rand=0.06):
    """Stille am Anfang/Ende eines Satzes kappen (laesst 60 ms Luft)."""
    a = np.abs(np.asarray(st, dtype=np.float32))
    idx = np.where(a > schwelle)[0]
    if len(idx) == 0:
        return st
    r = int(rand * audio.SR)
    return st[max(0, idx[0] - r): min(len(st), idx[-1] + r)]


def _tempo(st, f):
    """Sprechtempo mit ffmpeg atempo (Tonhoehe bleibt gleich)."""
    import subprocess
    if f <= 1.01:
        return st
    roh = np.asarray(st, dtype=np.float32).tobytes()
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(audio.SR), "-ac", "1", "-i", "pipe:0",
                        "-filter:a", f"atempo={f:.3f}", "-f", "f32le", "-ar", str(audio.SR), "-ac", "1", "pipe:1"],
                       input=roh, capture_output=True)
    if p.returncode != 0 or not p.stdout:
        return st
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def _zeitplan(dauern):
    """dauern: Sprechdauer je Satz. Gibt Szenen mit Start/Ende zurück."""
    plan, t = [], 0.0
    d_hook = max(2.0, dauern["hook"] + 0.3)
    plan.append(("hook", 0, t, t + d_hook))
    t += d_hook
    for i in range(len(dauern["ansagen"])):
        start = t
        timer = start + max(0.7, dauern["ansagen"][i] + 0.1)
        aufl = timer + T_TIMER
        ende = aufl + max(1.2, dauern["antworten"][i] + 0.35)
        plan.append(("stufe", i, start, ende, timer, aufl))
        t = ende
    d_ende = max(2.4, dauern["ende"] + 0.6)
    plan.append(("ende", 0, t, t + d_ende))
    return plan, t + d_ende


def render(auftrag, ausgabe, variante=None):
    fr = auftrag["fragen"][:5]
    texte = sprechtexte(auftrag)
    reihe = [texte["hook"]] + texte["ansagen"] + texte["antworten"] + [texte["ende"]]

    stimmen = [None] * len(reihe)
    if variante and variante != "keine":
        from shorts.engine import stimme
        stimmen = stimme.fuer_szenen(reihe, variante, auftrag.get("stimm_design", "quizgang"))

    def _dauer(k, txt):
        st = stimmen[k]
        return len(st) / audio.SR if st is not None else 0.062 * len(txt) + 0.3

    n5 = len(fr)
    dauern = {"hook": _dauer(0, reihe[0]),
              "ansagen": [_dauer(1 + i, reihe[1 + i]) for i in range(n5)],
              "antworten": [_dauer(1 + n5 + i, reihe[1 + n5 + i]) for i in range(n5)],
              "ende": _dauer(len(reihe) - 1, reihe[-1])}
    plan, dauer = _zeitplan(dauern)
    # Zeitbudget: zu lang -> Wissenssatz ("fakt") von vorne nach hinten weglassen, Stufe 5 behält ihn am längsten
    if not auftrag.get("sprechen", {}).get("antworten"):
        for i in [0, 1, 2, 3, 4][:n5]:  # notfalls auch Stufe 5
            if dauer <= ZIEL_DAUER:
                break
            if not fr[i].get("fakt"):
                continue
            k = 1 + n5 + i
            kurz = AUFLOESUNG_FAKT[i].format(a=_sprech_antwort(fr[i]["antwort"]))
            kurz = kurz[:1].upper() + kurz[1:]
            reihe[k] = kurz
            if stimmen[k] is not None:
                from shorts.engine import stimme
                stimmen[k] = stimme.fuer_szenen([kurz], variante, auftrag.get("stimm_design", "quizgang"))[0]
            dauern["antworten"][i] = _dauer(k, kurz)
            plan, dauer = _zeitplan(dauern)
    # Immer noch zu lang: Stille an den Satzrändern kappen, dann notfalls Stimme leicht beschleunigen (max. 12 %)
    if dauer > ZIEL_DAUER and any(st is not None for st in stimmen):
        stimmen = [_stille_weg(st) if st is not None else None for st in stimmen]
        dauern = {"hook": _dauer(0, reihe[0]), "ansagen": [_dauer(1 + i, reihe[1 + i]) for i in range(n5)],
                  "antworten": [_dauer(1 + n5 + i, reihe[1 + n5 + i]) for i in range(n5)],
                  "ende": _dauer(len(reihe) - 1, reihe[-1])}
        plan, dauer = _zeitplan(dauern)
        if dauer > ZIEL_DAUER:
            sprech = dauern["hook"] + sum(dauern["ansagen"]) + sum(dauern["antworten"]) + dauern["ende"]
            f = min(1.12, sprech / max(1.0, sprech - (dauer - ZIEL_DAUER)))
            stimmen = [_tempo(st, f) if st is not None else None for st in stimmen]
            dauern = {"hook": _dauer(0, reihe[0]), "ansagen": [_dauer(1 + i, reihe[1 + i]) for i in range(n5)],
                      "antworten": [_dauer(1 + n5 + i, reihe[1 + n5 + i]) for i in range(n5)],
                      "ende": _dauer(len(reihe) - 1, reihe[-1])}
            plan, dauer = _zeitplan(dauern)
            print(f"Professor Clever: Tempo x{f:.2f}")
    print(f"Professor Clever: {dauer:.1f} s")

    # Wann spricht der Professor was? (start, dauer, text, stimm-index)
    reden = [(0.35, dauern["hook"], reihe[0], 0)]
    for sz in plan:
        if sz[0] == "stufe":
            i = sz[1]
            reden.append((sz[2] + 0.15, dauern["ansagen"][i], reihe[1 + i], 1 + i))
            reden.append((sz[5] + 0.35, dauern["antworten"][i], reihe[1 + n5 + i], 1 + n5 + i))
        elif sz[0] == "ende":
            reden.append((sz[2] + 0.2, dauern["ende"], reihe[-1], len(reihe) - 1))

    # ---- Ton ----
    spur = audio.Spur(dauer)
    spur.setze(0.0, audio.jingle(), 0.9)
    spur.setze(0.25, audio.kreide(0.9, 1), 0.8)
    for sz in plan:
        if sz[0] == "stufe":
            _, i, start, ende, timer, aufl = sz
            spur.setze(start + 0.02, audio.pop(), 0.7)
            spur.setze(start + 0.05, audio.kreide(0.5, 10 + i), 0.7)
            v = fr[i]["visual"]
            if v["typ"] == "emoji" and v.get("emoji"):
                for j in range(min(4, len(_emoji_liste(v["emoji"])))):
                    spur.setze(start + EMOJI_START + j * EMOJI_TAKT, audio.marimba(523.25 * 2 ** ((j * 4) / 12), 0.4), 0.6)
            if v["typ"] == "entweder_oder":
                spur.setze(aufl + 0.3, audio.kreide(0.4, 40 + i), 0.8)
            for k in range(3):
                spur.setze(timer + k * TICK, audio.klopf(), 0.9)
            spur.setze(aufl, audio.richtig(), 0.75)
            spur.setze(aufl + 0.05, audio.kreide(0.55, 20 + i), 0.8)
            spur.setze(ende - 0.25, audio.whoosh(), 0.5)
        elif sz[0] == "ende":
            spur.setze(sz[2] + 0.05, audio.glocke(), 0.7)
            spur.setze(sz[2] + 0.1, audio.kreide(0.9, 3), 0.7)
    for (t0, _, _, k) in reden:
        if stimmen[k] is not None:
            spur.stimme(t0, stimmen[k])
    # Lautstärke-Kurve der Stimme für die Mundbewegung
    fenster = audio.SR // FPS
    lautheit = np.array([np.sqrt(np.mean(spur.voice[i * fenster:(i + 1) * fenster] ** 2) + 1e-12)
                         for i in range(int(dauer * FPS) + 1)])
    lautheit = np.clip(lautheit / (np.percentile(lautheit[lautheit > 1e-4], 90) if np.any(lautheit > 1e-4) else 1),
                       0, 1)

    # ---- Bild ----
    bg = _hintergrund()
    nachweise = []
    bilder = [_visual(q["visual"], nachweise) for q in fr]
    fakt_bilder = [_visual(q["fakt_visual"], nachweise) if q.get("fakt_visual") else None for q in fr]
    # Neue Visual-Typen: Emojis ploppen einzeln rein; bei "entweder_oder" wird nach der Auflösung markiert
    emoji_teile = [_emoji_zettel(q["visual"]) if q["visual"]["typ"] == "emoji" and q["visual"].get("emoji") else None
                   for q in fr]
    aufl_bilder = [_entweder_oder(q["visual"], q["antwort"])
                   if q["visual"]["typ"] == "entweder_oder" and q["visual"].get("links") and q["visual"].get("rechts")
                   else None for q in fr]
    quiz_zs = [q["visual"] if q["visual"]["typ"] == "zahlenstrahl" and q["visual"].get("von") is not None else None
               for q in fr]
    fragen_k = [kreide(q.get("frage", auftrag["frage"]), 54, max_b=920) for q in fr]
    vis_y = [max(_VIS_Y, TAFEL[1] + 165 + fk.height + 6 + max(b.height, (fb.height if fb else 0)) / 2)
             for fk, b, fb in zip(fragen_k, bilder, fakt_bilder)]
    tx0, ty0, tx1, ty1 = TAFEL
    tmitte = (tx0 + tx1) / 2
    logo = kreide("QUIZ DES TAGES", 44, (253, 224, 71), art="marker")
    hook_k = kreide(auftrag["hook"], 96, max_b=860)
    unter_k = kreide((auftrag.get("loops") or {}).get("chip") or "5 Stufen · 3 Sekunden", 58, (253, 224, 71),
                     max_b=880)
    stufe_k = [kreide(f"Stufe {i + 1} · {STUFEN[i][0]}", 56, STUFEN[i][1], art="marker") for i in range(n5)]
    antw_k = [_antwort_kreide(q["antwort"]) for q in fr]
    zus_k = [kreide(q.get("zusatz", ""), 42, (200, 230, 210), max_b=640) if q.get("zusatz") else None for q in fr]
    ende_k = kreide(auftrag.get("ende", "Wie viele hattest du?"), 100, max_b=860)
    ende2_k = kreide("Schreib's in die Kommentare!", 60, (253, 224, 71))
    zahlen_k = [kreide(z, 170, (255, 255, 255), art="marker") for z in ("3", "2", "1")]

    r = Render(ausgabe, dauer)
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img, "RGBA")
        img.paste(logo, (tx0 + 24, ty0 + 14), logo)
        # Fortschritt: 5 Kreide-Kreise oben rechts
        szene = next(s for s in plan if s[2] <= t < s[3]) if t < plan[-1][3] else plan[-1]
        fertig = 0
        for s in plan:
            if s[0] == "stufe" and t >= s[5]:
                fertig += 1
        for k in range(5):
            cx, cy = tx1 - 250 + k * 50, ty0 + 46
            if k < fertig:
                d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=STUFEN[k][1] + (230,))
            else:
                d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), outline=(235, 235, 230, 150), width=4)

        pose, zeiger = "reden", None
        if szene[0] == "hook":
            lt = t - szene[2]
            _einblenden(img, hook_k, tmitte, 540, lt / 0.7)
            _einblenden(img, unter_k, tmitte, 760, (lt - 0.8) / 0.5)
            pose = "zeigen" if 0.9 < lt < 1.8 else "reden"
            zeiger = (tmitte, 600)
        elif szene[0] == "stufe":
            _, i, start, ende, timer, aufl = szene
            lt = t - start
            img.paste(stufe_k[i], (int(tmitte - stufe_k[i].width / 2), ty0 + 90), stufe_k[i])
            fk = fragen_k[i]
            img.paste(fk, (int(tmitte - fk.width / 2), ty0 + 165), fk)
            # Nach der Auflösung wechselt das Bild zur Erklär-Grafik (z. B. Kreisdiagramm), wenn es eine gibt
            wechsel = aufl + 1.3
            if fakt_bilder[i] is not None and t >= wechsel:
                skaliert_einfuegen(img, fakt_bilder[i], tmitte, vis_y[i], max(0.01, ease_out_back(clamp((t - wechsel) / 0.35))))
            elif emoji_teile[i] is not None:
                zettel, emojis, pos = emoji_teile[i]
                skaliert_einfuegen(img, zettel, tmitte, vis_y[i], max(0.01, ease_out_back(clamp(lt / 0.35))))
                for j, (e, (ex, ey)) in enumerate(zip(emojis, pos)):
                    p = clamp((lt - EMOJI_START - j * EMOJI_TAKT) / 0.25)
                    if p > 0:
                        skaliert_einfuegen(img, e, tmitte + ex, vis_y[i] + ey, max(0.01, ease_out_back(p, 2.6)))
            elif quiz_zs[i] is not None:
                v_ = quiz_zs[i]
                wert_ = _zahl_aus(fr[i]["antwort"]) if t >= aufl else None
                zg = None if t >= aufl else 0.5 + 0.42 * math.sin(lt * 2.4) * (1 - clamp((t - timer) / 2.5) * 0.3)
                skaliert_einfuegen(img, _zahlenstrahl(v_, wert_, zg), tmitte, vis_y[i], max(0.01, ease_out_back(clamp(lt / 0.35))))
            elif aufl_bilder[i] is not None and t >= aufl + 0.3:
                skaliert_einfuegen(img, aufl_bilder[i], tmitte, vis_y[i], 1.0)
            else:
                skaliert_einfuegen(img, bilder[i], tmitte, vis_y[i], max(0.01, ease_out_back(clamp(lt / 0.35))))
            d = ImageDraw.Draw(img, "RGBA")
            if t < timer:
                pose, zeiger = "zeigen", (tmitte - 150, vis_y[i])
            elif t < aufl:
                pose = "denken"
                tt = t - timer
                k = min(2, int(tt / TICK))
                puls = 1 + 0.22 * (1 - ease_out_cubic(clamp((tt % TICK) / 0.25)))
                # Kreide-Ring läuft um die Zahl ab
                rest_r = 1 - clamp(tt / (3 * TICK))
                d.arc((tmitte - 90 - 105, 890 - 105, tmitte - 90 + 105, 890 + 105), -90, -90 + 360 * rest_r,
                      fill=STUFEN[i][1] + (230,), width=10)
                skaliert_einfuegen(img, zahlen_k[k], tmitte - 90, 890, puls)
                d = ImageDraw.Draw(img, "RGBA")
                rest = 1 - tt / T_TIMER
                d.line([(tx0 + 90, 962), (tx0 + 90 + (tx1 - tx0 - 400) * rest, 962)],
                       fill=STUFEN[i][1] + (220,), width=12)
            else:
                rt = t - aufl
                pose = "jubel" if rt < 0.9 else "reden"
                _einblenden(img, antw_k[i], tmitte - 90, 890, rt / 0.45)
                if rt < 0.7:                                     # Kreidestaub-Explosion bei der Auflösung
                    rr = np.random.default_rng(i * 7 + 1)
                    for _ in range(26):
                        w_ = rr.uniform(0, 2 * math.pi)
                        v_ = rr.uniform(220, 620)
                        px = tmitte - 90 + math.cos(w_) * v_ * rt
                        py = 890 + math.sin(w_) * v_ * rt + 300 * rt * rt
                        gr = rr.uniform(4, 10) * (1 - rt / 0.7)
                        d.ellipse((px - gr, py - gr, px + gr, py + gr), fill=STUFEN[i][1] + (int(230 * (1 - rt / 0.7)),))
                if zus_k[i] is not None:
                    _einblenden(img, zus_k[i], tmitte - 90, 964, (rt - 0.4) / 0.4)
                # Kreide-Haken neben der Antwort
                if rt > 0.45:
                    hx = tmitte - 90 + antw_k[i].width / 2 + 30
                    p = clamp((rt - 0.45) / 0.25)
                    pts = [(hx, 890), (hx + 22, 915), (hx + 70, 850)]
                    if p < 0.4:
                        pts = [pts[0], (hx + 22 * p / 0.4, 890 + 25 * p / 0.4)]
                    else:
                        q = (p - 0.4) / 0.6
                        pts = [pts[0], pts[1], (hx + 22 + 48 * q, 915 - 65 * q)]
                    d.line(pts, fill=(134, 239, 172, 240), width=12, joint="curve")
        else:
            lt = t - szene[2]
            _einblenden(img, ende_k, tmitte, 520, lt / 0.6)
            _einblenden(img, ende2_k, tmitte, 740, (lt - 0.7) / 0.5)
            pose = "jubel" if lt > dauern["ende"] + 0.2 else "reden"

        mund = float(lautheit[min(fi, len(lautheit) - 1)])
        spricht = None
        for (t0, dd, txt, k) in reden:
            if t0 <= t < t0 + dd + 0.35:
                spricht = (t0, dd, txt)
        if stimmen[0] is None and spricht and t < spricht[0] + spricht[1]:
            mund = 0.5 + 0.5 * math.sin(t * 26)
        ImageDraw.Draw(img, "RGBA").ellipse((PROF_X - 120, PROF_FUSS - 14, PROF_X + 120, PROF_FUSS + 18),
                                            fill=(0, 0, 0, 70))      # weicher Schatten unter dem Professor
        kopf = professor(img, PROF_X, PROF_FUSS, PROF_S, t, pose, mund, fi, zeiger)
        if spricht:
            ein = clamp((t - spricht[0]) / 0.2)
            aus = clamp((spricht[0] + spricht[1] + 0.35 - t) / 0.2)
            _blase(img, spricht[2], kopf, min(ein, aus), 0.85 + 0.15 * ease_out_back(ein))
        r.frame(img)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = auftrag.get("musik_seed", zlib.crc32(json.dumps(auftrag, sort_keys=True).encode()) % 1000)
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.3, stil=auftrag.get("musik_stil", "professor"))
        r.fertig(w.name)
    with open(ausgabe + ".nachweise.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(nachweise))
    if any(s is not None for s in stimmen):
        from shorts.engine import stimme
        with open(ausgabe + ".sprechtext.txt", "w", encoding="utf-8") as f:
            f.write(" ".join(stimme.sprechbar(x) for x, st in zip(reihe, stimmen) if st is not None))
    return ausgabe


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
