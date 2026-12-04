"""Schickt fertige Clips als Entwurf in den Posteingang des Clipgang-TikTok-Kontos.

Aufrufe:
  python tiktok.py            Videos aus fertig/ als Entwurf schicken (Standard; abschalten mit "tiktok": false)
  python tiktok.py --pruefen  nur pruefen, mit welchem TikTok-Konto der Zugang verbunden ist
  python tiktok.py --faellig   eingeplante Entwuerfe senden, deren Zeit erreicht ist (laeuft 3x taeglich)
  python tiktok.py --statistik Follower + Views/Likes/Kommentare/Shares aller Videos -> posts/tiktok_statistik.md
  python tiktok.py --test     5-Sekunden-Testvideo (Clipgang-Titelkarte) als Entwurf in die Inbox schicken

Ablauf bei TikTok: Das Video landet als Entwurf/Benachrichtigung in der TikTok-App (Posteingang).
Dort Sound waehlen, Caption einfuegen und selbst posten.

Sicherungen: nur wenn config.json -> autopost.tiktok true ist, nie fuer Streamer in config.json -> no_tiktok,
und nur wenn das verbundene Konto "clipgang" im Namen hat. Jeder Upload steht in posts/tiktok.md.
Secrets: TT_CLIENT_KEY, TT_CLIENT_SECRET, TT_REFRESH_TOKEN (mit tools/tt_token.py erzeugen).
"""

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import layouts_log

ROOT = Path(__file__).parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
LOG = ROOT / "posts" / "tiktok.md"
API = "https://open.tiktokapis.com/v2"
BERLIN = ZoneInfo("Europe/Berlin")


def request(method, url, tok=None, data=None, headers=None, form=False):
    h = dict(headers or {})
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    if data is not None and not isinstance(data, bytes):
        if form:
            data = urllib.parse.urlencode(data).encode()
            h["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(data).encode()
            h["Content-Type"] = "application/json; charset=UTF-8"
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
            return json.loads(raw) if raw and raw[:1] in b"{[" else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"TikTok-Fehler {e.code} bei {method} {url.split('?')[0]}: {e.read().decode(errors='replace')[:800]}")


def token():
    tok = request("POST", f"{API}/oauth/token/", form=True, data={
        "client_key": os.environ["TT_CLIENT_KEY"].strip(), "client_secret": os.environ["TT_CLIENT_SECRET"].strip(),
        "grant_type": "refresh_token", "refresh_token": os.environ["TT_REFRESH_TOKEN"].strip(),
    })
    if "access_token" not in tok:
        sys.exit(f"TikTok-Anmeldung fehlgeschlagen: {tok}\nZugang mit tools/tt_token.py neu herstellen.")
    if tok.get("refresh_token") and tok["refresh_token"] != os.environ["TT_REFRESH_TOKEN"]:
        print("Hinweis: TikTok hat einen neuen Refresh-Token ausgegeben. Der alte gilt laut TikTok bis zu "
              f"{int(tok.get('refresh_expires_in', 0)) // 86400} Tage; bei Fehlern tools/tt_token.py erneut ausfuehren.")
    return tok["access_token"]


def check_account(tok):
    # username braucht den Scope user.info.profile; display_name reicht mit user.info.basic
    data = request("GET", f"{API}/user/info/?fields=display_name", tok)
    user = data.get("data", {}).get("user", {})
    name = user.get("display_name", "")
    print(f"Verbundenes TikTok-Konto: {name}")
    if "clipgang" not in name.lower():
        sys.exit("Abbruch: Der Zugang gehoert nicht zum Clipgang-Konto. Nichts hochgeladen.")
    return name


def streamers(auftrag):
    links = [auftrag.get("link", "")] + list(auftrag.get("links", []))
    return {m.group(1).lower() for l in links if (m := re.search(r"twitch\.tv/([^/?#]+)", l or ""))}


def shrink(path, limit=4_700_000):
    """Grosse Dateien bleiben in der TikTok-Sandbox bei PROCESSING_UPLOAD haengen; kleine (<5 MB) kommen an.
    Deshalb vorher auf 720x1280 mit passender Bitrate verkleinern."""
    if path.stat().st_size <= limit:
        return path
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(path)], capture_output=True, text=True).stdout.strip() or 30)
    vbit = max(600_000, int(limit * 8 * 0.92 / dur) - 96_000)
    out = path.with_name(path.stem + "_tt.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(path), "-vf", "scale=720:1280",
                    "-c:v", "libx264", "-preset", "slow", "-b:v", str(vbit), "-maxrate", str(int(vbit * 1.2)),
                    "-bufsize", str(vbit * 2), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
                    "-movflags", "+faststart", str(out)], check=True)
    print(f"Fuer TikTok verkleinert: {path.stat().st_size // 1024} KB -> {out.stat().st_size // 1024} KB")
    return out


