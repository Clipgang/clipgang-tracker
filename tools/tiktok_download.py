"""Legt fertige Videos als oeffentlichen Download ab (GitHub-Release "tiktok"), damit Bre sie am Handy
direkt speichern und in TikTok hochladen kann. Nie fuer Streamer in config.json -> no_tiktok.
Laeuft nur in GitHub Actions (braucht gh und GH_TOKEN). Loescht Downloads, die aelter als 14 Tage sind."""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = "tiktok"
REPO = os.environ.get("GITHUB_REPOSITORY", "Clipgang/clipgang-tracker")


def gh(*args, check=True):
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=check)


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    a = json.loads(os.environ.get("AUFTRAG", "{}").strip().strip("`") or "{}")
    links = [a.get("link", "")] + list(a.get("links", []))
    logins = {m.group(1).lower() for l in links if (m := re.search(r"twitch\.tv/([^/?#]+)", l or ""))}
    blocked = logins & {s.lower() for s in cfg.get("no_tiktok", [])}
    if blocked:
        print(f"Kein TikTok-Download: {', '.join(sorted(blocked))} ist nur fuer YouTube.")
        return
    files = sorted((ROOT / "fertig").glob("*.mp4"))
    if not files:
        return
    if gh("release", "view", TAG, check=False).returncode != 0:
        gh("release", "create", TAG, "--title", "TikTok-Downloads",
           "--notes", "Fertige Clips zum Speichern und Hochladen in TikTok. Werden nach 14 Tagen geloescht.")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    run = os.environ.get("GITHUB_RUN_ID", "lokal")
    names = {}
    for f in files:
        name = f"{stamp}_{run}_{re.sub(r'[^A-Za-z0-9_.-]', '_', f.name)}"
        target = f.with_name(name)
        f.rename(target)
        gh("release", "upload", TAG, str(target), "--clobber")
        target.rename(f)
        names[f.name] = name
        print(f"TikTok-Download: https://github.com/{REPO}/releases/download/{TAG}/{name}")
    (ROOT / "fertig" / "_assets.json").write_text(json.dumps(names), encoding="utf-8")
    # alte Downloads aufraeumen
    assets = json.loads(gh("release", "view", TAG, "--json", "assets").stdout).get("assets", [])
    cutoff = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y%m%d")
    for asset in assets:
        m = re.match(r"(\d{8})_", asset["name"])
        if m and m.group(1) < cutoff:
            gh("release", "delete-asset", TAG, asset["name"], "-y", check=False)


if __name__ == "__main__":
    sys.exit(main())
