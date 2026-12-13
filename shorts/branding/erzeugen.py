import sys, math
sys.path.insert(0, '/home/claude/clipgang-tracker')
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from shorts.engine.video import font, verlauf
from shorts.engine import lowpoly as lp, pixel
OUT = '/home/claude/branding/'

def ctext(d, cx, y, t, f, **kw):
    w = d.textlength(t, font=f); d.text((cx - w/2, y), t, font=f, **kw)

def grad(w, h, a, b):
    return verlauf(a, b).resize((w, h))

# ---------- QUIZGANG ----------
def quiz(w, h, profil):
    img = grad(w, h, '#1b1446', '#4a0f6b').convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    for x in range(-h, w + h, 120):
        d.polygon([(x, 0), (x+40, 0), (x+40-h, h), (x-h, h)], fill=(255,255,255,14))
    farben = ['#22c55e','#eab308','#f97316','#ef4444','#a855f7']
    if profil:
        d.ellipse((150,120,650,620), fill=(255,255,255,255))
        ctext(d, 400, 110, '?', font('black', 470), fill=(74,15,107))
        for i, c in enumerate(farben):
            x = 400 - 2*70 + i*70
            d.ellipse((x-24, 668, x+24, 716), fill=c)
    else:
        cx, cy = w/2, h/2
        ctext(d, cx, cy-200, 'RATE MAL', font('black', 230), fill='white', stroke_width=10, stroke_fill=(0,0,0))
        ctext(d, cx, cy+60, 'Leicht bis unmöglich. Wie viele schaffst du?', font('bold', 62), fill=(255,255,255), stroke_width=4, stroke_fill=(30,10,60))
        for i, c in enumerate(farben):
            x = cx - 2*110 + i*110
            d.rounded_rectangle((x-45, cy+165, x+45, cy+189), radius=12, fill=c)
    return img.convert('RGB')

# ---------- GEHALTSCHECK ----------
def gehalt(w, h, profil):
    img = grad(w, h, '#05090f', '#0c1a14').convert('RGBA')
    glow = Image.new('RGBA', (w, h)); dg = ImageDraw.Draw(glow)
    gr = (34,197,94)
    if profil:
        for i, hh in enumerate([150, 250, 360]):
            x = 210 + i*140
            dg.rounded_rectangle((x, 620-hh, x+100, 620), radius=16, fill=gr+(255,))
        ctext(dg, 400, 120, '€', font('black', 250), fill=(255,255,255,255))
        dg.rounded_rectangle((170, 650, 630, 668), radius=9, fill=(255,255,255,200))
    else:
        cx, cy = w/2, h/2
        bx = cx + 860
        for i, hh in enumerate([120, 200, 290]):
            x = bx + i*95
            dg.rounded_rectangle((x, cy+150-hh, x+70, cy+150), radius=12, fill=gr+(255,))
        ctext(dg, cx, cy-175, 'LOHN LOGIK', font('black', 200), fill=(255,255,255,255))
        ctext(dg, cx, cy+70, 'Was Berufe wirklich verdienen, brutto und netto', font('bold', 60), fill=(200,230,210,255))
    blur = glow.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(blur); img.alpha_composite(glow)
    return img.convert('RGB')

# ---------- GYM FAKTEN ----------
def gym(w, h, profil):
    netz = lp.Netz(seed=9)
    base = netz.bild(1.3).resize((w, h)) if (w, h) != (lp.B, lp.H) else netz.bild(1.3)
    if profil:
        # Figur auf 1080x1920 zeichnen, dann Ausschnitt
        bg = netz.bild(1.3)
        f, l = lp.athlet(500, 1330, 0.3, lp.CYAN, 1.1)
        img = lp.glow(ImageChops.lighter(bg, f), l)
        img = img.crop((0, 640, 1080, 1720)).resize((800, 800))
        lay = Image.new('RGB', (800, 800)); dl = ImageDraw.Draw(lay)
        ctext(dl, 400, 590, 'FITWISE', font('black', 104), fill=lp.CYAN)
        img = lp_glow(img, lay, 800, 800)
        d = ImageDraw.Draw(img, 'RGBA')
        ctext(d, 400, 590, 'FITWISE', font('black', 104), fill=(235, 252, 255))
        return img
    bg = Image.new('RGB', (w, h))
    tile = netz.bild(1.3)
    for x in range(0, w, lp.B):
        bg.paste(tile.crop((0, 0, min(lp.B, w-x), h)), (x, 0))
    lay = Image.new('RGB', (w, h)); dl = ImageDraw.Draw(lay)
    cx, cy = w/2, h/2
    ctext(dl, cx, cy-160, 'FITWISE', font('black', 230), fill=lp.CYAN)
    img = lp_glow(bg, lay, w, h)
    d = ImageDraw.Draw(img)
    ctext(d, cx, cy-160, 'FITWISE', font('black', 230), fill=(235,252,255))
    ctext(d, cx, cy+90, 'Jeden Tag 1 Minute fitter. Zuhause, im Büro, im Gym.', font('bold', 58), fill=(190,240,255))
    return img

