"""Erzeugt die Knet-/Clay-Bausteine für Lohn LOGIK einmalig (nicht pro Video) nach shorts/assets/lohn/.

Braucht three.js (npm install three@0.170.0 in diesem Ordner oder Pfad in THREE_DIR) und Playwright-Chromium.
Ergebnis: kulisse_<umgebung>.png (1080x1920, nachbearbeitet: Sättigung, Bloom, Tilt-Shift),
figur_<v>.png und muenze_<farbe>.png (transparent). Aufruf: python shorts/branding/lohn3d/erzeugen.py
"""
import base64
import functools
import http.server
import os
import shutil
import sys
import threading

from PIL import Image, ImageEnhance, ImageFilter, ImageChops

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "..", "..", "assets", "lohn")
UMGEBUNGEN = ["stadt", "land", "kueste", "berge", "industrie"]


def nachbearbeiten(img):
    img = img.convert("RGB")
    img = ImageEnhance.Color(img).enhance(1.18)                          # Sättigung
    hell = img.convert("L").point(lambda v: 255 if v > 215 else 0)        # Bloom: helle Stellen weich aufhellen
    glow = Image.composite(img, Image.new("RGB", img.size), hell).filter(ImageFilter.GaussianBlur(18))
    img = ImageChops.screen(img, ImageEnhance.Brightness(glow).enhance(0.55))
    unscharf = img.filter(ImageFilter.GaussianBlur(7))                     # Tilt-Shift: oben/unten unscharf
    maske = Image.new("L", img.size, 0)
    w, h = img.size
    for y in range(h):
        m = abs(y - 0.55 * h) / (0.45 * h)
        maske.paste(int(255 * min(1.0, max(0.0, (m - 0.35) / 0.5))), (0, y, w, y + 1))
    return Image.composite(unscharf, img, maske)


def main():
    from playwright.sync_api import sync_playwright
    three = os.environ.get("THREE_DIR", os.path.join(HIER, "node_modules"))
    arbeit = os.path.join(HIER, "_build")
    os.makedirs(arbeit, exist_ok=True)
    shutil.copy(os.path.join(HIER, "kulisse.html"), arbeit)
    if not os.path.exists(os.path.join(arbeit, "node_modules")):
        os.symlink(os.path.abspath(three), os.path.join(arbeit, "node_modules"))
    os.makedirs(ZIEL, exist_ok=True)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8791), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=arbeit))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    auftraege = [(f"modus=kulisse&u={u}", f"kulisse_{u}.png", True) for u in UMGEBUNGEN]
    auftraege += [(f"modus=figur&v={v}", f"figur_{v}.png", False) for v in range(4)]
    auftraege += [(f"modus=muenze&f={f}", f"muenze_{f}.png", False) for f in ("gold", "gruen")]
    if len(sys.argv) > 1:
        auftraege = [a for a in auftraege if any(s in a[1] for s in sys.argv[1:])]
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for query, name, kulisse in auftraege:
            seite = b.new_page(viewport={"width": 1080, "height": 1920})
            seite.on("pageerror", lambda e: print("Seitenfehler:", e))
            seite.goto(f"http://127.0.0.1:8791/kulisse.html?{query}")
            seite.wait_for_function("window.FERTIG === true", timeout=180000)
            daten = seite.evaluate("document.querySelector('canvas').toDataURL('image/png')")
            pfad = os.path.join(ZIEL, name)
            open(pfad, "wb").write(base64.b64decode(daten.split(",")[1]))
            img = Image.open(pfad)
            if kulisse:
                nachbearbeiten(img).save(pfad, optimize=True)
            else:
                img.crop(img.getbbox()).save(pfad, optimize=True)
            print("ok", name)
            seite.close()
        b.close()
    srv.shutdown()
    shutil.rmtree(arbeit, ignore_errors=True)


if __name__ == "__main__":
    main()
