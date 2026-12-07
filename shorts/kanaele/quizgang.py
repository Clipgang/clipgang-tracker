"""Quizgang: Format "5 Stufen" (leicht bis unmöglich).

Ablauf (ca. 30 s, loop-fähig):
  0,0–1,6 s  Hook groß, poppt rein
  je Stufe 5,0 s: Bild poppt rein, 3-s-Timer mit Ticks, Auflösung mit Ding
  Ende 3 s   "Wie viele hattest du?" + Kommentar-Aufforderung

Aufruf: python -m shorts.kanaele.quizgang auftrag.json ausgabe.mp4
"""
import json
import zlib
import sys
import tempfile

from PIL import Image, ImageDraw

from shorts.engine import audio
from shorts.engine.video import (B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic,
                                 font, hex2rgb, kennzeichen, pille, skaliert_einfuegen,
                                 text_mitte, verlauf)

STUFEN = [("LEICHT", "#22c55e"), ("MITTEL", "#eab308"), ("SCHWER", "#f97316"),
          ("EXPERTE", "#ef4444"), ("UNMÖGLICH", "#a855f7")]
THEMEN = {
    "lila": ("#1b1446", "#4a0f6b"),
    "blau": ("#0b1d4a", "#0f4c81"),
    "petrol": ("#062b30", "#0d5c55"),
    "rot": ("#2a0a12", "#6b1027"),
}
T_HOOK, T_STUFE, T_ENDE = 1.6, 5.0, 3.0
T_POP, T_TIMER = 0.4, 3.0


