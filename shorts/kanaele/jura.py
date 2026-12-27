"""Du hast RECHT (Format "Ist das legal?"): Pixel-Art-Fälle aus dem Alltag.

Ablauf (ca. 25 s):
  hook        Pixel-Szene + Frage + "IST DAS LEGAL?"
  szene       der Fall spielt sich ab (Auto fährt auf den Gehweg, Fahrer geht zum Bäcker)
  abstimmung  LEGAL / ILLEGAL, 2 Ticks
  urteil      Stempel, Polizist kommt mit Knöllchen
  punkte      Begründung mit Paragraph und Bußgeld (je ein Punkt)
  ende        Community-Frage + "Keine Rechtsberatung"

Die Szene kommt aus einem Szenen-Baukasten (szene_typ), damit neue Fälle nur JSON brauchen.
Aufruf: python -m shorts.kanaele.jura auftrag.json ausgabe.mp4
"""
import json
import math
import sys
import tempfile
import zlib

from PIL import Image, ImageDraw

from PIL import ImageChops

from shorts.engine import audio, pixel, pixelfx
from shorts.engine.video import FPS, Render, clamp, ease_out_cubic

ROT, GRUEN, GELB = (214, 48, 49), (60, 180, 90), (255, 210, 63)
T = {"hook": 2.4, "szene": 4.0, "abstimmung": 2.6, "urteil": 2.4, "punkt": 3.4, "karte": 3.4, "ende": 3.0}


def _szene_gehweg(t_fall, t_gesamt, urteil_t=None):
    """Szenen-Baukasten 'gehweg_parken': Auto fährt auf den Gehweg, Fahrer geht rein."""
    s = pixel.strasse(True, t_gesamt)
    auto = pixel.sprite(pixel.AUTO)               # 52 x 20
    # Auto: fährt bis t=1.6 von links auf der Straße rein und hoppelt auf den Gehweg
    p = ease_out_cubic(clamp(t_fall / 1.6))
    ax = int(-56 + p * 70)
    unterkante = int(300 - 44 * clamp((t_fall - 0.9) / 0.5))
    s.alpha_composite(auto, (ax, unterkante - 20))
    # Fahrer steigt aus und läuft zur Tür
    if t_fall > 1.9:
        q = clamp((t_fall - 1.9) / 1.4)
        mx = int(ax + 40 + q * (104 - ax - 40))
        geht = int(t_fall * 6) % 2 == 0 and q < 1
        if q < 1:
            s.alpha_composite(pixel.sprite(pixel.MENSCH_GEHT if geht else pixel.MENSCH), (mx, 234))
    # Fußgängerin kommt von rechts und kommt nicht vorbei
    fx = int(170 - 52 * clamp(t_gesamt / 3))
    s.alpha_composite(pixel.sprite(pixel.MENSCH, spiegeln=True, palette={"B": (230, 120, 170)}), (fx, 234))
    if urteil_t is not None and urteil_t > 0.6:   # Polizei mit Knöllchen
        q = ease_out_cubic(clamp((urteil_t - 0.6) / 1.0))
        px = int(190 - q * 116)
        s.alpha_composite(pixel.sprite(pixel.POLIZEI, spiegeln=True), (px, 234))
        if q >= 1:
            d = ImageDraw.Draw(s)
            d.rectangle((ax + 24, unterkante - 18, ax + 32, unterkante - 12), fill=(255, 255, 255))
            d.rectangle((ax + 24, unterkante - 18, ax + 32, unterkante - 12), outline=(214, 48, 49))
    return s


def _lauf(t, start, dauer, von, bis):
    """Weg einer Figur: (x, läuft gerade?)."""
    q = clamp((t - start) / dauer)
    return von + (bis - von) * q, 0 < q < 1


def _szene_motor(t_fall, t, urteil_t=None):
    """'motor_warmlaufen': Wintermorgen, Auto vereist und mit laufendem Motor, Fahrer kratzt."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (70, 72, 80, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (120, 150, 190), (215, 225, 240), 230)
    pixel.haus(d, 4, 120, 58, 228, (185, 125, 105))
    pixel.haus(d, 66, 98, 118, 228, (150, 165, 190))
    pixel.haus(d, 126, 128, 178, 228, (205, 175, 130))
    for x0, x1, y in ((2, 60, 113), (64, 120, 91), (124, 180, 121)):
        d.rectangle((x0, y, x1, y + 3), fill=(250, 250, 255))
    d.rectangle((0, 228, 180, 250), fill=(235, 240, 248))
    for x in range(0, 180, 18):
        d.rectangle((x, 226 - x % 4, x + 12, 230), fill=(250, 252, 255))
    d.rectangle((0, 250, 180, 254), fill=(190, 198, 210))
    for x in range(0, 180, 24):
        d.rectangle((x + 4, 292, x + 16, 294), fill=(225, 230, 235))
    wackel = int(t * 12) % 2
    eis = clamp(1 - (t_fall - 1.0) / 2.6)
    blau = tuple(int(a + (b - a) * eis) for a, b in zip((120, 180, 215), (240, 248, 255)))
    ax, ay = 62, 238 + wackel
    auto = pixel.sprite(pixel.AUTO, skala=3, palette={"W": blau, "R": (60, 110, 200), "r": (40, 75, 150)})
    pixel.figur(s, 92 + (int(t * 5) % 2) * 3, 250, palette={"B": (200, 70, 60), "H": (200, 70, 60)})
    pixel.setze(s, auto, ax, ay)
    d.rectangle((ax + 22, ay - 2, ax + 56, ay + 1), fill=(250, 252, 255))
    for i in range(7):                                             # Abgaswolken links am Auspuff
        q = ((t * 0.7 + i / 7) % 1)
        r = int(3 + q * 9)
        x, y = ax - 4 - q * 46, ay + 20 - q * 26
        g = int(150 + q * 50)
        d.rectangle((x - r, y - r // 2, x + r, y + r // 2), fill=(g, g, g))
        d.rectangle((x - r // 2, y - r, x + r // 2, y + r), fill=(g, g, g))
    if 0 < t_fall < 4 or urteil_t is None and t_fall == 0:
        if int(t * 2) % 2 == 0:
            pixel.blase(s, 108, 208, "BRUMM")
    pixel.schnee(s, t)
    if urteil_t is not None and urteil_t > 0.6:
        x, l = _lauf(urteil_t, 0.6, 1.1, 186, 146)
        pixel.figur(s, x, 250, pixel.POLIZEI, spiegeln=True)
        if not l:
            pixel.setze(s, pixel.sprite(pixel.ZETTEL), 134, 226)
    return s


def _szene_umtausch(t_fall, t, urteil_t=None):
    """'umtausch': Kundin will im Laden ein Geschenk zurückgeben."""
    s = pixel.innenraum((190, 205, 215), (150, 140, 130), (100, 95, 90))
    d = ImageDraw.Draw(s)
    for y in (166, 196, 226):                                      # Regal hinten
        d.rectangle((4, y, 96, y + 3), fill=(120, 85, 55))
        for i, x in enumerate(range(8, 90, 13)):
            c = ((214, 90, 80), (90, 150, 210), (240, 190, 80), (110, 180, 110))[(i + y) % 4]
            h = 10 + (i * 5 + y) % 11
            d.rectangle((x, y - h, x + 9, y - 1), fill=c, outline=(50, 45, 45))
    d.rectangle((2, 146, 5, 246), fill=(95, 65, 42))
    d.rectangle((95, 146, 98, 246), fill=(95, 65, 42))
    d.rectangle((112, 146, 172, 168), fill=(150, 35, 40), outline=(90, 20, 25))
    pixel.wort(d, 122, 149, "KASSE", (255, 230, 150))
    for i, x in enumerate(range(0, 180, 12)):                      # Lichterkette
        an = (i + int(t * 3)) % 3
        d.line((x, 141, x + 12, 141), fill=(40, 60, 40))
        d.rectangle((x + 4, 142, x + 7, 145), fill=((255, 80, 80), (255, 220, 90), (90, 220, 120))[an])
    pixel.figur(s, 128, 246, spiegeln=True, skala=4, palette={"B": (40, 120, 80), "H": (200, 160, 80)})  # Verkäufer
    d.rectangle((108, 222, 180, 264), fill=(125, 85, 55))          # Theke
    d.rectangle((104, 218, 180, 224), fill=(165, 120, 80))
    for x in range(112, 180, 16):
        d.rectangle((x, 230, x + 11, 258), fill=(110, 74, 48))
    d.rectangle((156, 202, 178, 218), fill=(60, 60, 70))
    d.rectangle((159, 205, 171, 211), fill=(120, 220, 160))
    x, l = _lauf(t_fall, 0.2, 1.8, 8, 74)
    if t_fall == 0:
        x = 8
    _, oben = pixel.figur(s, x, 270, geht=l, t=t, skala=4, palette={"B": (200, 80, 140), "H": (110, 60, 30)})
    auf_theke = t_fall > 2.2
    gx, gy = (106, 202) if auf_theke else (x + 18, oben + 18)
    pixel.setze(s, pixel.sprite(pixel.GESCHENK), gx, gy)
    if urteil_t is not None and urteil_t > 0.5:
        pixel.blase(s, 132, 196, "NEIN!", ROT)
    elif t_fall > 2.4:
        pixel.blase(s, 80, 220, "ZURÜCK?", versatz=55)
    return s


def _szene_zweitschluessel(t_fall, t, urteil_t=None):
    """'zweitschluessel': Mieter sitzt auf dem Sofa, der Vermieter schließt mit eigenem Schlüssel auf."""
    s = pixel.innenraum((170, 190, 160), (150, 108, 72))
    d = ImageDraw.Draw(s)
    d.rectangle((14, 160, 48, 188), fill=(40, 50, 90), outline=(90, 65, 45), width=2)    # Fenster bei Nacht
    d.rectangle((36, 165, 41, 170), fill=(250, 245, 200))
    d.line((31, 160, 31, 188), fill=(90, 65, 45))
    d.rectangle((60, 164, 80, 182), fill=(230, 200, 120), outline=(90, 65, 45), width=2)  # Bild
    d.polygon(((62, 180), (70, 170), (78, 180)), fill=(90, 150, 90))
    offen = clamp((t_fall - 1.6) / 0.4)
    raus = urteil_t is not None and urteil_t > 1.9
    if raus:
        offen = 1 - clamp((urteil_t - 1.9) / 0.4)
    d.rectangle((116, 158, 168, 246), fill=(90, 62, 42))           # Türrahmen
    d.rectangle((120, 162, 164, 246), fill=(40, 38, 50))           # Flur
    if t_fall > 1.6 and not (raus and offen == 0):
        x = 134
        if urteil_t is None or urteil_t < 0.9:
            x = 134 - 22 * clamp((t_fall - 2.1) / 0.9)
        else:
            x = 112 + 22 * clamp((urteil_t - 0.9) / 0.9)
        if offen > 0.4:
            pixel.figur(s, x, 250, geht=2.1 < t_fall < 3, t=t, spiegeln=True,
                        palette={"B": (90, 90, 100), "H": (170, 170, 175)}, skala=4)
            if t_fall > 2.2 and not raus:
                pixel.setze(s, pixel.sprite(pixel.SCHLUESSEL, spiegeln=True), x - 20, 220 + int(t * 4) % 2 * 2)
    tw = int(44 * (1 - offen * 0.82))                              # Türblatt, geht nach rechts auf
    d.rectangle((164 - tw, 162, 164, 246), fill=(165, 115, 70), outline=(100, 68, 42))
    if tw > 20:
        d.rectangle((124 + 44 - tw, 170, 158, 198), outline=(125, 85, 52))
        d.rectangle((124 + 44 - tw, 206, 158, 238), outline=(125, 85, 52))
        d.rectangle((164 - tw + 5, 202, 164 - tw + 8, 206), fill=(255, 220, 90))
    # Sofa mit Mieter
    d.rectangle((12, 218, 88, 246), fill=(60, 80, 140))
    pixel.figur(s, 38, 258, palette={"B": (240, 150, 40)}, skala=4)
    d.rectangle((8, 236, 92, 260), fill=(75, 98, 165))
    d.rectangle((6, 226, 18, 262), fill=(52, 70, 125))
    d.rectangle((82, 226, 94, 262), fill=(52, 70, 125))
    if t_fall < 1.6 and t_fall > 0 or (t_fall == 0 and int(t * 2) % 2):
        pixel.blase(s, 128, 190, "KLACK")
    elif 2.4 < t_fall and urteil_t is None and int(t * 3) % 2 == 0:
        pixel.blase(s, 52, 206, "HÄ?!")
    elif urteil_t is not None and 0.5 < urteil_t < 2.6:
        pixel.blase(s, 52, 206, "RAUS!", ROT)
    if urteil_t is not None and offen == 0:                        # neues Schloss
        d.rectangle((118, 198, 134, 212), fill=(255, 220, 90), outline=(120, 90, 20))
        d.arc((121, 188, 131, 204), 180, 360, fill=(160, 160, 170), width=2)
        d.rectangle((125, 203, 127, 208), fill=(60, 45, 10))
    return s


def _szene_weihnachtsmarkt(t_fall, t, urteil_t=None):
    """'weihnachtsmarkt': krankgeschrieben am Glühweinstand, da kommt der Chef."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (60, 62, 85, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (18, 22, 55), (60, 50, 95), 240)
    for i in range(30):
        if (i + int(t * 2)) % 7:
            d.point(((i * 47) % 180, (i * 29) % 150), fill=(240, 240, 210))
    for x0, y0, x1 in ((0, 170, 34), (150, 160, 180)):
        pixel.haus(d, x0, y0, x1, 250, (70, 62, 95), (45, 40, 65), (245, 200, 100))
    # Tannenbaum
    for i in range(5):
        d.polygon(((132, 150 + i * 16), (116 - i * 3, 182 + i * 14), (148 + i * 3, 182 + i * 14)), fill=(35, 105 - i * 4, 60))
    d.rectangle((128, 238, 136, 252), fill=(95, 62, 40))
    for i, (x, y) in enumerate(((130, 176), (140, 190), (122, 198), (134, 208), (116, 222), (148, 224), (131, 230))):
        d.rectangle((x, y, x + 3, y + 3), fill=((255, 80, 80), (255, 220, 90), (90, 190, 255))[(i + int(t * 3)) % 3])
    d.rectangle((130, 144, 134, 148), fill=(255, 230, 90))
    d.rectangle((128, 146, 136, 147), fill=(255, 230, 90))
    # Bude
    d.rectangle((8, 178, 92, 250), fill=(115, 72, 42))
    d.rectangle((16, 192, 84, 224), fill=(250, 200, 110))
    pixel.figur(s, 22, 236, palette={"B": (220, 220, 225), "H": (190, 60, 60)}, skala=3)
    d.rectangle((12, 222, 88, 228), fill=(165, 110, 65))
    d.rectangle((8, 228, 92, 250), fill=(115, 72, 42))
    for x in range(8, 92, 12):
        d.line((x, 228, x, 250), fill=(92, 56, 32))
    d.polygon(((0, 180), (14, 154), (86, 154), (100, 180)), fill=(150, 45, 45))
    for x in range(0, 100, 10):
        d.rectangle((x, 178, x + 5, 182 + x % 4), fill=(245, 248, 255))
    d.rectangle((18, 157, 82, 175), fill=(60, 30, 20))
    pixel.wort(d, 19, 158, "GLÜHWEIN", (255, 220, 120))
    for x in (62, 72):
        d.rectangle((x, 214, x + 6, 222), fill=(200, 50, 50))
        d.point((x + 2, 211 - int(t * 4) % 4), fill=(255, 255, 255))
    d.rectangle((0, 250, 180, 320), fill=(215, 222, 235))
    for x in range(0, 180, 22):
        d.rectangle((x, 262 + x % 5, x + 10, 263 + x % 5), fill=(190, 200, 218))
    # Kranker Mensch mit roter Nase, Schal und Tasse
    x, l = _lauf(t_fall, 0.1, 1.5, 120, 88)
    x, oben = pixel.figur(s, x, 276, geht=l, t=t, skala=4, spiegeln=True, palette={"B": (70, 130, 90)})
    d.rectangle((x + 4, oben + 10, x + 19, oben + 14), fill=(230, 90, 60))
    d.rectangle((x + 10, oben + 6, x + 13, oben + 9), fill=(235, 60, 60))
    if t_fall > 1.7:
        d.rectangle((x - 6, oben + 18, x + 1, oben + 26), fill=(200, 50, 50))
        d.rectangle((x - 5, oben + 14 - int(t * 4) % 4, x - 3, oben + 15 - int(t * 4) % 4), fill=(255, 255, 255))
    else:
        pixel.setze(s, pixel.sprite(pixel.ZETTEL), x - 10, oben + 18)
    if t_fall > 1.9:                                               # Chef kommt
        cx, cl = _lauf(t_fall, 1.9, 1.5, 186, 142)
        cx, co = pixel.figur(s, cx, 276, geht=cl, t=t, skala=4, spiegeln=True,
                             palette={"B": (45, 45, 60), "H": (120, 120, 125)})
        d.rectangle((cx + 10, co + 13, cx + 13, co + 24), fill=ROT)
        if not cl and urteil_t is None:
            pixel.blase(s, 138, co - 2, "KRANK?", ROT)
    if urteil_t is None and t_fall < 1.5 and int(t * 1.5) % 2 == 0:
        pixel.blase(s, x + 10, oben - 2, "HATSCHI")
    pixel.schnee(s, t, 30)
    return s


