"""Merkt sich, welches Layout jeder Clip hatte (data/layouts.json), damit die Statistik
Layouts vergleichen kann. Schluessel ist der Dateiname des fertigen Clips."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
FILE = ROOT / "data" / "layouts.json"


def current():
    f = ROOT / "fertig" / "_layout.txt"
    return f.read_text(encoding="utf-8").strip() if f.exists() else ""


def add(datei, **fields):
    layout = current()
    if not layout:
        return None
    items = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []
    for it in items:
        if it.get("datei") == datei:
            it.update(fields, layout=layout)
            break
    else:
        items.append({"datei": datei, "layout": layout, **fields})
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps(items[-300:], ensure_ascii=False, indent=1), encoding="utf-8")
    return FILE


def _norm(t):
    t = re.sub(r"#\S+", "", (t or "").lower())
    return re.sub(r"[^a-z0-9äöüß]+", "", t)[:24]


def lookup(yt_id=None, text=None):
    if not FILE.exists():
        return ""
    items = json.loads(FILE.read_text(encoding="utf-8"))
    for it in items:
        if yt_id and it.get("yt_id") == yt_id:
            return it["layout"]
    n = _norm(text)
    if len(n) >= 8:
        for it in items:
            c = _norm(it.get("caption"))
            if c and (c.startswith(n[:16]) or n.startswith(c[:16])):
                return it["layout"]
    return ""
