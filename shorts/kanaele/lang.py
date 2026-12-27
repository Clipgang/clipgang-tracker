"""Lange Videos (format "lang"): 16:9, 1920x1080, 6 bis 10 Minuten, für jura, gymfakten, gehaltscheck, kochen.

Gleiche feste Kanal-Stimme und gleiche Bausteine wie die Shorts, aber ruhiger geschnitten:
  - Kapitel-Einblendung (Titel groß, 2 s), Fortschrittsleiste mit Kapiteln oben
  - Satz-Untertitel unten (y 940+), Inhalt bleibt darüber
  - je Kanal eine Bühne: jura = Pixel-Szene links + Urteil rechts, gymfakten = Coach mit echtem Timer,
    gehaltscheck = Münzturm + Rangliste, kochen = Foto mit Preis-Sticker + Wochenleiste
  - Thumbnail 1280x720 (<video>.thumb.jpg), Kapitel-Zeitmarken (<video>.kapitel.txt), Sprechtext, Bildnachweise
Auftragsfelder: kapitel[].titel/sprechen/szenen, thumbnail_text, thumbnail_stil (siehe regie.md).
Test ohne Stimme: python -m shorts.kanaele.lang auftrag.json out.mp4 keine   (Umgebung SHORTS_LANG_KAPITEL="2,3"
rendert nur diese Kapitel, SHORTS_LANG_STILLS="2,10" schreibt Standbilder statt Video).
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import zlib

from PIL import Image, ImageDraw, ImageFilter

from shorts.engine import audio
from shorts.engine import video as V
from shorts.engine.video import FPS, clamp, ease_out_back, ease_out_cubic, font

W, HT = 1920, 1080
WPS = 2.3                                   # Wörter pro Sekunde, wenn ohne Stimme getestet wird
HIER = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HIER, "..", "assets")
GELB, ROT, GRUEN = (255, 210, 63), (214, 48, 49), (60, 180, 90)
ZAHLWORT = {"zehn": 10, "fünfzehn": 15, "zwanzig": 20, "dreißig": 30, "vierzig": 40, "fünfzig": 50}
_C = {}


# ------------------------------------------------------------------------------------------ Hilfen
def _saetze(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def _umbruch(d, text, f, max_b):
    zeilen, z = [], ""
    for w in text.split():
        probe = (z + " " + w).strip()
        if d.textlength(probe, font=f) <= max_b or not z:
            z = probe
        else:
            zeilen.append(z)
            z = w
    if z:
        zeilen.append(z)
    return zeilen


def _text(d, xy, text, f, fill=(255, 255, 255), stroke=0, anker="la", stroke_fill=(0, 0, 0)):
    d.text(xy, text, font=f, fill=fill, anchor=anker, stroke_width=stroke, stroke_fill=stroke_fill)


def _block(d, x, y, text, f, max_b, fill=(255, 255, 255), stroke=0, zeile=1.12, mitte=False):
    """Mehrzeiliger Text; gibt die Unterkante zurück."""
    for z in _umbruch(d, text, f, max_b):
        _text(d, (x + (max_b / 2 if mitte else 0), y), z, f, fill, stroke, "ma" if mitte else "la")
        y += int(f.size * zeile)
    return y


def _passend(d, text, max_b, max_zeilen, gewicht="black", start=120, minimum=48):
    g = start
    while g > minimum:
        fg = font(gewicht, g)
        zl = _umbruch(d, text, fg, max_b)
        if len(zl) <= max_zeilen and all(d.textlength(z, font=fg) <= max_b for z in zl):
            break
        g -= 6
    return font(gewicht, g)


def _bild(pfad, modus="RGBA"):
    key = (pfad, modus)
    if key not in _C:
        _C[key] = Image.open(pfad).convert(modus)
    return _C[key]


def _cover(img, w=W, h=HT, zoom=1.0, fx=0.5, fy=0.5):
    """Bild so zuschneiden, dass es w x h füllt (mit Zoom um den Fokuspunkt)."""
    s = max(w / img.width, h / img.height) * zoom
    gross = img.resize((max(w, int(img.width * s) + 1), max(h, int(img.height * s) + 1)), Image.BILINEAR)
    x = int((gross.width - w) * fx)
    y = int((gross.height - h) * fy)
    return gross.crop((x, y, x + w, y + h))


def _kulisse_quer(pfad, dunkel=0.45, unschaerfe=3, fy=0.55):
    """Hochformat-Kulisse (1080x1920) als 16:9-Hintergrund: mittleres Band, leicht unscharf und abgedunkelt."""
    key = ("kq", pfad, dunkel)
    if key not in _C:
        bild = _bild(pfad, "RGB")
        band = bild.crop((0, int(bild.height * fy) - 304, bild.width, int(bild.height * fy) + 304))
        band = band.resize((W, HT), Image.BICUBIC).filter(ImageFilter.GaussianBlur(unschaerfe))
        _C[key] = Image.blend(band, Image.new("RGB", (W, HT), (8, 8, 22)), dunkel)
    return _C[key].copy()


def _verlauf(oben, unten):
    key = ("v", oben, unten)
    if key not in _C:
        col = Image.new("RGB", (1, HT))
        for y in range(HT):
            col.putpixel((0, y), V.mischen(oben, unten, y / HT))
        _C[key] = col.resize((W, HT))
    return _C[key].copy()


def _kopf_zeile(titel):
    return titel.split(":", 1)[1].strip() if ":" in titel else titel


# ------------------------------------------------------------------------------------------ Render
class LangRender(V.Render):
    AUDIO_KBIT = 128                     # Dateigröße: GitHub-Lager erlaubt höchstens 100 MB pro Datei

    def __init__(self, pfad, dauer):
        self.pfad, self.dauer = pfad, dauer
        self.roh = pfad + ".roh.mp4"
        self.dopamin = None
        self.p = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HT}",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-tune", "animation",
             "-crf", "27", "-maxrate", "1100k", "-bufsize", "2200k", "-pix_fmt", "yuv420p", self.roh],
            stdin=subprocess.PIPE)


# ------------------------------------------------------------------------------------------ Planung
def _stuecke(ka, zeitgesteuert):
    """Sprechstücke eines Kapitels. Normal: ein Stück je Absatz. Mit Timer: je Satz (Intro = Sätze vor dem
    ersten "Jetzt")."""
    if not zeitgesteuert:
        return [{"text": p, "art": "absatz", "absatz": i} for i, p in enumerate(ka["sprechen"])]
    out = []
    intro_ende = False
    for i, p in enumerate(ka["sprechen"]):
        saetze = _saetze(p)
        if i == 0:
            gruppe = []
            for j, s in enumerate(saetze):
                if re.match(r"^(Und )?[Jj]etzt\b", s) and j > 0:
                    intro_ende = True
                if intro_ende:
                    out.append({"text": s, "art": "satz", "absatz": i})
                else:
                    gruppe.append(s)
            if gruppe:
                out.insert(0, {"text": " ".join(gruppe), "art": "intro", "absatz": 0})
        else:
            out += [{"text": s, "art": "satz", "absatz": i} for s in saetze]
    return out


def _dauer(text, st):
    return len(st) / audio.SR if st is not None else len(text.split()) / WPS


def _plane(a, stimmen_je_kapitel):
    """Zeitplan: je Kapitel Start, Länge, Sprechstücke (absolut), Szenen, Timer. Zeiten relativ zum Kapitel."""
    plan, t_abs = [], 0.0
    for ki, ka in enumerate(a["kapitel"]):
        szenen = ka.get("szenen") or [{}]
        zeit = any("sekunden" in s for s in szenen)
        stuecke = stimmen_je_kapitel[ki]
        cur = 0.4 if ki else 0.3
        t0 = None
        secs = [int(s.get("sekunden", 0)) for s in szenen] if zeit else []
        sz_start = []
        if zeit:
            vor = [s for s in stuecke if s["art"] == "intro"]
            for s in vor:
                s["t"] = cur
                cur += s["dauer"] + 0.3
            t0 = cur + 0.6
            sz_start = [t0 + sum(secs[:i]) for i in range(len(secs))]
            t_ende = t0 + sum(secs)
            sp = 0
            for s in stuecke:
                if s["art"] == "intro":
                    continue
                txt, ziel = s["text"], None
                m = re.match(r"^[Nn]och (\w+)", txt)
                if m and m.group(1).lower() in ZAHLWORT and sp < len(secs):
                    ziel = t0 + sum(secs[:sp + 1]) - ZAHLWORT[m.group(1).lower()] - 0.5
                elif re.match(r"^fünf, vier", txt, re.I) and sp < len(secs):
                    ziel = t0 + sum(secs[:sp + 1]) - 5.2
                    sp += 1
                elif re.match(r"^(Und )?[Jj]etzt\b", txt) and sp + 1 < len(secs):
                    sp += 1
                    ziel = sz_start[sp] - 0.3
                elif sp >= len(secs):
                    ziel = t_ende + 0.4
                s["t"] = max(cur, ziel) if ziel is not None else cur
                cur = s["t"] + s["dauer"] + 0.15
            laenge = max(cur, t_ende) + 0.7
        else:
            for s in stuecke:
                s["t"] = cur
                cur += s["dauer"] + 0.4
            laenge = cur + 0.2
        # Szenen: gleich verteilt (Timer: ab Timer-Start je nach Sekunden)
        if zeit:
            starts = [0.0] + sz_start[1:]
        else:
            starts = [laenge * i / len(szenen) for i in range(len(szenen))]
        plan.append({"i": ki, "start": t_abs, "laenge": laenge, "stuecke": stuecke, "szenen": szenen,
                     "sz_start": starts, "t0": t0, "secs": secs, "titel": ka["titel"]})
        t_abs += laenge
    return plan, t_abs + 0.6


def _untertitel(plan, breite=1560):
    """Satz-Untertitel (absolut): [(von, bis, text)] – lange Sätze in Stücke zu höchstens 2 Zeilen."""
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    f = font("bold", 44)
    out = []
    for kp in plan:
        for s in kp["stuecke"]:
            saetze = _saetze(s["text"]) if s["art"] != "satz" else [s["text"]]
            gesamt = max(1, sum(len(x) for x in saetze))
            t = kp["start"] + s["t"]
            for satz in saetze:
                dauer = s["dauer"] * len(satz) / gesamt
                zeilen = _umbruch(d, satz, f, breite)
                chunks = list(zeilen)
                n = sum(len(c) for c in chunks)
                for c in chunks:
                    dd = dauer * len(c) / max(1, n)
                    out.append((t, t + dd + 0.05, c))
                    t += dd
    return out


# ------------------------------------------------------------------------------------------ Bühnen
class Buehne:
    farbe = GELB
    name = ""
    ut_mitte, ut_breite = 960, 1560          # Spalte der Untertitel (jura: rechte Spalte neben der Pixel-Szene)

    def __init__(self, a, plan):
        self.a, self.plan = a, plan

    def vorbereiten(self):
        pass

    def audio(self, spur, kp):
        pass

    def bild(self, t, kp, j, lt, dd):
        raise NotImplementedError

    def thumbnail(self):
        raise NotImplementedError


# ---------------- jura ----------------
class Jura(Buehne):
    farbe, name = GELB, "DU HAST RECHT"
    ut_mitte, ut_breite = 1290, 1120

    def vorbereiten(self):
        from shorts.kanaele import jura
        from shorts.engine import pixel, pixelfx
        self.jura, self.pixel, self.pixelfx = jura, pixel, pixelfx
        self.nr = {}
        n = 0
        for kp in self.plan:
            if kp["titel"].startswith("Fall "):
                n += 1
                self.nr[kp["i"]] = n
        self.faelle = n

    def _antwort(self, kp):
        for s in kp["stuecke"]:
            if s["absatz"] == 1 and re.match(r"^(Die )?Antwort", s["text"]):
                m = re.match(r"^(?:Die )?Antwort:\s*([^.,;!?]+)", s["text"])
                return kp["start"] + s["t"], (m.group(1).strip() if m else "ANTWORT")
        return None, None

    def audio(self, spur, kp):
        t_a, _ = self._antwort(kp)
        if t_a is not None:
            spur.setze(t_a + 0.2, audio.wumms(), 0.9)
        for s in kp["stuecke"]:
            if s["absatz"] == 0 and "Tipp jetzt" in s["text"]:
                tt = kp["start"] + s["t"] + s["dauer"]
                spur.setze(tt + 0.1, audio.tick(), 0.9)
                spur.setze(tt + 1.0, audio.tick(), 0.9)

    def _szene(self, kp, t, lt):
        sc = kp["szenen"][0]
        fn = self.jura.SZENEN.get(sc.get("szene_typ"), self.jura.SZENEN["zweitschluessel"])
        t_a, ans = self._antwort(kp)
        u_t = t - t_a if t_a is not None and t >= t_a else None
        self.pixel.ZEIT = t
        farbe = GELB if ans else None
        self.pixel.STIMMUNG = ("nachdenklich" if u_t is None else
                               "nachdenklich")
        szene = fn(lt if u_t is None else 4.0, t, u_t)
        try:
            szene = self.pixelfx.licht(szene)
            if u_t is not None:
                for art in self.pixelfx.art_fuer(ans.upper() if farbe else "", kp.get("_text", "")):
                    szene = self.pixelfx.effekt(szene, art, u_t - 0.1, kp["i"] * 7)
        except Exception:
            pass
        return szene.convert("RGB").resize((540, 960), Image.NEAREST), u_t, ans, farbe

    def bild(self, t, kp, j, lt, dd):
        img = _verlauf((18, 22, 52), (34, 22, 60))
        d = ImageDraw.Draw(img, "RGBA")
        for x in range(0, W, 96):                               # leichtes Raster
            d.line((x, 0, x, HT), fill=(255, 255, 255, 10))
        szene, u_t, ans, farbe = self._szene(kp, t, lt)
        d.rounded_rectangle((100, 52, 660, 1028), radius=18, fill=(10, 10, 20))
        img.paste(szene, (120, 60))
        d.rounded_rectangle((100, 52, 660, 1028), radius=18, outline=GELB, width=5)
        ki = kp["i"]
        nr = self.nr.get(ki)
        x0, br = 740, 1100
        sc = kp["szenen"][0]
        if nr:                                                  # Fall x von y
            _text(d, (x0, 130), f"FALL {nr} VON {self.faelle}", font("black", 54), GELB)
            titel = _kopf_zeile(kp["titel"])
            f = _passend(d, titel, br, 3, start=100, minimum=60)
            y = _block(d, x0, 210, titel, f, br, stroke=3)
            for k in range(self.faelle):                        # Fortschritts-Punkte
                c = (x0 + 24 + k * 64, 870)
                d.ellipse((c[0] - 22, c[1] - 22, c[0] + 22, c[1] + 22),
                          fill=GELB if k < nr else (60, 60, 90), outline=(255, 255, 255, 160), width=3)
                _text(d, c, str(k + 1), font("black", 26), (20, 20, 30) if k < nr else (170, 170, 200), anker="mm")
            if u_t is None:                                     # Abstimmung: LEGAL / ILLEGAL
                frage_ende = max([s["t"] + s["dauer"] for s in kp["stuecke"] if s["absatz"] == 0] or [3]) + kp["start"]
                if t > frage_ende - 3.5:
                    puls = 1 + 0.05 * math.sin(lt * 9)
                    for k, (lab, farbe2) in enumerate((("LEGAL?", GRUEN), ("ILLEGAL?", ROT))):
                        cx = x0 + 230 + k * 520
                        w2, h2 = int(440 * (puls if k == 0 else 2 - puls)), int(150 * (puls if k == 0 else 2 - puls))
                        d.rounded_rectangle((cx - w2 / 2, 620 - h2 / 2, cx + w2 / 2, 620 + h2 / 2), radius=34, fill=farbe2)
                        _text(d, (cx, 620), lab, font("black", 74), (255, 255, 255), anker="mm")
                    _text(d, (x0, 730), "Tipp jetzt – schreib's in die Kommentare", font("bold", 44), (255, 255, 255))
            else:                                               # Urteil-Stempel
                p = ease_out_back(clamp(u_t / 0.35))
                txt = (ans or "").upper()
                f2 = _passend(d, txt, 1000, 2, start=110, minimum=56)
                stempel = Image.new("RGBA", (1100, 330), (0, 0, 0, 0))
                sd = ImageDraw.Draw(stempel)
                sd.rounded_rectangle((8, 8, 1092, 322), radius=30, outline=farbe, width=14, fill=farbe + (45,))
                _block(sd, 30, 165 - len(_umbruch(sd, txt, f2, 1040)) * f2.size * 0.56, txt, f2, 1040, fill=farbe,
                       stroke=0, mitte=True)
                stempel = stempel.rotate(-4, expand=True, resample=Image.BICUBIC)
                sk = 0.8 * p
                s2 = stempel.resize((max(1, int(stempel.width * sk)), max(1, int(stempel.height * sk))), Image.LANCZOS) if p > 0.02 else None
                if s2:
                    img.paste(s2, (x0 + 10 + (int(stempel.width * 0.8) - s2.width) // 2, max(y + 10, 450) + (int(stempel.height * 0.8) - s2.height) // 2), s2)
        else:                                                   # Einstieg / Schluss
            txt = sc.get("text") or kp["titel"]
            f = _passend(d, txt, br, 3, start=130, minimum=70)
            _block(d, x0, 330, txt, f, br, fill=GELB, stroke=4)
            _text(d, (x0, 150), kp["titel"].upper(), font("black", 56), (255, 255, 255))
            if ki == 0:
                _text(d, (x0, 760), "Tipp bei jedem Fall: legal oder illegal?", font("bold", 52), (255, 255, 255))
        _text(d, (1840, 1040), "Allgemeine Info, keine Rechtsberatung", font("bold", 24), (170, 170, 200), anker="rs")
        return img

    def thumbnail(self):
        jura = self.jura
        self.pixel.ZEIT, self.pixel.STIMMUNG = 3.0, "nachdenklich"
        szene = jura.SZENEN["paket_nachbar"](2.6, 3.0, None).convert("RGB").resize((405, 720), Image.NEAREST)
        img = Image.new("RGB", (1280, 720), (20, 20, 40))
        d = ImageDraw.Draw(img)
        d.polygon([(0, 0), (700, 0), (520, 720), (0, 720)], fill=(30, 130, 70))
        d.polygon([(700, 0), (1280, 0), (1280, 720), (520, 720)], fill=(190, 40, 45))
        img.paste(szene, (40, 0))
        _text(d, (1230, 40), "?", font("black", 620), (255, 255, 255, 40), anker="ra")
        return img, (500, 1250, 360), GELB


def _urteil_farbe(ans):
    a = (ans or "").strip().lower()
    if re.match(r"^(ja|doch|legal|erlaubt|stimmt)\b", a):
        return GRUEN
    if re.match(r"^(nein|illegal|verboten|stimmt nicht|nicht)\b", a):
        return ROT
    return GELB


# ---------------- gymfakten ----------------
class Gym(Buehne):
    farbe, name = (0, 229, 255), "FITWISE"

    def vorbereiten(self):
        from shorts.kanaele import gymfakten
        self.g = gymfakten
        self.kulisse = os.path.join(ASSETS, "fitwise", "kulissen", (self.a.get("kulisse") or "studio") + ".jpg")

    def audio(self, spur, kp):
        if kp["t0"] is None:
            return
        cum = 0
        for sek in kp["secs"]:
            a0 = kp["start"] + kp["t0"] + cum
            spur.setze(a0, audio.ding(), 0.7)
            for r in (3, 2, 1):
                if sek > 6:
                    spur.setze(a0 + sek - r, audio.tick(), 0.7)
            cum += sek

    def bild(self, t, kp, j, lt, dd):
        img = _kulisse_quer(self.kulisse, dunkel=0.5)
        d = ImageDraw.Draw(img, "RGBA")
        sc = kp["szenen"][j]
        anim = sc.get("coach", "idle")
        abs_t = t - kp["start"]
        # Coach rechts
        d.ellipse((1180, 880, 1580, 935), fill=(0, 0, 0, 90))
        try:
            self.g._coach(img, anim, t, 1380, 905, groesse=0.8)
        except Exception:
            pass
        d = ImageDraw.Draw(img, "RGBA")
        x0 = 80
        zeit_k = kp["t0"] is not None and sc.get("sekunden")
        titel = sc.get("titel") or _kopf_zeile(kp["titel"])
        _text(d, (x0, 80), kp["titel"].upper(), font("black", 40), self.farbe)
        y = 140
        if "statistik" not in sc:
            f = _passend(d, titel, 880, 2, start=120, minimum=70)
            y = _block(d, x0, 140, titel, f, 880, stroke=3)
        if zeit_k:
            sek = int(sc["sekunden"])
            start = kp["t0"] + sum(kp["secs"][:j])
            rel = abs_t - start
            if rel < 0:
                inhalt, anteil = "BEREIT?", 1.0
            elif rel <= sek:
                inhalt, anteil = str(max(1, math.ceil(sek - rel))), 1 - rel / sek
            else:
                inhalt, anteil = "PAUSE" if j == len(kp["secs"]) - 1 else "WEITER", 0.0
            r = 170
            cx, cy = 400, max(520, y + 20 + r)       # Ring unter dem Titel (auch bei zwei Zeilen)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 120))
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, 270, fill=(255, 255, 255, 60), width=22)
            if anteil > 0:
                farbe = self.farbe if (sek - rel) > 5 or rel < 0 else (255, 120, 60)
                d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * anteil, fill=farbe, width=22)
            gross = inhalt.isdigit()
            puls = 1.0 + (0.06 * max(0, 1 - (rel % 1.0) * 4) if rel > 0 and gross else 0)
            _text(d, (cx, cy), inhalt, font("black", int((200 if gross else 70) * puls)), (255, 255, 255),
                  stroke=4, anker="mm")
            if gross:
                _text(d, (cx, cy + 105), "SEKUNDEN", font("bold", 30), (200, 230, 255), anker="mm")
        # Checks
        ys = 770 if zeit_k else 360
        for k, c in enumerate(sc.get("checks", [])):
            if lt < 0.8 + k * 0.7:
                continue
            p = ease_out_cubic((lt - 0.8 - k * 0.7) / 0.3)
            yy = ys + k * 50
            d.ellipse((x0, yy, x0 + 36, yy + 36), fill=GRUEN)
            d.line((x0 + 8, yy + 19, x0 + 15, yy + 26, x0 + 28, yy + 10), fill=(255, 255, 255), width=5)
            _text(d, (x0 + 52, yy - 2), c, font("bold", 34), (255, 255, 255, int(255 * p)))
        if "statistik" in sc:
            self._statistik(img, d, sc["statistik"], lt)
        if not zeit_k and "statistik" not in sc:
            _text(d, (x0, y + 30), "Mach mit – in deinem Tempo", font("bold", 44), (220, 235, 255))
        return img

    def _statistik(self, img, d, s, lt):
        d.rounded_rectangle((80, 180, 1000, 700), radius=30, fill=(10, 14, 36, 215), outline=self.farbe, width=4)
        _text(d, (120, 215), s.get("titel", ""), font("black", 54), self.farbe)
        werte = [{"label": w[0], "wert": w[1], "einheit": w[2] if len(w) > 2 else ""} if isinstance(w, (list, tuple)) else w
                 for w in s.get("werte", [])]
        for k, w in enumerate(werte[:4]):
            y = 330 + k * 150
            _text(d, (120, y), w.get("label", ""), font("bold", 44), (255, 255, 255))
            einheit = w.get("einheit", "")
            maxw = 7 if einheit == "Tage" else max(x["wert"] for x in werte) * 1.3
            p = ease_out_cubic((lt - 0.6) / 1.2)
            d.rounded_rectangle((120, y + 70, 960, y + 120), radius=14, fill=(255, 255, 255, 40))
            d.rounded_rectangle((120, y + 70, 120 + int(840 * clamp(w["wert"] / maxw) * p), y + 120), radius=14, fill=GRUEN)
            _text(d, (960, y), f"{w['wert']} {einheit}".strip(), font("black", 64), (255, 255, 255), anker="ra")
        if s.get("quelle"):
            _text(d, (120, 640), "Quelle: " + s["quelle"], font("bold", 30), (190, 200, 230))

    def thumbnail(self):
        img = _kulisse_quer(self.kulisse, dunkel=0.35, unschaerfe=2).resize((1280, 720), Image.BICUBIC)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse((90, 640, 470, 695), fill=(0, 0, 0, 120))
        try:
            self.g._coach(img, "kniebeuge", 0.5, 280, 680, groesse=0.8)
        except Exception:
            pass
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse((880, 470, 1180, 700), fill=(0, 0, 0, 160), outline=self.farbe, width=10)
        _text(d, (1030, 585), "10:00", font("black", 86), (255, 255, 255), stroke=4, anker="mm")
        return img, (640, 1250, 270), self.farbe


# ---------------- gehaltscheck ----------------
class Gehalt(Buehne):
    farbe, name = (46, 160, 90), "LOHN LOGIK"
    CREME, TINTE = (250, 240, 218), (58, 48, 40)

    def vorbereiten(self):
        a = self.a
        u = a.get("umgebung", "stadt")
        self.kulisse = os.path.join(ASSETS, "lohn", f"kulisse_{u}.png")
        werte = []
        self.rang = {}
        for kp in self.plan:
            sc = kp["szenen"][0]
            if sc.get("typ") == "zahl":
                werte.append(sc["wert"])
                self.rang[kp["i"]] = (kp["titel"], sc["wert"])
            elif sc.get("typ") == "balken":
                key = _kopf_zeile(kp["titel"]).split()[0].lower().replace("/-in", "")
                vals = [(l, v) for l, v in sc["werte"]]
                treffer = [v for l, v in vals if key[:6] in l.lower()] or [vals[-1][1]]
                werte += [v for _, v in vals]
                self.rang[kp["i"]] = (kp["titel"], treffer[0])
        self.vmax = max(werte or [1])
        self.ranking = sum(1 for kp in self.plan if kp["titel"].startswith("Platz")) >= 3

    def audio(self, spur, kp):
        sc = kp["szenen"][0]
        if sc.get("typ") in ("zahl", "balken"):
            spur.setze(kp["start"] + 1.6, audio.kaching(), 0.8)
            spur.setze(kp["start"] + 0.6, audio.zaehlen(1.6), 0.5)

    def _turm(self, img, cx, boden, n, anteil, farbe="gold", breit=210):
        muenze = _bild(os.path.join(ASSETS, "lohn", f"muenze_{farbe}.png"))
        mw = breit
        mh = int(muenze.height * mw / muenze.width)
        m = muenze.resize((mw, mh), Image.BILINEAR)
        sichtbar = int(round(n * anteil))
        pitch = 20
        for k in range(sichtbar):
            img.paste(m, (int(cx - mw / 2), int(boden - mh - k * pitch)), m)
        return boden - mh - max(0, sichtbar - 1) * pitch

    def _schild(self, d, cx, cy, w, h, zeilen):
        d.rounded_rectangle((cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10), radius=40, fill=(0, 0, 0, 70))
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=40, fill=self.CREME,
                            outline=(226, 208, 178), width=8)
        for txt, f, farbe, dy in zeilen:
            _text(d, (cx, cy + dy), txt, f, farbe, anker="mm")

    def bild(self, t, kp, j, lt, dd):
        img = _kulisse_quer(self.kulisse, dunkel=0.18, unschaerfe=1, fy=0.62)
        d = ImageDraw.Draw(img, "RGBA")
        sc = kp["szenen"][0]
        typ = sc.get("typ", "hook")
        cx_mitte = 760 if self.ranking else 960
        fig = _bild(os.path.join(ASSETS, "lohn", f"figur_{kp['i'] % 4}.png"))
        fig = fig.resize((int(fig.width * 0.95), int(fig.height * 0.95)), Image.BILINEAR)
        wack = int(6 * math.sin(int(lt * 12) / 12 * 6))
        if typ in ("zahl", "balken"):
            img.paste(fig, (110, 905 - fig.height + wack), fig)
        if typ == "hook":
            f = _passend(d, sc["text"], 1100, 3, start=130, minimum=70)
            p = ease_out_back(clamp(lt / 0.5))
            self._schild(d, cx_mitte, 460, int(1300 * p), int(520 * p), [])
            if p > 0.8:
                _block(d, cx_mitte - 560, 460 - len(_umbruch(d, sc["text"], f, 1120)) * f.size * 0.56, sc["text"], f, 1120,
                       fill=self.TINTE, mitte=True)
        elif typ == "zahl":
            anteil = ease_out_cubic((lt - 0.5) / 1.6)
            n = max(2, round(22 * sc["wert"] / self.vmax))
            self._turm(img, 640, 900, n, anteil)
            wert = int(sc["wert"] * anteil)
            self._schild(d, 1070, 330, 600, 380,
                         [(sc["label"], _passend(d, sc["label"], 520, 1, "bold", 44, 26), (110, 90, 70), -110),
                          (f"{wert:,}".replace(",", ".") + " €", font("black", 118), self.farbe, 20),
                          ("brutto im Monat (Median)", font("bold", 32), (110, 90, 70), 120)])
        elif typ == "balken":
            vals = sc["werte"]
            vm = max(v for _, v in vals)
            for k, (lab, v) in enumerate(vals):
                cx = 560 + k * 400
                anteil = ease_out_cubic((lt - 0.4 - k * 0.5) / 1.4)
                n = max(2, round(22 * v / self.vmax))
                spitze = self._turm(img, cx, 900, n, anteil, "gold" if k == 0 else "gruen", 230)
                if anteil > 0.3:
                    self._schild(d, cx, max(170, spitze - 150), 380, 220,
                                 [(lab, _passend(d, lab, 330, 1, "bold", 34, 22), (110, 90, 70), -52),
                                  (f"{int(v * anteil):,}".replace(",", ".") + " €", font("black", 62), self.farbe, 28)])
        else:
            txt = sc.get("text", "")
            self._schild(d, cx_mitte, 470, 1300, 560, [])
            _block(d, cx_mitte - 560, 330, txt, font("black", 100), 1120, fill=self.TINTE, mitte=True)
            _text(d, (cx_mitte, 640), "Schreib's in die Kommentare", font("bold", 56), self.farbe, anker="mm")
        if self.ranking:
            self._rangliste(img, d, kp)
        return img

    def _rangliste(self, img, d, kp):
        d.rounded_rectangle((1490, 80, 1890, 920), radius=28, fill=(250, 240, 218, 235), outline=(226, 208, 178), width=6)
        _text(d, (1690, 104), "DAS RANKING", font("black", 34), self.farbe, anker="mm")
        for k, kp2 in enumerate(self.plan):
            if kp2["i"] not in self.rang:
                continue
            titel, wert = self.rang[kp2["i"]]
            m = re.match(r"Platz (\d+)", titel)
            if not m:
                continue
            platz = int(m.group(1))
            y = 140 + (platz - 1) * 76
            if kp2["i"] > kp["i"]:
                d.rounded_rectangle((1510, y, 1870, y + 66), radius=14, fill=(226, 208, 178, 130))
                _text(d, (1540, y + 33), str(platz), font("black", 34), (160, 140, 110), anker="mm")
                continue
            aktuell = kp2["i"] == kp["i"]
            d.rounded_rectangle((1510, y, 1870, y + 66), radius=14, fill=(255, 235, 150) if aktuell else (255, 255, 255, 190))
            _text(d, (1540, y + 33), str(platz), font("black", 36), self.farbe, anker="mm")
            name = _kopf_zeile(titel)
            _text(d, (1580, y + 20), name, _passend(d, name, 280, 1, "bold", 25, 17), self.TINTE, anker="lm")
            _text(d, (1580, y + 47), f"{wert:,}".replace(",", ".") + " €", font("black", 26), self.farbe, anker="lm")

    def thumbnail(self):
        img = _kulisse_quer(self.kulisse, dunkel=0.15, unschaerfe=1, fy=0.62).resize((1280, 720), Image.BICUBIC)
        d = ImageDraw.Draw(img, "RGBA")
        for k, n in enumerate((6, 9, 12, 17, 24)):
            self._turm(img, 250 + k * 78, 700, n, 1.0, "gruen" if k == 4 else "gold", 120)
        fig = _bild(os.path.join(ASSETS, "lohn", "figur_1.png"))
        fig = fig.resize((int(fig.width * 0.55), int(fig.height * 0.55)), Image.BILINEAR)
        img.paste(fig, (10, 720 - fig.height), fig)
        _text(d, (560, 190), "?", font("black", 230), (46, 160, 90), stroke=6, stroke_fill=(255, 255, 255), anker="mm")
        return img, (640, 1250, 340), GELB


# ---------------- kochen ----------------
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


class Kochen(Buehne):
    farbe, name = GELB, "KOCHEN FÜR LAU"

    def vorbereiten(self):
        from shorts.engine import quellen
        self.nachweise, self.fotos = [], {}
        self.preise = []
        for kp in self.plan:
            sc = kp["szenen"][0]
            pfad = nach = None
            if sc.get("bild"):
                try:
                    pfad, nach = quellen.bild(sc["bild"], quer=True)
                except Exception as e:
                    print("Bild fehlt:", sc["bild"], e)
            if nach and nach not in self.nachweise:
                self.nachweise.append(nach)
            if pfad:
                self.fotos[kp["i"]] = _cover(_bild(pfad, "RGB"), int(W * 1.12), int(HT * 1.12))
            if "preis" in sc:
                tag = kp["titel"].split(":")[0]
                self.preise.append((kp["i"], tag, sc["preis"]))

    def audio(self, spur, kp):
        sc = kp["szenen"][0]
        if "preis" in sc or ("sticker" in sc and kp["i"] > 0):
            spur.setze(kp["start"] + 1.5, audio.kaching(), 0.8)

    @staticmethod
    def _euro(x):
        return f"{x:.2f}".replace(".", ",") + " €"

    def bild(self, t, kp, j, lt, dd):
        sc = kp["szenen"][0]
        foto = self.fotos.get(kp["i"])
        if foto is not None:
            p = lt / max(kp["laenge"], 1)
            z = 1.12 - 0.09 * p
            w, h = int(W * z), int(HT * z)
            x, y = (foto.width - w) // 2, (foto.height - h) // 2
            img = foto.crop((x, y, x + w, y + h)).resize((W, HT), Image.BILINEAR)
            img = Image.blend(img, Image.new("RGB", (W, HT), (24, 18, 12)), 0.28)
        else:
            img = _verlauf((70, 46, 28), (28, 20, 14))
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(300):                                    # Verlauf unten für Text
            y = HT - 560 + int(k * 560 / 300)
            d.rectangle((0, y, W, y + 2), fill=(10, 8, 4, int(190 * k / 300)))
        tag = kp["titel"].split(":")[0] if kp["titel"].split(":")[0] in TAGE else ""
        gericht = _kopf_zeile(kp["titel"]) if tag else ("" if kp["i"] == 0 else kp["titel"])
        if tag:
            f = font("black", 44)
            w = d.textlength(tag.upper(), font=f)
            d.rounded_rectangle((70, 100, 70 + w + 60, 176), radius=38, fill=GELB)
            _text(d, (100, 108), tag.upper(), f, (24, 18, 12))
        if gericht:
            f = _passend(d, gericht, 1100, 2, start=110, minimum=64)
            _block(d, 70, 640 if len(_umbruch(d, gericht, f, 1100)) == 1 else 560, gericht, f, 1100, stroke=4)
        if "preis" in sc:
            p = ease_out_back(clamp((lt - 1.2) / 0.5))
            if p > 0.02:
                r = int(190 * p)
                cx, cy = 1560, 640
                d.ellipse((cx - r + 8, cy - r + 10, cx + r + 8, cy + r + 10), fill=(0, 0, 0, 90))
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GELB, outline=(255, 255, 255), width=8)
                if p > 0.7:
                    _text(d, (cx, cy - 20), self._euro(sc["preis"]), font("black", 84), (24, 18, 12), anker="mm")
                    _text(d, (cx, cy + 62), "PRO PORTION", font("black", 36), (24, 18, 12), anker="mm")
        elif sc.get("sticker"):
            p = ease_out_back(clamp((lt - 0.8) / 0.5))
            txt = sc["sticker"]
            f2 = _passend(d, txt, 900, 1, start=96, minimum=50)
            w = d.textlength(txt, font=f2) + 100
            wp = int(w * p)
            if wp > 40:
                d.rounded_rectangle((W / 2 - wp / 2, 340, W / 2 + wp / 2, 340 + 150), radius=75, fill=GELB,
                                    outline=(255, 255, 255), width=8)
                if p > 0.8:
                    _text(d, (W / 2, 415), txt, f2, (24, 18, 12), anker="mm")
        # Wochenleiste
        gezeigt = [(i, tg, pr) for i, tg, pr in self.preise if i <= kp["i"]]
        if gezeigt:
            n = len(self.preise)
            d.rounded_rectangle((1620, 100, 1890, 100 + 60 + n * 52), radius=22, fill=(10, 8, 4, 190))
            _text(d, (1755, 130), "WOCHENPLAN", font("black", 28), GELB, anker="mm")
            for k, (i, tg, pr) in enumerate(self.preise):
                y = 170 + k * 52
                if i <= kp["i"]:
                    _text(d, (1640, y), tg[:2].upper(), font("black", 30), GELB if i == kp["i"] else (255, 255, 255), anker="lm")
                    _text(d, (1870, y), self._euro(pr), font("bold", 30), (255, 255, 255), anker="rm")
                else:
                    _text(d, (1640, y), tg[:2].upper(), font("black", 30), (140, 130, 120), anker="lm")
            if len(gezeigt) == n and kp["i"] >= self.plan[-1]["i"] - 1:
                summe = sum(pr for _, _, pr in self.preise)
                _text(d, (1640, 170 + n * 52 - 6), "SUMME", font("black", 28), GELB, anker="lm")
                _text(d, (1870, 170 + n * 52 - 6), self._euro(summe), font("black", 30), (255, 255, 255), anker="rm")
        return img

    def thumbnail(self):
        img = _verlauf((60, 40, 24), (20, 14, 10)).resize((1280, 720))
        d = ImageDraw.Draw(img, "RGBA")
        teller = [i for i, _, _ in self.preise][:7]
        for k, i in enumerate(teller):
            col, row = k % 3, k // 3
            x, y = 30 + col * 205, 30 + row * 225
            foto = self.fotos.get(i)
            kachel = _cover(foto, 190, 210).convert("RGB") if foto is not None else Image.new("RGB", (190, 210), (120 + k * 10, 80, 50))
            img.paste(kachel, (x, y))
            d.rectangle((x, y, x + 190, y + 210), outline=(255, 255, 255), width=4)
        d.ellipse((440, 480, 640, 680), fill=GELB, outline=(255, 255, 255), width=8)
        _text(d, (540, 565), "< 1 €", font("black", 60), (24, 18, 12), anker="mm")
        _text(d, (540, 620), "PRO PORTION", font("black", 20), (24, 18, 12), anker="mm")
        return img, (660, 1250, 330), GELB


BUEHNEN = {"jura": Jura, "gymfakten": Gym, "gehaltscheck": Gehalt, "kochen": Kochen}
STIL = {"jura": ("DU HAST RECHT", "minimal"), "gymfakten": ("FITWISE", "pop"), "gehaltscheck": ("LOHN LOGIK", "lofi"),
        "kochen": ("KOCHEN FÜR LAU", "lofi")}


# ------------------------------------------------------------------------------------------ gemeinsame Ebene
def _ueberlagerung(img, t, kp, plan, buehne, untertitel, gesamt):
    d = ImageDraw.Draw(img, "RGBA")
    lt = t - kp["start"]
    # Kopf: Kanalname + Fortschrittsleiste mit Kapiteln
    f = font("black", 28)
    w = d.textlength(buehne.name, font=f)
    d.rounded_rectangle((W - w - 90, 16, W - 30, 62), radius=23, fill=buehne.farbe + (235,))
    _text(d, (W - 60 - w / 2, 39), buehne.name, f, (20, 20, 30), anker="mm")
    d.rectangle((0, 0, W, 8), fill=(0, 0, 0, 120))
    for p2 in plan:
        x0 = int(W * p2["start"] / gesamt)
        x1 = int(W * (p2["start"] + p2["laenge"]) / gesamt)
        fuell = clamp((t - p2["start"]) / p2["laenge"])
        d.rectangle((x0, 0, x0 + int((x1 - x0) * fuell), 8), fill=buehne.farbe + (255,))
        d.rectangle((x1 - 2, 0, x1, 8), fill=(0, 0, 0, 255))
    # Kapitel-Einblendung
    if kp["i"] > 0 and lt < 2.2:
        rein, raus = ease_out_cubic(lt / 0.35), ease_out_cubic((2.2 - lt) / 0.3)
        a = min(rein, raus)
        x = int(-W * (1 - rein))
        band = Image.new("RGBA", (W, 250), (0, 0, 0, int(205 * a)))
        img.paste(band, (x, 420), band)
        d = ImageDraw.Draw(img, "RGBA")
        _text(d, (x + 110, 450), f"KAPITEL {kp['i']} VON {len(plan) - 1}", font("black", 36), buehne.farbe)
        ft = _passend(d, kp["titel"], 1700, 1, start=100, minimum=56)
        _text(d, (x + 110, 505), kp["titel"], ft, (255, 255, 255), stroke=2)
    # Untertitel (eine Zeile, y 940-1010; Inhalt bleibt darüber)
    for v, b, txt in untertitel:
        if v <= t < b:
            fu = font("bold", 44)
            ww = d.textlength(txt, font=fu) + 70
            cx = buehne.ut_mitte
            d.rounded_rectangle((cx - ww / 2, 940, cx + ww / 2, 1008), radius=22, fill=(0, 0, 0, 170))
            _text(d, (cx, 974), txt, fu, (255, 255, 255), anker="mm")
            break
    return img


def _zeit(sek):
    return f"{int(sek // 60)}:{int(sek % 60):02d}"


def _thumbnail_zeichnen(buehne, a, pfad):
    img, (bx0, bx1, cy), text_farbe = buehne.thumbnail()
    img = img.convert("RGB")
    if img.size != (1280, 720):
        img = img.resize((1280, 720), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    text = a.get("thumbnail_text", a["youtube"]["titel"]).upper()
    f = _passend(d, text, bx1 - bx0, 3, start=150, minimum=56)
    zeilen = _umbruch(d, text, f, bx1 - bx0)
    schritt = int(f.size * 1.08)
    y = cy - len(zeilen) * schritt // 2
    for k, z in enumerate(zeilen):
        _text(d, ((bx0 + bx1) // 2, y + k * schritt), z, f, text_farbe, stroke=9, anker="ma")
    img.save(pfad, "JPEG", quality=88)


def render(a, ausgabe, variante=None):
    from shorts.engine import stimme
    kanal = a["kanal"]
    variante = variante or a.get("stimme", "keine")
    if variante is True:
        variante = "keine"
    if kanal not in BUEHNEN:
        raise ValueError(f"Kein Lang-Renderer für {kanal}")
    nur = [int(x) for x in os.environ.get("SHORTS_LANG_KAPITEL", "").split(",") if x.strip()]
    a2 = dict(a)
    ka_alle = a["kapitel"]
    if nur:
        a2["kapitel"] = [ka_alle[i] for i in nur if i < len(ka_alle)]
    # 1) Sprechstücke + Stimme
    stuecke_je_ka, texte = [], []
    for ka in a2["kapitel"]:
        zeit = any("sekunden" in s for s in (ka.get("szenen") or [{}]))
        st = _stuecke(ka, zeit)
        stuecke_je_ka.append(st)
        texte += [s["text"] for s in st]
    stimmen = stimme.fuer_szenen(texte, variante, a.get("stimm_design", kanal))
    k = 0
    for st in stuecke_je_ka:
        for s in st:
            s["dauer"] = _dauer(s["text"], stimmen[k]) + (0.1 if stimmen[k] is not None else 0)
            s["stimme"] = stimmen[k]
            k += 1
    plan, dauer = _plane(a2, stuecke_je_ka)
    for kp, ka in zip(plan, a2["kapitel"]):
        kp["_text"] = " ".join(ka["sprechen"])
    buehne = BUEHNEN[kanal](a2, plan)
    buehne.vorbereiten()
    untertitel = _untertitel(plan, buehne.ut_breite - 70)

    # 2) Audio
    spur = audio.Spur(dauer)
    for kp in plan:
        if kp["i"] > 0 or nur:
            spur.setze(max(0.0, kp["start"] - 0.1), audio.whoosh(), 0.5)
        for s in kp["stuecke"]:
            if s["stimme"] is not None:
                spur.stimme(kp["start"] + s["t"], s["stimme"])
        buehne.audio(spur, kp)
    # 3) Bild
    os.makedirs(os.path.dirname(os.path.abspath(ausgabe)), exist_ok=True)
    stills = [float(x) for x in os.environ.get("SHORTS_LANG_STILLS", "").split(",") if x.strip()]
    r = None if stills else LangRender(ausgabe, dauer)
    starts = [kp["start"] for kp in plan]
    n = int(dauer * FPS)

    def zeichne(t):
        ki = max(i for i, s in enumerate(starts) if s <= t)
        kp = plan[ki]
        lt = t - kp["start"]
        j = max(i for i, s in enumerate(kp["sz_start"]) if s <= lt)
        dd = (kp["sz_start"][j + 1] if j + 1 < len(kp["sz_start"]) else kp["laenge"]) - kp["sz_start"][j]
        img = buehne.bild(t, kp, j, lt - kp["sz_start"][j], dd)
        z = 1.0 + 0.012 * (lt / max(kp["laenge"], 1))             # sehr ruhiger Push-in
        if z > 1.001:
            w2, h2 = int(W / z), int(HT / z)
            img = img.crop(((W - w2) // 2, (HT - h2) // 2, (W + w2) // 2, (HT + h2) // 2)).resize((W, HT), Image.BILINEAR)
        return _ueberlagerung(img.convert("RGB"), t, kp, plan, buehne, untertitel, dauer)

    if stills:
        stem = ausgabe[:-4] if ausgabe.endswith(".mp4") else ausgabe
        for t in stills:
            zeichne(min(t, dauer - 0.1)).save(f"{stem}_{t:06.1f}.jpg", quality=88)
        return ausgabe
    for fi in range(n):
        r.frame(zeichne(fi / FPS))
        if fi % 1800 == 0:
            print(f"  Frame {fi}/{n}", flush=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = zlib.crc32(json.dumps(a["kapitel"][0], sort_keys=True).encode()) % 1000
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.16, stil=STIL[kanal][1])
        r.fertig(w.name)
    # 4) Begleitdateien
    mb = os.path.getsize(ausgabe) / 1e6
    print(f"Video {mb:.0f} MB, {dauer / 60:.1f} Min.", flush=True)
    if mb > 95:
        print("WARNUNG: Datei über 95 MB, GitHub-Lager erlaubt höchstens 100 MB")
    with open(ausgabe + ".kapitel.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(f"{_zeit(kp['start'])} {kp['titel']}" for kp in plan))
    with open(ausgabe + ".sprechtext.txt", "w", encoding="utf-8") as f:
        f.write(" ".join(stimme.sprechbar(s["text"]) for kp in plan for s in kp["stuecke"] if s["stimme"] is not None))
    if getattr(buehne, "nachweise", None) is not None:
        with open(ausgabe + ".nachweise.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(buehne.nachweise))
    try:
        _thumbnail_zeichnen(buehne, a, ausgabe + ".thumb.jpg")
    except Exception as e:                                # ohne Thumbnail geht das Video trotzdem raus
        print("Thumbnail fehlgeschlagen:", e)
    return ausgabe


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
