"""Professor Schlaumeier: handgezeichnete Strichmännchen-Figur für Rate MAL.

Die Linien "zittern" leicht (alle 3 Frames neu), wie bei gezeichneten Animationen.
Posen: reden, zeigen, denken, jubel. Der Mund folgt der Lautstärke der Stimme.
"""
import math
import random

from PIL import Image, ImageDraw

from shorts.engine.video import font

STRICH = (34, 30, 38)
KOPF = (253, 249, 240)
HAAR = (196, 196, 204)
FLIEGE = (220, 38, 38)
QUASTE = (250, 204, 21)
SCHILD = (255, 244, 214)


class Stift:
    """Zeichnet wackelige Linien in lokalen Figur-Koordinaten (Füße bei 0,0; y nach oben negativ)."""

    def __init__(self, d, cx, fuss, s, seed, wackel=2.2):
        self.d, self.cx, self.fuss, self.s = d, cx, fuss, s
        self.rng = random.Random(seed)
        self.w = wackel

    def p(self, x, y, j=True):
        jx = self.rng.uniform(-self.w, self.w) if j else 0
        jy = self.rng.uniform(-self.w, self.w) if j else 0
        return (self.cx + (x + jx) * self.s, self.fuss + (y + jy) * self.s)

    def linie(self, pts, breite=11, farbe=STRICH):
        q = [self.p(x, y) for x, y in pts]
        b = max(1, int(breite * self.s))
        self.d.line(q, fill=farbe, width=b, joint="curve")
        r = b / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=farbe)

    def kreis(self, x, y, r, fill=None, rand=STRICH, breite=8, schritte=28):
        pts = []
        for k in range(schritte):
            a = 2 * math.pi * k / schritte
            rr = r + self.rng.uniform(-self.w, self.w) * 0.6
            pts.append(self.p(x + rr * math.cos(a), y + rr * math.sin(a), j=False))
        if fill:
            self.d.polygon(pts, fill=fill)
        self.d.line(pts + [pts[0]], fill=rand, width=max(1, int(breite * self.s)), joint="curve")

    def flaeche(self, pts, fill, rand=STRICH, breite=7):
        q = [self.p(x, y) for x, y in pts]
        self.d.polygon(q, fill=fill)
        if rand:
            self.d.line(q + [q[0]], fill=rand, width=max(1, int(breite * self.s)), joint="curve")


