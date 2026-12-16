"""Gym Fakten: Format "Mythos oder Fakt".

Ablauf (ca. 22 s):
  hook        Behauptung groß + "MYTHOS ODER FAKT?"
  abstimmung  2 Buttons pulsieren, 2 Ticks: Zuschauer entscheidet selbst
  stempel     MYTHOS (rot) oder FAKT (grün) knallt rein, Bild wackelt kurz
  punkte      Erklärung in 2-4 kurzen Punkten, einer nach dem anderen
  studie      Karte mit Studie und Kernaussage
  ende        Frage an die Community

Aufruf: python -m shorts.kanaele.gymfakten_alt auftrag.json ausgabe.mp4
"""
import json
import math
import re
import sys
import tempfile
import zlib

from PIL import Image, ImageDraw

from shorts.engine import audio
from shorts.engine.video import (B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic,
                                 font, pille, skaliert_einfuegen, text_mitte)

from shorts.engine import lowpoly as lp
from PIL import ImageChops

LIME = lp.CYAN
ROT = lp.NEON_ROT
GRUEN = lp.NEON_GRUEN
NETZ = lp.Netz()
T = {"hook": 2.2, "abstimmung": 2.5, "stempel": 2.0, "zahl": 3.0, "ergebnis": 2.8, "punkt": 3.2, "studie": 3.4,
     "ende": 3.0}


def _hintergrund(t, athlet=None):
    """Low-Poly-Netz, optional mit glühendem Athleten (athlet = (cx, boden, skala))."""
    img = NETZ.bild(t)
    if athlet:
        tiefe = 0.55 * (1 - math.cos(t * 2 * math.pi / 1.6)) / 2      # 1,6 s pro Kniebeuge
        f, l = lp.athlet(athlet[0], athlet[1], tiefe, lp.CYAN, athlet[2])
        img = lp.glow(ImageChops.lighter(img, f), l)
    return img, ImageDraw.Draw(img, "RGBA")


def _kopf(d):
    f = font("black", 40)
    txt = "FITWISE"
    w = d.textlength(txt, font=f)
    x = B / 2 - w / 2
    # kleine Hantel
    d.rounded_rectangle((x - 78, 166, x - 30, 176), radius=4, fill=LIME)
    d.rounded_rectangle((x - 84, 154, x - 72, 188), radius=4, fill=LIME)
    d.rounded_rectangle((x - 36, 154, x - 24, 188), radius=4, fill=LIME)
    d.text((x, 148), txt, font=f, fill=LIME)


def _format(a):
    return a.get("format", "mythos_fakt")


def _zahl_text(wert):
    """50 -> '50', 7000 -> '7.000', 0.9 -> '0,9' (deutsch)."""
    if float(wert).is_integer():
        return f"{int(wert):,}".replace(",", ".")
    return f"{wert:,}".replace(",", "_").replace(".", ",").replace("_", ".")


def _mit_einheit(wert, einheit, vorzeichen=""):
    z = vorzeichen + _zahl_text(wert)
    return f"{z} {einheit}".strip() if einheit else z


def _richtig(a):
    """Index der richtigen Option bei 'rechnung': explizit, sonst Zahl im Text, sonst die nächstgelegene Zahl."""
    e = a["ergebnis"]
    if isinstance(e.get("richtig"), int):
        return e["richtig"]
    ziel = _zahl_text(e["wert"])
    zahlen = []
    for i, o in enumerate(a["optionen"]):
        m = re.search(r"\d[\d.]*(,\d+)?", o)
        if m and m.group(0) == ziel:
            return i
        zahlen.append(float(m.group(0).replace(".", "").replace(",", ".")) if m else None)
    kandidaten = [(abs(z - e["wert"]), i) for i, z in enumerate(zahlen) if z is not None]
    return min(kandidaten)[1] if kandidaten else None


def _titel(a):
    """Großer Text im Hook je Format."""
    f = _format(a)
    if f == "erklaert":
        return a["frage"]
    if f in ("zahl", "rechnung"):
        return a["hook"]
    return a["behauptung"]