def upload(tok, path):
    path = shrink(path)
    size = path.stat().st_size
    # TikTok: Dateien unter 5 MB als ein Stueck; groessere in Stuecken von 5-64 MB, das letzte nimmt den Rest auf
    chunk = size if size <= 5 * 1024 * 1024 else 10 * 1024 * 1024
    count = max(1, size // chunk)
    init = request("POST", f"{API}/post/publish/inbox/video/init/", tok, data={
        "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": count}})
    d = init.get("data", {})
    if not d.get("upload_url"):
        sys.exit(f"TikTok hat keine Upload-Adresse geliefert: {init}")
    data = path.read_bytes()
    for i in range(count):
        start = i * chunk
        end = size if i == count - 1 else start + chunk
        part = data[start:end]
        request("PUT", d["upload_url"], data=part, headers={
            "Content-Type": "video/mp4", "Content-Length": str(len(part)),
            "Content-Range": f"bytes {start}-{end - 1}/{size}"})
    status = "?"
    for _ in range(36):
        time.sleep(5)
        s = request("POST", f"{API}/post/publish/status/fetch/", tok, data={"publish_id": d["publish_id"]})
        status = s.get("data", {}).get("status", "?")
        if status in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE", "FAILED"):
            if status == "FAILED":
                sys.exit(f"TikTok meldet FAILED: {s.get('data', {}).get('fail_reason', s)}")
            break
    return d["publish_id"], status


CAPTIONS = ROOT / "docs" / "captions.json"
QUEUE = ROOT / "data" / "tiktok_queue.json"
REPO = os.environ.get("GITHUB_REPOSITORY", "Clipgang/clipgang-tracker")
BASE_TAGS = ["gta6", "gta6deutsch", "gta6clips", "fyp"]


def caption_for(a):
    """Caption + Hashtags fuer TikTok: eigener Block "tiktok_caption" oder aus dem YouTube-Block gebaut."""
    if isinstance(a.get("tiktok_caption"), str) and a["tiktok_caption"].strip():
        return a["tiktok_caption"].strip()
    yt = a.get("youtube") or {}
    text = (yt.get("beschreibung") or yt.get("titel") or "").split("\n")[0].strip()
    text = re.sub(r"\s*#\S+", "", text).strip()
    tags = []
    for t in list(streamers(a)) + [str(x).lstrip("#").replace(" ", "").lower() for x in yt.get("tags", [])] + BASE_TAGS:
        if t and t not in tags:
            tags.append(t)
    return (text + "\n\n" if text else "") + " ".join("#" + t for t in tags[:6])


def save_caption(name, caption, when):
    items = json.loads(CAPTIONS.read_text(encoding="utf-8")) if CAPTIONS.exists() else []
    items.insert(0, {"zeit": when, "datei": name, "caption": caption})
    CAPTIONS.write_text(json.dumps(items[:40], ensure_ascii=False, indent=1), encoding="utf-8")


def log_and_commit(lines, msg, extra=()):
    LOG.parent.mkdir(exist_ok=True)
    if not LOG.exists():
        LOG.write_text("# TikTok-Entwuerfe\n\n| Gesendet | Datei | Publish-ID | Status |\n|---|---|---|---|\n",
                       encoding="utf-8")
    with LOG.open("a", encoding="utf-8") as f:
        f.write("".join(l + "\n" for l in lines))
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    for c in (["git", "config", "user.name", "clipgang-bot"],
              ["git", "config", "user.email", "clipgang-bot@users.noreply.github.com"],
              ["git", "add", str(LOG)], ["git", "add", str(CAPTIONS)], *[["git", "add", str(e)] for e in extra],
              ["git", "commit", "-qm", msg]):
        subprocess.run(c, check=False)
    for _ in range(5):
        if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0:
            return
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])


def slot_time(a):
    """Zeit, zu der der Entwurf in der Inbox landen soll: "tiktok_zeit" oder die YouTube-Zeit, sonst sofort."""
    z = a.get("tiktok_zeit") or (a.get("youtube") or {}).get("zeit") or ""
    if not z or z == "sofort":
        return None
    t = datetime.fromisoformat(z.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=BERLIN)
    return t if t > datetime.now(BERLIN) + timedelta(minutes=20) else None


