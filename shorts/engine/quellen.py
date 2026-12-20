"""Automatische Bild- und Videoquellen, nur mit Lizenzen für kommerzielle Nutzung.

- Wikimedia Commons: ohne Key, nur CC0 / Public Domain / CC BY (Namensnennung landet in der Beschreibung).
  CC BY-SA wird bewusst ausgelassen (Share-Alike würde das ganze Video betreffen).
- Pexels: mit PEXELS_KEY (kostenlos), Fotos und Videos frei nutzbar.

Alle Downloads werden im Cache-Ordner abgelegt, damit nichts doppelt geladen wird.
"""
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache")
UA = "ShortsNetzwerk/1.0 (https://github.com/Clipgang/clipgang-tracker; automatisierte Shorts)"


def _lizenz_ok(lizenz):
    """Nur CC0, Public Domain oder CC BY (ohne SA/NC/ND)."""
    l = lizenz.lower()
    if any(x in l for x in ("sa", "nc", "nd")):
        return False
    return "cc0" in l or "public domain" in l or l.startswith("pd") or bool(re.match(r"cc[ -]by[ -]\d", l))


def _get(url, headers=None, versuche=3):
    h = {"User-Agent": UA}
    h.update(headers or {})
    for i in range(versuche):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
                return r.read()
        except Exception:
            if i == versuche - 1:
                raise
            time.sleep(2 * (i + 1))   # höflich warten statt hämmern


def _lade(url, endung, headers=None):
    os.makedirs(CACHE, exist_ok=True)
    pfad = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest()[:16] + endung)
    if not os.path.exists(pfad):
        with open(pfad, "wb") as f:
            f.write(_get(url, headers))
    return pfad


def commons_bild(suche, min_breite=900, quer_ok=True):
    """Bestes frei lizenziertes Foto zur Suche. Gibt (pfad, nachweis) oder (None, None)."""
    params = {
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
        "gsrsearch": f"{suche} filetype:bitmap", "gsrlimit": "30", "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "1400",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    daten = json.loads(_get(url))
    kandidaten = []
    for seite in (daten.get("query", {}).get("pages", {}) or {}).values():
        info = (seite.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        lizenz = meta.get("LicenseShortName", {}).get("value", "").strip()
        if not _lizenz_ok(lizenz):
            continue
        if info.get("mime") not in ("image/jpeg", "image/png"):
            continue
        b, h = info.get("width", 0), info.get("height", 0)
        if b < min_breite:
            continue
        # Titel muss zur Suche passen (sonst kommen Gemälde, Festwagen usw.)
        titel = seite["title"].lower()
        worte = [w for w in suche.lower().split() if len(w) > 2]
        treffer = sum(1 for w in worte if w in titel)
        if treffer < min(2, len(worte)):
            continue
        autor = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "unbekannt")).strip()
        nachweis = f"{seite['title'].replace('File:', '')} – {autor} – {lizenz} (Wikimedia Commons)"
        # Hochformat oder großes Querformat bevorzugen, Suchrang beachten
        punkte = (h / max(1, b)) + min(b, 3000) / 3000 - seite.get("index", 0) * 0.03
        kandidaten.append((punkte, info.get("thumburl") or info["url"], nachweis))
    if not kandidaten:
        return None, None
    kandidaten.sort(reverse=True)
    _, bild_url, nachweis = kandidaten[0]
    return _lade(bild_url, ".jpg"), nachweis


def pexels_bild(suche, quer=False):
    key = os.environ.get("PEXELS_KEY")
    if not key:
        return None, None
    url = "https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
        {"query": suche, "orientation": "landscape" if quer else "portrait", "per_page": 5, "locale": "de-DE"})
    daten = json.loads(_get(url, {"Authorization": key}))
    fotos = daten.get("photos") or []
    if not fotos:
        return None, None
    f = fotos[0]
    return _lade(f["src"]["large"] if quer else f["src"]["portrait"], ".jpg"), f"Foto: {f['photographer']} (Pexels)"


def bild(suche, quer=False):
    """Erst Pexels (wenn Key da), sonst Commons. Gibt (pfad, nachweis)."""
    for quelle in (pexels_bild, commons_bild):
        try:
            pfad, nachweis = quelle(suche, quer) if quelle is pexels_bild else quelle(suche)
            if pfad:
                return pfad, nachweis
        except Exception as e:  # Quelle down -> nächste Quelle
            print(f"Quelle {quelle.__name__} fehlgeschlagen für '{suche}': {e}")
    return None, None