def lp_glow(img, lay, w, h):
    weich = lay.resize((w//2, h//2)).filter(ImageFilter.GaussianBlur(14)).resize((w, h))
    return ImageChops.add(ImageChops.add(img, weich), weich)

# ---------- DU HAST RECHT (Pixel) ----------
def recht(w, h, profil):
    if profil:
        s = Image.new('RGB', (100, 100), (25, 25, 40)); d = ImageDraw.Draw(s)
        for y in range(100):
            d.line((0, y, 100, y), fill=(30+y//4, 30+y//5, 60+y//3))
        d.fontmode = '1'
        f = pixel.schrift(48)
        tw = d.textlength('§', font=f)
        for dx, dy in ((-2,0),(2,0),(0,-2),(0,2),(3,3)):
            d.text((50-tw/2+dx, 2+dy), '§', font=f, fill=(0,0,0))
        d.text((50-tw/2, 2), '§', font=f, fill=(255,210,63))
        f2 = pixel.schrift(16)
        t = 'DU HAST'; tw2 = d.textlength(t, font=f2)
        for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
            d.text((50-tw2/2+dx, 51+dy), t, font=f2, fill=(0,0,0))
        d.text((50-tw2/2, 51), t, font=f2, fill=(255,255,255))
        d.rectangle((18, 70, 82, 86), fill=(214,48,49))
        t = 'RECHT'; tw2 = d.textlength(t, font=f2)
        d.text((50-tw2/2, 69), t, font=f2, fill=(255,255,255))
        return s.resize((800, 800), Image.NEAREST)
    sz = pixel.strasse(True, 0.0)               # 180x320
    band = sz.crop((0, 60, 180, 161)).resize((180*2, 101*2), Image.NEAREST)  # Häuserzeile
    lo = Image.new('RGB', (427, 240), (25, 25, 40))
    for x in range(0, 427, 180):
        lo.paste(sz.crop((0, 80, 180, 320)).convert('RGB'), (x, 0))
    d = ImageDraw.Draw(lo, 'RGBA')
    d.rectangle((78, 84, 349, 154), fill=(0, 0, 0, 200))
    d.fontmode = '1'
    f = pixel.schrift(32); t = 'DU HAST RECHT'
    tw = d.textlength(t, font=f)
    for dx, dy in ((-1,0),(1,0),(0,-1),(0,1),(2,2)):
        d.text((213-tw/2+dx, 90+dy), t, font=f, fill=(0,0,0))
    d.text((213-tw/2, 90), t, font=f, fill=(255,210,63))
    f2 = pixel.schrift(16); t2 = 'Alltag, Recht, 30 Sekunden.'
    d.text((213-d.textlength(t2, font=f2)/2, 130), t2, font=f2, fill=(255,255,255))
    return lo.resize((w, h), Image.NEAREST)

# ---------- 2-EURO-KÜCHE ----------
def kochen(w, h, profil):
    img = grad(w, h, '#3a2414', '#1a0f08').convert('RGBA')
    d = ImageDraw.Draw(img, 'RGBA')
    gelb, dunkel = (255,210,63), (24,18,12)
    if profil:
        d.ellipse((90, 90, 710, 710), fill=gelb)
        ctext(d, 400, 215, 'KOCHEN FÜR', font('black', 70), fill=dunkel)
        ctext(d, 400, 300, 'LAU', font('black', 230), fill=dunkel)
    else:
        cx, cy = w/2, h/2
        st = Image.new('RGBA', (720, 300), (0,0,0,0)); ds = ImageDraw.Draw(st)
        ds.rounded_rectangle((0,0,720,300), radius=50, fill=gelb)
        ctext(ds, 360, 26, 'KOCHEN FÜR', font('black', 96), fill=dunkel)
        ctext(ds, 360, 135, 'LAU', font('black', 140), fill=dunkel)
        st = st.rotate(-4, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(st, (int(cx - st.width/2 - 330), int(cy - st.height/2)))
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((cx + 70, cy - 56), 'Günstig, schnell, satt.', font=font('bold', 50), fill=(255,240,210))
        d.text((cx + 70, cy + 6), 'Echte Preise, echte Rezepte', font=font('black', 46), fill=gelb)
    return img.convert('RGB')

KANAELE = {'Rate_MAL': quiz, 'Lohn_LOGIK': gehalt, 'FITWISE': gym, 'Du_hast_RECHT': recht, 'Kochen_fuer_LAU': kochen}
for name, fn in KANAELE.items():
    fn(800, 800, True).save(OUT + f'{name}_Profilbild.png')
    fn(2560, 1440, False).save(OUT + f'{name}_Banner.png')
    print('ok', name)