def post_from_auftrag():
    a = json.loads(os.environ.get("AUFTRAG", "{}").strip().strip("`") or "{}")
    if a.get("tiktok") is False:
        print("Auftrag hat \"tiktok\": false, nichts an TikTok geschickt.")
        return
    if not CONFIG.get("autopost", {}).get("tiktok"):
        print("Autopost fuer TikTok ist in config.json ausgeschaltet, nichts geschickt.")
        return
    blocked = streamers(a) & {s.lower() for s in CONFIG.get("no_tiktok", [])}
    if blocked:
        print(f"Nicht fuer TikTok: {', '.join(sorted(blocked))} (config.json -> no_tiktok). Nichts geschickt.")
        return
    files = sorted((ROOT / "fertig").glob("*.mp4"))
    if not files:
        sys.exit("Keine fertigen Videos gefunden.")
    caption = caption_for(a)
    when = slot_time(a)
    assets_file = ROOT / "fertig" / "_assets.json"
    assets = json.loads(assets_file.read_text()) if assets_file.exists() else {}
    if when and all(f.name in assets for f in files):
        queue = json.loads(QUEUE.read_text(encoding="utf-8")) if QUEUE.exists() else []
        for i, f in enumerate(files):
            queue.append({"zeit": (when - timedelta(minutes=45)).isoformat(timespec="minutes"),
                          "asset": assets[f.name], "datei": f.stem,
                          "caption": caption + (f" (Teil {i + 1})" if len(files) > 1 else ""), "gesendet": False})
        QUEUE.parent.mkdir(parents=True, exist_ok=True)
        QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=1), encoding="utf-8")
        for f in files:
            layouts_log.add(f.stem, caption=caption)
        print(f"TikTok-Entwurf eingeplant fuer {when:%d.%m. %H:%M} (wird 45 Min vorher geschickt, TikTok braucht zum Verarbeiten oft 10-30 Min)")
        log_and_commit([], f"TikTok eingeplant: {files[0].stem[:60]}",
                       extra=[QUEUE] + ([layouts_log.FILE] if layouts_log.FILE.exists() else []))
        return
    tok = token()
    check_account(tok)
    now = datetime.now(BERLIN).strftime("%d.%m. %H:%M")
    lines = []
    for i, f in enumerate(files):
        pid, status = upload(tok, f)
        print(f"TikTok-Entwurf gesendet: {f.name} ({status})")
        lines.append(f"| {now} | {f.name} | {pid} | {status} |")
        save_caption(f.stem, caption + (f" (Teil {i + 1})" if len(files) > 1 else ""), now)
        layouts_log.add(f.stem, caption=caption)
    print("Caption zum Kopieren: https://clipgang.github.io/clipgang-tracker/captions.html\n" + caption)
    log_and_commit(lines, f"TikTok-Entwurf: {files[0].stem[:60]}",
                   extra=[layouts_log.FILE] if layouts_log.FILE.exists() else ())


def faellig():
    if not CONFIG.get("autopost", {}).get("tiktok"):
        print("Autopost fuer TikTok ist pausiert (config.json), nichts gesendet.")
        return
    if not QUEUE.exists():
        print("Nichts eingeplant.")
        return
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    now = datetime.now(BERLIN)
    due = [q for q in queue if not q.get("gesendet")
           and datetime.fromisoformat(q["zeit"]) <= now + timedelta(minutes=25)]
    if not due:
        print("Gerade nichts faellig.")
        return
    tok = token()
    check_account(tok)
    lines = []
    for q in due:
        path = Path("/tmp") / q["asset"]
        url = f"https://github.com/{REPO}/releases/download/tiktok/{q['asset']}"
        if subprocess.run(["curl", "-sSLf", "-o", str(path), url]).returncode != 0:
            print(f"Download fehlgeschlagen: {url}")
            continue
        pid, status = upload(tok, path)
        q["gesendet"] = True
        stamp = now.strftime("%d.%m. %H:%M")
        save_caption(q["datei"], q["caption"], stamp)
        lines.append(f"| {stamp} | {q['datei']} | {pid} | {status} |")
        print(f"TikTok-Entwurf gesendet: {q['datei']} ({status})\n{q['caption']}")
    cutoff = (now - timedelta(days=3)).isoformat()
    queue = [q for q in queue if not q.get("gesendet") or q["zeit"] >= cutoff]
    QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=1), encoding="utf-8")
    log_and_commit(lines, "TikTok-Entwuerfe gesendet", extra=[QUEUE])

