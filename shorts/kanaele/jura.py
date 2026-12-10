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

from shorts.engine import audio, pixel
from shorts.engine.video import FPS, Render, clamp, ease_out_cubic

ROT, GRUEN, GELB = (214, 48, 49), (60, 180, 90), (255, 210, 63)
T = {"hook": 2.4, "szene": 4.0, "abstimmung": 2.6, "urteil": 2.4, "punkt": 3.4, "ende": 3.0}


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


def _knopf(d, cx, cy, text, farbe, skala=1.0):
    w, h = int(120 * skala), int(36 * skala)
    d.rectangle((cx - w // 2 + 3, cy - h // 2 + 3, cx + w // 2 + 3, cy + h // 2 + 3), fill=(0, 0, 0))
    d.rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), fill=farbe)
    f = pixel.schrift(16)
    tw = d.textlength(text, font=f)
    pixel.pixeltext(d, (cx - tw / 2, cy - 9), text, umriss=None)


def render(a, ausgabe, variante=None):
    from shorts.engine import stimme
    plan = [("hook", T["hook"], None), ("szene", T["szene"], None), ("abstimmung", T["abstimmung"], None),
            ("urteil", T["urteil"], None)]
    plan += [("punkt", T["punkt"], i) for i in range(len(a["punkte"][:4]))]
    plan.append(("ende", T["ende"], None))
    texte = []
    for typ, _, idx in plan:
        texte.append({"hook": a["frage"], "szene": a.get("szene_text", ""),
                      "abstimmung": "Legal oder illegal? Schreib's in die Kommentare.",
                      "urteil": f"Die Antwort: {a['urteil'].lower()}!",
                      "ende": a.get("ende", "") + " Schreib's in die Kommentare."}.get(typ)
                     if typ != "punkt" else a["punkte"][idx])
    # Eigener Sprechtext hat Vorrang: Zahlen ausgeschrieben, § als "Paragraf", ganze Sätze
    sp = a.get("sprechen", {})
    for i, (typ, _, idx) in enumerate(plan):
        if typ == "punkt" and sp.get("punkte"):
            texte[i] = sp["punkte"][idx]
        elif typ in sp and isinstance(sp[typ], str):
            texte[i] = sp[typ]
    stimmen = stimme.fuer_szenen(texte, variante or a.get("stimme", "keine"), a.get("stimm_design", "jura"))
    plan = [(typ, max(dd, len(st) / audio.SR + 0.55) if st is not None else dd, idx)
            for (typ, dd, idx), st in zip(plan, stimmen)]
    dauer = sum(p[1] for p in plan)
    illegal = a["urteil"].upper() == "ILLEGAL"
    u_farbe = ROT if illegal else (GRUEN if a["urteil"].upper() == "LEGAL" else GELB)
    szene_fn = SZENEN[a["szene_typ"]]

    spur = audio.Spur(dauer)
    starts, t0 = [], 0.0
    for (typ, dd, _), st in zip(plan, stimmen):
        starts.append(t0)
        if st is not None:
            spur.stimme(t0 + (0.3 if typ == "urteil" else 0.15), st)
        if typ in ("hook", "punkt", "ende"):
            spur.setze(t0 + 0.03, audio.pop(), 0.8)
        if typ == "abstimmung":
            spur.setze(t0 + 0.6, audio.tick(), 1.0)
            spur.setze(t0 + 1.6, audio.tick(), 1.0)
        if typ == "urteil":
            spur.setze(t0 + 0.1, audio.wumms(), 1.0)
        t0 += dd
    t_szene = starts[1]
    t_urteil = starts[3]

    r = Render(ausgabe, dauer)
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        k = max(j for j, st in enumerate(starts) if st <= t)
        typ, dd, idx = plan[k]
        lt = t - starts[k]
        t_fall = 4.0 if typ in ("abstimmung", "urteil", "punkt", "ende") else (t - t_szene if typ == "szene" else 0)
        szene = szene_fn(t_fall, t, (t - t_urteil) if t >= t_urteil else None)
        txt = Image.new("RGBA", (pixel.TB, pixel.TH), (0, 0, 0, 0))
        d = ImageDraw.Draw(txt)
        # Kopfzeile
        d.rectangle((112, 40, 248, 62), fill=(25, 25, 35))
        pixel.pixeltext(d, (124, 43), "DU HAST RECHT", fill=GELB, umriss=None)

        if typ == "hook":
            d.rectangle((14, 78, 346, 178), fill=(0, 0, 0, 170))
            pixel.pixeltext_mitte(d, 92, a["frage"], groesse=16)
            if lt > 0.6 and int(lt * 4) % 2 == 0:
                pixel.pixeltext_mitte(d, 196, "> Mitraten! <", fill=GELB)
        elif typ == "szene":
            if a.get("szene_text"):
                d.rectangle((14, 78, 346, 130), fill=(0, 0, 0, 170))
                pixel.pixeltext_mitte(d, 90, a["szene_text"])
        elif typ == "abstimmung":
            d.rectangle((14, 78, 346, 178), fill=(0, 0, 0, 170))
            pixel.pixeltext_mitte(d, 92, "Legal oder illegal?", groesse=16, fill=GELB)
            pixel.pixeltext_mitte(d, 122, "Schreib's in die Kommentare")
            puls = 1 + 0.06 * math.sin(lt * 12)
            _knopf(d, 100, 222, "LEGAL", GRUEN, puls)
            _knopf(d, 260, 222, "ILLEGAL", ROT, 2 - puls)
        elif typ == "urteil":
            p = clamp(lt / 0.15)
            dick = 4
            basis = max(230, len(a['urteil']) * 16 + 40)
            w = int(basis + 120 * (1 - ease_out_cubic(p)))
            h = int(70 + 36 * (1 - ease_out_cubic(p)))
            cx, cy = 180 + (6 * math.sin(lt * 60) * math.exp(-lt * 8) if lt > 0.15 else 0), 120
            stempel = Image.new("RGBA", (w + 10, h + 10), (0, 0, 0, 0))
            ds = ImageDraw.Draw(stempel)
            ds.rectangle((5, 5, w + 5, h + 5), outline=u_farbe, width=dick)
            f = pixel.schrift(32)
            ds.fontmode = "1"
            tw = ds.textlength(a["urteil"].upper(), font=f)
            for dx in (0, 1, 2):
                ds.text(((w + 10 - tw) / 2 + dx, (h + 10) / 2 - 18), a["urteil"].upper(), font=f, fill=u_farbe)
            stempel = stempel.rotate(-7, expand=True, resample=Image.NEAREST)
            txt.alpha_composite(stempel, (int(cx - stempel.width / 2), int(cy - stempel.height / 2)))
        elif typ == "punkt":
            d.rectangle((14, 74, 346, 92 + 4 * 46), fill=(0, 0, 0, 185))
            y = 84
            for j in range(idx + 1):
                pt = a["punkte"][j]
                farbe = (255, 255, 255) if j == idx else (150, 150, 150)
                d.rectangle((24, y + 2, 38, y + 16), fill=GELB if j == idx else (110, 100, 60))
                pixel.pixeltext(d, (27, y + 1), str(j + 1), fill=(20, 20, 20), umriss=None, fett=False)
                f = pixel.schrift(16)
                worte, zeilen, z = pt.split(), [], ""
                for wort in worte:
                    probe = (z + " " + wort).strip()
                    if d.textlength(probe, font=f) <= 290:
                        z = probe
                    else:
                        zeilen.append(z)
                        z = wort
                zeilen.append(z)
                for zi, zl in enumerate(zeilen):
                    pixel.pixeltext(d, (46, y + zi * 20), zl, fill=farbe, umriss=None, fett=(j == idx))
                y += len(zeilen) * 20 + 10
            if a.get("norm") and idx == 0:
                d.rectangle((110, 284, 250, 308), fill=GELB)
                f = pixel.schrift(16)
                tw = d.textlength(a["norm"], font=f)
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
