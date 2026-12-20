"""Dopamin-Ebene für alle Renderer (Werkzeug-Ausbau 14.12.2026, siehe 2_regie.md "DOPAMIN-LOOPS").

Wird von video.Render auf jedes Frame angewendet, ohne dass ein Kanal-Renderer etwas ändern muss:
- Punch-in-Zoom (100 -> 107 %) auf jede Auflösung (Reveal-Sounds aus audio.Spur, liegen per Beat-Sync auf dem Takt)
- kein Stillstand: bleibt das Bild länger als 1,6 s gleich, startet eine langsame Kamerafahrt (Zoom)
- Fortschrittsanzeige oben (dünner Balken im Kanal-Stil, Punkte für jede Auflösung, die beim Erreichen aufleuchten)
Abschalten: Umgebungsvariable SHORTS_DOPAMIN=0 oder im Auftrag "dopamin": {"aus": true} (Renderer übergibt nichts,
dann gilt der Standard). Jeder Fehler schaltet die Ebene für dieses Video ab (Render-Fallback).
"""
import os

import numpy as np
from PIL import Image, ImageDraw

B, H, FPS = 1080, 1920, 30

# Kanal -> Stil der Fortschrittsanzeige
STIL = {
    "quizgang": {"bahn": (255, 255, 255, 70), "fuell": (255, 236, 150, 235), "punkt": (255, 255, 255), "form": "kreide"},
    "jura": {"bahn": (20, 16, 40, 170), "fuell": (255, 205, 60, 255), "punkt": (255, 240, 180), "form": "pixel", "ut_y": 1040},   # Untertitel an der freien Wand zwischen Textbox und Figuren
    "gymfakten": {"bahn": (10, 30, 50, 150), "fuell": (40, 230, 255, 240), "punkt": (200, 250, 255), "form": "glow", "ut_y": 905},
    "gehaltscheck": {"bahn": (70, 55, 40, 120), "fuell": (60, 190, 110, 245), "punkt": (255, 246, 225), "form": "rund", "ut_y": 1395},
    "kochen": {"bahn": (0, 0, 0, 110), "fuell": (255, 140, 60, 245), "punkt": (255, 230, 200), "form": "rund"},
}
STANDARD = {"bahn": (0, 0, 0, 110), "fuell": (255, 255, 255, 230), "punkt": (255, 255, 255), "form": "rund"}

BALKEN_X0, BALKEN_X1, BALKEN_Y = 70, 930, 100      # rechts 140 px frei (Shorts-Buttons), über den Kanal-Logos
ZOOM_MITTE = (540, 860)


def _kanal_aus_pfad(pfad):
    k = os.environ.get("SHORTS_KANAL")
    if k:
        return k
    name = os.path.basename(pfad)
    for kanal in STIL:
        if name.startswith(kanal + "_"):
            return kanal
    return None


def _ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