def _schild_bild():
    if not hasattr(_schild_bild, "img"):
        img = Image.new("RGBA", (380, 92), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((4, 4, 376, 88), radius=12, fill=SCHILD, outline=STRICH, width=6)
        f = font("marker", 34)
        t = "PROF. SCHLAUMEIER"
        d.text((190 - d.textlength(t, font=f) / 2, 22), t, font=f, fill=STRICH)
        _schild_bild.img = img
    return _schild_bild.img


def professor(img, cx, fuss, s, t, pose="reden", mund=0.0, frame=0, zeiger_ziel=None):
    """Zeichnet Professor Schlaumeier auf img (RGB). mund 0..1 = wie weit der Mund offen ist."""
    d = ImageDraw.Draw(img, "RGBA")
    st = Stift(d, cx, fuss, s, seed=frame // 3)
    hop = 0
    if pose == "jubel":
        hop = -abs(math.sin(t * 9)) * 22
    wipp = math.sin(t * 2.2) * 4
    oy = hop
    hals = (0 + wipp * 0.3, -330 + oy)
    huefte = (0, -170 + oy)
    schulter = (wipp * 0.3, -305 + oy)

    # Beine (beim Warten tippt der rechte Fuß im Sekundentakt)
    tipp = max(0, math.sin(t * 2 * math.pi)) * 14 if pose == "denken" else 0
    st.linie([huefte, (-28, -88 + oy * 0.5), (-52, 0 + min(0, oy))])
    st.linie([huefte, (30, -88 + oy * 0.5), (54, -tipp + min(0, oy))])
    st.linie([(-52, min(0, oy)), (-86, min(0, oy))], 13)
    st.linie([(54, -tipp + min(0, oy)), (90, -tipp - 4 + min(0, oy))], 13)

    # Körper
    st.linie([huefte, (wipp * 0.15, -250 + oy), hals])

    # Arme je nach Pose
    welle = math.sin(t * 6) * 10
    if pose == "zeigen":
        links = [schulter, (-75, -340 + oy), (-128, -398 + oy)]
        rechts = [schulter, (58, -245 + oy), (36, -185 + oy)]   # Hand an der Hüfte
    elif pose == "denken":
        links = [schulter, (-55, -235 + oy), (-62, -160 + oy)]
        rechts = [schulter, (70, -275 + oy), (24, -360 + oy)]   # Hand am Kinn
    elif pose == "jubel":
        links = [schulter, (-70, -380 + oy), (-92 + welle * 0.3, -470 + oy)]
        rechts = [schulter, (70, -380 + oy), (92 - welle * 0.3, -470 + oy)]
    else:  # reden
        links = [schulter, (-62, -250 + oy), (-92, -215 + oy + welle * 0.4)]
        rechts = [schulter, (66, -262 + oy), (104, -318 + oy - welle)]
    st.linie(links)
    st.linie(rechts)
    for hand in (links[-1], rechts[-1]):
        st.kreis(hand[0], hand[1], 11, fill=KOPF, breite=6, schritte=12)

    # Zeigestock in der linken Hand
    hx, hy = links[-1]
    if pose == "zeigen" and zeiger_ziel:
        zx, zy = (zeiger_ziel[0] - cx) / s, (zeiger_ziel[1] - fuss) / s
        lang = math.hypot(zx - hx, zy - hy)
        ex, ey = hx + (zx - hx) / lang * 230, hy + (zy - hy) / lang * 230
    elif pose == "jubel":
        ex, ey = hx - 20, hy - 200
    else:
        ex, ey = hx - 60, hy + 150
    st.linie([(hx, hy), (ex, ey)], 7, (120, 72, 36))
    st.kreis(ex, ey, 6, fill=(240, 240, 240), breite=4, schritte=10)

    # Kopf
    kx, ky = wipp * 0.4, -400 + oy
    # Haare: graue Büschel links und rechts
    for seite in (-1, 1):
        for k in range(3):
            st.linie([(kx + seite * 50, ky - 30 + k * 16), (kx + seite * (82 + k * 5), ky - 44 + k * 20)],
                     12, HAAR)
    st.kreis(kx, ky, 62, fill=KOPF, breite=8)
    # Brille
    blink = (t % 3.7) < 0.12
    for seite in (-1, 1):
        st.kreis(kx + seite * 24, ky - 8, 19, fill=(255, 255, 255), breite=6, schritte=16)
        if blink:
            st.linie([(kx + seite * 24 - 8, ky - 8), (kx + seite * 24 + 8, ky - 8)], 5)
        else:
            blick = 6 if pose == "zeigen" else 0
            st.kreis(kx + seite * 24 - blick, ky - 8, 5, fill=STRICH, breite=3, schritte=8)
    st.linie([(kx - 6, ky - 10), (kx + 6, ky - 10)], 5)
    # Augenbrauen (bei "denken" eine hoch)
    hoch = 10 if pose == "denken" else 0
    st.linie([(kx - 38, ky - 36), (kx - 12, ky - 38)], 6)
    st.linie([(kx + 12, ky - 38 - hoch), (kx + 38, ky - 36 - hoch)], 6)
    # Mund (unter dem Schnurrbart) und Schnurrbart
    mo = 4 + 22 * max(0.0, min(1.0, mund))
    if pose == "jubel" and mund < 0.1:
        mo = 18
    st.flaeche([(kx - 16, ky + 30), (kx + 16, ky + 30), (kx + 12, ky + 30 + mo), (kx - 12, ky + 30 + mo)],
               (120, 30, 40), breite=5)
    st.flaeche([(kx - 36, ky + 30), (kx - 20, ky + 14), (kx, ky + 22), (kx + 20, ky + 14), (kx + 36, ky + 30),
                (kx + 14, ky + 34), (kx, ky + 28), (kx - 14, ky + 34)], (88, 84, 92), breite=4)
    # Doktorhut
    hy0 = ky - 58
    st.flaeche([(kx - 40, hy0 + 4), (kx + 40, hy0 + 4), (kx + 36, hy0 - 20), (kx - 36, hy0 - 20)], (30, 30, 36))
    st.flaeche([(kx - 92, hy0 - 22), (kx, hy0 - 48), (kx + 92, hy0 - 22), (kx, hy0 + 2)], (30, 30, 36))
    schw = math.sin(t * 3.1) * 8
    st.linie([(kx, hy0 - 22), (kx + 70, hy0 - 26), (kx + 74 + schw, hy0 + 26)], 6, QUASTE)
    st.kreis(kx + 74 + schw, hy0 + 30, 8, fill=QUASTE, rand=QUASTE, breite=3, schritte=10)
    # Fliege
    fx, fy = hals[0], hals[1] + 4
    st.flaeche([(fx, fy), (fx - 26, fy - 14), (fx - 26, fy + 14)], FLIEGE, breite=4)
    st.flaeche([(fx, fy), (fx + 26, fy - 14), (fx + 26, fy + 14)], FLIEGE, breite=4)

    # Schild "PROF. SCHLAUMEIER" an einer Schnur um den Hals
    sch = _schild_bild()
    sw, sh = int(sch.width * s * 0.82), int(sch.height * s * 0.82)
    neig = math.sin(t * 1.7) * 2.5
    bild = sch.resize((sw, sh)).rotate(neig, expand=True, resample=Image.BICUBIC)
    mx, my = cx + (wipp * 0.2) * s, fuss + (-232 + oy) * s
    d.line([(cx + (hals[0] - 4) * s, fuss + (hals[1] + 10) * s), (mx - sw * 0.33, my - sh * 0.45)],
           fill=STRICH, width=max(1, int(4 * s)))
    d.line([(cx + (hals[0] + 4) * s, fuss + (hals[1] + 10) * s), (mx + sw * 0.33, my - sh * 0.45)],
           fill=STRICH, width=max(1, int(4 * s)))
    img.paste(bild, (int(mx - bild.width / 2), int(my - bild.height / 2)), bild)
    # Kopfposition zurückgeben (für die Sprechblase)
    return cx + kx * s, fuss + ky * s