def _pille(a):
    """Etikett über den Punkten und Farbe."""
    f = _format(a)
    if f == "erklaert":
        return "ERKLÄRT", LIME
    if f == "zahl":
        z = a["zahl"]
        return _mit_einheit(z["wert"], z.get("einheit", ""), z.get("vorzeichen", "")), LIME
    if f == "rechnung":
        e = a["ergebnis"]
        return _mit_einheit(e["wert"], e.get("einheit", "")), LIME
    return a["urteil"].upper(), ROT if a["urteil"].upper() == "MYTHOS" else GRUEN


def _knopf(img, cx, cy, text, farbe, skala=1.0, breite=380, hoehe=170, groesse=64, text_farbe="white"):
    bt = Image.new("RGBA", (breite, hoehe), (0, 0, 0, 0))
    db = ImageDraw.Draw(bt)
    db.rounded_rectangle((0, 0, breite, hoehe), radius=40, fill=farbe)
    f = font("black", groesse)
    while db.textlength(text, font=f) > breite - 50 and groesse > 30:
        groesse -= 4
        f = font("black", groesse)
    db.text((breite / 2 - db.textlength(text, font=f) / 2, hoehe / 2 - groesse * 0.62), text, font=f,
            fill=text_farbe)
    skaliert_einfuegen(img, bt, cx, cy, skala)


def _zeitplan(a):
    f = _format(a)
    plan = [("hook", T["hook"], None)]
    if f == "zahl":
        plan.append(("zahl", T["zahl"], None))
    elif f == "rechnung":
        plan += [("abstimmung", T["abstimmung"], None), ("ergebnis", T["ergebnis"], None)]
    elif f != "erklaert":
        plan += [("abstimmung", T["abstimmung"], None), ("stempel", T["stempel"], None)]
    for i, p in enumerate(a["punkte"][:4]):
        plan.append(("punkt", T["punkt"], i))
    if a.get("studie"):
        plan.append(("studie", T["studie"], None))
    plan.append(("ende", T["ende"], None))
    return plan


def _sprechtexte(a, plan):
    texte = []
    for typ, _, idx in plan:
        if typ == "hook":
            texte.append(_titel(a))
        elif typ == "abstimmung":
            if _format(a) == "rechnung":
                texte.append("Schätz mal: " + ", ".join(a["optionen"][:-1]) + " oder " + a["optionen"][-1] + "?")
            else:
                texte.append("Was denkst du: Mythos oder Fakt?")
        elif typ == "stempel":
            texte.append(a["urteil"] + "!")
        elif typ == "zahl":
            texte.append(_pille(a)[0] + " " + a["zahl"].get("label", ""))
        elif typ == "ergebnis":
            texte.append("Es sind " + _pille(a)[0] + ".")
        elif typ == "punkt":
            texte.append(a["punkte"][idx])
        elif typ == "studie":
            q = a["studie"]["quelle"].replace(",", " aus dem Jahr")
            texte.append(f"Eine Studie von {q} zeigt: {a['studie']['aussage']}")
        else:
            texte.append(a.get("ende", "") + " Schreib's in die Kommentare.")
    # Eigener Sprechtext hat Vorrang (ausformulierte Sätze, Zahlen ausgeschrieben)
    sp = a.get("sprechen", {})
    for i, (typ, _, idx) in enumerate(plan):
        if typ == "punkt" and sp.get("punkte"):
            texte[i] = sp["punkte"][idx]
        elif typ in sp and isinstance(sp[typ], str):
            texte[i] = sp[typ]
    return texte


