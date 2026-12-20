"""Lädt fertige Shorts geplant auf den passenden YouTube-Kanal hoch.

Ablauf (Workflow "Shorts hochladen", pro Kanal):
  - Videos liegen im Branch shorts-lager-<kanal> (dorthin legt "Shorts rendern" sie ab)
  - hochgeladen wird alles, dessen Slot in den nächsten 26 Stunden liegt (verteilt das API-Kontingent)
  - Video wird privat mit publishAt hochgeladen und geht zur Slot-Zeit automatisch online
  - gibt es für die Woche eine freigabe.json (Agent 4), werden nur freigegebene Videos hochgeladen
  - Protokoll: shorts/hochgeladen/<kanal>.json

Zugangsdaten (GitHub-Secrets): YT_SHORTS_CLIENT_ID / YT_SHORTS_CLIENT_SECRET für Projekt "S1",
YT_SHORTS2_CLIENT_ID / YT_SHORTS2_CLIENT_SECRET für "S2", pro Kanal YT_REFRESH_<KANAL>.
Welcher Kanal welches Projekt nutzt und wie er heißt, steht in shorts/einstellungen.json -> upload.

Aufruf: KANAL=<kanal> LAGER=<ordner mit videos> python -m shorts.hochladen [--pruefen]
"""
import glob
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HIER = os.path.dirname(os.path.abspath(__file__))
API = "https://www.googleapis.com/youtube/v3"
BERLIN = ZoneInfo("Europe/Berlin")
FENSTER_STUNDEN = 26


def _token(kanal, projekt):
    pre = "YT_SHORTS_" if projekt == "S1" else "YT_SHORTS2_"
    refresh = os.environ.get(f"YT_REFRESH_{kanal.upper()}")
    cid, sec = os.environ.get(pre + "CLIENT_ID"), os.environ.get(pre + "CLIENT_SECRET")
    if not (refresh and cid and sec):
        print(f"{kanal}: noch nicht verbunden (Secrets fehlen), nichts hochgeladen.")
        sys.exit(0)
    body = urllib.parse.urlencode({"client_id": cid, "client_secret": sec, "refresh_token": refresh,
                                   "grant_type": "refresh_token"}).encode()
    try:
        return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=body))["access_token"]
    except urllib.error.HTTPError as e:
        sys.exit(f"{kanal}: YouTube-Anmeldung fehlgeschlagen ({e.code}): {e.read().decode(errors='replace')[:300]}")


def _call(method, url, tok, data=None, headers=None):
    h = {"Authorization": f"Bearer {tok}"}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    with urllib.request.urlopen(req, timeout=600) as r:
        return r, r.read()


def _kanalname(tok):
    _, raw = _call("GET", f"{API}/channels?part=snippet&mine=true", tok)
    items = json.loads(raw).get("items", [])
    return items[0]["snippet"]["title"] if items else ""


def _upload(tok, pfad, yt, publish_at, ki_stimme):
    status = {"selfDeclaredMadeForKids": False, "containsSyntheticMedia": bool(ki_stimme)}
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    else:
        status["privacyStatus"] = "public"
    meta = {"snippet": {"title": yt["titel"][:100], "description": yt.get("beschreibung", "")[:4900],
                        "tags": [t.lstrip("#") for t in yt.get("tags", [])][:30], "categoryId": "27",
                        "defaultLanguage": "de", "defaultAudioLanguage": "de"},
            "status": status}
    groesse = os.path.getsize(pfad)
    r, _ = _call("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                 tok, json.dumps(meta).encode(),
                 {"Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4",
                  "X-Upload-Content-Length": str(groesse)})
    with open(pfad, "rb") as f:
        _, raw = _call("PUT", r.headers["Location"], tok, f.read(),
                       {"Content-Type": "video/mp4", "Content-Length": str(groesse)})
    return json.loads(raw)["id"]


def _kapitel_ersetzen(beschreibung, kapitel_text):
    """Ersetzt die geschätzten Zeitmarken im Block 'Kapitel:' durch die echten (Zeilen 'm:ss Titel')."""
    import re
    zeilen = beschreibung.split("\n")
    try:
        i = zeilen.index("Kapitel:")
    except ValueError:
        return beschreibung
    j = i + 1
    while j < len(zeilen) and zeilen[j].strip() and (re.match(r"^\d+:\d\d ", zeilen[j]) or zeilen[j].startswith("(Zeitmarken")):
        j += 1
    echte = [z for z in kapitel_text.split("\n") if z.strip()]
    return "\n".join(zeilen[:i + 1] + echte + zeilen[j:])


def _slot(auftrag):
    s = auftrag.get("slot")
    if not s:
        return None
    t = datetime.fromisoformat(s)
    return t.replace(tzinfo=BERLIN) if t.tzinfo is None else t


