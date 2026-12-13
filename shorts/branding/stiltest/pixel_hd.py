"""Testbild HD-Pixel-Art für Du hast RECHT: Nachbar grillt auf dem Balkon."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, S = 216, 384, 5          # Arbeitsauflösung, Skalierung auf 1080x1920
random.seed(7)
img = Image.new("RGB", (W, H))
px = img.load()
d = ImageDraw.Draw(img)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def kopf(x, y, haut, schatten, haare, blick=0):
    d.rectangle([x, y, x + 13, y + 13], fill=haut)
    d.rectangle([x + 10, y + 1, x + 13, y + 13], fill=schatten)     # Schattenseite
    d.rectangle([x - 1, y - 2, x + 14, y + 2], fill=haare)
    d.rectangle([x - 1, y + 2, x + 1, y + 6], fill=haare)
    d.rectangle([x + 3, y + 5, x + 4, y + 7], fill=(25, 20, 30))      # Augen
    d.rectangle([x + 8 + blick, y + 5, x + 9 + blick, y + 7], fill=(25, 20, 30))
    d.point([(x + 3, y + 5), (x + 8 + blick, y + 5)], fill=(255, 255, 255))
    d.rectangle([x + 13, y + 6, x + 14, y + 8], fill=schatten)        # Ohr

# Himmel: Abendverlauf mit Bayer-Dithering
bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
stops = [(0, (34, 24, 70)), (0.35, (120, 52, 110)), (0.6, (238, 118, 92)), (0.75, (255, 186, 120))]
pal = []
for i in range(len(stops) - 1):
    for k in range(6):
        pal.append(lerp(stops[i][1], stops[i + 1][1], k / 6))
pal.append(stops[-1][1])
for y in range(int(H * 0.75)):
    t = y / (H * 0.75) * (len(pal) - 1)
    for x in range(W):
        idx = int(t + (bayer[y % 4][x % 4] / 16 - 0.5))
        px[x, y] = pal[max(0, min(len(pal) - 1, idx))]
# Sterne
for _ in range(40):
    x, y = random.randrange(W), random.randrange(70)
    px[x, y] = (255, 240, 210) if random.random() < .3 else (170, 150, 210)
# Sonne halb hinter Skyline
d.ellipse([140, 205, 196, 261], fill=(255, 214, 140))
d.ellipse([146, 211, 190, 255], fill=(255, 232, 170))

# Hintere Skyline (Parallax-Ebene)
x = 0
while x < W:
    w, h = random.randint(14, 30), random.randint(40, 110)
    d.rectangle([x, 290 - h, x + w, 300], fill=(70, 42, 96))
    for wy in range(290 - h + 6, 290, 9):
        for wx in range(x + 3, x + w - 3, 6):
            if random.random() < .35:
                d.rectangle([wx, wy, wx + 2, wy + 3], fill=(250, 196, 110))
    x += w + random.randint(1, 4)

d.rectangle([0, 300, W, H], fill=(52, 32, 74))
# Hauptgebäude links (Balkon mit Griller) und rechts (wütender Nachbar)
def haus(x0, x1, top, wand, dunkel, hell):
    d.rectangle([x0, top, x1, H], fill=wand)
    for yy in range(top, H, 4):                      # Putz-Struktur
        for xx in range(x0, x1, 7):
            if random.random() < .25:
                px[xx + random.randint(0, 3), yy] = dunkel
    d.line([x1, top, x1, H], fill=hell)              # Kantenlicht (Rim Light)
    d.rectangle([x0, top, x1, top + 3], fill=dunkel)

haus(-1, 112, 150, (150, 98, 92), (122, 76, 76), (240, 160, 120))
haus(150, 216, 120, (96, 104, 140), (76, 82, 116), (200, 170, 200))

# Fenster rechts mit Licht + Nachbar
d.rectangle([162, 200, 206, 250], fill=(40, 34, 60))
d.rectangle([164, 202, 204, 248], fill=(255, 214, 130))
d.line([184, 202, 184, 248], fill=(200, 140, 90))
# Nachbar (wütend, lehnt raus, schattiert)
d.rectangle([166, 226, 190, 248], fill=(70, 120, 186))
d.rectangle([184, 226, 190, 248], fill=(52, 92, 150))
kopf(169, 208, (244, 196, 156), (214, 156, 120), (110, 74, 44), blick=-1)
d.line([171, 211, 175, 214], fill=(25, 20, 30)); d.line([181, 211, 177, 214], fill=(25, 20, 30))  # böse Brauen
d.rectangle([173, 217, 179, 219], fill=(120, 30, 40))                    # schreiender Mund
d.rectangle([174, 218, 178, 218], fill=(230, 230, 230))
d.rectangle([152, 228, 166, 232], fill=(244, 196, 156))                  # Arm
d.rectangle([147, 225, 153, 234], fill=(244, 196, 156))                  # Faust
d.rectangle([147, 232, 153, 234], fill=(214, 156, 120))
# Wut-Symbol
for p in [(192, 200), (196, 198), (194, 204)]:
    d.rectangle([p[0], p[1], p[0] + 2, p[1] + 1], fill=(240, 50, 50))

# Balkon links
by = 250
d.rectangle([18, by - 60, 104, by], fill=(60, 36, 50))        # Balkontür dunkel
d.rectangle([22, by - 56, 60, by], fill=(255, 200, 120))      # Licht aus der Tür
# Griller (größer, schattiert)
gx0 = 50
kopf(gx0, by - 44, (244, 196, 156), (214, 156, 120), (60, 36, 28))
d.line([gx0 + 3, by - 35, gx0 + 10, by - 34], fill=(150, 50, 50))   # Grinsen
d.point((gx0 + 10, by - 35), fill=(150, 50, 50))
d.rectangle([gx0 - 3, by - 29, gx0 + 16, by - 4], fill=(236, 236, 242))   # Shirt
d.rectangle([gx0 + 12, by - 29, gx0 + 16, by - 4], fill=(196, 196, 210))
d.rectangle([gx0 + 1, by - 26, gx0 + 12, by - 6], fill=(206, 62, 62))     # Schürze
d.rectangle([gx0 + 9, by - 26, gx0 + 12, by - 6], fill=(168, 44, 50))
d.rectangle([gx0 + 4, by - 20, gx0 + 8, by - 18], fill=(255, 220, 120))   # Logo
d.rectangle([gx0 + 16, by - 24, gx0 + 28, by - 21], fill=(244, 196, 156)) # Arm
d.rectangle([gx0 + 16, by - 22, gx0 + 28, by - 21], fill=(214, 156, 120))
d.line([gx0 + 28, by - 23, gx0 + 36, by - 17], fill=(170, 170, 185), width=1)   # Zange
d.rectangle([gx0 - 2, by - 4, gx0 + 6, by - 1], fill=(50, 50, 70))
d.rectangle([gx0 + 8, by - 4, gx0 + 15, by - 1], fill=(50, 50, 70))
# Grill
d.rectangle([80, by - 14, 98, by - 10], fill=(40, 40, 46))
d.rectangle([81, by - 16, 97, by - 14], fill=(255, 120, 40))  # Glut
for gx in range(82, 97, 3):
    px[gx, by - 16] = (255, 220, 90)
d.line([83, by - 10, 81, by], fill=(40, 40, 46))
d.line([95, by - 10, 97, by], fill=(40, 40, 46))
# Würstchen
for gx in (84, 89, 94):
    d.rectangle([gx - 1, by - 18, gx + 2, by - 17], fill=(170, 80, 50))
# Rauch (pixelig, zieht zum Nachbarn)
for i in range(26):
    t = i / 26
    cx = 90 + t * 75 + random.uniform(-4, 4)
    cy = by - 22 - t * 40 + random.uniform(-3, 3)
    r = 2 + t * 6
    c = lerp((200, 190, 200), (150, 130, 170), t)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
# Geländer
d.rectangle([14, by, 108, by + 4], fill=(30, 30, 40))
for gx in range(16, 108, 6):
    d.line([gx, by + 4, gx, by + 30], fill=(30, 30, 40))
d.rectangle([14, by + 30, 108, by + 33], fill=(30, 30, 40))
d.rectangle([10, by + 34, 112, by + 38], fill=(110, 70, 70))

# Warmes Glutlicht (additiv) um den Grill
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([66, by - 46, 112, by + 6], fill=(90, 40, 0))
glow = glow.filter(ImageFilter.GaussianBlur(8))
img = Image.blend(img, Image.eval(Image.merge("RGB", [a.point(lambda v: v) for a in img.split()]), lambda v: v), 0)
from PIL import ImageChops
img = ImageChops.add(img, glow)
# Funken
d = ImageDraw.Draw(img)
for _ in range(10):
    x, y = random.randint(80, 100), random.randint(by - 40, by - 18)
    d.point((x, y), fill=(255, 210, 90))

# Vignette (leicht, gedithert)
px = img.load()
for y in range(H):
    for x in range(W):
        dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
        v = dx * dx * .35 + dy * dy * .2
        if v > .18 + bayer[y % 4][x % 4] / 60:
            r, g, b = px[x, y]
            px[x, y] = (int(r * .82), int(g * .8), int(b * .9))

big = img.resize((W * S, H * S), Image.NEAREST)
D = ImageDraw.Draw(big)
F = "/home/claude/clipgang-tracker/shorts/assets/fonts/"
pix = ImageFont.truetype(F + "unifont.otf", 64)
pixs = ImageFont.truetype(F + "unifont.otf", 48)

def box_text(y, text, font, fg, bg, pad=22):
    tw = D.textlength(text, font=font)
    x = (1080 - tw) / 2
    D.rectangle([x - pad - 8, y - 10, x + tw + pad + 8, y + font.size + 18], fill=(20, 14, 30))
    D.rectangle([x - pad, y - 4, x + tw + pad, y + font.size + 12], fill=bg)
    D.text((x, y), text, font=font, fill=fg)

# Fortschritt + Hook
D.rectangle([60, 70, 1020, 96], fill=(20, 14, 30))
D.rectangle([66, 76, 66 + int(948 * .33), 90], fill=(255, 210, 90))
D.text((60, 104), "FALL 1/3", font=pixs, fill=(255, 240, 220))
box_text(200, "GRILLEN AUF DEM BALKON", pix, (255, 255, 255), (200, 60, 60))
box_text(300, "LEGAL?", ImageFont.truetype(F + "unifont.otf", 110), (20, 14, 30), (255, 210, 90))
# Untertitel unten, Schlüsselwort hervorgehoben
sub = ImageFont.truetype(F + "Inter-Black.otf", 60)
y = 1560
parts = [("Der Rauch zieht ", (255, 255, 255)), ("DIREKT", (255, 210, 90)), (" rüber…", (255, 255, 255))]
tw = sum(D.textlength(t, font=sub) for t, _ in parts)
x = (1080 - tw) / 2
for t, c in parts:
    D.text((x, y), t, font=sub, fill=c, stroke_width=8, stroke_fill=(20, 14, 30))
    x += D.textlength(t, font=sub)
D.text((540, 1850), "DU HAST RECHT", font=pixs, fill=(255, 240, 220), anchor="mm")
big.save("pixel_hd.png")
print("ok")
