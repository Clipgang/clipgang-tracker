"""Testbild Professor Clever 'Optimum': Raumtiefe, echte Kreidetafel, größerer Professor, Timer, Punktestand."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

random.seed(4)
S = 2                                   # Supersampling
W, H = 1080 * S, 1920 * S
F = "/home/claude/clipgang-tracker/shorts/assets/fonts/"
kreide = lambda s: ImageFont.truetype(F + "PatrickHand-Regular.ttf", s * S)
marker = lambda s: ImageFont.truetype(F + "PermanentMarker-Regular.ttf", s * S)
inter = lambda s: ImageFont.truetype(F + "Inter-Black.otf", s * S)
P = lambda *v: [int(x * S) for x in v]

img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
# Wand: warmer Verlauf + Tapetenstreifen
for y in range(H):
    t = y / H
    c = (int(236 - 30 * t), int(218 - 36 * t), int(184 - 40 * t))
    d.line([(0, y), (W, y)], fill=c)
for x in range(0, W, 46 * S):
    d.rectangle([x, 0, x + 18 * S, H], fill=None)
    d.line([(x, 0), (x, H)], fill=(222, 202, 166), width=6 * S)
# Fenster rechts oben mit Lichtstrahlen
licht = Image.new("L", (W, H), 0)
ld = ImageDraw.Draw(licht)
ld.polygon(P(930, 330, 1080, 330, 420, 1700, -200, 1700), fill=70)
licht = licht.filter(ImageFilter.GaussianBlur(60 * S))
img = Image.composite(Image.new("RGB", (W, H), (255, 240, 200)), img, licht)
d = ImageDraw.Draw(img)
# Bücherregal links, unscharf (Tiefe)
regal = Image.new("RGBA", (W, H), (0, 0, 0, 0))
rd = ImageDraw.Draw(regal)
rd.rectangle(P(-20, 1180, 250, 1560), fill=(120, 78, 50, 255))
for sy in (1180, 1300, 1420):
    x = 0
    while x < 240:
        bw = random.randint(18, 34)
        col = random.choice([(180, 60, 50), (60, 100, 150), (210, 170, 70), (70, 130, 90), (140, 90, 150)])
        bh = random.randint(80, 110)
        rd.rectangle(P(x, sy + 115 - bh, x + bw - 3, sy + 112), fill=col + (255,))
        x += bw
    rd.rectangle(P(-20, sy + 112, 250, sy + 120), fill=(90, 56, 36, 255))
regal = regal.filter(ImageFilter.GaussianBlur(5 * S))
img.paste(regal, (0, 0), regal)
d = ImageDraw.Draw(img)
# Boden
d.rectangle(P(0, 1560, 1080, 1920), fill=(150, 98, 62))
for y in range(1560, 1920, 38):
    d.line(P(0, y, 1080, y), fill=(128, 82, 52), width=4 * S)
d.rectangle(P(0, 1548, 1080, 1564), fill=(110, 70, 44))

# Tafel mit Holzrahmen und Schiefer-Struktur
bx0, by0, bx1, by1 = 50, 250, 1030, 1150
d.rounded_rectangle(P(bx0 - 6, by0 + 10, bx1 + 14, by1 + 24), radius=18 * S, fill=(70, 50, 36))      # Schatten
d.rounded_rectangle(P(bx0, by0, bx1, by1), radius=18 * S, fill=(128, 84, 52))
tafel = Image.new("RGB", (int((bx1 - bx0 - 44) * S), int((by1 - by0 - 44) * S)), (38, 74, 56))
px = tafel.load()
tw, th = tafel.size
noise = Image.effect_noise((tw // 4, th // 4), 40).resize((tw, th), Image.BICUBIC)
tafel = Image.blend(tafel, Image.merge("RGB", [noise.point(lambda v: v * .35 + 20)] * 3), .18)
# Wisch-Spuren alter Kreide
wisch = Image.new("L", tafel.size, 0)
wd = ImageDraw.Draw(wisch)
for _ in range(9):
    cx, cy = random.randint(0, tw), random.randint(0, th)
    wd.ellipse([cx - 260 * S, cy - 40 * S, cx + 260 * S, cy + 40 * S], fill=random.randint(18, 34))
wisch = wisch.filter(ImageFilter.GaussianBlur(40 * S))
tafel = Image.composite(Image.new("RGB", tafel.size, (210, 225, 215)), tafel, wisch)
# Vignette auf der Tafel
vig = Image.new("L", tafel.size, 0)
ImageDraw.Draw(vig).rectangle([0, 0, tw, th], outline=110, width=60 * S)
vig = vig.filter(ImageFilter.GaussianBlur(50 * S))
tafel = Image.composite(Image.new("RGB", tafel.size, (16, 34, 26)), tafel, vig)
img.paste(tafel, P(bx0 + 22, by0 + 22))
d = ImageDraw.Draw(img)
d.rectangle(P(bx0 + 30, by1 - 8, bx1 - 30, by1 + 8), fill=(110, 72, 44))          # Kreideablage
d.rounded_rectangle(P(140, by1 - 18, 210, by1 - 6), radius=6 * S, fill=(245, 245, 240))
d.rounded_rectangle(P(230, by1 - 18, 280, by1 - 6), radius=6 * S, fill=(250, 214, 90))

def kreidetext(xy, text, font, fill=(244, 244, 236), anchor="la"):
    lay = Image.new("L", img.size, 0)
    ImageDraw.Draw(lay).text(xy, text, font=font, fill=255, anchor=anchor)
    rau = Image.effect_noise(img.size, 90).point(lambda v: 255 if v > 70 else 120)
    lay = ImageChops.multiply(lay, rau)
    img.paste(Image.new("RGB", img.size, fill), (0, 0), lay)

# Kopfzeile auf der Tafel: Fortschritt + Punkte
kreidetext(P(110, 290), "QUIZ DES TAGES", kreide(46), (250, 214, 90))
for i in range(5):
    x = 700 + i * 58
    if i < 2:
        d.ellipse(P(x, 300, x + 40, 340), fill=(120, 220, 140))
    elif i == 2:
        d.ellipse(P(x, 300, x + 40, 340), fill=(250, 214, 90))
    else:
        d.ellipse(P(x, 300, x + 40, 340), outline=(220, 230, 220), width=4 * S)
kreidetext(P(540, 395), "FRAGE 3 / 5  ·  MITTEL", kreide(54), (140, 230, 160), "ma")
kreidetext(P(540, 470), "Was ist älter?", kreide(92), anchor="ma")

# Zwei Kreide-Zeichnungen statt Karten
def kranz(cx, cy):
    for k in range(18):
        a = k / 18 * 2 * math.pi
        x, y = cx + math.cos(a) * 95, cy + math.sin(a) * 38
        d.ellipse(P(x - 22, y - 16, x + 22, y + 16), outline=(140, 220, 150), width=5 * S)
    for i, ox in enumerate((-60, -20, 20, 60)):
        d.rectangle(P(cx + ox - 10, cy - 95, cx + ox + 10, cy - 20), outline=(240, 240, 230), width=5 * S)
        if i == 0:
            d.ellipse(P(cx + ox - 9, cy - 130, cx + ox + 9, cy - 98), fill=(250, 200, 80))
def flasche(cx, cy):
    pts = [(cx - 18, cy - 130), (cx + 18, cy - 130), (cx + 22, cy - 80), (cx + 48, cy - 30), (cx + 44, cy + 60),
           (cx - 44, cy + 60), (cx - 48, cy - 30), (cx - 22, cy - 80)]
    d.line(P(*sum(pts + [pts[0]], ())), fill=(240, 240, 230), width=6 * S, joint="curve")
    d.line(P(cx - 46, cy - 5, cx + 46, cy - 5), fill=(240, 110, 100), width=6 * S)
    d.line(P(cx - 46, cy + 25, cx + 46, cy + 25), fill=(240, 110, 100), width=6 * S)
kranz(300, 760)
flasche(780, 770)
kreidetext(P(300, 860), "Adventskranz", kreide(56), anchor="ma")
kreidetext(P(780, 860), "Cola", kreide(56), anchor="ma")
kreidetext(P(540, 720), "oder", kreide(60), (250, 214, 90), "ma")

# Timer-Ring
cx, cy, r = 540, 1010, 62
d.ellipse(P(cx - r, cy - r, cx + r, cy + r), outline=(70, 110, 90), width=12 * S)
d.arc(P(cx - r, cy - r, cx + r, cy + r), -90, -90 + 240, fill=(250, 214, 90), width=12 * S)
d.text(P(cx, cy), "2", font=inter(60), fill=(250, 214, 90), anchor="mm")

# Professor (größer, dickere Linien, Schatten)
sch = Image.new("L", img.size, 0)
ImageDraw.Draw(sch).ellipse(P(700, 1700, 980, 1750), fill=120)
sch = sch.filter(ImageFilter.GaussianBlur(14 * S))
img.paste(Image.new("RGB", img.size, (90, 56, 36)), (0, 0), sch)
d = ImageDraw.Draw(img)
K = (28, 24, 26)
LW = 13 * S
hx, hy = 850, 1225                                     # Kopfmitte
d.line(P(hx, hy + 85, hx, 1500), fill=K, width=LW)     # Körper
d.line(P(hx, 1500, hx - 70, 1720), fill=K, width=LW)   # Beine
d.line(P(hx, 1500, hx + 70, 1720), fill=K, width=LW)
d.line(P(hx - 70, 1720, hx - 110, 1722), fill=K, width=LW)
d.line(P(hx + 70, 1720, hx + 110, 1722), fill=K, width=LW)
d.line(P(hx, 1340, hx + 100, 1420), fill=K, width=LW)   # Arm rechts locker
d.line(P(hx, 1330, hx - 110, 1250), fill=K, width=LW)  # Arm zeigt
d.line(P(hx - 110, 1250, hx - 300, 1060), fill=(120, 76, 44), width=8 * S)   # Zeigestock
d.ellipse(P(hx - 308, 1052, hx - 292, 1068), fill=(250, 250, 245))
d.ellipse(P(hx - 85, hy - 85, hx + 85, hy + 85), fill=(255, 255, 255), outline=K, width=LW)
for ox in (-36, 36):                                   # Brille + Augen
    d.ellipse(P(hx + ox - 30, hy - 30, hx + ox + 30, hy + 30), outline=K, width=8 * S)
    d.ellipse(P(hx + ox - 12, hy - 8, hx + ox + 6, hy + 10), fill=K)
d.line(P(hx - 6, hy, hx + 6, hy), fill=K, width=8 * S)
d.arc(P(hx - 30, hy + 20, hx + 30, hy + 60), 20, 160, fill=K, width=8 * S)     # Lächeln
d.polygon(P(hx - 46, hy + 36, hx + 46, hy + 36, hx, hy + 58), fill=(90, 90, 95))   # Schnurrbart
for sx in (-1, 1):                                     # graue Haarbüschel
    for k in range(3):
        d.arc(P(hx + sx * 90 - 22, hy - 30 + k * 18, hx + sx * 90 + 22, hy - 4 + k * 18), 0, 360, fill=(170, 170, 178), width=6 * S)
d.polygon(P(hx - 120, hy - 88, hx, hy - 128, hx + 120, hy - 88, hx, hy - 52), fill=K)  # Doktorhut
d.rectangle(P(hx - 60, hy - 96, hx + 60, hy - 70), fill=K)
d.line(P(hx + 10, hy - 106, hx + 100, hy - 70, hx + 100, hy - 20), fill=(250, 200, 60), width=6 * S)
d.polygon(P(hx - 36, hy + 100, hx, hy + 118, hx - 36, hy + 136), fill=(210, 40, 50))   # Fliege
d.polygon(P(hx + 36, hy + 100, hx, hy + 118, hx + 36, hy + 136), fill=(210, 40, 50))
d.rounded_rectangle(P(hx - 150, 1430, hx + 150, 1510), radius=10 * S, fill=(252, 244, 222), outline=K, width=6 * S)
d.line(P(hx - 120, 1430, hx - 30, 1335), fill=K, width=4 * S)
d.line(P(hx + 120, 1430, hx + 30, 1335), fill=K, width=4 * S)
d.text(P(hx, 1470), "PROF. CLEVER", font=marker(40), fill=K, anchor="mm")

# Sprechblase (über der YouTube-Bedienzone)
d.rounded_rectangle(P(40, 1210, 590, 1420), radius=36 * S, fill=(255, 255, 255), outline=K, width=6 * S)
d.polygon(P(560, 1270, 650, 1250, 580, 1330), fill=(255, 255, 255))
d.line(P(560, 1268, 650, 1250, 584, 1332), fill=K, width=6 * S)
d.text(P(315, 1270), "Na, was glaubst du?", font=kreide(50), fill=K, anchor="ma")
parts = [("Tipp ", K), ("JETZT", (210, 40, 50)), (" in die Kommentare!", K)]
f = kreide(42)
x = 315 * S - sum(d.textlength(t, font=f) for t, _ in parts) / 2
for t, c in parts:
    d.text((x, 1345 * S), t, font=f, fill=c)
    x += d.textlength(t, font=f)

# Kopf-Branding oben
d.text(P(540, 140), "PROFESSOR CLEVER", font=marker(64), fill=(60, 40, 30), anchor="mm")
d.text(P(540, 200), "Heute mache ich dich clever!", font=kreide(42), fill=(110, 80, 56), anchor="mm")

img.resize((1080, 1920), Image.LANCZOS).save("clever_neu.png")
print("ok")
