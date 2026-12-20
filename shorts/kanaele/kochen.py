"""2-Euro-Küche: Budget-Rezepte mit Stimme, Fotos und Preis-Stickern.

Die Stimme gibt das Tempo vor: jede Szene dauert so lange wie ihr gesprochener Text.
Bilder kommen automatisch über engine.quellen (Pexels, sonst Wikimedia Commons, nur freie Lizenzen).

Szenen-Typen: hook, zutaten, schritt, summe, vergleich, ende (jeweils mit "sprechen" und "bild").
Aufruf: python -m shorts.kanaele.kochen auftrag.json ausgabe.mp4 [stimmvariante]
"""
import json
import sys
import tempfile
import zlib

from PIL import Image, ImageDraw, ImageFilter

from shorts.engine import audio
from shorts.kanaele.gymfakten import Partikel
from shorts.engine.video import (B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic, font,
                                 skaliert_einfuegen, text_mitte)

GELB = (255, 210, 63)
DUNKEL = (24, 18, 12)
KARTE_X = (250, 690)          # Karten-Mitten: rechts bleiben 140 px frei für die YouTube-Knöpfe
MIN_DAUER = {"hook": 2.4, "zutaten": 5.0, "schritt": 2.6, "summe": 3.2, "vergleich": 5.0, "ende": 2.6}


def preis(x):
    return f"{x:.2f} €".replace(".", ",")


