"""Gehaltscheck (ALTER Renderer, dunkles Flat-Design): Rückfallebene für shorts/kanaele/gehaltscheck.py.

Szenen-Typen (in auftrag["szenen"], nacheinander):
  hook       großer Einstiegstext
  zahl       eine Zahl zählt hoch (mit Label und Untertitel)
  balken     mehrere Balken wachsen nacheinander, Werte zählen hoch
  text       große Aussage, z. B. die Differenz
  ende       Frage an die Community
Unten steht in jeder Szene klein die Quelle.

Aufruf: python -m shorts.kanaele.gehaltscheck auftrag.json ausgabe.mp4
"""
import json
import zlib
import sys
import tempfile

from PIL import Image, ImageDraw

from shorts.engine import audio
from shorts.engine.video import (B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic,
                                 font, hex2rgb, pille, skaliert_einfuegen, text_mitte, verlauf)

GRUEN = (34, 197, 94)
FARBEN = ["#64748b", "#3b82f6", "#22c55e", "#eab308", "#f97316"]


def euro(x, einheit="€", nachkomma=0):
    """Zahl deutsch formatiert: 1.234 € oder 3,5 %."""
    txt = f"{x:,.{nachkomma}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"{txt} {einheit}" if einheit else txt


def _fmt(s, x):
    return euro(x, s.get("einheit", "€"), int(s.get("nachkomma", 0)))


def _zaehl(p):
    """Hochzählen: schnell starten, weich ankommen."""
    return ease_out_cubic(clamp(p))