class Dopamin:
    def __init__(self, pfad, dauer):
        from shorts.engine import audio
        self.dauer = dauer
        self.f = 0
        self.kanal = _kanal_aus_pfad(pfad)
        self.stil = STIL.get(self.kanal, STANDARD)
        spur = audio.LETZTE_SPUR
        passt = spur is not None and abs(spur.dauer - dauer) < 0.6
        self.punches = spur.punch_zeiten() if passt else []
        self.reveals = spur.reveal_zeiten() if passt else []
        if len(self.reveals) < 2:                       # Fortschritts-Punkte: sonst neue Elemente nehmen
            self.reveals = [z for z, s in self.punches]
        self.sprache = list(spur.sprache) if passt and getattr(spur, "sprache", None) else []
        self.untertitel_an = False                      # Renderer schaltet per Render.untertitel(True) ein
        self.vorher = None
        self.still_seit = 0
        self.drift = 0.0
        self.statistik = {"punch_ins": len(self.punches), "max_stillstand_s": 0.0, "drift_frames": 0}

    # --- Zoom -------------------------------------------------------------------------------------------
    def _punch(self, t):
        z = 0.0
        for te, staerke in self.punches:
            dt = t - te
            if -0.02 <= dt < 0.10:
                w = _ease((dt + 0.02) / 0.12)
            elif 0.10 <= dt < 0.45:
                w = 1.0
            elif 0.45 <= dt < 1.05:
                w = 1 - _ease((dt - 0.45) / 0.6)
            else:
                continue
            z = max(z, w * staerke)
        return 0.07 * z

    def _stillstand(self, img):
        klein = np.asarray(img.convert("L").resize((36, 64), Image.BILINEAR), dtype=np.int16)
        if self.vorher is not None and np.mean(np.abs(klein - self.vorher)) < 0.8:
            self.still_seit += 1
        else:
            self.still_seit = 0
        self.vorher = klein
        self.statistik["max_stillstand_s"] = max(self.statistik["max_stillstand_s"], self.still_seit / FPS)
        if self.still_seit > 1.6 * FPS:
            self.drift = min(0.10, self.drift + 0.0011)        # ~3 % pro Sekunde, sanfte Kamerafahrt
            self.statistik["drift_frames"] += 1
        else:
            self.drift *= 0.86                                  # bei neuer Bewegung weich zurück

    def _zoom(self, img, z):
        if z < 1.002:
            return img
        w, h = B / z, H / z
        cx = min(max(ZOOM_MITTE[0], w / 2), B - w / 2)
        cy = min(max(ZOOM_MITTE[1], h / 2), H - h / 2)
        box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        return img.resize((B, H), Image.BILINEAR, box=box)

    # --- Fortschritt ------------------------------------------------------------------------------------
    def _fortschritt(self, img, t):
        st = self.stil
        anteil = min(1.0, t / max(0.1, self.dauer - 0.3))
        ebene = Image.new("RGBA", (B, 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(ebene)
        y0, y1 = 14, 24
        x_end = BALKEN_X0 + (BALKEN_X1 - BALKEN_X0) * anteil
        if st["form"] == "pixel":                         # eckig, Pixel-Raster 6 px
            d.rectangle((BALKEN_X0 - 6, y0 - 6, BALKEN_X1 + 6, y1 + 6), fill=st["bahn"])
            x6 = BALKEN_X0 + int((x_end - BALKEN_X0) // 6 * 6)
            if x6 > BALKEN_X0:
                d.rectangle((BALKEN_X0, y0, x6, y1), fill=st["fuell"])
        else:
            d.rounded_rectangle((BALKEN_X0, y0, BALKEN_X1, y1), radius=5, fill=st["bahn"])
            if x_end > BALKEN_X0 + 10:
                if st["form"] == "glow":
                    g = st["fuell"][:3]
                    d.rounded_rectangle((BALKEN_X0 - 3, y0 - 4, x_end + 3, y1 + 4), radius=8, fill=g + (60,))
                d.rounded_rectangle((BALKEN_X0, y0, x_end, y1), radius=5, fill=st["fuell"])
        for te in self.reveals:                            # Belohnungs-Punkte: leuchten beim Erreichen auf
            x = BALKEN_X0 + (BALKEN_X1 - BALKEN_X0) * min(1.0, te / max(0.1, self.dauer - 0.3))
            erreicht = t >= te
            r = 9 if erreicht else 6
            if erreicht and t - te < 0.3:
                r = 9 + int(6 * (1 - (t - te) / 0.3))
            farbe = st["fuell"][:3] + (255,) if erreicht else st["punkt"] + (150,)
            cy = (y0 + y1) / 2
            if st["form"] == "pixel":
                d.rectangle((x - r, cy - r, x + r, cy + r), fill=farbe)
            else:
                d.ellipse((x - r, cy - r, x + r, cy + r), fill=farbe)
        img = img.convert("RGBA")
        img.alpha_composite(ebene, (0, BALKEN_Y - 20))
        return img

    # --- Wort-für-Wort-Untertitel ------------------------------------------------------------------------
    def _wort_index(self, worte, lt, dauer):
        gew = [len(w) + 1 + (3 if w[-1] in ",.!?:;" else 0) for w in worte]
        ges, acc = sum(gew), 0.0
        for i, g in enumerate(gew):
            acc += g / ges * dauer
            if lt < acc:
                return i
        return len(worte) - 1

    def _untertitel(self, img, t):
        seg = next(((z, d, txt) for z, d, txt in self.sprache if z <= t <= z + d + 0.15), None)
        if seg is None:
            return img
        from shorts.engine.video import font, FONTS
        from PIL import ImageFont
        z, d, txt = seg
        worte = txt.split()
        if not worte:
            return img
        i = self._wort_index(worte, t - z, d)
        # Häppchen zu höchstens 3 Wörtern, Satzzeichen beendet ein Häppchen
        gruppen, g = [], []
        for k, w in enumerate(worte):
            g.append(k)
            if len(g) == 3 or w[-1] in ",.!?:;":
                gruppen.append(g)
                g = []
        if g:
            gruppen.append(g)
        gruppe = next(gr for gr in gruppen if i in gr)
        akzent = self.stil["fuell"][:3]
        pixel = self.stil["form"] == "pixel"
        groesse = 60 if pixel else 68
        def f_(gr):
            if pixel:
                return ImageFont.truetype(os.path.join(FONTS, "unifont.otf"), gr)
            return font("black", gr)
        f = f_(groesse)
        d0 = ImageDraw.Draw(img)
        breiten = [d0.textlength(worte[k] + " ", font=f) for k in gruppe]
        # Lange Zahlwörter ("dreitausendeinhundertneunzig") dürfen nicht aus dem Bild laufen: notfalls bis 26 px
        while sum(breiten) > 900 and groesse > 26:
            groesse -= 2
            f = f_(groesse)
            breiten = [d0.textlength(worte[k] + " ", font=f) for k in gruppe]
        gesamt = sum(breiten) - d0.textlength(" ", font=f)
        x, y = B / 2 - gesamt / 2, self.stil.get("ut_y", 1385)
        img = img.convert("RGBA")
        ebene = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ebene)
        d.rounded_rectangle((x - 28, y - 14, x + gesamt + 28, y + groesse + 22), radius=0 if pixel else 22,
                            fill=(0, 0, 0, 150))
        for k, bw in zip(gruppe, breiten):
            w = worte[k]
            schluessel = any(c.isdigit() for c in w) or "€" in w or "%" in w
            farbe = akzent if (k == i or schluessel) else (255, 255, 255)
            dy = -6 if k == i else 0
            d.text((x, y + dy), w, font=f, fill=farbe + (255,), stroke_width=0 if pixel else 5, stroke_fill=(0, 0, 0, 255))
            x += bw
        img.alpha_composite(ebene)
        return img

    def anwenden(self, img):
        t = self.f / FPS
        self.f += 1
        self._stillstand(img)
        z = 1.0 + self._punch(t) + self.drift
        img = self._zoom(img, z)
        if self.untertitel_an and self.sprache:
            img = self._untertitel(img, t)
        return self._fortschritt(img, t)
