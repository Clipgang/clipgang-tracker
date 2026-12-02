# clipgang-tracker

Tracker, Schnitt und Formate für Clipgang. Alles läuft über **Actions**.

## So bekommst du ein fertiges Video

1. Die Morgen-Auswertung von Claude endet mit einer Format-Auswahl. Du antwortest dort mit der Nummer, Claude schickt dir eine Zeile, die mit `{` beginnt.
2. Hier im Repo: **Actions → „Auftrag ausfuehren“ → Run workflow** → Zeile einfügen → starten.
3. Nach 2–6 Minuten: Lauf öffnen → unten bei **Artifacts** „fertig“ laden.

Vorschaubilder landen im Branch `vorschau`.

## Formate

| Format | Was rauskommt |
|---|---|
| `einzel` | ein Clip im Standard- oder Facecam-Layout, optional mit Untertiteln, Auto-Start an der Pointe, Teil 1/2 |
| `versus` | zwei Streamer übereinander, nacheinander abgespielt, Hook auf der Trennlinie |
| `countdown` | 3–5 Clips hintereinander mit #3 → #2 → #1 |
| `zusammenschnitt` + `"modus":"namen"` | z. B. „3 Streamer, gleiches Finale“, Etikett = Streamer-Name |
| `rennen` | Story-Rennen: animiertes Ranking aus den Stream-Titeln, ohne fremde Clips |

Beispiele:

```
{"format":"einzel","link":"https://www.twitch.tv/zarbex/clip/...","hook":"Zarbex kann's nicht glauben 😳","layout":"facecam","untertitel":true,"start":"auto"}
{"format":"versus","links":["<clip A>","<clip B>"],"hook":"Wer crasht besser? 💀","untertitel":true,"start":["auto","auto"],"dauer":20}
{"format":"countdown","links":["<#3>","<#2>","<#1>"],"hook":"Die härtesten Crashes heute 💥","start":"auto","dauer":15}
{"format":"zusammenschnitt","modus":"namen","links":["<clip>","<clip>","<clip>"],"hook":"3 Streamer, gleiches Finale 😳"}
{"format":"rennen","hook":"Wer ist zuerst durch? 😳"}
```

## Optionen

- `untertitel: true`: Untertitel Wort für Wort in der Bildmitte, das aktive Wort ist pink. Die Hook wandert nach oben; beim Facecam-Layout sitzt sie in einem eigenen Streifen.
- `start: "auto"`: Der Clip beginnt 2,5 s vor der lautesten Stelle (Schrei, Lachen), damit die Pointe sofort kommt.
- `dauer`: maximale Länge in Sekunden. `teile: 2` schneidet in Teil 1 und Teil 2.
- `layout: "facecam"` geht nur für Streamer mit gespeicherter Facecam-Position (`config.json` → `facecams`). Sonst wird automatisch Standard genommen. Die Position misst du im Raster-Vorschaubild aus.

Der alte Workflow **„Clip schneiden“** funktioniert weiter und hat jetzt auch Untertitel, Auto-Start und Teile.

## YouTube automatisch

Steht im Auftrag ein Block `"youtube"`, lädt der Lauf das fertige Video direkt auf den Clipgang-Kanal:

```
{"format":"einzel","link":"...","hook":"...","youtube":{"titel":"...","beschreibung":"...","tags":["gta6","gta6deutsch"],"zeit":"2026-11-30T17:00"}}
```

- `zeit` leer oder `"sofort"` = direkt öffentlich, sonst geplant (Berliner Zeit).
- Stopp-Schalter: `config.json` → `"autopost": {"youtube": false}`.
- Sicherung: Hochgeladen wird nur, wenn der verbundene Kanal `youtube_kanal` (Clipgang) heißt.
- Jeder Upload steht in `posts/youtube.md`.
- Video zurückziehen: Actions → „YouTube verwalten“ → `zurueckziehen` + Video-ID.
- Zugang einrichten: einmalig `python3 tools/yt_token.py <client_secret.json>` auf dem Mac, die drei Werte als Secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` eintragen.

## TikTok als Entwurf

Jeder Auftrag schickt das fertige Video automatisch als Entwurf (abschalten pro Auftrag mit `"tiktok": false`) in den Posteingang der Clipgang-TikTok-App. Dort Sound wählen, Caption einfügen, posten.

- Einmalig: TikTok-Entwickler-App (Login Kit + Content Posting API, Scopes `user.info.basic`, `video.upload`, Redirect `https://clipgang.github.io/clipgang-tracker/callback.html`), dann `python3 tools/tt_token.py` auf dem Mac und die drei Secrets `TT_CLIENT_KEY`, `TT_CLIENT_SECRET`, `TT_REFRESH_TOKEN` eintragen.
- Ein/aus: `config.json` → `"autopost": {"tiktok": true}` (seit 01.12.2026 an). Laeuft im Sandbox-Modus der TikTok-App (nur Entwuerfe ins eigene Konto, kein Review noetig).
- Nie für Streamer in `no_tiktok` (MontanaBlack).
- Zugang prüfen: Actions → „TikTok pruefen“.
- Hat der Auftrag eine YouTube-Zeit (oder `"tiktok_zeit"`), wird der Entwurf eingeplant (`data/tiktok_queue.json`) und vom Workflow „TikTok senden“ ca. 45 Min vor dieser Uhrzeit in die Inbox geschickt (TikTok verarbeitet oft 10-30 Min). Ohne Zeit: sofort.
- Jeder Entwurf steht in `posts/tiktok.md`.
- Caption + Hashtags pro Clip (aus `"tiktok_caption"` oder dem YouTube-Block gebaut) zum Kopieren am Handy: https://clipgang.github.io/clipgang-tracker/captions.html
- Webseite für die App (Startseite, Datenschutz, Nutzungsbedingungen, Anmelde-Callback) liegt in `docs/` und läuft über GitHub Pages.