def _cover(pfad, zoom=1.12):
    """Bild so zuschneiden, dass es 9:16 füllt, mit Reserve für den Zoom."""
    if not pfad:
        img = Image.new("RGB", (B, H), (60, 40, 25))
    else:
        img = Image.open(pfad).convert("RGB")
    zb, zh = int(B * zoom), int(H * zoom)
    s = max(zb / img.width, zh / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x, y = (img.width - zb) // 2, (img.height - zh) // 2
    return img.crop((x, y, x + zb, y + zh))


def _kenburns(gross, p, unscharf=False):
    zoom = 1.12 - 0.1 * p          # langsam reinzoomen
    w, h = int(B * zoom), int(H * zoom)
    x, y = (gross.width - w) // 2, (gross.height - h) // 2
    img = gross.crop((x, y, x + w, y + h)).resize((B, H), Image.BILINEAR)
    if unscharf:
        img = img.filter(ImageFilter.GaussianBlur(18))
    return img


def _abdunkeln(img, staerke=150):
    ov = Image.new("RGBA", (B, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(0, H, 8):
        rel = abs(y / H - 0.5) * 2           # oben und unten dunkler
        d.rectangle((0, y, B, y + 8), fill=(0, 0, 0, int(staerke * (0.45 + 0.55 * rel))))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def _sticker(text, groesse=56, winkel=-6):
    f = font("black", groesse)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(tmp.textlength(text, font=f)) + 60
    st = Image.new("RGBA", (w, groesse + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    d.rounded_rectangle((0, 0, w, groesse + 50), radius=22, fill=GELB)
    d.text((30, 18), text, font=f, fill=DUNKEL)
    return st.rotate(winkel, expand=True, resample=Image.BICUBIC)


def _untertitel(d, text, lt, dauer_stimme):
    """Untertitel in 3-Wort-Häppchen, aktives Häppchen gelb, synchron zur Stimme."""
    worte = text.split()
    teile = [" ".join(worte[i:i + 3]) for i in range(0, len(worte), 3)]
    if not teile or dauer_stimme <= 0 or lt > dauer_stimme + 0.2:
        return
    laengen = [len(t) + 2 for t in teile]
    ges = sum(laengen)
    acc, aktiv = 0.0, len(teile) - 1
    for i, l in enumerate(laengen):
        acc += l / ges * dauer_stimme
        if lt < acc:
            aktiv = i
            break
    txt = teile[aktiv]
    groesse = 72
    f = font("black", groesse)
    while d.textlength(txt, font=f) > 960 and groesse > 44:
        groesse -= 4
        f = font("black", groesse)
    w = d.textlength(txt, font=f)
    d.text((B / 2 - w / 2, 1330), txt, font=f, fill=GELB, stroke_width=7, stroke_fill=(0, 0, 0))


def _umbruch(d, text, f, max_b):
    zeilen, z = [], ""
    for w in text.split():
        t = (z + " " + w).strip()
        if d.textlength(t, font=f) <= max_b or not z:
            z = t
        else:
            zeilen.append(z)
            z = w
    return zeilen + [z]


def _timer(text):
    """Runder Timer-Sticker (z. B. "10 Min.") mit kleiner Uhr."""
    g = 300
    st = Image.new("RGBA", (g, g), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    d.ellipse((6, 6, g - 6, g - 6), fill=DUNKEL)
    d.ellipse((18, 18, g - 18, g - 18), fill=GELB)
    d.ellipse((g / 2 - 34, 46, g / 2 + 34, 114), outline=DUNKEL, width=8)
    d.line((g / 2, 80, g / 2, 58), fill=DUNKEL, width=7)
    d.line((g / 2, 80, g / 2 + 18, 86), fill=DUNKEL, width=7)
    d.rectangle((g / 2 - 10, 32, g / 2 + 10, 44), fill=DUNKEL)
    gr = 74
    while d.textlength(text, font=font("black", gr)) > g - 60 and gr > 36:
        gr -= 4
    f = font("black", gr)
    d.text((g / 2 - d.textlength(text, font=f) / 2, 140), text, font=f, fill=DUNKEL)
    return st.rotate(8, expand=True, resample=Image.BICUBIC)


def _vergleich_karte(seite, guenstiger, breite=410, hoehe=620):
    """Karte für die Szene "vergleich": Name, Gesamtpreis, Portionen, gelber Sticker pro Portion."""
    k = Image.new("RGBA", (breite, hoehe), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.rounded_rectangle((0, 0, breite, hoehe), radius=34, fill=(255, 255, 255, 242),
                        outline=GELB if guenstiger else (255, 255, 255), width=10 if guenstiger else 2)
    g = 50
    while True:
        f = font("black", g)
        zeilen = _umbruch(d, seite["name"], f, breite - 50)
        if g <= 30 or (len(zeilen) <= 2 and max(d.textlength(z, font=f) for z in zeilen) <= breite - 40):
            break
        g -= 4
    y = 40
    for z in zeilen:
        d.text((breite / 2 - d.textlength(z, font=f) / 2, y), z, font=f, fill=DUNKEL)
        y += f.size * 1.15
    y = max(y + 20, 170)
    fp = font("black", 96)
    pt = preis(seite["preis"])
    d.text((breite / 2 - d.textlength(pt, font=fp) / 2, y), pt, font=fp, fill=DUNKEL)
    fpo = font("bold", 42)
    por = f"für {seite['portionen']} Portionen"
    d.text((breite / 2 - d.textlength(por, font=fpo) / 2, y + 120), por, font=fpo, fill=(90, 80, 70))
    # gelber Sticker unten
    sy = hoehe - 200
    d.rounded_rectangle((24, sy, breite - 24, hoehe - 30), radius=26, fill=GELB)
    fs = font("black", 74)
    ps = "= " + preis(seite["pro_portion"])
    d.text((breite / 2 - d.textlength(ps, font=fs) / 2, sy + 14), ps, font=fs, fill=DUNKEL)
    fk = font("bold", 38)
    d.text((breite / 2 - d.textlength("pro Portion", font=fk) / 2, sy + 104), "pro Portion", font=fk, fill=DUNKEL)
    return k


def _krone(breite=150):
    h = int(breite * 0.75)
    k = Image.new("RGBA", (breite, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    b = breite
    d.polygon([(8, h - 18), (8, h * 0.3), (b * 0.3, h * 0.6), (b / 2, 8), (b * 0.7, h * 0.6), (b - 8, h * 0.3),
               (b - 8, h - 18)], fill=GELB, outline=DUNKEL)
    d.rectangle((8, h - 26, b - 8, h - 4), fill=GELB, outline=DUNKEL, width=4)
    for x in (b * 0.3, b / 2, b * 0.7):
        d.ellipse((x - 9, h - 24, x + 9, h - 6), fill=(214, 48, 49))
    return k


def _szene_vergleich(img, s, lt):
    """Zwei Karten nebeneinander, die günstigere bekommt die Krone; < 5 Cent Unterschied = UNENTSCHIEDEN."""
    l, r_ = s["links"], s["rechts"]
    diff = abs(l["pro_portion"] - r_["pro_portion"])
    gleich = diff < 0.05
    sieger = None if gleich else (0 if l["pro_portion"] < r_["pro_portion"] else 1)
    d = ImageDraw.Draw(img, "RGBA")
    text_mitte(d, 250, s.get("titel", "Der Preis-Check"), font("black", 70), stroke=5)
    for i, seite in enumerate((l, r_)):
        tk = lt - 0.3 - i * 0.6
        if tk <= 0:
            continue
        karte = _vergleich_karte(seite, sieger == i and lt > 2.4)
        cx = KARTE_X[i]
        dy = 120 * (1 - ease_out_cubic(clamp(tk / 0.35)))
        skaliert_einfuegen(img, karte, cx, 730 + dy, 1.0, alpha=clamp(tk / 0.25))
        d = ImageDraw.Draw(img, "RGBA")
        if seite.get("quelle") and tk > 0.3:
            fq = font("bold", 26)
            for zi, z in enumerate(_umbruch(d, seite["quelle"], fq, 400)[:3]):
                d.text((cx - d.textlength(z, font=fq) / 2, 1058 + zi * 31), z, font=fq, fill=(235, 235, 235),
                       stroke_width=2, stroke_fill=(0, 0, 0))
    if lt > 2.4:
        p = ease_out_back((lt - 2.4) / 0.4)
        if gleich:
            skaliert_einfuegen(img, _sticker("UNENTSCHIEDEN", 76, -5), (KARTE_X[0] + KARTE_X[1]) / 2, 1225,
                               max(0.01, p))
        else:
            cx = KARTE_X[sieger]
            skaliert_einfuegen(img, _krone(120), cx, 372, max(0.01, p))
            skaliert_einfuegen(img, _sticker("GÜNSTIGER", 60, -5), cx, 1225, max(0.01, p))


def render(a, ausgabe, variante=None):
    if a.get("format") == "lang":              # 16:9, 6-10 Minuten (kanaele/lang.py)
        from shorts.kanaele import lang
        return lang.render(a, ausgabe, variante)
    from shorts.engine import quellen
    variante = variante or a.get("stimme", "qwen")
    szenen = a["szenen"]

    # 1) Stimme pro Szene -> Dauer
    stimmen = []
    for s in szenen:
        if variante == "keine" or not s.get("sprechen"):
            stimmen.append(None)
            continue
        from shorts.engine import stimme
        stimmen.append(stimme.fuer_szenen([s["sprechen"]], variante, "kochen")[0])
    dauern = []
    for s, st in zip(szenen, stimmen):
        lang = (len(st) / audio.SR + 0.35) if st is not None else 0
        dauern.append(max(MIN_DAUER[s["typ"]] + (1.6 if s.get("vergleich") else 0), lang))
    dauer = sum(dauern)

    # 2) Bilder automatisch suchen
    nachweise, bilder = [], []
    for s in szenen:
        pfad, nachweis = quellen.bild(s["bild"]) if s.get("bild") else (None, None)
        if nachweis and nachweis not in nachweise:
            nachweise.append(nachweis)
        bilder.append(_cover(pfad))

    # 3) Audio
    spur = audio.Spur(dauer)
    starts, t0 = [], 0.0
    knall = []                                   # Konfetti bei Preis-Auflösungen (Dopamin-Moment)
    for i, s in enumerate(szenen):
        starts.append(t0)
        if stimmen[i] is not None:
            spur.stimme(t0 + 0.15, stimmen[i])
        if t0 > 0:
            spur.setze(t0 - 0.25, audio.whoosh(), 0.5)
        if s["typ"] == "zutaten":
            n = len(s["liste"])
            for k in range(n):
                spur.setze(t0 + 0.4 + k * (dauern[i] - 1.2) / n, audio.pop(), 0.6)
        if s["typ"] == "vergleich":
            spur.setze(t0 + 0.3, audio.pop(), 0.6)
            spur.setze(t0 + 0.9, audio.pop(), 0.6)
            spur.setze(t0 + 2.4, audio.kaching(), 0.8)
        if s["typ"] == "summe":
            spur.setze(t0 + 0.4, audio.zaehlen(1.1), 0.7)
            spur.setze(t0 + 1.5, audio.kaching(), 0.8)
            knall.append(Partikel("konfetti", t0 + 1.5, i * 13 + 5, cy=700))
        if s["typ"] == "vergleich":
            knall.append(Partikel("konfetti", t0 + 2.4, i * 13 + 7, cy=900))
        t0 += dauern[i]

    # 4) Bild
    r = Render(ausgabe, dauer)
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        i = max(j for j, st in enumerate(starts) if st <= t)
        s, lt, dd = szenen[i], t - starts[i], dauern[i]
        typ = s["typ"]
        unscharf = typ in ("zutaten", "summe", "vergleich", "ende")
        img = _abdunkeln(_kenburns(bilder[i], lt / dd, unscharf), 170 if unscharf else 110)
        d = ImageDraw.Draw(img, "RGBA")
        # Kopf
        fk = font("black", 40)
        kw = d.textlength("KOCHEN FÜR LAU", font=fk)
        d.rounded_rectangle((B / 2 - kw / 2 - 26, 136, B / 2 + kw / 2 + 26, 200), radius=32, fill=GELB)
        d.text((B / 2 - kw / 2, 144), "KOCHEN FÜR LAU", font=fk, fill=DUNKEL)

        if typ == "hook":
            p = ease_out_back(lt / 0.45)
            eb = Image.new("RGBA", (B, 600), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            g = 110
            while g > 70 and max(de.textlength(w, font=font("black", g)) for w in s["titel"].split()) > 900:
                g -= 6
            text_mitte(de, 20, s["titel"], font("black", g), stroke=8, max_b=900)
            skaliert_einfuegen(img, eb, B / 2, 560, max(0.01, p))
            if lt > 0.5:
                skaliert_einfuegen(img, _sticker(s["sticker"], 64), B / 2 + 60, 900,
                                   ease_out_back((lt - 0.5) / 0.35))
            if s.get("timer") and lt > 0.8:
                skaliert_einfuegen(img, _timer(s["timer"]), 800, 1135,
                                   max(0.01, 0.8 * ease_out_back((lt - 0.8) / 0.35)))
        elif typ == "zutaten":
            text_mitte(d, 300, s.get("titel", "Das brauchst du"), font("black", 74), stroke=5)
            n = len(s["liste"])
            for k, z in enumerate(s["liste"]):
                tk = lt - 0.4 - k * (dd - 1.2) / n
                if tk < 0:
                    continue
                y = 520 + k * 120
                dx = 80 * (1 - ease_out_cubic(tk / 0.25))
                al = int(255 * clamp(tk / 0.2))
                d.rounded_rectangle((90 + dx, y, 990 + dx, y + 96), radius=26, fill=(255, 255, 255, int(al * 0.94)))
                d.text((125 + dx, y + 20), z["name"], font=font("bold", 48), fill=DUNKEL + (al,))
                pt = preis(z["preis"])
                fp = font("black", 48)
                pw = d.textlength(pt, font=fp)
                d.rounded_rectangle((960 + dx - pw - 40, y + 14, 970 + dx, y + 82), radius=18, fill=GELB + (al,))
                d.text((965 + dx - pw - 20, y + 20), pt, font=fp, fill=DUNKEL + (al,))
        elif typ == "schritt":
            nr = str(s["nr"])
            d.ellipse((90, 300, 210, 420), fill=GELB)
            fn = font("black", 80)
            d.text((150 - d.textlength(nr, font=fn) / 2, 312), nr, font=fn, fill=DUNKEL)
            f = font("black", 66)
            d.text((240, 318), s["titel"], font=f, fill="white", stroke_width=5, stroke_fill=(0, 0, 0))
        elif typ == "summe":
            text_mitte(d, 420, "Alles zusammen", font("black", 70), stroke=5)
            wert = s["gesamt"] * ease_out_cubic(clamp((lt - 0.4) / 1.1))
            fz = font("black", 170)
            tz = preis(wert)
            d.text((B / 2 - d.textlength(tz, font=fz) / 2, 560), tz, font=fz, fill="white",
                   stroke_width=6, stroke_fill=(0, 0, 0))
            if lt > 1.5:
                skaliert_einfuegen(img, _sticker(f"= {preis(s['pro_portion'])} pro Portion", 76, -4),
                                   B / 2, 940, ease_out_back((lt - 1.5) / 0.4))
                d = ImageDraw.Draw(img, "RGBA")
            vg = s.get("vergleich")
            if vg and lt > 2.3:                           # Fertig-Set rot durchgestrichen + grüner Sparbetrag
                rot = _sticker(f"{vg['text']} {preis(vg['preis'])}", 64, 3)
                rot_f = Image.new("RGBA", rot.size, (200, 40, 45, 255))
                rot_f.putalpha(rot.getchannel("A"))
                dr = ImageDraw.Draw(rot_f)
                dr.text((rot.width / 2, rot.height / 2), f"{vg['text']} {preis(vg['preis'])}", font=font("black", 64),
                        fill="white", anchor="mm")
                dr.line((20, rot.height / 2 + 4, rot.width - 20, rot.height / 2 - 4), fill=(20, 20, 20, 235), width=6)
                skaliert_einfuegen(img, rot_f, B / 2, 1110, ease_out_back((lt - 2.3) / 0.4))
                if lt > 3.0 and vg["preis"] > s["gesamt"]:
                    gr = _sticker(f"Du sparst {preis(vg['preis'] - s['gesamt'])}", 70, -3)
                    gf = Image.new("RGBA", gr.size, (46, 160, 90, 255))
                    gf.putalpha(gr.getchannel("A"))
                    ImageDraw.Draw(gf).text((gr.width / 2, gr.height / 2), f"Du sparst {preis(vg['preis'] - s['gesamt'])}",
                                            font=font("black", 70), fill="white", anchor="mm")
                    skaliert_einfuegen(img, gf, B / 2, 1270, ease_out_back((lt - 3.0) / 0.4))
                d = ImageDraw.Draw(img, "RGBA")
            text_mitte(d, 1380 if vg else 1090, s.get("hinweis", ""), font("bold", 38), fill=(230, 230, 230))
        elif typ == "vergleich":
            _szene_vergleich(img, s, lt)
        elif typ == "ende":
            p = ease_out_back(lt / 0.45)
            eb = Image.new("RGBA", (B, 700), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            yb = text_mitte(de, 20, s["text"], font("black", 100), stroke=7)
            text_mitte(de, yb + 30, "Schreib's in die Kommentare", font("bold", 54), fill=GELB)
            skaliert_einfuegen(img, eb, B / 2, 780 if a.get("teaser") else 700, max(0.01, p))

        d = ImageDraw.Draw(img, "RGBA")
        # Sichtbarer Open Loop unter dem Kopf, Teaser aufs nächste Rezept am Ende
        lo = a.get("loops") or {}
        if lo.get("chip") and 0.9 <= t < starts[-2] if len(starts) > 1 else False:
            fc = font("bold", 34)
            tw = d.textlength(lo["chip"], font=fc)
            d.rounded_rectangle((B / 2 - tw / 2 - 26, 214, B / 2 + tw / 2 + 26, 266), radius=26, fill=(255, 255, 255, 235))
            d.text((B / 2 - tw / 2, 220), lo["chip"], font=fc, fill=DUNKEL)
        if a.get("teaser") and typ == "ende" and lt > 0.7:
            skaliert_einfuegen(img, _sticker(a["teaser"], 46, 3), B / 2, 330, ease_out_back(clamp((lt - 0.7) / 0.35)))
            d = ImageDraw.Draw(img, "RGBA")
        for pa in knall:
            pa.zeichne(d, t)
        wack = max((t - pa.t0 for pa in knall if 0 <= t - pa.t0 < 0.3), default=None)
        if wack is not None:
            from shorts.kanaele.gymfakten import _shake
            img = _shake(img, wack, 12)
            d = ImageDraw.Draw(img, "RGBA")
        if stimmen[i] is not None:
            _untertitel(d, s["sprechen"], lt - 0.15, len(stimmen[i]) / audio.SR)
        r.frame(img)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = a.get("musik_seed", zlib.crc32(json.dumps(a, sort_keys=True).encode()) % 1000)
        stile = ["lofi", "minimal", "house"]
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.22,
                      stil=a.get("musik_stil", stile[seed % len(stile)]))
        r.fertig(w.name)
    # Bildnachweise für die YouTube-Beschreibung
    with open(ausgabe + ".nachweise.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(nachweise))
    from shorts.engine import stimme as _st
    with open(ausgabe + ".sprechtext.txt", "w", encoding="utf-8") as f:
        f.write(" ".join(_st.sprechbar(s["sprechen"]) for s, v in zip(szenen, stimmen) if v is not None))
    return ausgabe


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
