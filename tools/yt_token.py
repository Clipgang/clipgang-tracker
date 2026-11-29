"""Verbindet den Clipgang-YouTube-Kanal mit dem Upload auf GitHub. Einmalig auf dem Mac ausfuehren.

    python3 yt_token.py ~/Downloads/client_secret_XXXX.json

Es oeffnet sich der Browser: mit dem Clipgang-Google-Konto anmelden und den Clipgang-Kanal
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

SCOPE = "https://www.googleapis.com/auth/youtube"


def main():
    if len(sys.argv) < 2:
        sys.exit("Aufruf: python3 yt_token.py <heruntergeladene client_secret-Datei.json>")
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
    print("\nIm Browser: mit dem CLIPGANG-Google-Konto anmelden und den Kanal CLIPGANG waehlen.")
    print("Kommt 'Google hat diese App nicht ueberprueft': auf 'Erweitert' -> 'Zu clipgang wechseln'.\n")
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
    if "clipgang" not in name.lower():
        sys.exit("\nACHTUNG: Das ist nicht der Clipgang-Kanal. Nichts eintragen, Skript nochmal starten "
                 "und das Clipgang-Konto bzw. den Clipgang-Kanal auswaehlen.")

    print("\nJetzt in GitHub eintragen: Repository -> Settings -> Secrets and variables -> Actions")
    print("-> 'New repository secret', drei Mal:\n")
    print(f"  Name: YT_CLIENT_ID\n  Wert: {client_id}\n")
    print(f"  Name: YT_CLIENT_SECRET\n  Wert: {client_secret}\n")
    print(f"  Name: YT_REFRESH_TOKEN\n  Wert: {tok['refresh_token']}\n")
    print("Diese Werte nirgendwo sonst teilen, auch nicht im Chat.")


if __name__ == "__main__":
    main()
