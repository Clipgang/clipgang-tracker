"""Laedt fertige Clips auf den Clipgang-YouTube-Kanal hoch.

Aufrufe:
  python posten.py                      Videos aus fertig/ hochladen; Angaben aus dem Auftrag
                                        (Umgebungsvariable AUFTRAG, Block "youtube")
  python posten.py --privat <video-id>  ein Video auf privat stellen (zurueckziehen)
  python posten.py --pruefen            nur pruefen, mit welchem Kanal der Zugang verbunden ist
  python posten.py --statistik          Views/Likes aller protokollierten Uploads -> posts/statistik.md

Block "youtube" im Auftrag:
  {"titel": "...", "beschreibung": "...", "tags": ["gta6", ...],
   "zeit": "2026-11-29T17:00:00+01:00"}   (zeit leer/"sofort" = direkt oeffentlich)

Sicherungen: Upload nur, wenn config.json -> autopost.youtube true ist und der verbundene
Kanal so heisst wie config.json -> youtube_kanal (Standard "Clipgang").
Jeder Upload wird in posts/youtube.md protokolliert.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import layouts_log

ROOT = Path(__file__).parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
LOG = ROOT / "posts" / "youtube.md"
API = "https://www.googleapis.com/youtube/v3"
BERLIN = ZoneInfo("Europe/Berlin")


def token():
    body = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token",
    }).encode()
    try:
        return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=body))["access_token"]
    except urllib.error.HTTPError as e:
        sys.exit(f"YouTube-Anmeldung fehlgeschlagen ({e.code}): {e.read().decode(errors='replace')}\n"
                 "Zugang mit tools/yt_token.py neu herstellen.")


def call(method, url, tok, data=None, headers=None):
    h = {"Authorization": f"Bearer {tok}"}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r, r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"YouTube-Fehler {e.code} bei {method} {url.split('?')[0]}: {e.read().decode(errors='replace')[:800]}")


def check_channel(tok):
    _, raw = call("GET", f"{API}/channels?part=snippet&mine=true", tok)
    items = json.loads(raw).get("items", [])
    name = items[0]["snippet"]["title"] if items else ""
    want = CONFIG.get("youtube_kanal", "Clipgang")
    print(f"Verbundener Kanal: {name or '(keiner)'}")
    if want.lower() not in name.lower():
        sys.exit(f"Abbruch: Der Zugang gehoert zum Kanal '{name}', nicht zu '{want}'. Nichts hochgeladen.")
    return name


def parse_time(zeit):
    """Leer/'sofort' -> None. Sonst ISO-Zeit; ohne Zeitzone = Berliner Zeit."""
    if not zeit or str(zeit).strip().lower() == "sofort":
        return None
    t = datetime.fromisoformat(str(zeit).strip())
    if t.tzinfo is None:
        t = t.replace(tzinfo=BERLIN)
    if t <= datetime.now(timezone.utc) + timedelta(minutes=15):
        return None   # liegt in der Vergangenheit oder zu nah dran: sofort veroeffentlichen
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def upload(tok, path, title, description, tags, publish_at):
    status = {"selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    else:
        status["privacyStatus"] = "public"
    meta = {
        "snippet": {"title": title[:100], "description": description[:4900],
                    "tags": [t.lstrip("#") for t in tags][:30], "categoryId": "20",
                    "defaultLanguage": "de", "defaultAudioLanguage": "de"},
        "status": status,
    }
    size = path.stat().st_size
    r, _ = call("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                tok, data=json.dumps(meta).encode(),
                headers={"Content-Type": "application/json; charset=UTF-8",
                         "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    location = r.headers["Location"]
    _, raw = call("PUT", location, tok, data=path.read_bytes(),
                  headers={"Content-Type": "video/mp4", "Content-Length": str(size)})
    video = json.loads(raw)
    return video["id"], video.get("status", {})


def log_line(text):
    LOG.parent.mkdir(exist_ok=True)
    if not LOG.exists():
        LOG.write_text("# YouTube-Uploads\n\n| Hochgeladen | Geplant fuer | Titel | Link | Status |\n|---|---|---|---|---|\n",
                       encoding="utf-8")
    with LOG.open("a", encoding="utf-8") as f:
        f.write(text + "\n")


def commit_log(msg, extra=None):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    cmds = [["git", "config", "user.name", "clipgang-bot"],
            ["git", "config", "user.email", "clipgang-bot@users.noreply.github.com"],
            ["git", "add", str(LOG), *(extra or [])], ["git", "commit", "-qm", msg]]
    for c in cmds:
        subprocess.run(c, check=False)
    for _ in range(5):
        if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0:
            return
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])


def post_from_auftrag():
    a = json.loads(os.environ.get("AUFTRAG", "{}").strip().strip("`") or "{}")
    yt = a.get("youtube")
    if not yt:
        print("Kein YouTube-Block im Auftrag, nichts hochzuladen.")
        return
    if not CONFIG.get("autopost", {}).get("youtube"):
        print("Autopost fuer YouTube ist in config.json ausgeschaltet, nichts hochgeladen.")
        return
    files = sorted((ROOT / "fertig").glob("*.mp4"))
    if not files:
        sys.exit("Keine fertigen Videos gefunden.")
    tok = token()
    check_channel(tok)
    publish_at = parse_time(yt.get("zeit"))
    now = datetime.now(BERLIN).strftime("%d.%m. %H:%M")
    for i, f in enumerate(files):
        title = yt.get("titel") or f.stem
        if len(files) > 1:
            title = f"{title} (Teil {i + 1})"
        vid, st = upload(tok, f, title, yt.get("beschreibung", ""), yt.get("tags", []), publish_at)
        when = datetime.fromisoformat(publish_at.replace("Z", "+00:00")).astimezone(BERLIN).strftime("%d.%m. %H:%M") if publish_at else "sofort"
        print(f"Hochgeladen: https://youtube.com/shorts/{vid} ({st.get('privacyStatus')}, {when})")
        log_line(f"| {now} | {when} | {title.replace('|', '/')} | https://youtube.com/shorts/{vid} | "
                 f"{st.get('privacyStatus', '?')}{', ' + st['uploadStatus'] if st.get('uploadStatus') else ''} |")
        layouts_log.add(f.stem, yt_id=vid, titel=title)
    commit_log(f"YouTube-Upload: {yt.get('titel', '')[:60]}", extra=[str(layouts_log.FILE)] if layouts_log.FILE.exists() else None)


def make_private(video_id):
    tok = token()
    check_channel(tok)
    _, raw = call("GET", f"{API}/videos?part=status&id={urllib.parse.quote(video_id)}", tok)
    items = json.loads(raw).get("items", [])
    if not items:
        sys.exit(f"Video {video_id} nicht gefunden (oder nicht auf diesem Kanal).")
    status = items[0]["status"]
    status["privacyStatus"] = "private"
    status.pop("publishAt", None)
    call("PUT", f"{API}/videos?part=status", tok, data=json.dumps({"id": video_id, "status": status}).encode(),
         headers={"Content-Type": "application/json"})
    print(f"Video {video_id} ist jetzt privat.")
    log_line(f"| {datetime.now(BERLIN):%d.%m. %H:%M} | – | zurueckgezogen | https://youtube.com/shorts/{video_id} | private |")
    commit_log(f"YouTube: {video_id} zurueckgezogen")


def statistik():
    """Schreibt posts/statistik.md: pro Video Sendezeit (Berlin), Views, Likes, Kommentare, Tags."""
    import re
    ids = []
    if LOG.exists():
        for m in re.finditer(r"youtube\.com/shorts/([\w-]{6,})", LOG.read_text(encoding="utf-8")):
            if m.group(1) not in ids:
                ids.append(m.group(1))
    tok = token()
    check_channel(tok)
    rows = []
    for i in range(0, len(ids), 50):
        q = ",".join(ids[i:i + 50])
        _, raw = call("GET", f"{API}/videos?part=snippet,statistics,status&id={q}", tok)
        for it in json.loads(raw).get("items", []):
            st, sn, stat = it["status"], it["snippet"], it.get("statistics", {})
            when = st.get("publishAt") if st.get("privacyStatus") == "private" and st.get("publishAt") else sn.get("publishedAt")
            t = datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(BERLIN)
            rows.append((t, it["id"], sn.get("title", ""), st.get("privacyStatus"),
                         int(stat.get("viewCount", 0)), int(stat.get("likeCount", 0)),
                         int(stat.get("commentCount", 0)), " ".join(sn.get("tags", []))))
    rows.sort(reverse=True)
    now = datetime.now(BERLIN)
    tage = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
    out = [f"# YouTube-Statistik ({now:%d.%m.%Y %H:%M})", "",
           "Alter = Stunden seit Veroeffentlichung. Bewertung erst ab 72 h.", "",
           "| Live seit | Tag | Uhrzeit | Alter h | Views | Likes | Komm. | Layout | Status | Titel | ID | Tags |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, vid, title, status, v, l, c, tags in rows:
        age = max(0, int((now - t).total_seconds() // 3600))
        out.append(f"| {t:%d.%m.} | {tage[t.weekday()]} | {t:%H:%M} | {age} | {v} | {l} | {c} | {layouts_log.lookup(yt_id=vid) or '-'} | {status} | "
                   f"{title.replace('|', '/')} | {vid} | {tags.replace('|', '/')} |")
    (ROOT / "posts").mkdir(exist_ok=True)
    (ROOT / "posts" / "statistik.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    commit_log("YouTube-Statistik aktualisiert", extra=["posts/statistik.md"])


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--privat":
        make_private(sys.argv[2])
    elif len(sys.argv) > 1 and sys.argv[1] == "--statistik":
        statistik()
    elif len(sys.argv) > 1 and sys.argv[1] == "--pruefen":
        check_channel(token())
    else:
        post_from_auftrag()