def render(auftrag, ausgabe, variante=None):
    szenen = auftrag["szenen"]
    dauer = sum(s["dauer"] for s in szenen)
    bg = verlauf("#05090f", "#0c1a14").convert("RGBA")
    glow = Image.new("RGBA", (B, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    for r in range(600, 0, -20):
        dg.ellipse((B / 2 - r, 880 - r, B / 2 + r, 880 + r), fill=GRUEN + (int(10 * (1 - r / 600)),))
    bg.alpha_composite(glow)
    bg = bg.convert("RGB")
    quelle = auftrag.get("quelle", "")

    # ---- Audio planen ----
    spur = audio.Spur(dauer)
    t0 = 0.0
    for s in szenen:
        typ = s["typ"]
        if typ in ("hook", "text", "ende"):
            spur.setze(t0 + 0.03, audio.pop(), 1.0)
        elif typ == "zahl":
            spur.setze(t0 + 0.03, audio.pop(), 0.8)
            spur.setze(t0 + 0.5, audio.zaehlen(1.2), 0.9)
            spur.setze(t0 + 1.7, audio.kaching(), 0.9)
        elif typ == "balken":
            for i in range(len(s["werte"])):
                tb = t0 + 0.4 + i * s.get("abstand", 2.4)
                spur.setze(tb, audio.zaehlen(1.0, 400 + i * 200, 1200 + i * 300), 0.8)
                spur.setze(tb + 1.0, audio.kaching(), 0.7)
        if t0 > 0:
            spur.setze(t0 - 0.28, audio.whoosh(), 0.7)
        t0 += s["dauer"]

    r = Render(ausgabe, dauer)
    starts = []
    acc = 0.0
    for s in szenen:
        starts.append(acc)
        acc += s["dauer"]

    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        idx = max(i for i, st in enumerate(starts) if st <= t)
        s, lt = szenen[idx], t - starts[idx]
        img = bg.copy()
        d = ImageDraw.Draw(img, "RGBA")
        d.text((B / 2 - d.textlength("LOHN LOGIK", font=font("black", 38)) / 2, 150),
               "LOHN LOGIK", font=font("black", 38), fill=GRUEN)
        typ = s["typ"]

        if typ in ("hook", "text"):
            p = ease_out_back(lt / 0.45)
            ebene = Image.new("RGBA", (B, 900), (0, 0, 0, 0))
            de = ImageDraw.Draw(ebene)
            yb = text_mitte(de, 40, s["text"], font("black", s.get("groesse", 100)), stroke=6)
            if s.get("unter"):
                text_mitte(de, yb + 30, s["unter"], font("bold", 52), fill=(200, 230, 210))
            skaliert_einfuegen(img, ebene, B / 2, 900, max(0.01, p))
            if s.get("hervor"):
                a = int(255 * clamp((lt - 0.5) / 0.3))
                pille(d, B / 2, 1330, s["hervor"], font("black", 50), GRUEN + (a,))

        elif typ == "zahl":
            pille(d, B / 2, 470, s["label"], font("black", 44), (255, 255, 255, 40))
            if s.get("frage"):
                text_mitte(d, 560, s["frage"], font("black", 60), stroke=4)
            wert = s["wert"] * _zaehl((lt - 0.5) / 1.2) if lt > 0.5 else 0
            zf = font("black", 190)
            txt = _fmt(s, wert)
            puls = 1 + 0.08 * (1 - ease_out_cubic(clamp((lt - 1.7) / 0.3))) if lt > 1.7 else 1
            ebene = Image.new("RGBA", (B, 300), (0, 0, 0, 0))
            de = ImageDraw.Draw(ebene)
            de.text((B / 2 - de.textlength(txt, font=zf) / 2, 30), txt, font=zf, fill=GRUEN,
                    stroke_width=4, stroke_fill=(0, 0, 0))
            skaliert_einfuegen(img, ebene, B / 2, 920, puls)
            if s.get("unter") and lt > 1.8:
                a = int(255 * clamp((lt - 1.8) / 0.3))
                f = font("bold", 50)
                w = d.textlength(s["unter"], font=f)
                d.text((B / 2 - w / 2, 1100), s["unter"], font=f, fill=(255, 255, 255, a))

        elif typ == "balken":
            text_mitte(d, 420, s["titel"], font("black", 66), stroke=4)
            werte = s["werte"]
            maxw = max(v["wert"] for v in werte)
            ab = s.get("abstand", 2.4)
            n = len(werte)
            y0, hoehe, gap = 660, 150, 75
            for i, v in enumerate(werte):
                tb = lt - 0.4 - i * ab
                y = y0 + i * (hoehe + gap)
                f_lab = font("black", 46)
                a_lab = 255 if tb > -0.3 else 90
                d.text((120, y - 60), v["name"], font=f_lab, fill=(255, 255, 255, a_lab))
                d.rounded_rectangle((120, y, 960, y + hoehe - 40), radius=20, fill=(255, 255, 255, 25))
                if tb > 0:
                    p = _zaehl(tb / 1.0)
                    breite = 840 * (v["wert"] / maxw) * p
                    farbe = hex2rgb(v.get("farbe", FARBEN[(i + 1) % len(FARBEN)]))
                    d.rounded_rectangle((120, y, 120 + max(40, breite), y + hoehe - 40), radius=20, fill=farbe)
                    txt = _fmt(s, v["wert"] * p)
                    fz = font("black", 58)
                    tw = d.textlength(txt, font=fz)
                    x = 120 + max(40, breite) - tw - 24
                    if x < 140:
                        x = 120 + max(40, breite) + 20
                    d.text((x, y + 22), txt, font=fz, fill=(255, 255, 255), stroke_width=3,
                           stroke_fill=(0, 0, 0))
            if s.get("fuss") and lt > 0.4 + (n - 1) * ab + 1.2:
                f = font("bold", 44)
                w = d.textlength(s["fuss"], font=f)
                d.text((B / 2 - w / 2, y0 + n * (hoehe + gap) - 20), s["fuss"], font=f, fill=(200, 230, 210))

        elif typ == "ende":
            p = ease_out_back(lt / 0.45)
            ebene = Image.new("RGBA", (B, 900), (0, 0, 0, 0))
            de = ImageDraw.Draw(ebene)
            yb = text_mitte(de, 40, s["text"], font("black", 104), stroke=6)
            text_mitte(de, yb + 40, s.get("unter", "Schreib's in die Kommentare"), font("bold", 54),
                       fill=(200, 230, 210))
            skaliert_einfuegen(img, ebene, B / 2, 900, max(0.01, p))

        if quelle:
            fq = font("bold", 30)
            text_mitte(d, 1440, quelle, fq, fill=(255, 255, 255, 130), max_b=820)
        r.frame(img)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = auftrag.get("musik_seed", zlib.crc32(json.dumps(auftrag, sort_keys=True).encode()) % 1000)
        stile = ["house", "minimal", "trap", "lofi"]
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.3,
                      stil=auftrag.get("musik_stil", stile[seed % len(stile)]))
        r.fertig(w.name)
    return ausgabe


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2])
