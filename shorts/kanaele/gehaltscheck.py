"""Lohn LOGIK (gehaltscheck): 3D-Miniaturstadt im Knet-/Clay-Look mit fester Stimme (Stil-Entscheidung 14.12.2026).

Gleiche Szenen wie bisher (auftrag["szenen"], nacheinander):
  hook   großer Einstiegstext auf cremefarbenem Knet-Schild
  zahl   Zahl zählt hoch, daneben wächst ein Münzturm (Lohn-Leiter)
  balken Lohn-Leiter: mehrere Münztürme wachsen nacheinander, Werte auf Schildern
  text   große Aussage (mit "unter" und "hervor")
  ende   Frage an die Community
Neu: "sprechen" je Szene (feste Stimme shorts/assets/stimmen/gehaltscheck.wav, Variante A). Fehlt "sprechen",
wird der Sprechtext aus den Texten/Zahlen der Szene gebildet (Zahlen ausgeschrieben, Fakten unverändert).
Optional "umgebung": stadt|land|kueste|berge|industrie (sonst aus dem Thema erraten).
Kulissen, Figuren und Münzen sind einmalig mit three.js vorgerendert (shorts/branding/lohn3d/, Ergebnis
shorts/assets/lohn/). Bewegung im Stop-Motion-Takt (12 fps bei 30 fps Video), kleine Squash-and-Stretch-Wackler.
Fällt etwas aus, rendert der alte Renderer (gehaltscheck_alt.py) – der Kanal fällt nie aus.

Aufruf: python -m shorts.kanaele.gehaltscheck auftrag.json ausgabe.mp4 [stimme]
"""
import json
import math
import os
import re
import sys
import tempfile
import zlib

from PIL import Image, ImageDraw, ImageFilter

from shorts.engine import audio
from shorts.engine.video import B, FPS, H, Render, clamp, ease_out_back, ease_out_cubic, font, hex2rgb

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "lohn")
CREME, CREME_RAND = (250, 240, 218), (226, 208, 178)
TINTE, GRUEN = (58, 48, 40), (46, 160, 90)
UMGEBUNGEN = ["stadt", "land", "kueste", "berge", "industrie"]
STOP = 12                       # Stop-Motion-Takt für Bewegungen
BASIS = 1100                    # Boden der Münztürme und der Figur (darunter Namen, Untertitel, Quelle)

_STICHWORTE = {
    "land": ["landwirt", "bauer", "gärtner", "gaertner", "förster", "tierpfleg", "winzer", "agrar"],
    "kueste": ["fischer", "hafen", "schiff", "kapitän", "kapitaen", "küste", "seemann", "lotse", "werft"],
    "berge": ["berg", "ski", "alm", "seilbahn", "förster", "hütte"],
    "industrie": ["industrie", "metall", "elektr", "chemie", "fabrik", "mechatron", "schweiß", "tarif",
                  "lager", "logistik", "kfz", "produktion", "ig metall"],
    "stadt": ["pflege", "büro", "buero", "bank", "verkauf", "einzelhandel", "lehrer", "arzt", "pilot",
              "informatik", "polizei", "friseur", "koch", "kita", "erzieher"],
}


def euro(x, einheit="€", nachkomma=0):
    """Zahl deutsch formatiert: 1.234 € oder 3,5 %."""
    txt = f"{x:,.{nachkomma}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"{txt} {einheit}" if einheit else txt


def _fmt(s, x):
    return euro(x, s.get("einheit", "€"), int(s.get("nachkomma", 0)))


# ---------------------------------------------------------------------------------------------------
# Sprechtext: aus den Szenen gebildet, Zahlen ausgeschrieben (sprechtext_pruefen verlangt: keine Ziffern/Zeichen)
# ---------------------------------------------------------------------------------------------------
_ERSETZEN = [("÷", " geteilt durch "), ("≈", " ungefähr "), ("×", " mal "), ("Std.", "Stunden"),
             ("Mio.", "Millionen"), ("Mrd.", "Milliarden"), ("ca.", "circa"), ("z. B.", "zum Beispiel"),
             ("bzw.", "beziehungsweise"), ("usw.", "und so weiter"), ("vs.", "gegen"), ("Abs.", "Absatz"),
             ("Nr.", "Nummer"), ("§§", "Paragrafen "), ("§", "Paragraf "), ("SGB", "Sozialgesetzbuch"),
             ("EStG", "Einkommensteuergesetz"), ("&", " und "), ("=", " gleich "), ("+", " plus "),
             ("€", " Euro"), ("%", " Prozent"), ("/", " pro "), ("(", ", "), (")", ", "), ("#", ""),
             ('"', ""), ("„", ""), ("“", ""), ("”", ""), ("–", ","), ("—", ","), ("…", "."), ("→", ", ")]


