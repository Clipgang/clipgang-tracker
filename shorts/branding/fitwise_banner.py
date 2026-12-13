import math, os
os.chdir('/home/claude/clipgang-tracker')
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from shorts.engine import lowpoly as lp
from shorts.engine.video import font
W, H = 2560, 1440
netz = lp.Netz(seed=9)
tile = netz.bild(1.3)
bg = Image.new('RGB', (W, H))
for x in range(0, W, lp.B):
    bg.paste(tile.crop((0, 0, min(lp.B, W - x), H)), (x, 0))
# Farbverlauf: links tiefes Violett, rechts Cyan-Schimmer
ver = Image.new('RGB', (W, H)); dv = ImageDraw.Draw(ver)
for x in range(W):
    k = x / W
    dv.line([(x, 0), (x, H)], fill=(int(40 + 10 * k), int(10 + 40 * k), int(70 + 40 * k)))
bg = Image.blend(bg, ver, 0.35)
glow_lay = Image.new('RGB', (W, H)); dg = ImageDraw.Draw(glow_lay)
fig_lay = Image.new('RGB', (W, H))
# Bewegungsfolge: 4 Phasen einer Kniebeuge im sicheren Bereich rechts
for i, (tiefe, farbe, x) in enumerate([(0.0, lp.CYAN, 1530), (0.35, lp.CYAN, 1660), (0.7, lp.NEON_GRUEN, 1790), (1.0, lp.NEON_GRUEN, 1920)]):
    f, l = lp.athlet(540, 1700, tiefe, farbe, 0.5)
    # Figur von 1080x1920 ausschneiden (Bereich um x=540)
    box = (290, 1170, 790, 1720)
    ff, ll = f.crop(box), l.crop(box)
    a = 0.45 + 0.55 * (i / 3)
    ff = Image.blend(Image.new('RGB', ff.size), ff, a)
    fig_lay.paste(ImageChops.lighter(fig_lay.crop((x - 250, 905 - 550, x + 250, 905)), ff), (x - 250, 905 - 550))
    glow_lay.paste(ImageChops.lighter(glow_lay.crop((x - 250, 905 - 550, x + 250, 905)), ll), (x - 250, 905 - 550))
# Bodenlinie
dg.line([(1420, 907), (2040, 907)], fill=lp.CYAN, width=8)
# Timer-Ring "1:00"
cx, cy, r = 1150, 720, 0
img = ImageChops.lighter(bg, fig_lay)
klein = glow_lay.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(9)).resize((W, H))
img = ImageChops.add(ImageChops.add(ImageChops.add(img, klein), klein), glow_lay)
d = ImageDraw.Draw(img, 'RGBA')
d.line([(1420, 907), (2040, 907)], fill=(200, 250, 255), width=4)
# Text links im sicheren Bereich
def ctext(d, x, y, t, f, **kw):
    w = d.textlength(t, font=f); d.text((x - w / 2, y), t, font=f, **kw)
lay = Image.new('RGB', (W, H)); dl = ImageDraw.Draw(lay)
ctext(dl, 1010, 520, 'FITWISE', font('black', 190), fill=lp.CYAN)
weich = lay.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(16)).resize((W, H))
img = ImageChops.add(ImageChops.add(img, weich), weich)
d = ImageDraw.Draw(img, 'RGBA')
ctext(d, 1010, 520, 'FITWISE', font('black', 190), fill=(235, 252, 255))
ctext(d, 1010, 745, 'Jeden Tag 1 Minute fitter.', font('black', 62), fill=(255, 255, 255))
# Pillen: Zuhause · Büro · Gym, gleichmäßig verteilt
f = font('bold', 42)
breiten = [d.textlength(t, font=f) + 64 for t in ['Zuhause', 'Büro', 'Gym']]
gesamt = sum(breiten) + 2 * 28
px = 1010 - gesamt / 2
for t, w in zip(['Zuhause', 'Büro', 'Gym'], breiten):
    d.rounded_rectangle((px, 838, px + w, 898), radius=30, outline=lp.NEON_GRUEN + (255,), width=4, fill=(10, 40, 30, 180))
    d.text((px + 32, 845), t, font=f, fill=(190, 255, 220))
    px += w + 28
# Vignette
vig = Image.new('L', (W, H), 0); dvv = ImageDraw.Draw(vig)
dvv.ellipse((-500, -400, W + 500, H + 400), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(200))
img = Image.composite(img.convert('RGB'), Image.new('RGB', (W, H), (8, 4, 20)), vig)
img.save('shorts/branding/FITWISE_Banner.png')
# Vorschau mit sicherem Bereich
p = img.copy(); dp = ImageDraw.Draw(p)
dp.rectangle(((W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2), outline=(255, 0, 0), width=4)
p.resize((1024, 576)).save('/tmp/q/fitbanner.png')
