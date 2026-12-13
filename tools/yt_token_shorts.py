"""Verbindet einen Shorts-Kanal mit dem Upload auf GitHub. Einmal pro Kanal auf dem Mac ausfuehren.

    python3 yt_token_shorts.py ~/Downloads/client_secret_S1.json quizgang

Kanaele: quizgang, jura, gymfakten (Projekt S1) | gehaltscheck, kochen (Projekt S2)

Es oeffnet sich der Browser: mit dem Clipgang-Google-Konto anmelden und den jeweiligen Shorts-Kanal
auswaehlen. Danach zeigt das Skript drei Werte, die du in GitHub als Secrets eintraegst.
Braucht nur Python, keine Zusatzpakete.
"""

import http.server
import json
import secrets
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser

SCOPE = ("https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl "
         "https://www.googleapis.com/auth/yt-analytics.readonly")  # Upload, Kommentare, Zuschauerbindung


def main():
    if len(sys.argv) < 3:
        sys.exit("Aufruf: python3 yt_token_shorts.py <client_secret-Datei.json> <kanal>")
    kanal = sys.argv[2].lower()
    pre = "YT_SHORTS_" if kanal in ("quizgang", "jura", "gymfakten") else "YT_SHORTS2_"
    cfg = json.load(open(sys.argv[1]))
    cfg = cfg.get("installed") or cfg.get("web") or cfg
    client_id, client_secret = cfg["client_id"], cfg["client_secret"]

    result = {}
    state = secrets.token_urlsafe(16)

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get("state", [""])[0] == state and "code" in q:
                result["code"] = q["code"][0]
                msg = "Fertig! Du kannst dieses Fenster schliessen und zurueck ins Terminal."
            else:
                result["error"] = q.get("error", ["unbekannt"])[0]
                msg = "Das hat nicht geklappt: " + result["error"]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"<h2 style='font-family:sans-serif'>{msg}</h2>".encode())

        def log_message(self, *a):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    redirect = f"http://127.0.0.1:{server.server_port}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": client_id, "redirect_uri": redirect, "response_type": "code",
        "scope": SCOPE, "access_type": "offline", "prompt": "consent select_account",
        "state": state,
    })
    print(f"\nIm Browser: mit deinem Google-Konto anmelden und den Kanal fuer '{kanal}' waehlen.")
    print("Kommt 'Google hat diese App nicht ueberprueft': auf 'Erweitert' -> 'Zu ... wechseln'.\n")
    webbrowser.open(url)
    t = threading.Thread(target=server.handle_request)
    t.start()
    t.join(timeout=600)
    if "code" not in result:
        sys.exit(f"Keine Freigabe erhalten ({result.get('error', 'Zeit abgelaufen')}).")

    body = urllib.parse.urlencode({
        "code": result["code"], "client_id": client_id, "client_secret": client_secret,
        "redirect_uri": redirect, "grant_type": "authorization_code",
    }).encode()
    tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=body))
    if "refresh_token" not in tok:
        sys.exit("Google hat keinen dauerhaften Schluessel geliefert. Bitte nochmal ausfuehren.")

    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                                 headers={"Authorization": f"Bearer {tok['access_token']}"})
    items = json.load(urllib.request.urlopen(req)).get("items", [])
    name = items[0]["snippet"]["title"] if items else "(kein Kanal gefunden)"
    print(f"Verbundener Kanal: {name}")
    if "clipgang" in name.lower():
        sys.exit("\nACHTUNG: Das ist der Clipgang-Kanal, nicht der Shorts-Kanal. Nichts eintragen, Skript "
                 "nochmal starten und im Browser den richtigen Shorts-Kanal auswaehlen.")

    print("\nJetzt in GitHub eintragen: Repository -> Settings -> Secrets and variables -> Actions")
    print("-> 'New repository secret':\n")
    print(f"  Name: YT_REFRESH_{kanal.upper()}\n  Wert: {tok['refresh_token']}\n")
    print("Nur beim ersten Kanal dieses Projekts zusaetzlich:\n")
    print(f"  Name: {pre}CLIENT_ID\n  Wert: {client_id}\n")
    print(f"  Name: {pre}CLIENT_SECRET\n  Wert: {client_secret}\n")
    print("Diese Werte nirgendwo sonst teilen, auch nicht im Chat.")
    try:   # Mac: Refresh-Token direkt in die Zwischenablage legen
        import subprocess
        subprocess.run(["pbcopy"], input=tok["refresh_token"].encode(), check=True)
        print(f"\n>>> Der Wert fuer YT_REFRESH_{kanal.upper()} ist jetzt in deiner Zwischenablage.")
        print(">>> In GitHub einfach ins Feld klicken und Cmd + V druecken.\n")
    except Exception:
        pass


if __name__ == "__main__":
    main()