def _wort(n):
    from num2words import num2words
    return num2words(int(n), lang="de")


def zahlen_sprechen(text):
    text = re.sub(r"(\d)\s?h\b", r"\1 Stunden", text)
    # Beträge mit Cent: 14,60 € -> vierzehn Euro sechzig
    text = re.sub(r"(\d{1,3}(?:\.\d{3})+|\d+),(\d{2})\s?€",
                  lambda m: f"{_wort(m.group(1).replace('.', ''))} Euro" + (
                      f" {_wort(m.group(2))}" if int(m.group(2)) else ""), text)
    # Dezimalzahlen: 3,5 -> drei Komma fünf
    text = re.sub(r"(\d{1,3}(?:\.\d{3})+|\d+),(\d+)",
                  lambda m: f"{_wort(m.group(1).replace('.', ''))} Komma " + " ".join(_wort(c) for c in m.group(2)),
                  text)
    # Ganze Zahlen (mit Tausenderpunkt)
    text = re.sub(r"\d{1,3}(?:\.\d{3})+|\d+", lambda m: _wort(m.group(0).replace(".", "")), text)
    for a, b in _ERSETZEN:
        text = text.replace(a, b)
    text = re.sub(r"\s+([,.!?:])", r"\1", text)
    text = re.sub(r",\s*([,.!?:])", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip(" ,")
    # Satzanfänge groß
    return re.sub(r"(^|[.!?]\s+)([a-zäöü])", lambda m: m.group(1) + m.group(2).upper(), text)


def _satz(t):
    t = t.strip()
    return t if not t or t[-1] in ".!?:" else t + "."


def sprechtexte(auftrag, anzeige=False):
    """Sprechtexte je Szene. anzeige=True: dieselben Sätze mit Ziffern (für die Untertitel)."""
    out = []
    for s in auftrag["szenen"]:
        if s.get("sprechen"):
            out.append(s["sprechen"])
            continue
        wandeln = (lambda x: re.sub(r"\s+", " ", x).strip()) if anzeige else zahlen_sprechen
        typ = s["typ"]
        if typ in ("hook", "text"):
            teile = [_satz(s.get("text", "")), _satz(s.get("unter", "")), _satz(s.get("hervor", ""))]
        elif typ == "zahl":
            teile = [s.get("frage") or s.get("label", "").capitalize(), _satz(_fmt(s, s["wert"])), _satz(s.get("unter", ""))]
        elif typ == "balken":
            teile = [_satz(s.get("titel", ""))] + [_satz(f"{v['name']}: {_fmt(s, v['wert'])}") for v in s["werte"]]
            if s.get("fuss"):
                teile[-1] = teile[-1].rstrip(".") + f", {s['fuss']}."
        elif typ == "ende":
            teile = [_satz(s.get("text", "")), _satz(s.get("unter", "Schreib's in die Kommentare"))]
        else:
            teile = []
        out.append(wandeln(" ".join(t for t in teile if t)))
    return out


# ---------------------------------------------------------------------------------------------------
# Bausteine
# ---------------------------------------------------------------------------------------------------
_BILD = {}


def _bild(name):
    if name not in _BILD:
        _BILD[name] = Image.open(os.path.join(ASSETS, name)).convert("RGBA")
    return _BILD[name]


def umgebung(auftrag):
    if auftrag.get("umgebung") in UMGEBUNGEN:
        return auftrag["umgebung"]
    text = json.dumps(auftrag.get("szenen", []), ensure_ascii=False).lower()
    for u, worte in _STICHWORTE.items():
        if any(re.search(r"\b" + re.escape(w), text) for w in worte):
            return u
    return UMGEBUNGEN[zlib.crc32(text.encode()) % len(UMGEBUNGEN)]


def _stop(t):
    return math.floor(t * STOP) / STOP


_SCHILDER = {}


def schild(text, f, max_b=860, fill=TINTE, pad=(40, 26), zeilen_abstand=10, rand_farbe=CREME_RAND,
           grund=CREME, glanz=(255, 250, 238)):
    key = (text, id(f), max_b, fill, pad, rand_farbe, grund)
    if key not in _SCHILDER:
        if len(_SCHILDER) > 400:
            _SCHILDER.clear()
        _SCHILDER[key] = _schild(text, f, max_b, fill, pad, zeilen_abstand, rand_farbe, grund, glanz)
    return _SCHILDER[key]


def _schild(text, f, max_b, fill, pad, zeilen_abstand, rand_farbe, grund, glanz):
    """Cremefarbenes Knet-Schild mit weichem Schatten; Text umbrochen. Gibt RGBA-Bild zurück."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    zeilen, z = [], ""
    for w in text.split():
        t = (z + " " + w).strip()
        if d0.textlength(t, font=f) > max_b - 2 * pad[0] and z:
            zeilen.append(z)
            z = w
        else:
            z = t
    zeilen.append(z)
    asc, desc = f.getmetrics()
    zh = asc + desc
    bw = int(max(d0.textlength(z, font=f) for z in zeilen) + 2 * pad[0])
    bh = int(len(zeilen) * zh + (len(zeilen) - 1) * zeilen_abstand + 2 * pad[1])
    s = 26
    img = Image.new("RGBA", (bw + 2 * s, bh + 2 * s + 12), (0, 0, 0, 0))
    schatten = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(schatten).rounded_rectangle((s + 4, s + 14, s + bw + 4, s + bh + 14), radius=34, fill=(70, 40, 20, 90))
    img.alpha_composite(schatten.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((s, s + 6, s + bw, s + bh + 6), radius=34, fill=rand_farbe)       # Knet-Kante
    d.rounded_rectangle((s, s, s + bw, s + bh), radius=34, fill=grund)
    d.rounded_rectangle((s + 10, s + 8, s + bw - 10, s + 22), radius=8, fill=glanz)  # Glanz
    y = s + pad[1]
    for z in zeilen:
        w = d.textlength(z, font=f)
        d.text((s + (bw - w) / 2, y), z, font=f, fill=fill)
        y += zh + zeilen_abstand
    return img


def einsetzen(img, ebene, cx, cy, skala=1.0, sx=1.0, sy=1.0):
    """Mittig einsetzen, mit Squash-and-Stretch (sx, sy)."""
    w, h = max(1, int(ebene.width * skala * sx)), max(1, int(ebene.height * skala * sy))
    if (w, h) != ebene.size:
        ebene = ebene.resize((w, h), Image.BILINEAR)
    img.alpha_composite(ebene, (int(cx - w / 2), int(cy - h / 2)))


def plopp(lt, dauer=0.42):
    """Erscheinen wie Knete: überschwingen, dann leicht wackeln (im Stop-Motion-Takt)."""
    t = _stop(lt)
    if t <= 0:
        return 0.0, 1.0, 1.0
    p = ease_out_back(clamp(t / dauer), 2.2)
    w = math.sin(t * 9) * math.exp(-t * 3) * 0.06
    return max(0.01, p), 1 + w, 1 - w


def muenzturm(img, x, basis_y, n_ziel, p, gruen=False, breite=150):
    """Münzturm (Lohn-Leiter): Münzen fallen nacheinander auf den Stapel. p = Fortschritt 0..1."""
    m = _bild("muenze_gruen.png" if gruen else "muenze_gold.png")
    mh = int(m.height * breite / m.width)
    m = m.resize((breite, mh), Image.BILINEAR)
    schritt = int(mh * 0.36)
    k = p * n_ziel
    voll = int(k)
    for i in range(voll):
        img.alpha_composite(m, (int(x - breite / 2), int(basis_y - mh - i * schritt)))
    if voll < n_ziel and k - voll > 0:
        f = k - voll                                 # fallende Münze
        y = basis_y - mh - voll * schritt - (1 - ease_out_cubic(f)) * 90
        img.alpha_composite(m, (int(x - breite / 2), int(y)))
    return basis_y - mh - max(0, voll) * schritt     # Oberkante


_MZ = {}


def _muenz_sound(spur, zeit):
    try:
        k = audio.sfx("muenzen")
        if k:
            spur.setze(max(0.0, zeit - k[1]), k[0], 0.55)
    except Exception:
        pass


def _muenzregen(img, dt, x0, y0, seed):
    """Goldmünzen platzen aus dem Wert heraus und fallen (Dopamin-Moment bei der Auflösung)."""
    if dt < 0 or dt > 1.6:
        return
    if "m" not in _MZ:
        mg = _bild("muenze_gold.png")
        _MZ["m"] = [mg.resize((g, int(g * mg.height / mg.width)), Image.BILINEAR) for g in (54, 70, 86)]
    import random
    r = random.Random(seed)
    for _ in range(18):                           # Münzregen an den Seiten, verdeckt keine Zahlen
        x = r.uniform(30, 250) if r.random() < 0.5 else r.uniform(830, 1050)
        y = -100 - r.uniform(0, 500) + r.uniform(1300, 1800) * dt + 600 * dt * dt
        m = _MZ["m"][r.randrange(3)]
        if -150 < y < H:
            img.alpha_composite(m, (int(x - m.width / 2), int(y - m.height / 2)))


def render_neu(auftrag, ausgabe, variante=None):
    from shorts.engine import stimme
    szenen = auftrag["szenen"]
    texte = sprechtexte(auftrag)
    anzeige = sprechtexte(auftrag, anzeige=True)
    stimmen = stimme.fuer_szenen(texte, variante or auftrag.get("stimme", "keine"), "gehaltscheck")
    dauern = [max(s["dauer"], (len(st) / audio.SR + 0.55) if st is not None else 0) for s, st in zip(szenen, stimmen)]
    dauer = sum(dauern)
    u = umgebung(auftrag)
    kulisse = _bild(f"kulisse_{u}.png").convert("RGB")
    figur = _bild(f"figur_{zlib.crc32(json.dumps(szenen).encode()) % 4}.png")
    figur = figur.resize((int(figur.width * 330 / figur.height), 330), Image.BILINEAR)
    quelle = auftrag.get("quelle", "")

    # ---- Audio planen ----
    spur = audio.Spur(dauer)
    starts, t0 = [], 0.0
    knall = []                                   # (zeit, x, y): Münz-Explosion + kurzer Wackler
    for s, dd, st, txt in zip(szenen, dauern, stimmen, anzeige):
        starts.append(t0)
        typ = s["typ"]
        if st is not None:
            spur.stimme(t0 + 0.15, st, txt)
        if typ in ("hook", "text", "ende"):
            spur.setze(t0 + 0.03, audio.pop(), 1.0)
        elif typ == "zahl":
            spur.setze(t0 + 0.03, audio.pop(), 0.8)
            spur.setze(t0 + 0.5, audio.zaehlen(1.2), 0.8)
            spur.setze(t0 + 1.7, audio.kaching(), 0.9)
            _muenz_sound(spur, t0 + 1.75)
            knall.append((t0 + 1.7, B / 2 + 40, 655))
        elif typ == "balken":
            for i in range(len(s["werte"])):
                tb = t0 + 0.4 + i * s.get("abstand", 2.4)
                spur.setze(tb, audio.zaehlen(1.0, 400 + i * 200, 1200 + i * 300), 0.7)
                spur.setze(tb + 1.0, audio.kaching(), 0.75)
                if i == len(s["werte"]) - 1:
                    _muenz_sound(spur, tb + 1.05)
                    knall.append((tb + 1.0, B / 2, 700))
        if t0 > 0:
            spur.setze(t0 - 0.28, audio.whoosh(), 0.7)
        t0 += dd

    global _LAUF
    r = _LAUF = Render(ausgabe, dauer)
    r.untertitel(True)
    marke = schild("LOHN LOGIK", font("black", 40), fill=GRUEN, pad=(30, 14))
    q_schild = schild(quelle, font("bold", 26), max_b=900, fill=(110, 95, 80), pad=(22, 10)) if quelle else None
    bg_cache = {}
    lo = auftrag.get("loops") or {}
    chip_s = schild(lo["chip"], font("black", 34), max_b=860, fill=(60, 40, 10), rand_farbe=(200, 150, 30),
                    grund=(255, 214, 90), glanz=(255, 236, 160), pad=(26, 12)) if lo.get("chip") else None
    bis = lo.get("chip_bis")
    if isinstance(bis, int) and 0 <= bis < len(starts):
        chip_bis = starts[bis]
    else:
        letzte = [i for i, sz in enumerate(szenen) if sz["typ"] in ("zahl", "balken")]
        chip_bis = starts[letzte[-1]] + 1.7 if letzte else dauer - 3
    teaser_s = schild(auftrag["teaser"], font("black", 36), max_b=880, fill=(60, 40, 10), rand_farbe=(200, 150, 30),
                      grund=(255, 214, 90), glanz=(255, 236, 160), pad=(26, 12)) if auftrag.get("teaser") else None
    for fi in range(int(dauer * FPS)):
        t = fi / FPS
        idx = max(i for i, st in enumerate(starts) if st <= t)
        s, lt, typ = szenen[idx], t - starts[idx], szenen[idx]["typ"]
        # Kulisse: langsame Kamerafahrt im Stop-Motion-Takt (Miniatur-Diorama)
        ts = _stop(t)
        if ts not in bg_cache:
            bg_cache.clear()
            z = 1.0 + 0.06 * ts / max(1.0, dauer)
            w, h = B / z, H / z
            cx = min(max(B / 2 + 20 * math.sin(ts * 0.35), w / 2), B - w / 2)
            cy = min(max(H / 2 + 30 * ts / max(1.0, dauer), h / 2), H - h / 2)
            bg_cache[ts] = kulisse.resize((B, H), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
        img = bg_cache[ts].convert("RGBA")
        einsetzen(img, marke, B / 2, 190)

        # Figur auf dem Platz: atmet/wippt (Squash-and-Stretch), hüpft bei jedem Szenenwechsel
        hopp = max(0.0, math.sin(clamp(_stop(lt) / 0.5) * math.pi)) * 40 if lt < 0.5 else 0
        atem = math.sin(ts * 4.2) * 0.025
        fx = 170 if typ in ("balken", "zahl") else 220
        einsetzen(img, figur, fx, BASIS + 5 - figur.height / 2 - hopp, 1.0, 1 - atem, 1 + atem)

        if typ in ("hook", "text", "ende"):
            groesse = s.get("groesse", 96) if typ != "ende" else 92
            groesse = min(110, max(64, int(groesse * 0.8)))
            haupt = schild(s.get("text", ""), font("black", groesse), max_b=900)
            sk, sx, sy = plopp(lt)
            einsetzen(img, haupt, B / 2, 560, sk, sx, sy)
            unter = s.get("unter") if typ != "ende" else s.get("unter", "Schreib's in die Kommentare")
            if unter and lt > 0.35:
                us = schild(unter, font("bold", 44), max_b=820, fill=(90, 75, 60), pad=(30, 16))
                sk2, sx2, sy2 = plopp(lt - 0.35)
                einsetzen(img, us, B / 2, 560 + haupt.height / 2 + 70, sk2, sx2, sy2)
            if s.get("hervor") and lt > 0.7:
                gruen = schild(s["hervor"], font("black", 54), max_b=860, fill=(255, 255, 255),
                               rand_farbe=(30, 120, 66), grund=(60, 180, 100), glanz=(120, 210, 150))
                sk3, sx3, sy3 = plopp(lt - 0.7)
                einsetzen(img, gruen, B / 2 + 60, 1120, sk3, sx3, sy3)
            if typ == "ende":                       # Münzregen als Belohnung am Ende
                for k in range(6):
                    tk = _stop(lt) - 0.15 * k
                    if tk > 0:
                        x = 360 + (k * 97) % 420
                        y = min(1180, 860 + tk * 900)
                        mg = _bild("muenze_gold.png")
                        img.alpha_composite(mg.resize((90, int(90 * mg.height / mg.width))), (int(x), int(y)))

        elif typ == "zahl":
            lab = schild(s.get("label", ""), font("black", 38), fill=GRUEN, pad=(26, 12))
            einsetzen(img, lab, B / 2, 330, *plopp(lt))
            if s.get("frage"):
                fr = schild(s["frage"], font("black", 54), max_b=900)
                einsetzen(img, fr, B / 2, 460, *plopp(lt - 0.15))
            p = ease_out_cubic(clamp((_stop(lt) - 0.5) / 1.2))
            oben = muenzturm(img, 600, BASIS, 9, p, gruen=True, breite=170)
            wert = s["wert"] * p
            ws = schild(_fmt(s, wert), font("black", 104), fill=GRUEN, pad=(36, 14))
            puls = 1 + 0.1 * (1 - ease_out_cubic(clamp((lt - 1.7) / 0.3))) if lt > 1.7 else 1
            einsetzen(img, ws, B / 2 + 40, 655, puls if lt > 0.4 else 0.01)
            if s.get("unter") and lt > 1.8:
                us = schild(s["unter"], font("bold", 42), fill=(90, 75, 60), pad=(26, 12))
                einsetzen(img, us, B / 2 + 40, BASIS + 60, *plopp(lt - 1.8))

        elif typ == "balken":
            ts_ = schild(s.get("titel", ""), font("black", 58), max_b=900)
            einsetzen(img, ts_, B / 2, 400, *plopp(lt))
            werte = s["werte"]
            n = len(werte)
            maxw = max(v["wert"] for v in werte) or 1
            ab = s.get("abstand", 2.4)
            links, rechts = 380 if n <= 3 else 330, 900
            for i, v in enumerate(werte):
                x = links + (rechts - links) * (i / max(1, n - 1) if n > 1 else 0.5)
                tb = _stop(lt) - 0.4 - i * ab
                farbe = hex2rgb(v.get("farbe", "#eab308"))
                gruen = farbe[1] > farbe[0] + 40 and farbe[1] > farbe[2]
                n_m = max(2, round(3 + 13 * v["wert"] / maxw))
                p = ease_out_cubic(clamp(tb / 1.0)) if tb > 0 else 0
                br = 150 if n <= 3 else 118
                oben = muenzturm(img, x, BASIS, n_m, p, gruen=gruen, breite=br)
                spalte = (rechts - links) / max(1, n - 1) if n > 1 else 400
                ns = schild(str(v["name"]), font("black", 28 if n <= 3 else 24), max_b=int(spalte) - 6,
                            pad=(12, 6), zeilen_abstand=2)
                einsetzen(img, ns, x, BASIS + 18 + ns.height / 2)
                if tb > 0:
                    vs = schild(_fmt(s, v["wert"] * p), font("black", 46 if n <= 3 else 36),
                                fill=GRUEN if gruen else TINTE, pad=(18, 10))
                    einsetzen(img, vs, x, oben - 50, plopp(tb)[0])
            if s.get("fuss") and lt > 0.4 + (n - 1) * ab + 1.2:
                fs = schild(s["fuss"], font("bold", 40), fill=(90, 75, 60), pad=(24, 10))
                einsetzen(img, fs, B / 2, BASIS + 225, *plopp(lt - 0.4 - (n - 1) * ab - 1.2))

        if q_schild is not None:
            einsetzen(img, q_schild, B / 2, 1575, 0.85)
        # Sichtbarer Open Loop oben (bis zur Auflösung) und Teaser aufs nächste Video am Ende
        if chip_s is not None and 0.9 <= t < chip_bis:
            einsetzen(img, chip_s, B / 2, 268, plopp(t - 0.9)[0] * (1 + 0.03 * math.sin(t * 6)))
        if teaser_s is not None and typ == "ende" and lt > 0.8:
            einsetzen(img, teaser_s, B / 2, 330, *plopp(lt - 0.8))
        for tk, kx, ky in knall:
            _muenzregen(img, t - tk, kx, ky, int(tk * 10))
        wack = max((t - tk for tk, _, _ in knall if 0 <= t - tk < 0.3), default=None)
        if wack is not None:
            k = math.exp(-wack * 12)
            img = img.transform(img.size, Image.AFFINE, (1, 0, -14 * k * math.sin(wack * 70), 0, 1,
                                                         -9 * k * math.cos(wack * 55)), Image.BILINEAR)
        r.frame(img)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as w:
        seed = auftrag.get("musik_seed", zlib.crc32(json.dumps(auftrag, sort_keys=True).encode()) % 1000)
        stile = ["house", "minimal", "lofi", "pop"]
        spur.schreibe(w.name, musik_seed=seed, musik_gain=0.26,
                      stil=auftrag.get("musik_stil", stile[seed % len(stile)]))
        r.fertig(w.name)
    with open(ausgabe + ".sprechtext.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(texte))
    return ausgabe


_LAUF = None


def render(auftrag, ausgabe, variante=None):
    if auftrag.get("format") == "lang":              # 16:9, 6-10 Minuten (kanaele/lang.py)
        from shorts.kanaele import lang
        return lang.render(auftrag, ausgabe, variante)
    """Neuer Knet-Renderer; bei einem Fehler automatisch der alte Renderer (Kanal fällt nie aus)."""
    if auftrag.get("renderer") != "alt":
        try:
            return render_neu(auftrag, ausgabe, variante)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print("Knet-Renderer fehlgeschlagen, nutze alten Renderer:", e)
            if _LAUF is not None:                   # halbfertiges Video verwerfen
                try:
                    _LAUF.p.kill()
                    _LAUF.p.wait()
                    os.remove(_LAUF.roh)
                except Exception:
                    pass
    from shorts.kanaele import gehaltscheck_alt
    return gehaltscheck_alt.render(auftrag, ausgabe, variante)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
