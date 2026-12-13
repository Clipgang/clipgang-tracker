"""Zuschauer-Statistik der Shorts-Kanäle (für Agent 1).

Holt pro verbundenem Kanal Abos/Gesamtaufrufe und pro hochgeladenem Video Aufrufe, Likes, Kommentare
(YouTube Data API, kostet je Abruf nur wenige Einheiten). Schreibt:
- shorts/statistik/<kanal>.json  : Verlauf (ein Eintrag pro Tag) mit Kanal- und Videozahlen
- shorts/statistik/uebersicht.md : lesbare Tabelle mit dem neuesten Stand
"""
import datetime as dt
import json
import os
import statistics
import urllib.parse
import urllib.request

KANAELE = ["quizgang", "jura", "gehaltscheck", "gymfakten", "kochen"]
ORDNER = "shorts/statistik"


def token(kanal, projekt):
    pre = "YT_SHORTS_" if projekt == "S1" else "YT_SHORTS2_"
    refresh = os.environ.get(f"YT_REFRESH_{kanal.upper()}")
    cid, sec = os.environ.get(pre + "CLIENT_ID"), os.environ.get(pre + "CLIENT_SECRET")
    if not (refresh and cid and sec):
        return None
    body = urllib.parse.urlencode({"client_id": cid, "client_secret": sec, "refresh_token": refresh,
                                   "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=body))["access_token"]


def api(tok, pfad, **p):
    url = "https://www.googleapis.com/youtube/v3/" + pfad + "?" + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok})
    return json.load(urllib.request.urlopen(req))


def main():
    einst = json.load(open("shorts/einstellungen.json"))["upload"]
    jetzt = dt.datetime.now(dt.timezone.utc)
    heute = jetzt.date().isoformat()
    os.makedirs(ORDNER, exist_ok=True)
    zeilen = [f"# Statistik Shorts-Kanäle (Stand {jetzt:%d.%m.%Y %H:%M} UTC)", "",
              "Aufrufe = YouTube-Aufrufe laut Data API. Median nur über Videos, die älter als 72 Stunden sind.", ""]
    for kanal in KANAELE:
        try:
            tok = token(kanal, einst.get(kanal, {}).get("projekt", "S1"))
        except Exception as e:  # noqa: BLE001
            zeilen += [f"## {kanal}", f"Anmeldung fehlgeschlagen: {e}", ""]
            continue
        if not tok:
            continue
        ch = api(tok, "channels", part="snippet,statistics", mine="true")["items"][0]
        protokoll = f"shorts/hochgeladen/{kanal}.json"
        hoch = json.load(open(protokoll)) if os.path.exists(protokoll) else {}
        ids = {v["video"]: (k, v) for k, v in hoch.items() if v.get("video")}
        videos = []
        liste = list(ids)
        for i in range(0, len(liste), 50):
            for it in api(tok, "videos", part="statistics,status", id=",".join(liste[i:i + 50])).get("items", []):
                auftrag, v = ids[it["id"]]
                s = it.get("statistics", {})
                slot = dt.datetime.fromisoformat(v["slot"])
                videos.append({"video": it["id"], "auftrag": auftrag, "titel": v.get("titel", ""), "slot": v["slot"],
                               "status": it.get("status", {}).get("privacyStatus"),
                               "alter_h": round((jetzt - slot).total_seconds() / 3600, 1),
                               "aufrufe": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                               "kommentare": int(s.get("commentCount", 0))})
        cs = ch["statistics"]
        stand = {"datum": heute, "abos": int(cs.get("subscriberCount", 0)), "aufrufe": int(cs.get("viewCount", 0)),
                 "videos": videos}
        pfad = f"{ORDNER}/{kanal}.json"
        verlauf = json.load(open(pfad)) if os.path.exists(pfad) else []
        verlauf = [x for x in verlauf if x["datum"] != heute] + [stand]
        json.dump(verlauf, open(pfad, "w"), ensure_ascii=False, indent=1)

        alt = [v for v in videos if v["alter_h"] >= 72 and v["status"] == "public"]
        live = [v for v in videos if v["alter_h"] >= 0 and v["status"] == "public"]
        med = statistics.median([v["aufrufe"] for v in alt]) if alt else None
        vorher = verlauf[-8] if len(verlauf) >= 8 else verlauf[0]
        zeilen += [f"## {ch['snippet']['title']} ({kanal})",
                   f"- Abos: {stand['abos']} (vor 7 Tagen bzw. Start: {vorher['abos']})",
                   f"- Aufrufe gesamt: {stand['aufrufe']} | Videos live: {len(live)} | "
                   f"Median-Aufrufe (älter 72 h): {med if med is not None else 'noch keine'}", "",
                   "| Aufrufe | Likes | Kommentare | Alter (h) | Titel |", "|---|---|---|---|---|"]
        for v in sorted(live, key=lambda v: -v["aufrufe"]):
            zeilen.append(f"| {v['aufrufe']} | {v['likes']} | {v['kommentare']} | {v['alter_h']:.0f} | {v['titel']} |")
        zeilen.append("")
    open(f"{ORDNER}/uebersicht.md", "w").write("\n".join(zeilen) + "\n")
    print("\n".join(zeilen))


if __name__ == "__main__":
    main()