def _freigegeben(auftrag_key):
    """Gibt es freigabe.json-Dateien, zählt nur, was dort steht. Sonst ist alles freigegeben."""
    listen = glob.glob(os.path.join(HIER, "woche", "*", "freigabe.json"))
    if not listen:
        return True
    for p in listen:
        inhalt = json.load(open(p, encoding="utf-8"))
        eintraege = inhalt if isinstance(inhalt, list) else inhalt.get("videos", [])
        for e in eintraege:
            if auftrag_key in json.dumps(e, ensure_ascii=False):
                return True
    return False


def main():
    kanal, lager = os.environ["KANAL"], os.environ.get("LAGER", "lager")
    pause = os.path.join(HIER, "pause", f"{kanal}.txt")
    if os.path.exists(pause) and "--pruefen" not in sys.argv:   # Notfall-Stopp (siehe shorts/statistik.py)
        print(f"{kanal}: Uploads pausiert: {open(pause, encoding='utf-8').read().strip()}")
        return
    einst = json.load(open(os.path.join(HIER, "einstellungen.json")))["upload"][kanal]
    tok = _token(kanal, einst["projekt"])
    name = _kanalname(tok)
    print(f"{kanal}: verbunden mit YouTube-Kanal '{name}'")
    norm = lambda t: "".join(ch for ch in t.lower() if ch.isalnum())
    erlaubt = einst["kanalname"] if isinstance(einst["kanalname"], list) else [einst["kanalname"]]
    if not any(norm(k) in norm(name) for k in erlaubt):
        sys.exit(f"Abbruch: Zugang gehört zu '{name}', erwartet '{einst['kanalname']}'. Nichts hochgeladen.")
    if "--pruefen" in sys.argv:
        return
    protokoll_pfad = os.path.join(HIER, "hochgeladen", f"{kanal}.json")
    os.makedirs(os.path.dirname(protokoll_pfad), exist_ok=True)
    protokoll = json.load(open(protokoll_pfad)) if os.path.exists(protokoll_pfad) else {}
    gerendert = json.load(open(os.path.join(HIER, "gerendert", f"{kanal}.json")))
    jetzt = datetime.now(timezone.utc)
    max_pro_lauf = einst.get("max_pro_tag", 2) + 1
    hochgeladen = 0
    for key, video in sorted(gerendert.items(), key=lambda kv: kv[0]):
        if key in protokoll or hochgeladen >= max_pro_lauf:
            continue
        pfad_auftrag = os.path.join(HIER, key)
        pfad_video = os.path.join(lager, video)
        if not (os.path.exists(pfad_auftrag) and os.path.exists(pfad_video)):
            continue
        auftrag = json.load(open(pfad_auftrag, encoding="utf-8"))
        slot = _slot(auftrag)
        if not slot or not auftrag.get("youtube") or slot > jetzt + timedelta(hours=FENSTER_STUNDEN):
            continue
        if slot < jetzt - timedelta(hours=6) or not _freigegeben(key):
            continue
        publish_at = (slot.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
                      if slot > jetzt + timedelta(minutes=15) else None)
        ki = bool(auftrag.get("stimme", auftrag["kanal"] in ("kochen", "quizgang")))
        yt = dict(auftrag["youtube"])
        nachweis = pfad_video + ".nachweise.txt"   # Bildnachweise (CC BY verlangt Namensnennung)
        if os.path.exists(nachweis) and open(nachweis, encoding="utf-8").read().strip():
            yt["beschreibung"] = yt.get("beschreibung", "") + "\n\nBilder:\n" + open(nachweis, encoding="utf-8").read().strip()
        kap = pfad_video + ".kapitel.txt"            # lange Videos: echte Kapitel-Zeitmarken aus dem Render
        if auftrag.get("format") == "lang" and os.path.exists(kap):
            yt["beschreibung"] = _kapitel_ersetzen(yt.get("beschreibung", ""), open(kap, encoding="utf-8").read())
        vid = _upload(tok, pfad_video, yt, publish_at, ki)
        thumb = pfad_video + ".thumb.jpg"
        if os.path.exists(thumb):   # eigenes Vorschaubild (für Kanalseite und Suche)
            try:
                with open(thumb, "rb") as f:
                    _call("POST", f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                          tok, f.read(), {"Content-Type": "image/jpeg"})
                print(f"{kanal}: Vorschaubild gesetzt")
            except Exception as e:  # noqa: BLE001
                print(f"{kanal}: Vorschaubild nicht gesetzt ({e})")
        protokoll[key] = {"video": vid, "slot": slot.isoformat(), "titel": auftrag["youtube"]["titel"],
                          "hochgeladen": jetzt.isoformat()}
        hochgeladen += 1
        pfad_url = "watch?v=" if auftrag.get("format") == "lang" else "shorts/"
        print(f"Hochgeladen: https://youtube.com/{pfad_url}{vid} (geplant {slot:%d.%m. %H:%M})")
        json.dump(protokoll, open(protokoll_pfad, "w"), indent=1, ensure_ascii=False)
    print(f"{kanal}: {hochgeladen} Videos hochgeladen")


if __name__ == "__main__":
    main()