def render(a, ausgabe, variante=None):
    from shorts.engine import stimme
    plan = _zeitplan(a)
    texte = _sprechtexte(a, plan)
    stimmen = stimme.fuer_szenen(texte, variante or a.get("stimme", "keine"), "gymfakten")
    plan = [(typ, max(dd, len(st) / audio.SR + 0.55) if st is not None else dd, idx)
            for (typ, dd, idx), st in zip(plan, stimmen)]
    dauer = sum(p[1] for p in plan)
    etikett, farbe = _pille(a)
    fmt = _format(a)
    richtig = _richtig(a) if fmt == "rechnung" else None

    spur = audio.Spur(dauer)
    t0 = 0.0
    starts = []
    for (typ, dd, i), st, txt in zip(plan, stimmen, texte):
        starts.append(t0)
        if st is not None:
            spur.stimme(t0 + (0.3 if typ == "stempel" else 0.15), st, txt)
        if typ in ("hook", "punkt", "studie", "ende"):
            spur.setze(t0 + 0.03, audio.pop(), 0.9)
        if typ == "abstimmung":
            spur.setze(t0 + 0.5, audio.tick(), 1.0)
            spur.setze(t0 + 1.5, audio.tick(), 1.0)
        if typ == "stempel":
            spur.setze(t0 + 0.12, audio.wumms(), 1.0)
        if typ == "zahl":
            spur.setze(t0 + 0.3, audio.zaehlen(1.1), 0.8)
            spur.setze(t0 + 1.4, audio.wumms(), 1.0)
        if typ == "ergebnis":
            spur.setze(t0 + 0.12, audio.wumms(), 1.0)
            spur.setze(t0 + 0.2, audio.kaching(), 0.6)
        if t0 > 0 and typ not in ("stempel", "ergebnis"):
            spur.setze(t0 - 0.28, audio.whoosh(), 0.6)
        t0 += dd

    r = Render(ausgabe, dauer)
    r.untertitel(True)
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        k = max(j for j, st in enumerate(starts) if st <= t)
        typ, dd, idx = plan[k]
        lt = t - starts[k]
        athl = (540, 1540, 0.8) if typ in ("hook", "ende") else None
        img, d = _hintergrund(t, athl)
        _kopf(d)

        if typ == "hook":
            p = ease_out_back(lt / 0.45)
            eb = Image.new("RGBA", (B, 800), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            g = 112
            while g > 72 and max(de.textlength(w, font=font("black", g)) for w in _titel(a).split()) > 960:
                g -= 6
            text_mitte(de, 40, _titel(a), font("black", g), stroke=8, max_b=960)
            skaliert_einfuegen(img, eb, B / 2, 620, max(0.01, p))
            hook_pille = {"erklaert": "ERKLÄRT", "zahl": "DIE ZAHL DES TAGES",
                          "rechnung": "SCHÄTZ MAL!"}.get(fmt, "MYTHOS ODER FAKT?")
            if lt > 0.6:
                al = int(255 * clamp((lt - 0.6) / 0.25))
                pille(d, B / 2, 900, hook_pille, font("black", 52), LIME + (al,),
                      text_fill=(8, 12, 30, al))

        elif typ == "abstimmung" and fmt == "rechnung":
            text_mitte(d, 330, _titel(a), font("black", 72), stroke=5)
            text_mitte(d, 610, "Schätz mal!", font("bold", 56), fill=(220, 220, 220))
            for j, opt in enumerate(a["optionen"][:3]):
                puls = 1 + 0.05 * math.sin((lt * 2 + j * 0.7) * math.pi * 2)
                c = (ROT, (255, 150, 30), (120, 90, 255))[j]
                _knopf(img, B / 2, 820 + j * 200, opt, c, puls, breite=640, hoehe=160, groesse=64)
            d = ImageDraw.Draw(img, "RGBA")
            text_mitte(d, 1400, "Schreib's in die Kommentare", font("bold", 44), fill=(170, 170, 170))

        elif typ == "ergebnis":
            e = a["ergebnis"]
            text_mitte(d, 330, _titel(a), font("black", 60), stroke=4)
            p = clamp(lt / 0.18)
            eb = Image.new("RGBA", (B, 260), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            g = 190
            while de.textlength(etikett, font=font("black", g)) > 920 and g > 90:
                g -= 10
            de.text((B / 2 - de.textlength(etikett, font=font("black", g)) / 2, 20), etikett, font=font("black", g),
                    fill=GRUEN, stroke_width=6, stroke_fill=(0, 0, 0))
            skaliert_einfuegen(img, eb, B / 2, 660, 2.0 - ease_out_cubic(p), alpha=clamp(p * 2))
            d = ImageDraw.Draw(img, "RGBA")
            if lt > 0.3:
                text_mitte(d, 810, e.get("text", ""), font("bold", 52),
                           fill=(255, 255, 255, int(255 * clamp((lt - 0.3) / 0.3))))
            for j, opt in enumerate(a["optionen"][:3]):
                ok = j == richtig
                leuchten = ok and lt < 1.6 and int(lt * 4) % 2 == 0
                _knopf(img, B / 2, 1060 + j * 150, opt, GRUEN if ok else (60, 60, 80), 1.08 if leuchten else 1.0,
                       breite=560, hoehe=120, groesse=52, text_farbe=(10, 12, 20) if ok else (160, 160, 175))
            d = ImageDraw.Draw(img, "RGBA")

        elif typ == "zahl":
            z = a["zahl"]
            text_mitte(d, 330, _titel(a), font("black", 64), stroke=4)
            p = ease_out_cubic(clamp((lt - 0.3) / 1.1))
            wert = z["wert"] * p
            anzeige = _zahl_text(int(round(wert)) if float(z["wert"]).is_integer() else round(wert, 1))
            einheit = z.get("einheit", "")
            kurz = len(einheit) <= 2
            anhang = (" " + einheit) if kurz and einheit else ""
            haupt = z.get("vorzeichen", "") + anzeige + anhang
            ziel = z.get("vorzeichen", "") + _zahl_text(z["wert"]) + anhang
            puls = 1 + 0.12 * (1 - ease_out_cubic(clamp((lt - 1.4) / 0.35))) if lt > 1.4 else 1
            eb = Image.new("RGBA", (B, 320), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            g = 240
            while de.textlength(ziel, font=font("black", g)) > 900 and g > 100:
                g -= 10
            de.text((B / 2 - de.textlength(haupt, font=font("black", g)) / 2, 20), haupt, font=font("black", g),
                    fill=LIME, stroke_width=6, stroke_fill=(0, 0, 0))
            skaliert_einfuegen(img, eb, B / 2, 720, puls)
            d = ImageDraw.Draw(img, "RGBA")
            yb = 900
            if einheit and not kurz:
                yb = text_mitte(d, 880, einheit, font("black", 90), fill=LIME, stroke=4) + 10
            if lt > 1.4:
                al = int(255 * clamp((lt - 1.4) / 0.3))
                text_mitte(d, yb + 20, z.get("label", ""), font("bold", 56), fill=(255, 255, 255, al))

        elif typ == "abstimmung":
            text_mitte(d, 420, a["behauptung"], font("black", 72), stroke=5)
            text_mitte(d, 700, "Was denkst du?", font("bold", 56), fill=(220, 220, 220))
            for j, (lab, c) in enumerate([("MYTHOS", ROT), ("FAKT", GRUEN)]):
                puls = 1 + 0.06 * math.sin((lt * 2 + j) * math.pi * 2)
                bt = Image.new("RGBA", (380, 170), (0, 0, 0, 0))
                db = ImageDraw.Draw(bt)
                db.rounded_rectangle((0, 0, 380, 170), radius=40, fill=c)
                f = font("black", 64)
                db.text((190 - db.textlength(lab, font=f) / 2, 46), lab, font=f, fill="white")
                skaliert_einfuegen(img, bt, B / 2 + (-215 if j == 0 else 215), 960, puls)
            d = ImageDraw.Draw(img, "RGBA")
            text_mitte(d, 1150, "Schreib's in die Kommentare", font("bold", 44), fill=(170, 170, 170))

        elif typ == "stempel":
            text_mitte(d, 420, a["behauptung"], font("black", 72), stroke=5)
            p = clamp(lt / 0.18)
            skala = 2.4 - 1.4 * ease_out_cubic(p)
            st = Image.new("RGBA", (840, 260), (0, 0, 0, 0))
            ds = ImageDraw.Draw(st)
            ds.rounded_rectangle((0, 0, 840, 260), radius=30, outline=farbe, width=18)
            f = font("black", 150)
            ds.text((420 - ds.textlength(a["urteil"].upper(), font=f) / 2, 40), a["urteil"].upper(),
                    font=f, fill=farbe)
            st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
            wackel = 18 * math.exp(-lt * 12) * math.sin(lt * 70) if lt > 0.12 else 0
            skaliert_einfuegen(img, st, B / 2 + wackel, 900 + wackel * 0.5, skala, alpha=clamp(p * 2))

        elif typ == "punkt":
            # Urteil klein oben, Punkte darunter: die bisherigen bleiben stehen
            pille(d, B / 2, 330, etikett, font("black", 46), farbe + (255,),
                  text_fill=(8, 12, 30) if farbe == LIME else (255, 255, 255))
            y = 470
            for j in range(idx + 1):
                txt = a["punkte"][j]
                al = 255 if j < idx else int(255 * clamp(lt / 0.25))
                dx = 0 if j < idx else 60 * (1 - ease_out_cubic(lt / 0.3))
                gedimmt = j < idx
                d.ellipse((90 + dx, y, 160 + dx, y + 70), fill=(LIME if not gedimmt else (0, 90, 110)) + (al,))
                fz = font("black", 44)
                d.text((125 + dx - d.textlength(str(j + 1), font=fz) / 2, y + 8), str(j + 1), font=fz,
                       fill=(10, 10, 12, al))
                # Text links ausgerichtet mit Umbruch
                f = font("black" if not gedimmt else "bold", 54 if not gedimmt else 44)
                zeilen, z = [], ""
                for w in txt.split():
                    probe = (z + " " + w).strip()
                    if d.textlength(probe, font=f) <= 760:
                        z = probe
                    else:
                        zeilen.append(z)
                        z = w
                zeilen.append(z)
                fc = (255, 255, 255, al) if not gedimmt else (150, 150, 150, 255)
                for zi, zl in enumerate(zeilen):
                    d.text((190 + dx, y + 4 + zi * f.size * 1.2), zl, font=f, fill=fc)
                y += max(90, len(zeilen) * f.size * 1.2 + 50)

        elif typ == "studie":
            p = ease_out_back(lt / 0.4)
            karte = Image.new("RGBA", (900, 560), (0, 0, 0, 0))
            dk = ImageDraw.Draw(karte)
            dk.rounded_rectangle((0, 0, 900, 560), radius=40, fill=(245, 245, 240))
            dk.rounded_rectangle((50, 50, 260, 110), radius=30, fill=(10, 10, 12))
            dk.text((80, 58), "STUDIE", font=font("black", 38), fill=LIME)
            gq = 40
            while dk.textlength(a["studie"]["quelle"], font=font("bold", gq)) > 800 and gq > 24:
                gq -= 2
            dk.text((50, 140), a["studie"]["quelle"], font=font("bold", gq), fill=(90, 90, 90))
            zeilen, z, f = [], "", font("black", 58)
            for w in a["studie"]["aussage"].split():
                probe = (z + " " + w).strip()
                if dk.textlength(probe, font=f) <= 800:
                    z = probe
                else:
                    zeilen.append(z)
                    z = w
            zeilen.append(z)
            for zi, zl in enumerate(zeilen):
                dk.text((50, 220 + zi * 72), zl, font=f, fill=(15, 15, 15))
            skaliert_einfuegen(img, karte, B / 2, 900, max(0.01, p))

        elif typ == "ende":
            p = ease_out_back(lt / 0.45)
            eb = Image.new("RGBA", (B, 900), (0, 0, 0, 0))
            de = ImageDraw.Draw(eb)
            yb = text_mitte(de, 40, a.get("ende", "Welchen Mythos soll ich als Nächstes checken?"),
                            font("black", 96), stroke=6)
            text_mitte(de, yb + 40, "Schreib's in die Kommentare", font("bold", 54), fill=LIME)
            skaliert_einfuegen(img, eb, B / 2, 640, max(0.01, p))
        r.frame(img)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = a.get("musik_seed", zlib.crc32(json.dumps(a, sort_keys=True).encode()) % 1000)
        stile = ["trap", "house", "pop"]
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.33,
                      stil=a.get("musik_stil", stile[seed % len(stile)]))
        r.fertig(w.name)
    with open(ausgabe + ".sprechtext.txt", "w", encoding="utf-8") as f:
        f.write(" ".join(stimme.sprechbar(t) for t, st in zip(texte, stimmen) if st is not None))
    return ausgabe


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
