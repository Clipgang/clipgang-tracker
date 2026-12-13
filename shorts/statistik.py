"""Zuschauer-Statistik der Shorts-Kanäle (für Agent 1).

Holt pro verbundenem Kanal Abos/Gesamtaufrufe und pro hochgeladenem Video Aufrufe, Likes, Kommentare
(YouTube Data API, kostet je Abruf nur wenige Einheiten). Schreibt:
- shorts/statistik/<kanal>.json  : Verlauf (ein Eintrag pro Tag) mit Kanal- und Videozahlen
- shorts/statistik/uebersicht.md : lesbare Tabelle mit dem neuesten Stand
- shorts/statistik/warnungen.md  : Probleme (Anmeldung kaputt, Video abgelehnt/entfernt/blockiert)
Notfall-Stopp: Bei abgelehnten oder entfernten Videos wird shorts/pause/<kanal>.txt angelegt, dann lädt
"Shorts hochladen" für diesen Kanal nichts mehr hoch, bis der Notfall-Check (Agent) die Pause aufhebt.
"""
import datetime as dt
import json
import os
import statistics
import urllib.parse
import urllib.request

KANAELE = ["quizgang", "jura", "gehaltscheck", "gymfakten", "kochen"]
ORDNER = "shorts/statistik"


ERSTER_KOMMENTAR = {
    "quizgang": "Wie viele hattest du richtig? Schreib deine Punktzahl 👇",
    "jura": "Legal oder illegal: Was hättest du gedacht? 👇",
    "gymfakten": "Was tut dir am meisten weh? Dazu mache ich die nächste Übung 👇",
    "gehaltscheck": "Was verdienst du in deinem Job: mehr oder weniger als gedacht? 👇",
    "kochen": "Was soll ich als Nächstes günstig kochen? 👇",
}


