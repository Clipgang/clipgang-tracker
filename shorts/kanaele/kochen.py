"""2-Euro-Küche: Budget-Rezepte mit Stimme, Fotos und Preis-Stickern.

Die Stimme gibt das Tempo vor: jede Szene dauert so lange wie ihr gesprochener Text.
Bilder kommen automatisch über engine.quellen (Pexels, sonst Wikimedia Commons, nur freie Lizenzen).

Szenen-Typen: hook, zutaten, schritt, summe, ende (jeweils mit "sprechen" und "bild").
Aufruf: python -m shorts.kanaele.kochen auftrag.json ausgabe.mp4 [stimmvariante]
"""
import json
import sys
import tempfile
import zlib

from PIL import Image, ImageDraw, ImageFilter

from shorts.engine import audio
from shorts.engine.video import (B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic, font,
                                 skaliert_einfuegen, text_mitte)

GELB = (255, 210, 63)
DUNKEL = (24, 18, 12)
MIN_DAUER = {"hook": 2.4, "zutaten": 5.0, "schritt": 2.6, "summe": 3.2, "ende": 2.6}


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


def render(a, ausgabe, variante=None):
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
        dauern.append(max(MIN_DAUER[s["typ"]], lang))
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
        if s["typ"] == "summe":
            spur.setze(t0 + 0.4, audio.zaehlen(1.1), 0.7)
            spur.setze(t0 + 1.5, audio.kaching(), 0.8)
        t0 += dauern[i]

    # 4) Bild
    r = Render(ausgabe, dauer)
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        i = max(j for j, st in enumerate(starts) if st <= t)
        s, lt, dd = szenen[i], t - starts[i], dauern[i]
        typ = s["typ"]
        unscharf = typ in ("zutaten", "summe", "ende")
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
            text_mitte(ImageDraw.Draw(eb), 20, s["titel"], font("black", 110), stroke=8)
            skaliert_einfuegen(img, eb, B / 2, 560, max(0.01, p))
            if lt > 0.5:
                skaliert_einfuegen(img, _sticker(s["sticker"], 64), B / 2 + 60, 900,
                                   ease_out_back((lt - 0.5) / 0.35))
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
            text_mitte(d, 1090, s.get("hinweis", ""), font("bold", 38), fill=(230, 230, 230))
        elif typ == "ende":
            p = ease_out_back(lt / 0.45)
            eb = Image.new("RGBA", (B, 700), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            yb = text_mitte(de, 20, s["text"], font("black", 100), stroke=7)
            text_mitte(de, yb + 30, "Schreib's in die Kommentare", font("bold", 54), fill=GELB)
            skaliert_einfuegen(img, eb, B / 2, 700, max(0.01, p))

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
