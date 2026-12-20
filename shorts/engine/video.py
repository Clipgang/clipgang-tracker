"""Bausteine für Shorts: Frames mit Pillow zeichnen und per ffmpeg zu MP4 machen.

Format: 1080x1920, 30 fps, H.264 + AAC, Lautheit -14 LUFS.
Safe Zone für YouTube Shorts: Inhalte zwischen y=220 und y=1500 halten,
rechts 140 px frei lassen (Like/Kommentar-Buttons), unten die Beschreibung.
"""
import json
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

B, H, FPS = 1080, 1920, 30
HIER = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HIER, "..", "assets", "fonts")
_font_cache = {}


def font(gewicht, groesse):
    datei = {"black": "Inter-Black.otf", "bold": "Inter-Bold.otf", "hand": "PatrickHand-Regular.ttf",
             "marker": "PermanentMarker-Regular.ttf"}[gewicht]
    key = (datei, groesse)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(os.path.join(FONTS, datei), groesse)
    return _font_cache[key]


# ---------- Easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_out_back(x, s=1.8):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mischen(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


# ---------- Zeichnen ----------
def verlauf(farbe_oben, farbe_unten):
    oben, unten = hex2rgb(farbe_oben), hex2rgb(farbe_unten)
    col = Image.new("RGB", (1, H))
    for y in range(H):
        col.putpixel((0, y), mischen(oben, unten, y / H))
    return col.resize((B, H))


def streifen(img, t, farbe=(255, 255, 255), alpha=14, abstand=120):
    """Langsam laufende Diagonalstreifen: Bewegung im Hintergrund hält die Retention."""
    ebene = Image.new("RGBA", (B, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ebene)
    off = int(t * 40) % abstand
    for x in range(-H, B + H, abstand):
        x0 = x + off
        d.polygon([(x0, 0), (x0 + 40, 0), (x0 + 40 - H, H), (x0 - H, H)], fill=farbe + (alpha,))
    img.alpha_composite(ebene)


def text_mitte(d, y, text, f, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), max_b=920):
    """Text zentriert; bricht bei Bedarf in mehrere Zeilen um. Gibt die Unterkante zurück."""
    worte, zeilen, z = text.split(), [], ""
    for w in worte:
        probe = (z + " " + w).strip()
        if d.textlength(probe, font=f) <= max_b:
            z = probe
        else:
            zeilen.append(z)
            z = w
    zeilen.append(z)
    hoehe = f.size * 1.15
    for i, zeile in enumerate(zeilen):
        w = d.textlength(zeile, font=f)
        d.text(((B - w) / 2, y + i * hoehe), zeile, font=f, fill=fill,
               stroke_width=stroke, stroke_fill=stroke_fill)
    return y + len(zeilen) * hoehe


def pille(d, cx, cy, text, f, fill, text_fill=(255, 255, 255), pad=(34, 16)):
    w = d.textlength(text, font=f)
    x0, y0 = cx - w / 2 - pad[0], cy - f.size / 2 - pad[1]
    x1, y1 = cx + w / 2 + pad[0], cy + f.size / 2 + pad[1] + 6
    d.rounded_rectangle((x0, y0, x1, y1), radius=(y1 - y0) / 2, fill=fill)
    d.text((cx - w / 2, y0 + pad[1] - 2), text, font=f, fill=text_fill)


def skaliert_einfuegen(ziel, quelle, cx, cy, skala, alpha=1.0):
    if skala <= 0.01 or alpha <= 0.01:
        return
    w, h = quelle.size
    q = quelle.resize((max(1, int(w * skala)), max(1, int(h * skala))), Image.LANCZOS)
    if alpha < 1:
        a = q.getchannel("A").point(lambda v: int(v * alpha))
        q.putalpha(a)
    pos = (int(cx - q.width / 2), int(cy - q.height / 2))
    if ziel.mode == "RGB":
        ziel.paste(q, pos, q)
    else:
        ziel.alpha_composite(q, pos)


def kennzeichen(text):
    """Deutsches Kfz-Kennzeichen (EU-Streifen, schwarzer Rand) als RGBA-Bild."""
    w, h = 900, 200
    img = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((12, 18, w + 12, h + 18), radius=22, fill=(0, 0, 0, 90))  # Schatten
    d.rounded_rectangle((6, 6, w + 6, h + 6), radius=22, fill=(20, 20, 20))
    d.rounded_rectangle((14, 14, w - 2, h - 2), radius=16, fill=(250, 250, 248))
    d.rounded_rectangle((14, 14, 110, h - 2), radius=16, fill=(0, 51, 153))
    d.rectangle((80, 14, 110, h - 2), fill=(0, 51, 153))
    # EU-Sterne
    for i in range(12):
        a = 2 * math.pi * i / 12
        x, y = 62 + 26 * math.cos(a), 70 + 26 * math.sin(a)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 204, 0))
    d.text((62 - d.textlength("D", font=font("black", 56)) / 2, 116), "D", font=font("black", 56), fill="white")
    f = font("black", 140)
    tw = d.textlength(text, font=f)
    d.text((110 + (w - 110 - tw) / 2, h / 2 - 76), text, font=f, fill=(15, 15, 15))
    return img


class Render:
    """Frames werden direkt in ffmpeg gepiped, danach Audio dazu und Lautheit normalisiert."""
    AUDIO_KBIT = 192

    def __init__(self, pfad, dauer, dopamin=True):
        self.pfad, self.dauer = pfad, dauer
        self.roh = pfad + ".roh.mp4"
        self.p = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{B}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", self.roh],
            stdin=subprocess.PIPE)
        self.dopamin = None
        if dopamin and os.environ.get("SHORTS_DOPAMIN", "1") != "0":
            try:
                from shorts.engine.dopamin import Dopamin
                self.dopamin = Dopamin(pfad, dauer)
            except Exception as e:      # Fallback: Frames unverändert
                print("Dopamin-Ebene aus (Fehler):", e)

    def untertitel(self, an=True):
        """Wort-für-Wort-Untertitel (Texte aus spur.stimme(..., text=...)) einschalten."""
        if self.dopamin is not None:
            self.dopamin.untertitel_an = an

    def frame(self, img):
        if self.dopamin is not None:
            try:
                img = self.dopamin.anwenden(img)
            except Exception as e:
                print("Dopamin-Ebene aus (Fehler):", e)
                self.dopamin = None
        self.p.stdin.write(img.convert("RGB").tobytes())

    def fertig(self, wav):
        self.p.stdin.close()
        self.p.wait()
        if self.dopamin is not None:
            print("Dopamin:", self.dopamin.statistik, flush=True)
        # Zwei Durchgänge: erst messen, dann exakt auf -14 LUFS bringen
        mess = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", wav, "-af",
             "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
            capture_output=True, text=True).stderr
        werte = json.loads(mess[mess.rindex("{"):mess.rindex("}") + 1])
        filt = ("loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
                f"measured_I={werte['input_i']}:measured_TP={werte['input_tp']}:"
                f"measured_LRA={werte['input_lra']}:measured_thresh={werte['input_thresh']}:"
                f"offset={werte['target_offset']}")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", self.roh, "-i", wav,
             "-af", filt, "-c:v", "copy", "-c:a", "aac",
             "-b:a", f"{self.AUDIO_KBIT}k", "-ar", "44100", "-shortest", "-movflags", "+faststart", self.pfad],
            check=True)
        os.remove(self.roh)