def _visual(v):
    if v["typ"] == "kennzeichen":
        return kennzeichen(v["text"])
    # Fallback: großes Wort auf Karte, Schrift schrumpft bei langen Wörtern
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    groesse = 130
    f = font("black", groesse)
    while tmp.textlength(v["text"], font=f) > 820 and groesse > 60:
        groesse -= 6
        f = font("black", groesse)
    w = int(tmp.textlength(v["text"], font=f)) + 120
    img = Image.new("RGBA", (w, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((0, 0, w, 230), radius=36, fill=(255, 255, 255))
    d.text((60, 115 - f.size * 0.62), v["text"], font=f, fill=(20, 20, 20))
    return img


def _streifen_vorlage():
    st = Image.new("RGBA", (B + 240, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    for x in range(-H, B + H + 240, 120):
        d.polygon([(x, 0), (x + 40, 0), (x + 40 - H, H), (x - H, H)], fill=(255, 255, 255, 12))
    return st


def render(auftrag, ausgabe, variante=None):
    fr = auftrag["fragen"][:5]
    dauer = T_HOOK + len(fr) * T_STUFE + T_ENDE
    oben, unten = THEMEN.get(auftrag.get("thema", "lila"), THEMEN["lila"])
    bg = verlauf(oben, unten).convert("RGBA")
    st = _streifen_vorlage()
    bilder = [_visual(q["visual"]) for q in fr]

    spur = audio.Spur(dauer)
    spur.setze(0.05, audio.pop(), 1.0)
    spur.setze(T_HOOK - 0.3, audio.whoosh(), 1.0)
    for i in range(len(fr)):
        t0 = T_HOOK + i * T_STUFE
        spur.setze(t0 + 0.02, audio.pop(), 0.9)
        for k in range(3):
            spur.setze(t0 + T_POP + k, audio.tick(), 0.9)
        spur.setze(t0 + T_POP + T_TIMER, audio.ding(), 0.8)
        spur.setze(t0 + T_STUFE - 0.3, audio.whoosh(), 0.8)
    spur.setze(dauer - T_ENDE + 0.05, audio.pop(), 1.0)

    r = Render(ausgabe, dauer)
    n = int(dauer * FPS)
    for fi in range(n):
        t = fi / FPS
        img = bg.copy()
        off = int(t * 40) % 120
        img.alpha_composite(st.crop((off, 0, off + B, H)))
        img = img.convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")

        # Kopfzeile: Kanalname + Fortschritt
        d.text((B / 2 - d.textlength("RATE MAL", font=font("black", 38)) / 2, 150),
               "RATE MAL", font=font("black", 38), fill=(255, 255, 255, 200))
        aktiv = int((t - T_HOOK) // T_STUFE) if t >= T_HOOK else -1
        seg_b, gap, x0 = 150, 14, (B - (5 * 150 + 4 * 14)) / 2
        for k in range(5):
            x = x0 + k * (seg_b + gap)
            farbe = hex2rgb(STUFEN[k][1])
            fuell = farbe + (255,) if k < aktiv or (k == aktiv and t >= T_HOOK + k * T_STUFE + T_POP + T_TIMER) \
                else (255, 255, 255, 50)
            if k == aktiv and fuell[3] == 50:
                fuell = farbe + (140,)
            d.rounded_rectangle((x, 225, x + seg_b, 241), radius=8, fill=fuell)

        if t < T_HOOK:
            p = ease_out_back(t / 0.45)
            ebene = Image.new("RGBA", (B, 700), (0, 0, 0, 0))
            de = ImageDraw.Draw(ebene)
            text_mitte(de, 40, auftrag["hook"], font("black", 104), stroke=8, stroke_fill=(0, 0, 0))
            skaliert_einfuegen(img, ebene, B / 2, 880, max(0.01, p))
            if t > 0.5:
                a = int(255 * clamp((t - 0.5) / 0.3))
                pille(d, B / 2, 1290, "5 STUFEN · 3 SEKUNDEN", font("black", 44), (255, 255, 255, a),
                      text_fill=hex2rgb(oben) + (a,))
        elif t < dauer - T_ENDE:
            i = aktiv
            q = fr[i]
            lt = t - (T_HOOK + i * T_STUFE)
            name, farbe = STUFEN[i]
            pille(d, B / 2, 440, f"STUFE {i + 1} · {name}", font("black", 46), hex2rgb(farbe) + (255,))
            text_mitte(d, 530, auftrag["frage"], font("black", 64), stroke=5)
            skaliert_einfuegen(img, bilder[i], B / 2, 880, 1.08 * ease_out_back(lt / T_POP))
            d = ImageDraw.Draw(img, "RGBA")
            timer_t = lt - T_POP
            if 0 <= timer_t < T_TIMER:
                rest = 1 - timer_t / T_TIMER
                d.rounded_rectangle((140, 1090, 940, 1120), radius=15, fill=(255, 255, 255, 60))
                d.rounded_rectangle((140, 1090, 140 + 800 * rest, 1120), radius=15, fill=hex2rgb(farbe) + (255,))
                zahl = str(3 - int(timer_t))
                puls = 1 + 0.25 * (1 - ease_out_cubic((timer_t % 1) / 0.35))
                zf = font("black", int(150 * puls))
                d.text((B / 2 - d.textlength(zahl, font=zf) / 2, 1280 - zf.size / 2), zahl, font=zf,
                       fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
            elif timer_t >= T_TIMER:
                rt = timer_t - T_TIMER
                y = 1250 + 120 * (1 - ease_out_cubic(rt / 0.3))
                karte = Image.new("RGBA", (860, 260), (0, 0, 0, 0))
                dk = ImageDraw.Draw(karte)
                dk.rounded_rectangle((0, 0, 860, 260), radius=40, fill=(34, 197, 94))
                ga = 96
                fa = font("black", ga)
                while dk.textlength(q["antwort"], font=fa) > 800 and ga > 48:
                    ga -= 6
                    fa = font("black", ga)
                dk.text((430 - dk.textlength(q["antwort"], font=fa) / 2, 40 + (96 - ga) * 0.55), q["antwort"], font=fa,
                        fill="white")
                if q.get("zusatz"):
                    fz = font("bold", 42)
                    dk.text((430 - dk.textlength(q["zusatz"], font=fz) / 2, 170), q["zusatz"], font=fz,
                            fill=(255, 255, 255, 230))
                skaliert_einfuegen(img, karte, B / 2, y, 1.0, alpha=clamp(rt / 0.2))
        else:
            et = t - (dauer - T_ENDE)
            p = ease_out_back(et / 0.45)
            ebene = Image.new("RGBA", (B, 900), (0, 0, 0, 0))
            de = ImageDraw.Draw(ebene)
            yb = text_mitte(de, 40, auftrag.get("ende", "Wie viele hattest du?"), font("black", 110),
                            stroke=8)
            text_mitte(de, yb + 40, "Schreib deine Punktzahl in die Kommentare", font("bold", 54),
                       fill=(255, 255, 255))
            skaliert_einfuegen(img, ebene, B / 2, 940, max(0.01, p))
        r.frame(img)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = auftrag.get("musik_seed", zlib.crc32(json.dumps(auftrag, sort_keys=True).encode()) % 1000)
        stile = ["pop", "house", "trap"]
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.35,
                      stil=auftrag.get("musik_stil", stile[seed % len(stile)]))
        r.fertig(w.name)
    return ausgabe


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2])