def send_test():
    out = Path("/tmp/clipgang_test.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "color=c=0x140a1e:s=1080x1920:d=5:r=30", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-vf", "drawtext=text='CLIPGANG':fontcolor=0xff28a0:fontsize=150:x=(w-text_w)/2:y=(h-text_h)/2-120,"
                           "drawtext=text='Test-Upload':fontcolor=white:fontsize=80:x=(w-text_w)/2:y=(h-text_h)/2+80",
                    "-t", "5", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)],
                   check=True)
    tok = token()
    check_account(tok)
    pid, status = upload(tok, out)
    print(f"Testvideo gesendet ({status}). In der TikTok-App unter Posteingang/Benachrichtigungen nachsehen.")
    log_and_commit([f"| {datetime.now(BERLIN).strftime('%d.%m. %H:%M')} | Testvideo | {pid} | {status} |"],
                   "TikTok-Testvideo gesendet")


def statistik():
    tok = token()
    u = request("GET", f"{API}/user/info/?fields=display_name,follower_count,likes_count,video_count", tok)
    user = u.get("data", {}).get("user", {})
    videos, cursor = [], None
    for _ in range(10):
        body = {"max_count": 20}
        if cursor:
            body["cursor"] = cursor
        r = request("POST", f"{API}/video/list/?fields=id,title,video_description,create_time,duration,"
                            "view_count,like_count,comment_count,share_count,share_url", tok, data=body)
        d = r.get("data", {})
        videos += d.get("videos", [])
        if not d.get("has_more"):
            break
        cursor = d.get("cursor")
    now = datetime.now(BERLIN)
    snap = {"zeit": now.isoformat(timespec="minutes"), "konto": user, "videos": videos}
    snapdir = ROOT / "data" / "tiktok_stats"
    snapdir.mkdir(parents=True, exist_ok=True)
    (snapdir / f"{now:%Y-%m-%d}.json").write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
    cut30 = now.timestamp() - 30 * 86400
    v30 = sum(v.get("view_count", 0) for v in videos if v.get("create_time", 0) >= cut30)
    rows = []
    for v in sorted(videos, key=lambda v: v.get("view_count", 0), reverse=True):
        when = datetime.fromtimestamp(v.get("create_time", 0), BERLIN).strftime("%d.%m. %H:%M")
        txt = (v.get("title") or v.get("video_description") or "").replace("|", "/").replace("\n", " ")[:70]
        er = (v.get("like_count", 0) + v.get("comment_count", 0) + v.get("share_count", 0)) / max(v.get("view_count", 0), 1)
        rows.append(f"| {when} | {txt} | {v.get('view_count', 0)} | {v.get('like_count', 0)} | "
                    f"{v.get('comment_count', 0)} | {v.get('share_count', 0)} | {er:.1%} | {layouts_log.lookup(text=v.get('title') or v.get('video_description')) or '-'} | {v.get('share_url', '')} |")
    fol = user.get("follower_count", 0)
    md = [f"# TikTok-Statistik (Stand {now:%d.%m.%Y %H:%M})", "",
          f"- Follower: **{fol}** von 10.000 fuer Creator Rewards ({fol / 100:.1f} %)",
          f"- Views der letzten 30 Tage (Videos aus diesem Zeitraum): **{v30}** von 100.000 ({v30 / 1000:.1f} %)",
          f"- Likes gesamt: {user.get('likes_count', 0)} · Videos: {user.get('video_count', len(videos))}", "",
          "Sortiert nach Views. Engagement = (Likes + Kommentare + Shares) / Views.", "",
          "| Gepostet | Text | Views | Likes | Komm. | Shares | Engagement | Layout | Link |", "|---|---|---|---|---|---|---|---|---|"] + rows
    out = ROOT / "posts" / "tiktok_statistik.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:6]))
    if os.environ.get("GITHUB_ACTIONS") == "true":
        for c in (["git", "config", "user.name", "clipgang-bot"],
                  ["git", "config", "user.email", "clipgang-bot@users.noreply.github.com"],
                  ["git", "add", str(out), str(snapdir)], ["git", "commit", "-qm", "TikTok-Statistik"]):
            subprocess.run(c, check=False)
        for _ in range(5):
            if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0:
                break
            subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--pruefen":
        check_account(token())
    elif len(sys.argv) > 1 and sys.argv[1] == "--status":
        tok = token()
        ids = re.findall(r"\| (v_inbox_file~[^ |]+) \|", LOG.read_text(encoding="utf-8"))[-3:]
        for pid in ids:
            r = request("POST", f"{API}/post/publish/status/fetch/", tok, data={"publish_id": pid})
            print(pid, json.dumps(r.get("data", r), ensure_ascii=False))
    elif len(sys.argv) > 1 and sys.argv[1] == "--faellig":
        faellig()
    elif len(sys.argv) > 1 and sys.argv[1] == "--statistik":
        statistik()
    elif len(sys.argv) > 1 and sys.argv[1] == "--test":
        send_test()
    else:
        post_from_auftrag()
