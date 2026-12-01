"""Verbindet das Clipgang-TikTok-Konto mit dem Upload auf GitHub. Einmalig auf dem Mac ausfuehren.

    python3 tt_token.py

Das Skript fragt nach Client Key und Client Secret (aus dem TikTok-Entwicklerportal, App -> Credentials),
oeffnet den Browser zur TikTok-Anmeldung und zeigt danach drei Werte, die du in GitHub als Secrets eintraegst.
Braucht nur Python, keine Zusatzpakete.
"""

import getpass
import http.server
import json
import secrets
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

REDIRECT = "https://clipgang.github.io/clipgang-tracker/callback.html"
SCOPES = "user.info.basic,video.upload,user.info.stats,video.list"


def post(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(),
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit(f"TikTok-Fehler {e.code}: {e.read().decode(errors='replace')}")


def main():
    client_key = input("Client Key: ").strip()
    client_secret = getpass.getpass("Client Secret (wird beim Tippen/Einfuegen nicht angezeigt): ").strip()
    if not client_key or not client_secret:
        sys.exit("Client Key und Client Secret werden gebraucht.")

    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get("state", [""])[0] == state and "code" in q:
                result["code"] = q["code"][0]
                msg = "Fertig! Du kannst dieses Fenster schliessen und zurueck ins Terminal."
            else:
                result["error"] = q.get("error_description", q.get("error", ["unbekannt"]))[0]
                msg = "Das hat nicht geklappt: " + result["error"]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"<h2 style='font-family:sans-serif'>{msg}</h2>".encode())

        def log_message(self, *a):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    state = f"p{server.server_port}-{secrets.token_urlsafe(12)}"
    url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
        "client_key": client_key, "scope": SCOPES, "response_type": "code",
        "redirect_uri": REDIRECT, "state": state,
    })
    print("\nIm Browser: mit dem CLIPGANG-TikTok-Konto anmelden und 'Autorisieren' tippen.\n")
    webbrowser.open(url)
    t = threading.Thread(target=server.handle_request)
    t.start()
    t.join(timeout=600)
    if "code" not in result:
        sys.exit(f"Keine Freigabe erhalten ({result.get('error', 'Zeit abgelaufen')}).")

    tok = post("https://open.tiktokapis.com/v2/oauth/token/", {
        "client_key": client_key, "client_secret": client_secret, "code": result["code"],
        "grant_type": "authorization_code", "redirect_uri": REDIRECT,
    })
    if "refresh_token" not in tok:
        sys.exit(f"TikTok hat keinen dauerhaften Schluessel geliefert: {tok}")

    name = ""
    try:
        req = urllib.request.Request("https://open.tiktokapis.com/v2/user/info/?fields=display_name",
                                     headers={"Authorization": f"Bearer {tok['access_token']}"})
        user = json.load(urllib.request.urlopen(req)).get("data", {}).get("user", {})
        name = user.get("display_name", "")
        print(f"Verbundenes TikTok-Konto: {name}")
    except Exception as e:  # Kontoname nicht lesbar (z. B. Sandbox) - Werte trotzdem ausgeben
        print(f"Hinweis: Kontoname konnte nicht gelesen werden ({e}). Die Freigabe hat trotzdem geklappt.")
    if name and "clipgang" not in name.lower():
        sys.exit("\nACHTUNG: Das ist nicht das Clipgang-Konto. Nichts eintragen, in der TikTok-App/im Browser "
                 "abmelden, mit Clipgang anmelden und das Skript nochmal starten.")

    print("\nJetzt in GitHub eintragen: https://github.com/Clipgang/clipgang-tracker/settings/secrets/actions/new")
    print("Drei Mal 'New repository secret'. Jeweils NUR die Zeile unter dem Namen kopieren:\n")
    for n, v in (("TT_CLIENT_KEY", client_key), ("TT_CLIENT_SECRET", client_secret),
                 ("TT_REFRESH_TOKEN", tok["refresh_token"])):
        print(f"--- Name: {n}")
        print(v)
        print()
    print("Diese Werte nirgendwo sonst teilen, auch nicht im Chat. Der Schluessel gilt ca. 1 Jahr.")


if __name__ == "__main__":
    main()
