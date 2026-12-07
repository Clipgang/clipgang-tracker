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


SZENEN = {"gehweg_parken": _szene_gehweg}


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
            w = int(230 + 120 * (1 - ease_out_cubic(p)))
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
            pixel.pixeltext_mitte(d, 214, "Allgemeine Info, keine Rechtsberatung", fill=(200, 200, 200),
                                  groesse=16, fett=False)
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
