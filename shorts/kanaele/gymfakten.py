"""Gym Fakten: Format "Mythos oder Fakt".

Ablauf (ca. 22 s):
  hook        Behauptung groß + "MYTHOS ODER FAKT?"
  abstimmung  2 Buttons pulsieren, 2 Ticks: Zuschauer entscheidet selbst
  stempel     MYTHOS (rot) oder FAKT (grün) knallt rein, Bild wackelt kurz
  punkte      Erklärung in 2-4 kurzen Punkten, einer nach dem anderen
  studie      Karte mit Studie und Kernaussage
  ende        Frage an die Community

Aufruf: python -m shorts.kanaele.gymfakten auftrag.json ausgabe.mp4
"""
import json
import math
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
T = {"hook": 2.2, "abstimmung": 2.5, "stempel": 2.0, "punkt": 3.2, "studie": 3.4, "ende": 3.0}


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
    txt = "WIR MACHEN DICH FIT"
    w = d.textlength(txt, font=f)
    x = B / 2 - w / 2
    # kleine Hantel
    d.rounded_rectangle((x - 78, 166, x - 30, 176), radius=4, fill=LIME)
    d.rounded_rectangle((x - 84, 154, x - 72, 188), radius=4, fill=LIME)
    d.rounded_rectangle((x - 36, 154, x - 24, 188), radius=4, fill=LIME)
    d.text((x, 148), txt, font=f, fill=LIME)


def _zeitplan(a):
    plan = [("hook", T["hook"], None), ("abstimmung", T["abstimmung"], None), ("stempel", T["stempel"], None)]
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
            texte.append(a["behauptung"])
        elif typ == "abstimmung":
            texte.append("Was denkst du: Mythos oder Fakt?")
        elif typ == "stempel":
            texte.append(a["urteil"] + "!")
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
    mythos = a["urteil"].upper() == "MYTHOS"
    farbe = ROT if mythos else GRUEN

    spur = audio.Spur(dauer)
    t0 = 0.0
    starts = []
    for (typ, dd, i), st in zip(plan, stimmen):
        starts.append(t0)
        if st is not None:
            spur.stimme(t0 + (0.3 if typ == "stempel" else 0.15), st)
        if typ in ("hook", "punkt", "studie", "ende"):
            spur.setze(t0 + 0.03, audio.pop(), 0.9)
        if typ == "abstimmung":
            spur.setze(t0 + 0.5, audio.tick(), 1.0)
            spur.setze(t0 + 1.5, audio.tick(), 1.0)
        if typ == "stempel":
            spur.setze(t0 + 0.12, audio.wumms(), 1.0)
        if t0 > 0 and typ != "stempel":
            spur.setze(t0 - 0.28, audio.whoosh(), 0.6)
        t0 += dd

    r = Render(ausgabe, dauer)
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
            text_mitte(ImageDraw.Draw(eb), 40, a["behauptung"], font("black", 112), stroke=8)
            skaliert_einfuegen(img, eb, B / 2, 620, max(0.01, p))
            if lt > 0.6:
                al = int(255 * clamp((lt - 0.6) / 0.25))
                pille(d, B / 2, 900, "MYTHOS ODER FAKT?", font("black", 52), LIME + (al,),
                      text_fill=(8, 12, 30, al))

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
            pille(d, B / 2, 330, a["urteil"].upper(), font("black", 46), farbe + (255,))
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
            dk.text((50, 140), a["studie"]["quelle"], font=font("bold", 40), fill=(90, 90, 90))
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