def _szene_apfel(t_fall, t, urteil_t=None):
    """'apfel_nachbar': Ast mit Äpfeln hängt über den Zaun, jemand streckt sich danach."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (95, 165, 80, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (90, 160, 230), (190, 225, 245), 230)
    wx = int(t * 3) % 220
    for cx in (wx - 40, wx + 70):
        d.rectangle((cx, 60, cx + 26, 66), fill=(250, 250, 255))
        d.rectangle((cx + 6, 56, cx + 20, 60), fill=(250, 250, 255))
    pixel.haus(d, 0, 172, 40, 240, (225, 200, 170))
    d.rectangle((0, 238, 180, 320), fill=(95, 165, 80))
    for i in range(50):
        x, y = (i * 41) % 180, 242 + (i * 23) % 60
        d.line((x, y, x, y + 2), fill=(75, 140, 62))
    # Nachbar hinter dem Zaun
    nx = 150
    if urteil_t is not None:
        pixel.figur(s, nx, 252, spiegeln=True, palette={"B": (150, 90, 170), "H": (190, 190, 190)}, skala=4)
    pixel.baum(d, 138, 256, 110, 92)
    for y in (174, 184):                                           # Ast über den Zaun
        d.rectangle((74, y, 130, y + 6), fill=(64, 140, 66))
    d.rectangle((66, 170, 108, 196), fill=(70, 150, 70))
    d.rectangle((74, 164, 100, 172), fill=(86, 168, 80))
    d.rectangle((70, 192, 92, 200), fill=(58, 130, 62))
    for x, y in ((112, 168), (126, 182), (146, 170), (158, 184), (138, 156), (84, 172)):
        pixel.setze(s, pixel.sprite(pixel.APFEL), x, y)
    # Zaun als Grundstücksgrenze
    for x in range(106, 180, 12):
        d.rectangle((x, 226, x + 7, 268), fill=(235, 225, 205), outline=(150, 135, 110))
        d.polygon(((x, 226), (x + 3, 221), (x + 7, 226)), fill=(235, 225, 205))
    d.rectangle((104, 236, 180, 240), fill=(210, 195, 170))
    d.rectangle((104, 256, 180, 260), fill=(210, 195, 170))
    # Mensch streckt sich nach dem Apfel
    x, l = _lauf(t_fall, 0.2, 1.4, 14, 52)
    hopp = 0
    if t_fall > 1.8 and urteil_t is None:
        hopp = int(abs(math.sin(t * 5)) * 7)
    x, oben = pixel.figur(s, x, 276 - hopp, geht=l, t=t, skala=4, palette={"B": (60, 110, 200)})
    if t_fall > 1.8 and urteil_t is None:
        d.rectangle((x + 20, oben + 2, x + 24, oben + 18), fill=(60, 110, 200))
        d.rectangle((x + 20, oben - 3, x + 24, oben + 2), fill=(240, 190, 150))
    ay = 198
    if urteil_t is not None and urteil_t > 1.0:                    # dieser fällt von selbst: Fallobst
        ay = min(270, 198 + 160 * (urteil_t - 1.0) ** 2)
    pixel.setze(s, pixel.sprite(pixel.APFEL), 84, ay)
    if urteil_t is not None and 0.4 < urteil_t < 3:
        pixel.blase(s, 146, 202, "HEY!", ROT)
    elif urteil_t is None and int(t * 2) % 2 == 0:
        pixel.blase(s, x + 10, oben - 2, "LECKER")
    return s


def _szene_paket(t_fall, t, urteil_t=None):
    """'paket_unbestellt': ein Paket liegt vor der Tür, das niemand bestellt hat."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (190, 190, 195, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (120, 170, 225), (215, 230, 240), 240)
    d.rectangle((40, 130, 180, 250), fill=(215, 180, 140))         # Hauswand mit Ziegeln
    for y in range(130, 250, 8):
        for x in range(40 + (y // 8 % 2) * 8, 180, 16):
            d.line((x, y, x, y + 8), fill=(198, 160, 122))
        d.line((40, y, 180, y), fill=(198, 160, 122))
    d.rectangle((34, 122, 180, 132), fill=(130, 65, 55))
    d.rectangle((52, 160, 80, 196), fill=(170, 220, 245), outline=(90, 65, 45), width=2)
    d.line((66, 160, 66, 196), fill=(90, 65, 45))
    d.rectangle((50, 196, 82, 201), fill=(120, 75, 45))
    for x in range(52, 80, 6):
        d.rectangle((x, 191, x + 3, 195), fill=(230, 70, 90))
    offen = clamp((t_fall - 1.9) / 0.4)
    d.rectangle((112, 160, 160, 250), fill=(95, 65, 45))           # Tür
    d.rectangle((116, 164, 156, 250), fill=(70, 55, 60))
    if offen > 0.3:
        mx, l = _lauf(t_fall, 2.3, 0.8, 124, 112)
        pixel.figur(s, mx, 256, geht=l, t=t, skala=4, spiegeln=True, palette={"B": (90, 160, 110), "H": (60, 40, 25)})
    tw = int(40 * (1 - offen * 0.85))
    d.rectangle((156 - tw, 164, 156, 250), fill=(45, 100, 90), outline=(25, 65, 58))
    if tw > 20:
        d.rectangle((158 - tw + 4, 206, 158 - tw + 8, 210), fill=(255, 220, 90))
        d.rectangle((134, 176, 148, 190), fill=(170, 220, 245))
    d.rectangle((0, 250, 180, 270), fill=(185, 185, 190))
    d.rectangle((104, 250, 170, 258), fill=(160, 158, 160))
    for x in range(0, 180, 18):
        d.line((x, 258, x, 270), fill=(160, 160, 168))
    d.rectangle((0, 270, 180, 320), fill=(95, 160, 85))
    # Bote bringt das Paket und geht wieder (schon im Hook zu sehen)
    if t < 1.2:
        bx = -30 + 82 * clamp(t / 1.2)
        b_geht, dreh = True, False
    elif t < 1.7:
        bx, b_geht, dreh = 52, False, False
    else:
        bx, b_geht, dreh = 52 - 110 * clamp((t - 1.7) / 1.8), True, True
    if bx > -30:
        pixel.figur(s, bx, 266, geht=b_geht, t=t, skala=4, spiegeln=dreh,
                    palette={"B": (240, 180, 40), "H": (200, 60, 50)})
    px, py = (bx + 22, 238) if t < 1.2 else (78, 248)
    hopp = int(abs(math.sin(t * 8)) * 3) if urteil_t is None and 0 < t_fall < 2 else 0
    auf = urteil_t is not None and urteil_t > 0.6
    pixel.setze(s, pixel.sprite(pixel.PAKET, skala=3), px, py - 2 - hopp)
    if auf:                                                        # Paket geht auf, Konfetti
        d.polygon(((px, py - 2), (px - 8, py - 12), (px + 8, py - 12), (px + 15, py - 2)), fill=(170, 120, 70))
        d.polygon(((px + 30, py - 2), (px + 38, py - 12), (px + 22, py - 12), (px + 15, py - 2)), fill=(170, 120, 70))
        for i in range(16):
            q = (urteil_t * 0.8 + (i * 7 % 16) / 16) % 1
            kx = px + 15 + (i - 8) * 5 * q
            ky = py - 10 - 70 * q + 60 * q * q
            d.rectangle((kx, ky, kx + 2, ky + 2), fill=(ROT, GRUEN, GELB, (90, 150, 230))[i % 4])
    elif t_fall > 3.0:
        pixel.blase(s, 116, 206, "MEINS?")
    elif t > 1.8 and int(t * 2) % 2 == 0:
        pixel.blase(s, 90, 244, "???")
    return s


SZENEN = {"gehweg_parken": _szene_gehweg, "motor_warmlaufen": _szene_motor, "umtausch": _szene_umtausch,
          "zweitschluessel": _szene_zweitschluessel, "weihnachtsmarkt": _szene_weihnachtsmarkt,
          "apfel_nachbar": _szene_apfel, "paket_unbestellt": _szene_paket}


# ---------------------------------------------------------------- Szenen KW 51
def _tanne(d, x, fuss, hoehe=60, farbe=(35, 110, 60), schnee=False):
    """Tanne aus 4 Dreiecken, Stamm unten (x = Mitte)."""
    d.rectangle((x - 3, fuss - 8, x + 3, fuss), fill=(95, 62, 40))
    stufen = 4
    for i in range(stufen):
        oben = fuss - hoehe + i * hoehe // (stufen + 1)
        unten = oben + hoehe // 2
        b = 8 + i * hoehe // 7
        c = tuple(max(0, v - i * 6) for v in farbe)
        d.polygon(((x, oben), (x - b, unten), (x + b, unten)), fill=c)
        if schnee:
            d.line((x - b + 2, unten - 1, x + b - 2, unten - 1), fill=(240, 245, 255))


def _winterstrasse(t, glatt=0.0):
    """Wintermorgen: Häuser, verschneiter Gehweg; glatt = Eis-Glitzer (0..1)."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (70, 72, 80, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (130, 160, 200), (220, 230, 242), 230)
    pixel.haus(d, 0, 120, 70, 232, (190, 140, 110))
    pixel.haus(d, 78, 104, 180, 232, (160, 170, 195))
    for x0, x1, y in ((-2, 72, 113), (76, 182, 97)):
        d.rectangle((x0, y, x1, y + 3), fill=(250, 250, 255))
    d.rectangle((96, 190, 120, 232), fill=(90, 60, 45))           # Haustür
    d.rectangle((114, 210, 116, 213), fill=(255, 220, 90))
    d.rectangle((0, 232, 180, 266), fill=(222, 228, 238))         # Gehweg mit Schnee
    d.rectangle((0, 266, 180, 270), fill=(150, 155, 165))
    d.rectangle((0, 270, 180, 320), fill=(80, 82, 92))
    for x in range(0, 180, 24):
        d.rectangle((x + 4, 292, x + 16, 294), fill=(210, 215, 222))
    if glatt > 0:                                                  # Eisflächen + Glitzer
        for i, x in enumerate(range(6, 176, 28)):
            d.rectangle((x, 244 + i % 2 * 8, x + 18, 248 + i % 2 * 8), fill=(180, 215, 240))
            if (i + int(t * 4)) % 3 == 0 and glatt > 0.3:
                gx, gy = x + 8, 240 + i % 2 * 8
                d.point(((gx, gy - 2), (gx, gy + 2), (gx - 2, gy), (gx + 2, gy), (gx, gy)), fill=(255, 255, 255))
    return s, d


def _szene_salz(t_fall, t, urteil_t=None):
    """'salz_streuen': Figur mit Eimer streut Salzkörner, der Eis-Glitzer verschwindet."""
    weg = clamp((t_fall - 1.2) / 2.0)
    s, d = _winterstrasse(t, 1 - weg)
    x, l = _lauf(t_fall, 0.1, 1.0, 10, 58)
    if t_fall == 0:
        x = 30
    x, oben = pixel.figur(s, x, 262, geht=l, t=t, skala=4, palette={"B": (200, 60, 60), "H": (60, 40, 25)})
    ex, ey = x + 20, oben + 22                                     # Eimer
    d.rectangle((ex, ey, ex + 10, ey + 10), fill=(60, 130, 210), outline=(30, 70, 130))
    d.line((ex, ey, ex + 5, ey - 4, ex + 10, ey), fill=(30, 70, 130))
    if t_fall > 1.1 and urteil_t is None or (t_fall == 0 and int(t * 2) % 2):
        for i in range(18):                                        # Salzkörner fliegen im Bogen
            q = (t * 1.3 + i / 18) % 1
            kx = ex + 10 + q * (40 + i % 5 * 12)
            ky = ey - 4 + -30 * q + 50 * q * q + i % 3
            d.rectangle((kx, ky, kx + 1, ky + 1), fill=(255, 255, 255))
    if urteil_t is not None and urteil_t > 0.6:                    # Nachbarin vom Ordnungsamt?
        nx, nl = _lauf(urteil_t, 0.6, 1.0, 186, 140)
        pixel.figur(s, nx, 262, geht=nl, t=t, skala=4, spiegeln=True, palette={"B": (40, 90, 60), "H": (150, 150, 155)})
        if not nl:
            pixel.blase(s, 132, 208, "SALZ?!", ROT, versatz=40)
    pixel.schnee(s, t, 30)
    return s


def _buero(t, lichter=True):
    s = pixel.innenraum((200, 205, 190), (120, 110, 100), (90, 80, 70))
    d = ImageDraw.Draw(s)
    d.rectangle((10, 150, 60, 196), fill=(120, 170, 220), outline=(80, 80, 90), width=2)   # Fenster
    d.line((35, 150, 35, 196), fill=(80, 80, 90))
    if lichter:
        for i, x in enumerate(range(0, 180, 12)):
            d.line((x, 140 + (i % 2), x + 12, 140 + ((i + 1) % 2)), fill=(40, 60, 40))
            an = (i + int(t * 3)) % 3
            d.rectangle((x + 4, 142, x + 7, 145), fill=((255, 80, 80), (255, 220, 90), (90, 220, 120))[an])
    return s, d


def _uhr(d, cx, cy, r, stunde):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 250, 245), outline=(40, 40, 45), width=2)
    w = math.radians(stunde % 12 * 30 - 90)
    d.line((cx, cy, cx + math.cos(w) * (r - 4), cy + math.sin(w) * (r - 4)), fill=(20, 20, 24), width=2)
    d.line((cx, cy, cx, cy - r + 3), fill=(20, 20, 24))


def _szene_weihnachtsfeier(t_fall, t, urteil_t=None):
    """'weihnachtsfeier': Büro, Chef hält Schild hoch, Mitarbeiter schaut auf die Uhr (Zeiger springt auf 18)."""
    s, d = _buero(t)
    _uhr(d, 150, 172, 13, 18 if t_fall > 2.2 else 17)
    if 2.2 < t_fall < 2.6:
        pixel.wort(d, 132, 192, "PLING", GELB)
    d.rectangle((70, 222, 140, 228), fill=(150, 105, 70))         # Schreibtisch mit Bildschirm
    d.rectangle((76, 228, 80, 262), fill=(110, 75, 50))
    d.rectangle((130, 228, 134, 262), fill=(110, 75, 50))
    d.rectangle((96, 202, 122, 220), fill=(40, 40, 48))
    d.rectangle((98, 204, 120, 216), fill=(90, 170, 220))
    d.rectangle((107, 220, 111, 223), fill=(40, 40, 48))
    # Mitarbeiter am Tisch (schaut zur Uhr nach rechts)
    pixel.figur(s, 116, 268, skala=4, palette={"B": (90, 140, 200), "H": (200, 150, 70)})
    if t_fall > 2.6 and urteil_t is None and int(t * 2) % 2 == 0:
        pixel.blase(s, 124, 170, "MUSS ICH?", versatz=20)
    # Chef mit Schild
    cx, cl = _lauf(t_fall, 0.2, 1.2, -30, 14)
    if t_fall == 0:
        cx, cl = 14, False
    cx, co = pixel.figur(s, cx, 268, geht=cl, t=t, skala=4, palette={"B": (45, 45, 60), "H": (120, 120, 125)})
    d.rectangle((cx + 10, co + 13, cx + 13, co + 24), fill=ROT)
    d.rectangle((cx + 4, co - 46, cx + 76, co - 6), fill=(250, 250, 240), outline=(90, 60, 40), width=2)
    d.rectangle((cx + 18, co - 6, cx + 20, co + 16), fill=(90, 60, 40))
    pixel.wort(d, cx + 10, co - 45, "FEIER", ROT)
    pixel.wort(d, cx + 10, co - 27, "18 UHR", (40, 40, 48))
    if urteil_t is not None and 0.5 < urteil_t < 2.3:
        pixel.blase(s, 124, 170, "FREIWILLIG!", GRUEN, versatz=30)
    return s


def _szene_kalender(t_fall, t, urteil_t=None):
    """'kalender_2027': Abreißkalender, Blätter fliegen ab, bleibt bei 1 JAN 2027 stehen, Konfetti."""
    s = pixel.innenraum((215, 200, 175), (140, 100, 70))
    d = ImageDraw.Draw(s)
    tage = [("28", "DEZ"), ("29", "DEZ"), ("30", "DEZ"), ("31", "DEZ"), ("1", "JAN")]
    n = min(4, int(clamp((t_fall - 0.3) / 2.0) * 4.999)) if t_fall > 0.3 else 0
    if t_fall >= 4.0:
        n = 4
    x0, y0, x1, y1 = 46, 150, 134, 250
    d.rectangle((x0 + 4, y0 + 4, x1 + 4, y1 + 4), fill=(110, 80, 60))
    d.rectangle((x0, y0 - 14, x1, y0 + 2), fill=(170, 40, 40))     # Kopf vom Block
    pixel.wort(d, x0 + 28, y0 - 14, "2027" if n == 4 else "2026", (255, 235, 170))
    d.rectangle((x0, y0 + 2, x1, y1), fill=(252, 250, 244), outline=(120, 110, 100))
    zahl, monat = tage[n]
    big = pixel.schrift(32)
    d.fontmode = "1"
    tw = d.textlength(zahl, font=big)
    farbe = ROT if n == 4 else (40, 40, 48)
    for dx in (0, 1):
        d.text(((x0 + x1) / 2 - tw / 2 + dx, y0 + 22), zahl, font=big, fill=farbe)
    mw = d.textlength(monat, font=pixel.schrift(16))
    pixel.wort(d, (x0 + x1) / 2 - mw / 2, y0 + 64, monat, farbe)
    # abfliegendes Blatt
    if 0 < t_fall < 4.0 and n < 4:
        q = ((t_fall - 0.3) / 2.0 * 4.999) % 1 if t_fall > 0.3 else 0
        if q > 0:
            bx = x0 + q * 70
            by = y0 + 10 - 60 * q + 80 * q * q
            breite = int((x1 - x0) * (1 - q * 0.6))
            d.polygon(((bx, by), (bx + breite, by - 8 * q), (bx + breite, by + 50 - 8 * q), (bx, by + 50)),
                      fill=(245, 242, 232), outline=(150, 140, 130))
    if n == 4:                                                      # Konfetti
        lt = t_fall - 2.3 if t_fall < 4.0 else 2 + (t % 2)
        for i in range(30):
            q = ((lt * 0.5 + i / 30) % 1)
            kx = (i * 37) % 180 + math.sin(t * 3 + i) * 4
            ky = 20 + q * 280
            d.rectangle((kx, ky, kx + 2, ky + 2), fill=(ROT, GRUEN, GELB, (90, 150, 230))[i % 4])
    return s


def _szene_schnee_sturz(t_fall, t, urteil_t=None):
    """'schnee_sturz': Postbote rutscht vor der Haustür aus, Paket fliegt, Sterne über dem Kopf."""
    s, d = _winterstrasse(t, 1.0)
    pal = {"B": (240, 180, 40), "H": (200, 60, 50)}
    sturz = 1.6
    if t_fall < sturz or t_fall == 0:
        x, l = _lauf(t_fall, 0.0, sturz, -20, 70)
        if t_fall == 0:
            x, l = 40, True
        x, oben = pixel.figur(s, x, 262, geht=l, t=t, skala=4, palette=pal)
        pixel.setze(s, pixel.sprite(pixel.PAKET, skala=2), x + 18, oben + 18)
    else:
        q = clamp((t_fall - sturz) / 0.4)
        fig = pixel.sprite(pixel.MENSCH, skala=4, palette=pal)
        if q < 1:                                                    # kippt nach hinten
            fig = fig.rotate(-90 * q, expand=True, resample=Image.NEAREST)
            pixel.setze(s, fig, 70, 262 - fig.height)
        else:
            fig = fig.rotate(-90, expand=True, resample=Image.NEAREST)
            pixel.setze(s, fig, 66, 262 - fig.height)
            for i in range(3):                                       # Sterne
                w = t * 4 + i * 2.1
                sx, sy = 70 + 6 + math.cos(w) * 10, 236 + math.sin(w) * 4
                d.point(((sx, sy), (sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)), fill=GELB)
        pq = clamp((t_fall - sturz) / 0.8)                           # Paket fliegt
        px = 92 + pq * 50
        py = 220 - 50 * pq + 90 * pq * pq if pq < 1 else 246
        pixel.setze(s, pixel.sprite(pixel.PAKET, skala=2), px, min(246, py))
        if t_fall < sturz + 1.2:
            pixel.blase(s, 60, 220, "WHOA!", versatz=30)
    if urteil_t is not None and urteil_t > 0.4:
        pixel.figur(s, 100, 234, skala=3, palette={"B": (90, 160, 110)})
        pixel.blase(s, 104, 186, "UPS...", ROT, versatz=20)
    pixel.schnee(s, t, 30)
    return s


def _szene_essen_am_steuer(t_fall, t, urteil_t=None):
    """'essen_am_steuer': Auto von der Seite, Fahrer beißt in einen Burger, Krümel fliegen, Auto schlingert kurz."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (0, 0, 0, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (100, 160, 230), (200, 225, 245), 200)
    for i, x in enumerate(range(-40, 220, 46)):                      # Bäume ziehen vorbei
        bx = (x - int(t * 40)) % 230 - 30
        pixel.baum(d, bx, 214, 60 + i % 2 * 14, 40)
    d.rectangle((0, 214, 180, 222), fill=(120, 170, 90))
    d.rectangle((0, 222, 180, 300), fill=(70, 72, 80))
    for x in range(0, 220, 30):
        sx = (x - int(t * 90)) % 210 - 20
        d.rectangle((sx, 270, sx + 14, 272), fill=(240, 240, 240))
    d.rectangle((0, 300, 180, 320), fill=(110, 160, 80))
    schling = 0
    if 1.6 < t_fall < 2.8:
        schling = int(math.sin((t_fall - 1.6) * 14) * 3)
    ax, ay = 26, 232 + schling + int(t * 8) % 2
    auto = pixel.sprite(pixel.AUTO, skala=5, palette={"R": (60, 120, 210), "r": (40, 85, 160)})
    # Fahrer im Fenster (vor dem Auto zeichnen, Fenster ist durchsichtig genug)
    pixel.setze(s, auto, ax, ay)
    kx, ky = ax + 68, ay + 2                                           # Kopf im hinteren Fenster
    d.rectangle((kx, ky + 2, kx + 8, ky + 10), fill=(240, 190, 150))
    d.rectangle((kx, ky, kx + 8, ky + 3), fill=(90, 55, 30))
    beiss = t_fall > 0.8 and int(t * 3) % 2 == 0 or t_fall == 0 and int(t * 2) % 2
    bx, by = kx + 9, ky + 5 if beiss else ky + 9
    d.rectangle((bx, by, bx + 8, by + 2), fill=(220, 160, 70))       # Burger: Brötchen, Salat, Fleisch
    d.rectangle((bx, by + 3, bx + 8, by + 3), fill=(90, 180, 70))
    d.rectangle((bx, by + 4, bx + 8, by + 5), fill=(110, 60, 35))
    d.rectangle((bx, by + 6, bx + 8, by + 7), fill=(220, 160, 70))
    if beiss and t_fall > 0.8:
        for i in range(6):
            q = (t * 2 + i / 6) % 1
            d.point((bx + 10 + q * 14, by + 2 + q * 20 + i % 3), fill=(220, 160, 70))
    if 1.6 < t_fall < 2.8:
        pixel.blase(s, 120, ay - 4, "HUCH!", ROT, versatz=40)
    if urteil_t is not None and 0.4 < urteil_t < 3:
        pixel.blase(s, 120, ay - 4, "MAMPF", versatz=40)
    return s


def _szene_gutschein(t_fall, t, urteil_t=None):
    """'gutschein': Kunde reicht einen Gutschein mit Schleife über die Theke, Verkäuferin zeigt ein rotes X."""
    s = pixel.innenraum((205, 190, 215), (150, 140, 130), (100, 95, 90))
    d = ImageDraw.Draw(s)
    for y in (166, 196):                                              # Regal hinten
        d.rectangle((110, y, 176, y + 3), fill=(120, 85, 55))
        for i, x in enumerate(range(114, 172, 12)):
            c = ((214, 90, 80), (90, 150, 210), (240, 190, 80), (110, 180, 110))[(i + y) % 4]
            d.rectangle((x, y - 12 - i % 3 * 2, x + 8, y - 1), fill=c, outline=(50, 45, 45))
    pixel.figur(s, 128, 246, spiegeln=True, skala=4, palette={"B": (200, 60, 120), "H": (60, 40, 30)})  # Verkäuferin
    d.rectangle((100, 222, 180, 264), fill=(125, 85, 55))           # Theke
    d.rectangle((96, 218, 180, 224), fill=(165, 120, 80))
    x, l = _lauf(t_fall, 0.2, 1.4, 6, 60)
    if t_fall == 0:
        x = 30
    _, oben = pixel.figur(s, x, 276, geht=l, t=t, skala=4, palette={"B": (60, 130, 90), "H": (150, 90, 40)})
    gx, gy = (x + 22, oben + 16) if t_fall < 1.7 else (88, 204)
    d.rectangle((gx, gy, gx + 18, gy + 11), fill=(250, 215, 90), outline=(150, 110, 30))   # Gutschein-Karte
    d.rectangle((gx + 7, gy, gx + 9, gy + 11), fill=ROT)
    d.rectangle((gx + 4, gy - 3, gx + 12, gy - 1), fill=ROT)
    if urteil_t is not None and urteil_t > 0.5:                      # Mythos: doch noch gültig
        d.line((140, 190, 146, 198, 160, 180), fill=GRUEN, width=3)
        pixel.blase(s, 120, 178, "DOCH GÜLTIG!", GRUEN, versatz=80)
    elif t_fall > 2.0:
        d.line((138, 180, 158, 200), fill=ROT, width=4)
        d.line((158, 180, 138, 200), fill=ROT, width=4)
        if int(t * 2) % 2 == 0:
            pixel.blase(s, 120, 176, "ABGELAUFEN!", ROT, versatz=80)
    return s


def _szene_paket_nachbar(t_fall, t, urteil_t=None):
    """'paket_nachbar': Flur mit 2 Türen, Bote gibt das Paket ab, Figur stolpert, Paket fällt, KLIRR."""
    s = pixel.innenraum((225, 215, 190), (150, 120, 90))
    d = ImageDraw.Draw(s)
    for tx, farbe, nr in ((14, (120, 80, 50), "12"), (124, (70, 100, 130), "14")):
        d.rectangle((tx, 160, tx + 42, 246), fill=farbe, outline=(60, 45, 35), width=2)
        d.rectangle((tx + 34, 204, tx + 37, 208), fill=(255, 220, 90))
        d.rectangle((tx + 12, 168, tx + 30, 180), fill=(250, 245, 230))
        pixel.wort(d, tx + 13, 166, nr, (40, 40, 48))
    d.rectangle((70, 170, 110, 200), fill=(250, 250, 240), outline=(90, 70, 50))   # Bild an der Wand
    d.polygon(((74, 196), (86, 180), (98, 196)), fill=(110, 170, 110))
    # Bote übergibt
    bx = 104 if t_fall < 1.4 else 104 + (t_fall - 1.4) * 60
    if bx < 190:
        pixel.figur(s, bx, 270, geht=t_fall > 1.4, t=t, skala=4, spiegeln=t_fall < 1.4,
                    palette={"B": (240, 180, 40), "H": (200, 60, 50)})
    stolper = t_fall > 1.8
    fx = 52 if not stolper else 52 + min(1, (t_fall - 1.8) / 0.4) * 8
    fig = pixel.sprite(pixel.MENSCH, skala=4, palette={"B": (90, 90, 200), "H": (60, 40, 25)})
    if stolper:
        fig = fig.rotate(-25 * clamp((t_fall - 1.8) / 0.3), expand=True, resample=Image.NEAREST)
    pixel.setze(s, fig, fx, 270 - fig.height)
    if t_fall < 1.2:
        px, py = 92, 222
    elif not stolper:
        px, py = 74, 222
    else:
        q = clamp((t_fall - 1.9) / 0.5)
        px, py = 76 + 18 * q, 222 + 40 * q * q
    pixel.setze(s, pixel.sprite(pixel.PAKET, skala=2), px, py)
    if t_fall > 2.4:
        for i in range(6):                                           # Scherben
            d.rectangle((px + 4 + i * 4, py + 18 + i % 2 * 2, px + 5 + i * 4, py + 19 + i % 2 * 2), fill=(200, 230, 250))
        if t_fall < 4.0 or urteil_t is None and int(t * 2) % 2 == 0:
            pixel.blase(s, 96, 212, "KLIRR!", ROT, versatz=20)
    if urteil_t is not None and urteil_t > 0.5:
        pixel.blase(s, 60, 212, "OH NEIN", versatz=40)
    return s


def _szene_boeller(t_fall, t, urteil_t=None):
    """'boeller': Straße am hellen Tag, Figur zündet einen Böller, Funken, Knall-Blitz, Nachbar am Fenster."""
    s = pixel.strasse(False, t)
    d = ImageDraw.Draw(s)
    d.rectangle((52, 118, 128, 232), fill=(225, 205, 175))          # Haus in der Lücke
    for fx in (60, 100):
        d.rectangle((fx, 140, fx + 18, 164), fill=(170, 220, 245), outline=(80, 60, 40))
    d.rectangle((76, 190, 100, 232), fill=(110, 70, 40))
    knall = 2.2
    if t_fall > knall + 0.3 or urteil_t is not None:               # Nachbar schaut raus
        d.rectangle((100, 140, 118, 164), fill=(60, 55, 70))
        d.rectangle((104, 144, 114, 154), fill=(240, 190, 150))
        d.rectangle((104, 142, 114, 145), fill=(150, 150, 155))
        if urteil_t is None and t_fall < 4.0:
            pixel.blase(s, 110, 196, "HEY!", ROT, versatz=50)
    x = 40
    pixel.figur(s, x, 260, skala=4, palette={"B": (90, 90, 100), "H": (200, 120, 40)})
    bx, by = 76, 252
    if t_fall < knall + 0.1:
        d.rectangle((bx, by, bx + 4, by + 8), fill=ROT)            # Böller mit Lunte
        d.rectangle((bx, by, bx + 4, by + 1), fill=(240, 240, 240))
        if t_fall > 0.6 or t_fall == 0:
            for i in range(5):                                       # Funken
                q = (t * 3 + i / 5) % 1
                d.point((bx + 2 + math.cos(i * 1.3) * 6 * q, by - 3 - 6 * q), fill=(255, 220 - i * 20, 90))
            pixel.wort(d, 70, 228, "zisch", (60, 60, 60))
    elif t_fall < knall + 0.9:
        q = (t_fall - knall - 0.1) / 0.8                             # Blitz
        r = int(6 + 26 * q)
        d.ellipse((bx + 2 - r, by + 4 - r, bx + 2 + r, by + 4 + r), fill=(255, 245, 180))
        d.ellipse((bx + 2 - r // 2, by + 4 - r // 2, bx + 2 + r // 2, by + 4 + r // 2), fill=(255, 255, 255))
        pixel.blase(s, 70, 220, "PENG!", ROT, versatz=10)
    else:
        for i in range(4):                                           # Rauch
            d.rectangle((bx - 6 + i * 5, by - 4 - i * 3, bx + i * 5, by - i * 3), fill=(170, 170, 175))
    if urteil_t is not None and urteil_t > 0.6:
        px, pl = _lauf(urteil_t, 0.6, 1.1, 190, 120)
        pixel.figur(s, px, 260, pixel.POLIZEI, skala=4, spiegeln=True)
        if not pl:
            pixel.setze(s, pixel.sprite(pixel.ZETTEL), 112, 226)
    return s


def _szene_krank_urlaub(t_fall, t, urteil_t=None):
    """'krank_urlaub': Figur im Bett mit Fieberthermometer, Koffer in der Ecke, Niesen (HATSCHI)."""
    s = pixel.innenraum((180, 205, 220), (160, 120, 85))
    d = ImageDraw.Draw(s)
    d.rectangle((120, 150, 168, 196), fill=(120, 200, 240), outline=(90, 65, 45), width=2)   # Fenster: Strand
    d.rectangle((122, 182, 166, 194), fill=(240, 215, 150))
    d.ellipse((150, 156, 160, 166), fill=(255, 220, 90))
    d.rectangle((136, 168, 138, 182), fill=(110, 75, 45))
    d.rectangle((128, 164, 146, 168), fill=(60, 150, 70))
    # Koffer in der Ecke mit Aufklebern
    d.rectangle((140, 222, 172, 250), fill=(200, 80, 60), outline=(120, 45, 35), width=2)
    d.rectangle((150, 216, 162, 222), outline=(90, 60, 40), width=2)
    d.rectangle((146, 228, 154, 234), fill=(250, 230, 120))
    d.rectangle((158, 238, 166, 244), fill=(120, 200, 240))
    # Bett
    d.rectangle((10, 228, 120, 262), fill=(140, 95, 60))
    d.rectangle((10, 206, 18, 262), fill=(120, 80, 50))
    d.rectangle((18, 218, 44, 230), fill=(250, 250, 250))           # Kissen
    hatschi = int(t * 0.8) % 2 == 0 and t_fall < 4.0 and (t * 0.8) % 1 > 0.55
    ruck = -2 if hatschi else 0
    kx, ky = 24, 210 + ruck                                          # Kopf
    d.rectangle((kx, ky, kx + 12, ky + 12), fill=(240, 190, 150))
    d.rectangle((kx, ky - 2, kx + 12, ky + 2), fill=(90, 55, 30))
    d.rectangle((kx + 9, ky + 6, kx + 12, ky + 9), fill=(235, 70, 70))       # rote Nase
    d.line((kx + 13, ky + 9, kx + 22, ky + 5), fill=(230, 230, 235), width=2)   # Thermometer
    d.point((kx + 22, ky + 5), fill=ROT)
    d.rectangle((40, 224, 118, 244), fill=(90, 140, 210))           # Decke
    for x in range(44, 116, 10):
        d.rectangle((x, 228, x + 4, 232), fill=(120, 170, 230))
    if hatschi or (t_fall == 0 and int(t * 2) % 2):
        pixel.blase(s, kx + 10, ky - 4, "HATSCHI!", versatz=0)
        for i in range(5):
            d.point((kx + 16 + i * 3, ky + 8 + (i % 2) * 2), fill=(200, 230, 255))
    if urteil_t is not None and urteil_t > 0.5:
        d.rectangle((60, 252, 84, 262), fill=(255, 255, 255), outline=(60, 60, 70))   # Attest
        d.line((64, 255, 80, 255), fill=(150, 150, 160))
        d.line((64, 258, 76, 258), fill=(150, 150, 160))
        pixel.blase(s, 80, 200, "ATTEST!", GRUEN, versatz=10)
    return s


def _szene_lichterkette(t_fall, t, urteil_t=None):
    """'lichterkette': Balkon mit blinkender Lichterkette, Vermieter unten hält einen Zettel hoch."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (40, 40, 60, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (25, 30, 70), (80, 70, 120), 260)
    for i in range(20):
        if (i + int(t * 2)) % 6:
            d.point(((i * 47) % 180, (i * 23) % 100), fill=(240, 240, 210))
    d.rectangle((20, 110, 180, 262), fill=(200, 180, 150))          # Hauswand
    for y in range(110, 262, 10):
        d.line((20, y, 180, y), fill=(185, 165, 135))
    d.rectangle((60, 146, 120, 206), fill=(250, 220, 140), outline=(90, 65, 45), width=2)   # Balkontür
    d.line((90, 146, 90, 206), fill=(90, 65, 45))
    d.rectangle((40, 206, 150, 212), fill=(150, 150, 160))          # Balkon
    for x in range(42, 150, 8):
        d.rectangle((x, 186, x + 2, 206), fill=(110, 110, 120))
    d.rectangle((40, 184, 150, 187), fill=(110, 110, 120))
    for i, x in enumerate(range(42, 150, 7)):                        # Lichterkette am Geländer
        y = 188 + int(3 * math.sin(i * 0.9))
        an = (i + int(t * 4)) % 3 == 0
        c = ((255, 80, 80), (255, 220, 90), (90, 220, 120), (90, 160, 255))[i % 4]
        if an:
            d.rectangle((x - 1, y - 1, x + 3, y + 3), fill=tuple(min(255, v // 2 + 60) for v in c))
        d.rectangle((x, y, x + 2, y + 2), fill=c if an else tuple(v // 2 for v in c))
    d.rectangle((0, 262, 180, 320), fill=(90, 92, 100))
    vx, vl = _lauf(t_fall, 0.3, 1.3, 190, 112)
    if t_fall == 0:
        vx, vl = 112, False
    vx, vo = pixel.figur(s, vx, 300, geht=vl, t=t, skala=4, spiegeln=True,
                         palette={"B": (90, 90, 100), "H": (170, 170, 175)})
    if not vl:
        d.rectangle((vx - 10, vo - 22, vx + 14, vo - 4), fill=(255, 255, 255), outline=(60, 60, 70))
        d.line((vx - 6, vo - 17, vx + 10, vo - 17), fill=ROT)
        d.line((vx - 6, vo - 12, vx + 8, vo - 12), fill=ROT)
        if urteil_t is None and t_fall > 1.8:
            pixel.blase(s, vx - 10, vo - 26, "MUSS WEG!", ROT, versatz=50)
    if urteil_t is not None and 0.5 < urteil_t < 2.3:
        pixel.blase(s, 70, 168, "BLEIBT!", GRUEN, versatz=10)
    return s


def _szene_weihnachtsbaum_wald(t_fall, t, urteil_t=None):
    """'weihnachtsbaum_wald': Wald mit Tannen, Figur sägt eine kleine Tanne um, Förster taucht am Rand auf."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (0, 0, 0, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (150, 180, 215), (225, 232, 240), 240, ferne_ebene=False)
    for i, x in enumerate(range(-10, 200, 22)):
        _tanne(d, x, 200 + i % 3 * 6, 90 + i % 2 * 20, (30, 90, 55), schnee=True)
    d.rectangle((0, 212, 180, 320), fill=(232, 236, 244))
    for i, x in enumerate((20, 150, 170)):
        _tanne(d, x, 262 + i * 6, 80, (35, 110, 60), schnee=True)
    # kleine Tanne, wird gefällt
    fall = clamp((t_fall - 2.2) / 0.6)
    klein = Image.new("RGBA", (40, 50), (0, 0, 0, 0))
    _tanne(ImageDraw.Draw(klein), 20, 50, 46, (45, 130, 70))
    if fall > 0:
        klein = klein.rotate(-80 * fall, expand=True, resample=Image.NEAREST, center=(20, 49))
    pixel.setze(s, klein, 92 if fall == 0 else 92, 262 - klein.height if fall == 0 else 262 - klein.height + 4)
    x, l = _lauf(t_fall, 0.1, 1.2, 10, 58)
    if t_fall == 0:
        x = 40
    x, oben = pixel.figur(s, x, 266, geht=l, t=t, skala=4, palette={"B": (180, 50, 50), "H": (90, 55, 30)})
    if t_fall > 1.3 and fall < 1:                                      # Säge
        sx = x + 22 + int(math.sin(t * 20) * 3)
        d.rectangle((sx, oben + 30, sx + 16, oben + 33), fill=(190, 195, 205))
        for k in range(sx, sx + 16, 3):
            d.point((k, oben + 34), fill=(120, 125, 135))
        if int(t * 4) % 2 == 0:
            pixel.wort(d, x + 26, oben + 8, "RATSCH", (60, 60, 60))
    if fall >= 1 and urteil_t is None and t_fall < 4.0:
        pixel.wort(d, 100, 230, "KNACK", (60, 60, 60))
    if t_fall > 2.9 or urteil_t is not None:                           # Förster
        fx, fl = _lauf(t_fall if urteil_t is None else 4.0, 2.9, 0.9, 190, 140)
        fx, fo = pixel.figur(s, fx, 266, geht=fl, t=t, skala=4, spiegeln=True,
                             palette={"B": (70, 100, 50), "H": (60, 80, 40)})
        d.rectangle((fx - 2, fo - 2, fx + 26, fo + 2), fill=(60, 80, 40))   # Hutkrempe
        if not fl:
            pixel.blase(s, fx - 4, fo - 4, "HALT!", ROT, versatz=30)
    pixel.schnee(s, t, 25)
    return s


def _szene_weihnachtsgeld(t_fall, t, urteil_t=None):
    """'weihnachtsgeld': Chef schüttelt den Kopf, ein leerer Umschlag geht auf, eine Motte fliegt raus."""
    s, d = _buero(t)
    d.rectangle((50, 222, 140, 228), fill=(150, 105, 70))            # Tisch
    d.rectangle((56, 228, 60, 262), fill=(110, 75, 50))
    d.rectangle((130, 228, 134, 262), fill=(110, 75, 50))
    # Chef hinter dem Tisch, schüttelt den Kopf
    schuett = int(math.sin(t * 14) * 2) if 0.6 < t_fall < 3.5 else 0
    cx = 120
    pixel.figur(s, cx + schuett, 262, skala=4, spiegeln=True, palette={"B": (45, 45, 60), "H": (120, 120, 125)})
    d.rectangle((cx + 10 + schuett, 228, cx + 13 + schuett, 236), fill=ROT)
    # Mitarbeiterin vorne links
    pixel.figur(s, 20, 276, skala=4, palette={"B": (220, 140, 50), "H": (110, 60, 30)})
    # Umschlag auf dem Tisch
    ux, uy = 70, 206
    d.rectangle((ux, uy, ux + 30, uy + 16), fill=(245, 235, 210), outline=(150, 130, 100))
    auf = clamp((t_fall - 1.2) / 0.4)
    if auf > 0:
        d.polygon(((ux, uy), (ux + 15, uy - 12 * auf), (ux + 30, uy)), fill=(235, 222, 190), outline=(150, 130, 100))
    else:
        d.polygon(((ux, uy), (ux + 15, uy + 9), (ux + 30, uy)), fill=(235, 222, 190), outline=(150, 130, 100))
    pixel.wort(d, ux + 1, uy, "€", (190, 170, 130))
    if t_fall > 1.6:                                                  # Motte flattert raus
        q = (t_fall - 1.6) if t_fall < 4.0 else 2.4 + (t % 3)
        mx = ux + 14 + q * 18 + math.sin(t * 5) * 6
        my = uy - 6 - q * 22 + math.sin(t * 7) * 4
        flug = int(t * 10) % 2
        d.rectangle((mx, my, mx + 2, my + 3), fill=(110, 100, 90))
        d.rectangle((mx - 4, my - flug * 2, mx - 1, my + 2), fill=(170, 160, 140))
        d.rectangle((mx + 3, my - flug * 2, mx + 6, my + 2), fill=(170, 160, 140))
    if 0.6 < t_fall < 3.5 and urteil_t is None:
        pixel.blase(s, 118, 214, "NÖ.", ROT, versatz=20)
    if urteil_t is not None and urteil_t > 0.5:
        pixel.blase(s, 30, 222, "STEHT'S IM VERTRAG?", versatz=10)
    return s


SZENEN.update({"salz_streuen": _szene_salz, "weihnachtsfeier": _szene_weihnachtsfeier,
               "kalender_2027": _szene_kalender, "schnee_sturz": _szene_schnee_sturz,
               "essen_am_steuer": _szene_essen_am_steuer, "gutschein": _szene_gutschein,
               "paket_nachbar": _szene_paket_nachbar, "boeller": _szene_boeller,
               "krank_urlaub": _szene_krank_urlaub, "lichterkette": _szene_lichterkette,
               "weihnachtsbaum_wald": _szene_weihnachtsbaum_wald, "weihnachtsgeld": _szene_weihnachtsgeld})


def _szene_treppenhaus(t_fall, t, urteil_t=None):
    """'treppenhaus': Flur mit Wohnungstür + Türkranz, Lichterkette am Geländer, Nachbar zeigt genervt auf die Deko."""
    s = pixel.innenraum((196, 200, 190), (120, 104, 92), (96, 84, 74), grund=250)
    d = ImageDraw.Draw(s)
    d.rectangle((16, 150, 76, 250), fill=(80, 56, 40))                       # Wohnungstür mit Rahmen
    d.rectangle((20, 154, 72, 250), fill=(150, 104, 66), outline=(100, 68, 42))
    d.rectangle((26, 164, 66, 196), outline=(120, 82, 52))
    d.rectangle((26, 206, 66, 240), outline=(120, 82, 52))
    d.rectangle((62, 204, 65, 208), fill=(255, 220, 90))
    d.rectangle((38, 128, 56, 144), fill=(240, 240, 240), outline=(70, 70, 70))   # Klingelschild
    pixel.wort(d, 40, 127, "14", (40, 40, 40))
    d.ellipse((30, 166, 62, 198), outline=(40, 120, 60), width=5)             # Türkranz
    for i, (kx, ky) in enumerate(((34, 172), (56, 174), (46, 194), (34, 188), (58, 190))):
        d.rectangle((kx, ky, kx + 2, ky + 2), fill=(214, 48, 49) if i % 2 else (255, 220, 90))
    d.polygon(((44, 196), (48, 196), (50, 206), (42, 206)), fill=(214, 48, 49))       # Schleife
    # Treppe + Geländer rechts
    for i in range(6):
        d.rectangle((104 + i * 13, 250 - i * 14, 180, 256 - i * 14 + 6), fill=(150 - i * 6, 132 - i * 5, 112 - i * 4))
    d.line((100, 190, 180, 120), fill=(70, 50, 36), width=3)                    # Handlauf
    for i, x in enumerate(range(102, 180, 8)):
        d.line((x, 250 - (x - 100) * 0.9 + 6, x, 192 - (x - 100) * 0.9 + 4), fill=(70, 50, 36))
    for i, x in enumerate(range(104, 178, 6)):                                  # Lichterkette
        y = int(190 - (x - 100) * 0.88 + 6 + 3 * math.sin(i))
        an = (i + int(t * 4)) % 3 == 0
        c = ((255, 80, 80), (255, 220, 90), (90, 220, 120), (90, 160, 255))[i % 4]
        d.rectangle((x, y, x + 2, y + 2), fill=c if an else tuple(v // 2 for v in c))
    # Nachbar läuft ein und zeigt auf die Deko
    nx, laeuft = _lauf(t_fall, 0.2, 1.4, 150, 92)
    if t_fall == 0:
        nx, laeuft = 92, False
    nx, no = pixel.figur(s, nx, 262, geht=laeuft, t=t, skala=4, spiegeln=True,
                         palette={"B": (120, 120, 130), "H": (200, 200, 205)})
    if not laeuft and (urteil_t is None):
        d.line((nx + 4, no + 36, nx - 14, no + 30), fill=(240, 190, 150), width=3)   # Arm zeigt zur Tür
        if t_fall > 1.8:
            pixel.blase(s, nx - 10, no - 2, "DAS MUSS WEG!", ROT, versatz=40)
    if urteil_t is not None and 0.5 < urteil_t < 2.5:
        pixel.blase(s, nx - 10, no - 2, "HMM ...", (20, 20, 20), versatz=20)
    return s


def _szene_baum_strasse(t_fall, t, urteil_t=None):
    """'baum_strasse': Gehweg vor Mehrfamilienhaus, abgeschmückter Baum am Straßenrand, Figur schleift einen zweiten
    heran, Zettel 'Abholtermin?' an der Laterne."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (70, 72, 80, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (140, 165, 200), (220, 228, 240), 200)
    pixel.haus(d, 0, 110, 120, 236, (176, 140, 120))
    pixel.haus(d, 124, 96, 182, 236, (150, 165, 185))
    d.rectangle((50, 196, 74, 236), fill=(90, 60, 45))
    d.rectangle((0, 236, 180, 268), fill=(190, 190, 196))                        # Gehweg
    d.rectangle((0, 268, 180, 272), fill=(130, 130, 138))
    d.rectangle((0, 272, 180, 320), fill=(76, 78, 88))
    for x in range(0, 180, 26):
        d.rectangle((x + 4, 296, x + 16, 298), fill=(210, 212, 220))
    # Laterne + Zettel
    d.rectangle((140, 170, 143, 266), fill=(50, 52, 60))
    d.rectangle((134, 166, 150, 172), fill=(50, 52, 60))
    d.rectangle((127, 196, 156, 220), fill=(255, 255, 255), outline=(60, 60, 70))
    pixel.wort(d, 129, 189, "Abholtermin?", (50, 50, 60)) if False else None
    d.line((131, 203, 152, 203), fill=(214, 48, 49))
    d.line((131, 209, 148, 209), fill=(80, 80, 90))
    d.line((131, 214, 150, 214), fill=(80, 80, 90))
    # Baum 1 liegt am Rand (abgeschmückt), Baum 2 wird herangeschleift
    b1 = Image.new("RGBA", (64, 40), (0, 0, 0, 0))
    _tanne(ImageDraw.Draw(b1), 32, 40, 38, (40, 110, 60))
    b1 = b1.rotate(86, expand=True, resample=Image.NEAREST)
    pixel.setze(s, b1, 86, 262 - b1.height + 8)
    x, l = _lauf(t_fall, 0.1, 1.5, -30, 40)
    if t_fall == 0:
        x = 40
    x, oben = pixel.figur(s, x, 290, geht=l, t=t, skala=4, palette={"B": (60, 120, 200), "H": (90, 55, 30)})
    b2 = Image.new("RGBA", (64, 40), (0, 0, 0, 0))
    _tanne(ImageDraw.Draw(b2), 32, 40, 38, (50, 130, 70))
    b2 = b2.rotate(86, expand=True, resample=Image.NEAREST)
    pixel.setze(s, b2, x + 26, 292 - b2.height + 2)
    if not l and urteil_t is None and t_fall > 1.8:
        pixel.blase(s, x, oben - 2, "WEG DAMIT!", (20, 20, 20), versatz=10)
    if urteil_t is not None and 0.5 < urteil_t < 2.5:
        pixel.blase(s, x, oben - 2, "WANN?", ROT, versatz=10)
    pixel.schnee(s, t, 12)
    return s


SZENEN.update({"treppenhaus": _szene_treppenhaus, "baum_strasse": _szene_baum_strasse})


# ---------------------------------------------------------------- Szenen KW 53 (Silvester & Co.)
def _rakete(d, x, y, schraeg=0):
    d.rectangle((x, y, x + 3, y + 12), fill=ROT)
    d.polygon(((x, y), (x + 3, y), (x + 1, y - 5)), fill=(255, 255, 255))
    d.line((x + 1, y + 12, x + 1 + schraeg, y + 30), fill=(120, 80, 40))


def _funken(d, cx, cy, q, farben=((255, 80, 80), (255, 220, 90), (90, 200, 255))):
    for i in range(12):
        w = i * 0.52
        r = 4 + 24 * q
        d.rectangle((cx + math.cos(w) * r, cy + math.sin(w) * r * 0.9, cx + math.cos(w) * r + 1,
                     cy + math.sin(w) * r * 0.9 + 1), fill=farben[i % 3])


def _nachthimmel(d, bis=200):
    pixel.himmel(d, (14, 18, 48), (52, 44, 92), bis, ferne_ebene=False)
    for i in range(18):
        d.point(((i * 47) % 180, (i * 29) % int(bis * 0.6)), fill=(240, 240, 255))


def _szene_balkon_rakete(t_fall, t, urteil_t=None):
    """'balkon_rakete': Mehrfamilienhaus bei Nacht, Figur auf dem Balkon zündet eine Rakete, Nachbar im Fenster darüber."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (20, 22, 40, 255))
    d = ImageDraw.Draw(s)
    _nachthimmel(d, 200)
    d.rectangle((20, 70, 160, 300), fill=(150, 120, 105))
    d.rectangle((18, 64, 162, 72), fill=(100, 60, 55))
    for fx in (36, 112):
        for fy in (88, 150):
            d.rectangle((fx, fy, fx + 22, fy + 30), fill=(250, 230, 150), outline=(60, 50, 50))
            d.line((fx + 11, fy, fx + 11, fy + 30), fill=(60, 50, 50))
    # Nachbar im oberen Fenster rechts
    d.rectangle((112, 88, 134, 118), fill=(60, 55, 70))
    d.rectangle((118, 94, 128, 106), fill=(240, 190, 150))
    # Balkon (Erdgeschoss-Fenster der Figur ersetzt durch Balkon im 2. Stock)
    d.rectangle((30, 196, 118, 202), fill=(90, 90, 100))
    for x in range(30, 119, 8):
        d.line((x, 202, x, 222), fill=(60, 60, 70))
    d.rectangle((30, 222, 118, 225), fill=(90, 90, 100))
    knall = 2.3
    x0 = 56
    pixel.figur(s, x0, 196, skala=3, palette={"B": (200, 90, 40), "H": (60, 40, 30)})
    rx = x0 + 28
    if t_fall < knall:
        ry = 182
        _rakete(d, rx, ry)
        if t_fall > 0.6:
            for i in range(4):
                q = (t * 4 + i / 4) % 1
                d.point((rx + 2 + math.cos(i * 2) * 4 * q, ry - 6 - 6 * q), fill=(255, 220 - i * 30, 90))
    else:
        q = clamp((t_fall - knall) / 1.4)
        ry = 182 - q * 150
        _rakete(d, rx, int(ry))
        for i in range(8):
            d.rectangle((rx + 1, ry + 14 + i * 5, rx + 2, ry + 16 + i * 5), fill=(255, 200 - i * 20, 70))
        if q >= 0.95 or urteil_t is not None:
            _funken(d, rx + 10, 36, clamp((t_fall - knall - 1.3) / 1.0) if urteil_t is None else 1.0)
    if t_fall > knall + 0.5 or urteil_t is not None:
        if urteil_t is None and t_fall < 4.2:
            pixel.blase(s, 100, 86, "HEY!", ROT, versatz=40)
    if urteil_t is not None and urteil_t > 0.6:
        px, pl = _lauf(urteil_t, 0.6, 1.1, 190, 140)
        pixel.figur(s, px, 300, pixel.POLIZEI, skala=4, spiegeln=True)
    return s


def _szene_grenze_feuerwerk(t_fall, t, urteil_t=None):
    """'grenze_feuerwerk': Straße bei Nacht, Grenzschild, Auto mit offenem Kofferraum voller Böllerkisten, Figur lädt ein."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (20, 22, 40, 255))
    d = ImageDraw.Draw(s)
    _nachthimmel(d, 200)
    d.rectangle((0, 236, 180, 320), fill=(66, 68, 78))
    for x in range(0, 180, 26):
        d.rectangle((x + 4, 290, x + 16, 292), fill=(210, 212, 220))
    d.rectangle((0, 226, 180, 236), fill=(120, 120, 128))
    # Grenzschild + Schranke
    d.rectangle((150, 130, 153, 236), fill=(200, 200, 205))
    d.rectangle((126, 120, 178, 150), fill=(30, 80, 190), outline=(255, 255, 255))
    pixel.wort(d, 130, 123, "PL", (255, 255, 255))
    d.rectangle((96, 214, 150, 220), fill=(255, 255, 255))
    for x in range(98, 150, 12):
        d.rectangle((x, 214, x + 5, 220), fill=ROT)
    auto = pixel.sprite(pixel.AUTO, spiegeln=True)
    ax = int(-60 + 90 * ease_out_cubic(clamp(t_fall / 1.5)))
    s.alpha_composite(auto, (ax, 250))
    # offener Kofferraum mit Kisten (links am Heck)
    kx = ax - 4
    d.rectangle((kx - 16, 262, kx + 4, 270), fill=(70, 70, 78))
    for i, c in enumerate(((214, 48, 49), (255, 210, 63), (60, 160, 220))):
        d.rectangle((kx - 14 + i * 6, 252 - i % 2 * 4, kx - 9 + i * 6, 262), fill=c, outline=(30, 30, 30))
        d.rectangle((kx - 13 + i * 6, 248 - i % 2 * 4, kx - 12 + i * 6, 252 - i % 2 * 4), fill=(255, 255, 255))
    if t_fall > 1.6:
        pixel.figur(s, ax + 56, 276, skala=3, geht=t_fall < 2.4, t=t, palette={"B": (40, 150, 90)})
    if t_fall > 2.2 and urteil_t is None:
        pixel.blase(s, ax + 52, 238, "Nur 3 Kisten!", (20, 20, 20), versatz=40)
    if urteil_t is not None and urteil_t > 0.6:
        px, pl = _lauf(urteil_t, 0.6, 1.1, 190, 130)
        pixel.figur(s, px, 300, pixel.POLIZEI, skala=4, spiegeln=True)
        if not pl:
            pixel.setze(s, pixel.sprite(pixel.ZETTEL), 120, 262)
    return s


def _szene_silvesterparty(t_fall, t, urteil_t=None):
    """'silvesterparty': Wand zwischen zwei Wohnungen, links Party mit Lichtern und Noten, rechts Figur im Bett."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (40, 30, 60, 255))
    d = ImageDraw.Draw(s)
    d.rectangle((0, 0, 88, 320), fill=(70, 40, 100))                      # links: Party
    d.rectangle((92, 0, 180, 320), fill=(60, 70, 110))                    # rechts: Schlafzimmer
    d.rectangle((88, 0, 92, 320), fill=(30, 25, 40))                      # Wand
    d.rectangle((0, 246, 88, 320), fill=(60, 36, 80))
    d.rectangle((92, 246, 180, 320), fill=(80, 60, 50))
    farben = ((255, 80, 80), (255, 220, 90), (90, 220, 120), (90, 160, 255))
    for i in range(7):                                                      # Lichterkette
        y = 40 + int(8 * math.sin(i))
        an = (i + int(t * 5)) % 2 == 0
        c = farben[i % 4]
        d.rectangle((6 + i * 12, y, 9 + i * 12, y + 3), fill=c if an else tuple(v // 3 for v in c))
    d.rectangle((6, 40, 84, 41), fill=(30, 30, 30)) if False else None
    for i, (fx, fy) in enumerate(((20, 220), (52, 230), (70, 214))):         # Partyfiguren hüpfen
        hop = int(abs(math.sin(t * 7 + i)) * 8)
        pixel.figur(s, fx, 280 - hop, skala=3, palette={"B": farben[i % 4]})
    for i in range(3):                                                      # Musiknoten
        q = (t * 0.8 + i / 3) % 1
        pixel.wort(d, 20 + i * 24, int(200 - q * 120), "♪", (255, 230, 120))
    # rechts: Bett mit Figur und Kissen über dem Kopf
    d.rectangle((100, 236, 176, 262), fill=(200, 200, 215))
    d.rectangle((100, 230, 176, 240), fill=(90, 60, 50))
    d.rectangle((104, 226, 130, 240), fill=(250, 250, 255))
    d.rectangle((110, 240, 176, 262), fill=(90, 130, 200))
    d.ellipse((110, 224, 126, 238), fill=(240, 190, 150))
    d.rectangle((106, 216, 134, 228), fill=(250, 250, 255), outline=(150, 150, 160))   # Kissen über dem Kopf
    zeit = "23:58" if t_fall < 2.5 else "00:00"
    d.rectangle((126, 170, 174, 188), fill=(20, 20, 24))
    pixel.wort(d, 130, 169, zeit, (255, 80, 80))
    if t_fall > 1.8 and urteil_t is None:
        pixel.blase(s, 106, 212, "RUHE!", ROT, versatz=20)
    if urteil_t is not None and 0.5 < urteil_t < 2.5:
        pixel.blase(s, 106, 212, "HMM ...", (20, 20, 20), versatz=20)
    return s


def _szene_auto_rakete(t_fall, t, urteil_t=None):
    """'auto_rakete': geparktes Auto, Raketenstab auf dem Dach, Rauch, Brandloch, Besitzer kommt dazu."""
    s = pixel.strasse(False, t)
    d = ImageDraw.Draw(s)
    d.rectangle((52, 118, 128, 232), fill=(225, 205, 175))          # Haus in der Lücke
    for fx in (60, 100):
        d.rectangle((fx, 140, fx + 18, 164), fill=(170, 220, 245), outline=(80, 60, 40))
    d.rectangle((76, 190, 100, 232), fill=(110, 70, 40))
    s.alpha_composite(pixel.sprite(pixel.AUTO), (66, 284))
    knall = 1.8
    if t_fall < knall:
        d.rectangle((94, 270, 96, 284), fill=(120, 80, 40))               # Raketenstab steckt im Dach
        _rakete(d, 92, 258)
    elif t_fall < knall + 1.2:
        q = (t_fall - knall) / 1.2
        d.rectangle((94, 250 - q * 160, 96, 264 - q * 160), fill=(120, 80, 40))
        for i in range(6):
            d.rectangle((92, 270 - i * 5 + q * 10, 94, 273 - i * 5 + q * 10), fill=(255, 200 - i * 25, 70))
    else:
        d.ellipse((100, 285, 108, 291), fill=(30, 28, 28))                # Brandloch
        for i in range(4):
            q = (t * 1.5 + i / 4) % 1
            d.rectangle((100 + i * 3, 276 - q * 24, 104 + i * 3, 280 - q * 24), fill=(175, 175, 180))
    ox, lau = _lauf(t_fall, 2.0, 1.2, 170, 128)
    if t_fall > 2.0:
        pixel.figur(s, ox, 300, skala=4, spiegeln=True, geht=lau, t=t, palette={"B": (180, 80, 60)})
        if not lau and urteil_t is None:
            pixel.blase(s, ox - 6, 242, "MEIN AUTO!", ROT, versatz=50)
    if urteil_t is not None and urteil_t > 0.6:
        px, pl = _lauf(urteil_t, 0.6, 1.1, 190, 150)
        pixel.figur(s, px, 300, pixel.POLIZEI, skala=4, spiegeln=True)
    return s


def _szene_boellerreste(t_fall, t, urteil_t=None):
    """'boellerreste': Gehweg am Neujahrsmorgen voller Pappe und Raketenstäbe, Figur mit Besen, Hausfassade."""
    s = Image.new("RGBA", (pixel.SB, pixel.SH), (70, 72, 80, 255))
    d = ImageDraw.Draw(s)
    pixel.himmel(d, (200, 190, 200), (250, 225, 200), 200)
    pixel.haus(d, 0, 100, 180, 236, (200, 180, 160))
    d.rectangle((70, 190, 96, 236), fill=(110, 70, 40))
    d.rectangle((0, 236, 180, 276), fill=(180, 180, 188))
    d.rectangle((0, 276, 180, 320), fill=(76, 78, 88))
    reste = ((14, 250, 3, (214, 48, 49)), (30, 258, 3, (255, 210, 63)), (52, 246, 1, (140, 100, 60)),
             (100, 254, 3, (60, 160, 220)), (126, 248, 1, (140, 100, 60)), (150, 258, 3, (214, 48, 49)),
             (40, 266, 1, (140, 100, 60)), (84, 264, 3, (255, 255, 255)), (140, 268, 1, (140, 100, 60)))
    wen = max(0, 1.0 - clamp((t_fall - 1.6) / 2.4)) if urteil_t is None else 0.4
    for i, (rx, ry, w, c) in enumerate(reste):
        if (i % 3) / 3 < wen + 0.01:
            d.rectangle((rx, ry, rx + w + 3, ry + w), fill=c)
    bx, lau = _lauf(t_fall, 0.1, 1.0, -20, 24)
    if t_fall == 0:
        bx, lau = 24, False
    bx, oben = pixel.figur(s, bx, 296, skala=4, geht=lau, t=t, palette={"B": (90, 130, 90), "H": (60, 40, 30)})
    kehr = int(math.sin(t * 6) * 4) if not lau else 0
    d.line((bx + 26, oben + 28, bx + 40 + kehr, 292), fill=(120, 80, 40), width=2)       # Besen
    d.rectangle((bx + 34 + kehr, 290, bx + 46 + kehr, 296), fill=(200, 160, 70))
    if not lau and urteil_t is None and t_fall > 1.4:
        pixel.blase(s, bx, oben - 2, "WER RÄUMT AUF?", (20, 20, 20), versatz=10)
    if urteil_t is not None and urteil_t > 0.6:
        px, pl = _lauf(urteil_t, 0.6, 1.1, 190, 120)
        pixel.figur(s, px, 296, pixel.POLIZEI, skala=4, spiegeln=True)
    return s


def _szene_fitnessstudio(t_fall, t, urteil_t=None):
    """'fitnessstudio': Empfangstresen mit Vertrag, Kalender "Januar", Figur mit Sporttasche."""
    s = pixel.innenraum((210, 215, 225), (90, 95, 110), (60, 64, 80), grund=250)
    d = ImageDraw.Draw(s)
    d.rectangle((14, 60, 166, 86), fill=(255, 140, 40))                              # Banner
    pixel.wort(d, 24, 62, "FIT-CLUB", (255, 255, 255))
    d.rectangle((120, 110, 164, 160), fill=(255, 255, 255), outline=(60, 60, 70))    # Kalender
    d.rectangle((120, 110, 164, 124), fill=ROT)
    pixel.wort(d, 128, 109, "JAN", (255, 255, 255))
    for i in range(12):
        d.rectangle((124 + (i % 4) * 10, 130 + (i // 4) * 8, 129 + (i % 4) * 10, 134 + (i // 4) * 8), fill=(110, 110, 120))
    d.rectangle((96, 200, 176, 262), fill=(120, 80, 50))                              # Tresen
    d.rectangle((96, 196, 176, 202), fill=(170, 120, 80))
    d.rectangle((120, 184, 148, 196), fill=(255, 255, 255), outline=(60, 60, 70))     # Vertrag
    d.line((124, 188, 144, 188), fill=(110, 110, 120))
    d.line((124, 191, 138, 191), fill=(110, 110, 120))
    d.rectangle((156, 168, 164, 196), fill=(70, 70, 80))                              # Empfangsfigur
    d.rectangle((154, 160, 166, 170), fill=(240, 190, 150))
    fx, lau = _lauf(t_fall, 0.1, 1.2, -20, 40)
    if t_fall == 0:
        fx, lau = 40, False
    fx, oben = pixel.figur(s, fx, 280, skala=4, geht=lau, t=t, palette={"B": (60, 120, 200)})
    d.rectangle((fx + 26, oben + 36, fx + 44, oben + 52), fill=(214, 48, 49), outline=(40, 40, 40))   # Sporttasche
    if not lau and t_fall > 1.5 and urteil_t is None:
        pixel.blase(s, fx, oben - 2, "KÜNDIGEN!", (20, 20, 20), versatz=10)
    if urteil_t is not None and 0.5 < urteil_t < 2.5:
        pixel.blase(s, fx, oben - 2, "UND JETZT?", ROT, versatz=10)
    return s


def _szene_katze_wohnung(t_fall, t, urteil_t=None):
    """'katze_wohnung': Wohnzimmer, Katze auf dem Sofa, Vermieter in der Tür mit Zettel 'Keine Haustiere'."""
    s = pixel.innenraum((225, 205, 175), (140, 100, 70), (110, 80, 60), grund=250)
    d = ImageDraw.Draw(s)
    d.rectangle((120, 120, 170, 250), fill=(90, 60, 45))                              # Tür
    d.rectangle((124, 124, 166, 250), fill=(70, 50, 38))
    d.rectangle((20, 196, 108, 250), fill=(70, 120, 150))                             # Sofa
    d.rectangle((20, 180, 108, 200), fill=(90, 140, 170))
    d.rectangle((14, 192, 26, 250), fill=(60, 105, 135))
    d.rectangle((102, 192, 114, 250), fill=(60, 105, 135))
    d.rectangle((26, 90, 70, 140), fill=(170, 220, 245), outline=(80, 60, 40))        # Fenster
    d.line((48, 90, 48, 140), fill=(80, 60, 40))
    # Katze auf dem Sofa (Schwanz wedelt)
    cx, cy = 56, 184
    d.rectangle((cx, cy, cx + 20, cy + 12), fill=(235, 150, 60))
    d.rectangle((cx + 16, cy - 8, cx + 28, cy + 4), fill=(235, 150, 60))
    d.polygon(((cx + 16, cy - 8), (cx + 18, cy - 13), (cx + 21, cy - 8)), fill=(235, 150, 60))
    d.polygon(((cx + 23, cy - 8), (cx + 26, cy - 13), (cx + 28, cy - 8)), fill=(235, 150, 60))
    d.point((cx + 20, cy - 3), fill=(20, 20, 20))
    d.point((cx + 25, cy - 3), fill=(20, 20, 20))
    wedel = int(math.sin(t * 5) * 5)
    d.line((cx, cy + 4, cx - 8, cy - 4 + wedel), fill=(235, 150, 60), width=3)
    # Vermieter kommt in die Tür
    vx, lau = _lauf(t_fall, 0.2, 1.0, 190, 134)
    if t_fall == 0:
        vx, lau = 134, False
    vx, oben = pixel.figur(s, vx, 262, skala=4, spiegeln=True, geht=lau, t=t, palette={"B": (90, 90, 100), "H": (200, 200, 205)})
    if not lau:
        pixel.setze(s, pixel.sprite(pixel.ZETTEL, skala=3), vx - 14, oben + 30)
        if t_fall > 1.6 and urteil_t is None:
            pixel.blase(s, vx - 12, oben - 2, "KEINE TIERE!", ROT, versatz=50)
    if urteil_t is not None and 0.5 < urteil_t < 2.5:
        pixel.blase(s, vx - 12, oben - 2, "HMM ...", (20, 20, 20), versatz=50)
    return s


SZENEN.update({"balkon_rakete": _szene_balkon_rakete, "grenze_feuerwerk": _szene_grenze_feuerwerk,
               "silvesterparty": _szene_silvesterparty, "auto_rakete": _szene_auto_rakete,
               "boellerreste": _szene_boellerreste, "fitnessstudio": _szene_fitnessstudio,
               "katze_wohnung": _szene_katze_wohnung})


BLAU, ORANGE = (60, 120, 220), (235, 130, 40)


def _knopf(d, cx, cy, text, farbe, skala=1.0, breite=120, hoehe=36, groesse=16):
    """Pixel-Knopf; Text wird bei Bedarf zweizeilig umgebrochen."""
    w, h = int(breite * skala), int(hoehe * skala)
    d.rectangle((cx - w // 2 + 3, cy - h // 2 + 3, cx + w // 2 + 3, cy + h // 2 + 3), fill=(0, 0, 0))
    d.rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), fill=farbe)
    f = pixel.schrift(groesse)
    zeilen = _umbruch(d, text, f, breite - 12)
    zh = groesse + 2
    y0 = cy - len(zeilen) * zh / 2
    for i, z in enumerate(zeilen):
        tw = d.textlength(z, font=f)
        pixel.pixeltext(d, (cx - tw / 2, y0 + i * zh), z, umriss=None, groesse=groesse)


def _umbruch(d, text, f, max_b):
    zeilen, z = [], ""
    for wort in text.split():
        probe = (z + " " + wort).strip()
        if d.textlength(probe, font=f) <= max_b or not z:
            z = probe
        else:
            zeilen.append(z)
            z = wort
    return zeilen + [z]


def _format(a):
    return a.get("format", "ist_das_legal")


def _wahl(a):
    """Knöpfe der Abstimmung: [(Text, Farbe), ...] und Index des richtigen Knopfs (oder None)."""
    f, u = _format(a), a["urteil"].strip().lower()
    if f == "drei_dinge":
        return [], None
    if f == "mythos_wahrheit":
        knoepfe = [("MYTHOS", ROT), ("WAHRHEIT", GRUEN)]
        return knoepfe, 0 if u.startswith("mythos") else 1 if u.startswith("wahr") else None
    if f == "was_wuerdest_du_tun":
        opt = a["optionen"][:2]
        knoepfe = [(opt[0], BLAU), (opt[1], ORANGE)]
        richtig = None
        for i, o in enumerate(opt):
            if o.strip().lower() == u or (":" in o and ":" in u and o.split(":")[0].strip().lower() == u.split(":")[0].strip()):
                richtig = i
        return knoepfe, richtig
    knoepfe = [("LEGAL", GRUEN), ("ILLEGAL", ROT)]
    return knoepfe, 0 if u == "legal" else 1 if u == "illegal" else None


def _urteil_farbe(a):
    f, u = _format(a), a["urteil"].strip().upper()
    if f == "mythos_wahrheit":
        return ROT if u.startswith("MYTHOS") else GRUEN if u.startswith("WAHR") else GELB
    if f == "was_wuerdest_du_tun":
        return GELB
    return ROT if u == "ILLEGAL" else (GRUEN if u == "LEGAL" else GELB)


def _abstimm_frage(a):
    f = _format(a)
    if f == "mythos_wahrheit":
        return "Mythos oder Wahrheit?"
    if f == "was_wuerdest_du_tun":
        return "Was würdest du tun?"
    if f == "drei_dinge":
        return "Rate die drei!"
    return "Legal oder illegal?"


def _plan(a):
    f = _format(a)
    plan = [("hook", T["hook"], None), ("szene", T["szene"], None)]
    if f == "neu_ab_2027":
        plan += [("karte", T["karte"], i) for i in range(len(a["regeln"][:4]))]
    else:
        plan += [("abstimmung", T["abstimmung"], None), ("urteil", T["urteil"], None)]
        plan += [("punkt", T["punkt"], i) for i in range(len(a["punkte"][:4]))]
    plan.append(("ende", T["ende"], None))
    return plan


def _texte(a, plan):
    f = _format(a)
    abst = {"mythos_wahrheit": "Mythos oder Wahrheit? Schreib's in die Kommentare.",
            "was_wuerdest_du_tun": " oder ".join(a.get("optionen", [])[:2]) + "? Schreib's in die Kommentare."
            }.get(f, "Legal oder illegal? Schreib's in die Kommentare.")
    texte = []
    for typ, _, idx in plan:
        if typ in ("punkt", "karte"):
            r = a["regeln"][idx] if typ == "karte" else None
            texte.append(a["punkte"][idx] if idx < len(a.get("punkte", [])) else f"{r['titel']}, {r['text']}.")
        else:
            texte.append({"hook": a["frage"], "szene": a.get("szene_text", ""), "abstimmung": abst,
                          "urteil": f"Die Antwort: {a['urteil']}!",
                          "ende": a.get("ende", "") + " Schreib's in die Kommentare."}.get(typ))
    # Eigener Sprechtext hat Vorrang: Zahlen ausgeschrieben, § als "Paragraf", ganze Sätze
    sp = a.get("sprechen", {})
    for i, (typ, _, idx) in enumerate(plan):
        if typ in ("punkt", "karte") and sp.get("punkte") and idx < len(sp["punkte"]):
            texte[i] = sp["punkte"][idx]
        elif typ in sp and isinstance(sp[typ], str):
            texte[i] = sp[typ]
    return texte


def _stempel(txt, text, u_farbe, lt):
    """Urteil-Stempel; lange Urteile (z. B. "B: Nur bei grober Schlamperei") zweizeilig in kleinerer Schrift."""
    p = clamp(lt / 0.15)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    gr = 32
    zeilen = [text]
    if tmp.textlength(text, font=pixel.schrift(32)) > 290:
        gr = 16
        zeilen = _umbruch(tmp, text, pixel.schrift(16), 250)
    f = pixel.schrift(gr)
    breit = max(tmp.textlength(z, font=f) for z in zeilen)
    basis = max(200 if gr == 16 else 230, int(breit) + 40)
    hb = 70 if gr == 32 else 24 + len(zeilen) * 20
    w = int(basis + 120 * (1 - ease_out_cubic(p)))
    h = int(hb + 36 * (1 - ease_out_cubic(p)))
    cx, cy = 180 + (6 * math.sin(lt * 60) * math.exp(-lt * 8) if lt > 0.15 else 0), 120
    stempel = Image.new("RGBA", (w + 10, h + 10), (0, 0, 0, 0))
    ds = ImageDraw.Draw(stempel)
    ds.rectangle((5, 5, w + 5, h + 5), fill=(0, 0, 0, 150) if gr == 16 else None, outline=u_farbe, width=4)
    ds.fontmode = "1"
    zh = gr + 4 if gr == 16 else gr
    y0 = (h + 10) / 2 - len(zeilen) * zh / 2 - (2 if gr == 32 else 0)
    for i, z in enumerate(zeilen):
        tw = ds.textlength(z, font=f)
        for dx in ((0, 1, 2) if gr == 32 else (0, 1)):
            ds.text(((w + 10 - tw) / 2 + dx, y0 + i * zh), z, font=f, fill=u_farbe)
    stempel = stempel.rotate(-7, expand=True, resample=Image.NEAREST)
    txt.alpha_composite(stempel, (int(cx - stempel.width / 2), int(cy - stempel.height / 2)))


def _karte(txt, regel, x, y, breite, gross, alpha=255):
    """Kalenderblatt-Karte für "neu_ab_2027": Datum oben, Titel fett, Text klein."""
    d = ImageDraw.Draw(txt)
    if gross:
        h = 118
        d.rectangle((x + 3, y + 3, x + breite + 3, y + h + 3), fill=(0, 0, 0, alpha))
        d.rectangle((x, y, x + breite, y + h), fill=(250, 248, 240, alpha))
        d.rectangle((x, y, x + breite, y + 30), fill=ROT + (alpha,))
        for rx in (x + 20, x + breite - 26):                                 # Ringe vom Abreißblock
            d.rectangle((rx, y - 6, rx + 6, y + 6), fill=(60, 60, 70, alpha))
        f = pixel.schrift(16)
        tw = d.textlength(regel["datum"], font=f)
        pixel.pixeltext(d, (x + (breite - tw) / 2, y + 7), regel["datum"], umriss=None)
        zeilen = _umbruch(d, regel["titel"], f, breite - 20)[:2]
        yy = y + 38
        for z in zeilen:
            tw = d.textlength(z, font=f)
            pixel.pixeltext(d, (x + (breite - tw) / 2, yy), z, fill=(20, 20, 24), umriss=None)
            yy += 18
        for z in _umbruch(d, regel["text"], f, breite - 20)[:3 - len(zeilen)]:
            tw = d.textlength(z, font=f)
            pixel.pixeltext(d, (x + (breite - tw) / 2, yy + 2), z, fill=(90, 90, 100), umriss=None, fett=False)
            yy += 18
        return h
    h = 26                                                                   # verkleinerte, frühere Karte
    d.rectangle((x + 2, y + 2, x + breite + 2, y + h + 2), fill=(0, 0, 0, alpha))
    d.rectangle((x, y, x + breite, y + h), fill=(220, 218, 210, alpha))
    d.rectangle((x, y, x + 96, y + h), fill=ROT + (alpha,))
    pixel.pixeltext(d, (x + 8, y + 5), regel["datum"], umriss=None, fett=False)
    f = pixel.schrift(16)
    t = regel["titel"]
    while d.textlength(t, font=f) > breite - 110 and len(t) > 4:
        t = t[:-2].rstrip() + "…"
    pixel.pixeltext(d, (x + 104, y + 5), t, fill=(20, 20, 24), umriss=None)
    return h


def render(a, ausgabe, variante=None):
    if a.get("format") == "lang":              # 16:9, 6-10 Minuten (kanaele/lang.py)
        from shorts.kanaele import lang
        return lang.render(a, ausgabe, variante)
    from shorts.engine import stimme
    fmt = _format(a)
    plan = _plan(a)
    texte = _texte(a, plan)
    stimmen = stimme.fuer_szenen(texte, variante or a.get("stimme", "keine"), a.get("stimm_design", "jura"))
    plan = [(typ, max(dd, len(st) / audio.SR + 0.55) if st is not None else dd, idx)
            for (typ, dd, idx), st in zip(plan, stimmen)]
    dauer = sum(p[1] for p in plan)
    u_farbe = _urteil_farbe(a)
    knoepfe, richtig = _wahl(a) if fmt != "neu_ab_2027" else ([], None)
    szene_fn = SZENEN.get(a["szene_typ"]) or SZENEN[a.get("szene_ersatz", "zweitschluessel")]

    spur = audio.Spur(dauer)
    starts, t0 = [], 0.0
    for (typ, dd, _), st, txt in zip(plan, stimmen, texte):
        starts.append(t0)
        if st is not None:
            spur.stimme(t0 + (0.3 if typ == "urteil" else 0.15), st, txt)
        if typ in ("hook", "punkt", "ende"):
            spur.setze(t0 + 0.03, audio.pop(), 0.8)
        if typ == "karte":
            spur.setze(t0 + 0.02, audio.whoosh(), 0.6)
            spur.setze(t0 + 0.3, audio.pop(), 0.8)
        if typ == "abstimmung":
            spur.setze(t0 + 0.6, audio.tick(), 1.0)
            spur.setze(t0 + 1.6, audio.tick(), 1.0)
        if typ == "urteil":
            spur.setze(t0 + 0.1, audio.wumms(), 1.0)
        t0 += dd
    t_szene = starts[1]
    t_urteil = next((st for st, p in zip(starts, plan) if p[0] == "urteil"), None)
    # HD-Pixel-Effekte (engine/pixelfx.py): Partikel + Shake zum Urteil, passender Sound
    fx_seed = zlib.crc32(a.get("szene_typ", "").encode()) % 997
    fx_arten = pixelfx.art_fuer(a.get("urteil", ""), " ".join(
        [str(x) for x in (a.get("punkte") or []) + (a.get("regeln") or [])] + [a.get("norm") or ""]))
    if t_urteil is not None:
        for art, versatz in (("muenzen", 0.35), ("konfetti", 0.2)):
            if art in fx_arten:
                try:
                    klang = audio.sfx(art, variante=fx_seed)
                    if klang:
                        spur.setze(max(0.0, t_urteil + versatz - klang[1]), klang[0], 0.6)
                except Exception:
                    pass

    r = Render(ausgabe, dauer)
    r.untertitel(True)
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        k = max(j for j, st in enumerate(starts) if st <= t)
        typ, dd, idx = plan[k]
        lt = t - starts[k]
        t_fall = (t - t_szene if typ == "szene" else 0) if typ in ("hook", "szene") else 4.0
        u_t = (t - t_urteil) if t_urteil is not None and t >= t_urteil else None
        pixel.ZEIT = t
        if u_t is not None:                                       # Mimik: Reaktion aufs Urteil
            pixel.STIMMUNG = ("froh" if "konfetti" in fx_arten else
                              "geschockt" if ("muenzen" in fx_arten or "funken" in fx_arten) else "nachdenklich")
        elif typ == "abstimmung":
            pixel.STIMMUNG = "nachdenklich"
        else:
            pixel.STIMMUNG = "neutral"
        szene = szene_fn(t_fall, t, u_t)
        try:
            szene = pixelfx.licht(szene)
            if u_t is not None:
                for art in fx_arten:
                    szene = pixelfx.effekt(szene, art, u_t - (0.35 if art == "muenzen" else 0.1), fx_seed)
                dx, dy = pixelfx.shake(u_t - 0.12)
                if dx or dy:
                    szene = ImageChops.offset(szene, dx, dy)
        except Exception as e:                                   # Effekte dürfen das Video nie blockieren
            if fi == 0:
                print("pixelfx aus:", e)
        txt = Image.new("RGBA", (pixel.TB, pixel.TH), (0, 0, 0, 0))
        d = ImageDraw.Draw(txt)
        # Kopfzeile
        d.rectangle((112, 40, 248, 62), fill=(25, 25, 35))
        pixel.pixeltext(d, (124, 43), "DU HAST RECHT", fill=GELB, umriss=None)

        if typ == "hook":
            bh = 100
            if fmt == "mythos_wahrheit" and a.get("behauptung"):
                bh = 150
            d.rectangle((14, 78, 346, 78 + bh), fill=(0, 0, 0, 170))
            yb = pixel.pixeltext_mitte(d, 92, a["frage"], groesse=16)
            if fmt == "mythos_wahrheit" and a.get("behauptung"):
                pixel.pixeltext_mitte(d, yb + 10, "„" + a["behauptung"] + "“", fill=GELB, fett=False)
            elif lt > 0.6 and int(lt * 4) % 2 == 0:
                label = {"neu_ab_2027": "> NEU AB 2027 <", "was_wuerdest_du_tun": "> Was würdest du tun? <",
                         "drei_dinge": "> 3 Dinge <"}.get(fmt, "> Mitraten! <")
                pixel.pixeltext_mitte(d, 78 + bh + 18, label, fill=GELB)
        elif typ == "szene":
            if a.get("szene_text"):
                d.rectangle((14, 78, 346, 130), fill=(0, 0, 0, 170))
                pixel.pixeltext_mitte(d, 90, a["szene_text"])
        elif typ == "abstimmung":
            d.rectangle((14, 78, 346, 178), fill=(0, 0, 0, 170))
            pixel.pixeltext_mitte(d, 92, _abstimm_frage(a), groesse=16, fill=GELB)
            pixel.pixeltext_mitte(d, 122, "Schreib's in die Kommentare")
            puls = 1 + 0.06 * math.sin(lt * 12)
            breit = fmt == "was_wuerdest_du_tun"
            if fmt == "drei_dinge":                                   # drei verdeckte Karten
                for j in range(3):
                    yk = 196 + j * 52
                    d.rectangle((60, yk, 300, yk + 44), fill=(40, 40, 60, 235), outline=GELB)
                    pixel.pixeltext(d, (72, yk + 13), str(j + 1), fill=GELB, umriss=None)
                    pixel.pixeltext(d, (170, yk + 13), "?" if (int(lt * 3) + j) % 3 else "??", fill=(255, 255, 255), umriss=None)
            for j, (lab, farbe) in enumerate(knoepfe):
                _knopf(d, 96 if j == 0 else 264, 228, lab, farbe, puls if j == 0 else 2 - puls,
                       breite=150 if breit else 120, hoehe=52 if breit else 36)
        elif typ == "urteil":
            _stempel(txt, a["urteil"].upper() if fmt != "was_wuerdest_du_tun" else a["urteil"], u_farbe, lt)
            if fmt == "was_wuerdest_du_tun":                                  # richtiger Knopf leuchtet kurz
                d = ImageDraw.Draw(txt)
                for j, (lab, farbe) in enumerate(knoepfe):
                    an = j == richtig
                    blink = an and lt < 1.6 and int(lt * 5) % 2 == 0
                    f2 = GELB if blink else (farbe if an else (70, 70, 80))
                    _knopf(d, 96 if j == 0 else 264, 228, lab, f2, 1.1 if an else 0.92, breite=150, hoehe=52)
        elif typ == "karte":
            vorige = a["regeln"][:idx]
            y = 78
            for j, rg in enumerate(vorige):
                _karte(txt, rg, 30, y, 300, False)
                y += 32
            p = ease_out_cubic(clamp(lt / 0.4))
            x = int(30 + (1 - p) * 330)
            _karte(txt, a["regeln"][idx], x, y + 8, 300, True)
        elif typ == "punkt" and fmt == "drei_dinge":
            for j in range(3):
                yk = 80 + j * 100
                if j > idx:                                           # noch verdeckt
                    d.rectangle((14, yk, 346, yk + 90), fill=(40, 40, 60, 235), outline=(110, 110, 140))
                    pixel.pixeltext(d, (24, yk + 34), str(j + 1), fill=(150, 150, 180), umriss=None)
                    pixel.pixeltext(d, (170, yk + 34), "?", fill=(150, 150, 180), umriss=None)
                    continue
                hh = 90 if j < idx else int(90 * ease_out_cubic(clamp(lt / 0.35)))      # neue Karte klappt auf
                y0 = yk + (90 - hh) // 2
                d.rectangle((14, y0, 346, y0 + hh), fill=(0, 0, 0, 200), outline=GELB if j == idx else (110, 100, 60))
                if hh > 60:
                    d.rectangle((22, yk + 8, 38, yk + 24), fill=GELB if j == idx else (110, 100, 60))
                    pixel.pixeltext(d, (26, yk + 7), str(j + 1), fill=(20, 20, 20), umriss=None, fett=False)
                    for zi, zl in enumerate(_umbruch(d, a["punkte"][j], pixel.schrift(16), 280)[:3]):
                        pixel.pixeltext(d, (48, yk + 8 + zi * 20), zl, fill=(255, 255, 255) if j == idx else (160, 160, 160),
                                        umriss=None, fett=(j == idx))
            if a.get("norm") and idx == 0:
                f = pixel.schrift(16)
                tw = d.textlength(a["norm"], font=f)
                d.rectangle((180 - tw / 2 - 12, 392, 180 + tw / 2 + 12, 416), fill=GELB)
                pixel.pixeltext(d, ((360 - tw) / 2, 396), a["norm"], fill=(20, 20, 20), umriss=None)
        elif typ == "punkt":
            d.rectangle((14, 74, 346, 92 + 4 * 46), fill=(0, 0, 0, 185))
            y = 84
            for j in range(idx + 1):
                pt = a["punkte"][j]
                farbe = (255, 255, 255) if j == idx else (150, 150, 150)
                d.rectangle((24, y + 2, 38, y + 16), fill=GELB if j == idx else (110, 100, 60))
                pixel.pixeltext(d, (27, y + 1), str(j + 1), fill=(20, 20, 20), umriss=None, fett=False)
                zeilen = _umbruch(d, pt, pixel.schrift(16), 290)
                for zi, zl in enumerate(zeilen):
                    pixel.pixeltext(d, (46, y + zi * 20), zl, fill=farbe, umriss=None, fett=(j == idx))
                y += len(zeilen) * 20 + 10
            if a.get("norm") and idx == 0:
                f = pixel.schrift(16)
                tw = d.textlength(a["norm"], font=f)
                d.rectangle((180 - tw / 2 - 12, 284, 180 + tw / 2 + 12, 308), fill=GELB)
                pixel.pixeltext(d, ((360 - tw) / 2, 288), a["norm"], fill=(20, 20, 20), umriss=None)
        elif typ == "ende":
            d.rectangle((14, 78, 346, 200), fill=(0, 0, 0, 185))
            yb = pixel.pixeltext_mitte(d, 92, a.get("ende", "Welchen Fall soll ich als Nächstes checken?"))
            pixel.pixeltext_mitte(d, yb + 10, "Schreib's in die Kommentare", fill=GELB)
            d.rectangle((14, 208, 346, 238), fill=(0, 0, 0, 185))
            pixel.pixeltext_mitte(d, 214, "Allgemeine Info, keine Rechtsberatung", fill=(220, 220, 220),
                                  groesse=16, fett=False, umriss=None)
        r.frame(pixel.hoch(szene, txt))

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = a.get("musik_seed", zlib.crc32(json.dumps(a, sort_keys=True).encode()) % 1000)
        stile = ["minimal", "lofi", "pop"]
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.3,
                      stil=a.get("musik_stil", stile[seed % len(stile)]))
        r.fertig(w.name)
    with open(ausgabe + ".sprechtext.txt", "w", encoding="utf-8") as f:
        f.write(" ".join(stimme.sprechbar(t) for t, st in zip(texte, stimmen) if st is not None))
    return ausgabe


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