def auswerten(kanal, name, videos):
    """Vorgerechnete Kennzahlen je Merkmal (Reihe, Titelmuster, Hook, Uhrzeit, Länge, A/B-Test)."""
    basis = [v for v in videos if v["status"] == "public" and v["alter_h"] >= 48 and v["format"] != "lang"]
    out = [f"## {name} ({kanal}), {len(basis)} Shorts", ""]
    if not basis:
        return out + ["Noch keine Daten.", ""]

    def gruppe(titel, schluessel):
        g = {}
        for v in basis:
            k = schluessel(v)
            if k not in (None, ""):
                g.setdefault(k, []).append(v)
        if not g:
            return []
        z = [f"**{titel}**", "", "| Wert | n | Median-Aufrufe | Likes/1k | Kommentare/1k |", "|---|---|---|---|---|"]
        for k, vs in sorted(g.items(), key=lambda kv: -statistics.median([v["aufrufe"] for v in kv[1]])):
            auf = sum(v["aufrufe"] for v in vs) or 1
            z.append(f"| {k} | {len(vs)} | {statistics.median([v['aufrufe'] for v in vs]):.0f} | "
                     f"{1000 * sum(v['likes'] for v in vs) / auf:.1f} | {1000 * sum(v['kommentare'] for v in vs) / auf:.1f} |")
        return z + [""]

    def laenge(v):
        d = v.get("dauer_s")
        return None if not d else ("unter 40 s" if d < 40 else "40–55 s" if d < 55 else "über 55 s")
    out += gruppe("Reihe", lambda v: v["reihe"])
    out += gruppe("Format", lambda v: v["format"])
    out += gruppe("Titelmuster", lambda v: v["titel_muster"] or ("Frage im Titel" if "?" in v["titel"] else "Aussage"))
    out += gruppe("Hook-Art", lambda v: v["hook_art"])
    out += gruppe("Loop-Art", lambda v: v.get("loop_art", ""))
    out += gruppe("Uhrzeit (UTC+1)", lambda v: f"{v['stunde']}:00")
    out += gruppe("Länge", laenge)
    out += gruppe("A/B-Tests (name:variante)", lambda v: v["test"])
    top = sorted(basis, key=lambda v: -v["aufrufe"])
    out += ["**Top 3:** " + " | ".join(f"{v['aufrufe']} – {v['titel']}" for v in top[:3]),
            "**Flop 3:** " + " | ".join(f"{v['aufrufe']} – {v['titel']}" for v in top[-3:]), ""]
    return out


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
    warnungen, hinweise = [], []
    auswertung = [f"# Auswertung für die Agenten (Stand {jetzt:%d.%m.%Y %H:%M} UTC)", "",
                  "Nur öffentliche Videos älter als 48 h. Median-Aufrufe, Likes und Kommentare pro 1.000 Aufrufe, n = Anzahl.",
                  "Gruppen mit n < 3 sind nur Hinweise, keine Belege.", ""]
    for kanal in KANAELE:
        try:
            tok = token(kanal, einst.get(kanal, {}).get("projekt", "S1"))
        except Exception as e:  # noqa: BLE001
            text = e.read().decode(errors="replace")[:200] if hasattr(e, "read") else str(e)
            warnungen.append(f"- **{kanal}: Anmeldung fehlgeschlagen** ({text}). Kanal neu verbinden "
                             f"(tools/yt_token_shorts.py), Bre muss den neuen Token eintragen.")
            continue
        if not tok:
            continue
        try:
            ch = api(tok, "channels", part="snippet,statistics,status", mine="true")["items"][0]
        except Exception as e:  # noqa: BLE001
            warnungen.append(f"- **{kanal}: Kanal nicht abrufbar** ({e}). Möglich: Kanal gesperrt oder Zugang entzogen.")
            continue
        qa_pfad = f"shorts/gerendert/{kanal}.qa.json"
        qa = json.load(open(qa_pfad)) if os.path.exists(qa_pfad) else {}
        protokoll = f"shorts/hochgeladen/{kanal}.json"
        hoch = json.load(open(protokoll)) if os.path.exists(protokoll) else {}
        ids = {v["video"]: (k, v) for k, v in hoch.items() if v.get("video") and not v.get("geloescht")}
        videos = []
        gefunden = set()
        pausieren = []
        liste = list(ids)
        for i in range(0, len(liste), 50):
            for it in api(tok, "videos", part="statistics,status", id=",".join(liste[i:i + 50])).get("items", []):
                auftrag, v = ids[it["id"]]
                gefunden.add(it["id"])
                s = it.get("statistics", {})
                st = it.get("status", {})
                slot = dt.datetime.fromisoformat(v["slot"])
                if st.get("uploadStatus") in ("rejected", "failed", "deleted"):
                    grund = st.get("rejectionReason") or st.get("failureReason") or st.get("uploadStatus")
                    warnungen.append(f"- **{kanal}: Video abgelehnt/gesperrt** ({grund}): {v.get('titel')} "
                                     f"(https://youtube.com/shorts/{it['id']}, {auftrag})")
                    if grund in ("copyright", "claim", "termsOfUse", "inappropriate", "trademark", "legal"):
                        pausieren.append(f"Video {it['id']} abgelehnt ({grund})")
                elif st.get("privacyStatus") == "private" and (jetzt - slot).total_seconds() > 3 * 3600:
                    warnungen.append(f"- {kanal}: Video ist 3 h nach dem Slot noch privat (nicht veröffentlicht?): "
                                     f"{v.get('titel')} (https://youtube.com/shorts/{it['id']})")
                try:
                    adat = json.load(open(os.path.join("shorts", auftrag)))
                except Exception:  # noqa: BLE001
                    adat = {}
                fmt = adat.get("format", "")
                test = adat.get("test") or {}
                videos.append({"video": it["id"], "auftrag": auftrag, "format": fmt, "titel": v.get("titel", ""),
                               "reihe": adat.get("reihe", ""), "titel_muster": adat.get("titel_muster", ""),
                               "hook_art": adat.get("hook_art", ""),
                               "loop_art": (adat.get("loops") or {}).get("art", ""),
                               "test": f"{test.get('name', '')}:{test.get('variante', '')}" if test else "",
                               "stunde": slot.hour, "dauer_s": qa.get(auftrag.replace("auftraege/", "auftraege/"), {}).get("dauer_s"),
                               "kommentar_gesetzt": bool(v.get("kommentar")),
                               "slot": v["slot"],
                               "status": it.get("status", {}).get("privacyStatus"),
                               "alter_h": round((jetzt - slot).total_seconds() / 3600, 1),
                               "aufrufe": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                               "kommentare": int(s.get("commentCount", 0))})
        for vid, (auftrag, v) in ids.items():
            if vid not in gefunden:
                warnungen.append(f"- **{kanal}: Video nicht mehr auf YouTube** (entfernt oder gelöscht): "
                                 f"{v.get('titel')} ({vid}, {auftrag})")
                pausieren.append(f"Video {vid} entfernt")
        if pausieren:
            os.makedirs("shorts/pause", exist_ok=True)
            pfad_p = f"shorts/pause/{kanal}.txt"
            if not os.path.exists(pfad_p):
                open(pfad_p, "w", encoding="utf-8").write(f"{jetzt:%d.%m.%Y %H:%M} UTC: " + "; ".join(pausieren) + "\n")
        cs = ch["statistics"]
        stand = {"datum": heute, "abos": int(cs.get("subscriberCount", 0)), "aufrufe": int(cs.get("viewCount", 0)),
                 "videos": videos}
        pfad = f"{ORDNER}/{kanal}.json"
        verlauf = json.load(open(pfad)) if os.path.exists(pfad) else []
        verlauf = [x for x in verlauf if x["datum"] != heute] + [stand]
        json.dump(verlauf, open(pfad, "w"), ensure_ascii=False, indent=1)

        # Erster Kommentar des Kanals unter jedem öffentlichen Video (bringt Gespräche in Gang)
        for v in videos:
            if v["status"] != "public" or v["kommentar_gesetzt"] or v["alter_h"] < 0:
                continue
            eintrag = hoch[v["auftrag"]]
            try:
                adat = json.load(open(os.path.join("shorts", v["auftrag"])))
            except Exception:  # noqa: BLE001
                adat = {}
            text = adat.get("erster_kommentar") or ERSTER_KOMMENTAR.get(kanal)
            if not text or eintrag.get("kommentar_fehler"):
                continue
            try:
                body = json.dumps({"snippet": {"channelId": ch["id"], "videoId": v["video"],
                                               "topLevelComment": {"snippet": {"textOriginal": text}}}}).encode()
                req = urllib.request.Request("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet",
                                             data=body, method="POST",
                                             headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
                eintrag["kommentar"] = json.load(urllib.request.urlopen(req))["id"]
                v["kommentar_gesetzt"] = True
            except Exception as e:  # noqa: BLE001
                fehler = e.read().decode(errors="replace")[:160] if hasattr(e, "read") else str(e)
                if "insufficient" in fehler.lower() or "scope" in fehler.lower():
                    hinweise.append(f"- {kanal}: erster Kommentar noch nicht möglich (Berechtigung fehlt). "
                                    f"Wird automatisch nachgeholt, sobald der Kanal neu verbunden ist.")
                    break
                eintrag["kommentar_fehler"] = fehler
        json.dump(hoch, open(protokoll, "w"), ensure_ascii=False, indent=1)
        auswertung += auswerten(kanal, ch["snippet"]["title"], videos)

        alt = [v for v in videos if v["alter_h"] >= 72 and v["status"] == "public"]
        live = [v for v in videos if v["alter_h"] >= 0 and v["status"] == "public"]
        med = statistics.median([v["aufrufe"] for v in alt]) if alt else None
        vorher = verlauf[-8] if len(verlauf) >= 8 else verlauf[0]
        zeilen += [f"## {ch['snippet']['title']} ({kanal})",
                   f"- Abos: {stand['abos']} (vor 7 Tagen bzw. Start: {vorher['abos']})",
                   f"- Aufrufe gesamt: {stand['aufrufe']} | Videos live: {len(live)} | "
                   f"Median-Aufrufe (älter 72 h): {med if med is not None else 'noch keine'}", "",
                   "| Aufrufe | Likes | Kommentare | Alter (h) | Titel |", "|---|---|---|---|---|"]
        for v in sorted([v for v in live if v["format"] != "lang"], key=lambda v: -v["aufrufe"]):
            zeilen.append(f"| {v['aufrufe']} | {v['likes']} | {v['kommentare']} | {v['alter_h']:.0f} | {v['titel']} |")
        lang = [v for v in live if v["format"] == "lang"]
        if lang:
            zeilen += ["", "**Lange Videos**", "", "| Aufrufe | Likes | Kommentare | Alter (h) | Titel |", "|---|---|---|---|---|"]
            for v in sorted(lang, key=lambda v: -v["aufrufe"]):
                zeilen.append(f"| {v['aufrufe']} | {v['likes']} | {v['kommentare']} | {v['alter_h']:.0f} | {v['titel']} |")
        zeilen.append("")
    open(f"{ORDNER}/uebersicht.md", "w").write("\n".join(zeilen) + "\n")
    open(f"{ORDNER}/auswertung.md", "w").write("\n".join(auswertung) + "\n")
    w = [f"# Warnungen (Stand {jetzt:%d.%m.%Y %H:%M} UTC)", ""] + (warnungen or ["Keine."])
    if hinweise:
        w += ["", "## Hinweise (kein Notfall)"] + hinweise
    if os.path.isdir("shorts/pause"):
        w += ["", "## Pausierte Kanäle"] + [f"- {f[:-4]}: {open('shorts/pause/' + f).read().strip()}"
                                           for f in sorted(os.listdir("shorts/pause")) if f.endswith(".txt")]
    open(f"{ORDNER}/warnungen.md", "w").write("\n".join(w) + "\n")
    print("\n".join(w))
    print("\n".join(zeilen))


if __name__ == "__main__":
    main()
