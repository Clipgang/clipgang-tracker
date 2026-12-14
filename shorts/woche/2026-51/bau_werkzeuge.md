# Werkzeug-Ausbau 14.12.2026 (Bau-Agent, Nachtlauf)

Auftrag: Bre, 14.12.2026 01:48 – Sound, Dopamin-Loops, Optik für alle Kanäle; heute schon wirksam.
Nicht vorhanden: `shorts/agenten/wissen/` und `shorts/woche/2026-51/regie_nacht.md` (keine Nacht-Recherche/Regie gefunden).

## Stufe 1 – Sound (alle Kanäle) ✅
- **Sound-Bibliothek** `shorts/assets/sfx/` (67 Sounds, 15 Kategorien: reveal, richtig, falsch, swoosh, pop, klick, tick,
  riser, impact, muenzen, zahl, kreide, konfetti, seite, sting) aus dem **SFX Kit von Wyzowl (CC0)**. Lizenz je Datei
  in `shorts/assets/sfx/LIZENZEN.json`, Übersicht `shorts/LIZENZEN.md`. CC0 → keine Namensnennung, daher nichts in den Nachweisen.
- **`audio.sfx(name)`**: zieht eine Variante aus der Kategorie; pro Video eine feste Variante je Kategorie (Video klingt
  einheitlich, Videos untereinander verschieden). Treffpunkt (sync) aus den Metadaten → Sound sitzt exakt auf dem Bildereignis.
- **Spur**: synthetische Effekte werden ersetzt (Tick, Swoosh, Pop, Kreide) oder mit echten Sounds geschichtet
  (Ding/Reveal, Kasse→Münzen, Wumms→Impact, Richtig). Vor jeder großen Auflösung: 0,3 s Musik-Dip, wo davor Ruhe ist
  zusätzlich ein kurzer Riser.
- **Beat-Sync** `engine/takt.py`: Tempo kommt direkt aus der eigenen Musik (kein librosa nötig, librosa optional zum
  Nachmessen). Die Musik wird so versetzt, dass ihre Schläge auf den Reveals liegen. Testrender: 50–100 % der Reveals
  auf dem Schlag (±80 ms), Bild-Timing bleibt unverändert.
- Fallbacks: Fehler in Bibliothek/Beat-Sync → alter Synth-Mix (try/except, Log-Zeile "Sound-Bibliothek aus"/"Beat-Sync aus").
- Openverse: aus der Bau-Umgebung gesperrt (Netz-Allowlist) → offen. Earshot SFX: Lizenz nicht prüfbar → weggelassen.

## Stufe 2 – Dopamin-Loops (alle Renderer) ✅
`engine/dopamin.py`, greift automatisch in `video.Render` (kein Kanal muss dafür etwas ändern; aus mit `SHORTS_DOPAMIN=0`):
- **Punch-in-Zoom** 100→107 % auf jede Auflösung, 100→103,5 % auf neue Elemente (Pop/Swoosh) – dank Beat-Sync auf dem Takt.
- **Kein Stillstand > 3 s**: bleibt das Bild 1,6 s gleich, startet eine langsame Kamerafahrt (~3 %/s), weich zurück bei Bewegung.
- **Fortschrittsanzeige** oben (y 100, über den Kanal-Logos, rechts 140 px frei) im Kanal-Stil (Kreide/Pixel/Glow/rund) mit
  Belohnungs-Punkten an jeder Auflösung, die beim Erreichen aufleuchten.
- **Wort-für-Wort-Untertitel** (aktuelles Wort + Zahlen in Kanalfarbe, Häppchen ≤ 3 Wörter, y 1385): jura, gymfakten,
  gehaltscheck. quizgang zeigt den Text schon in der Sprechblase, kochen hat eigene 3-Wort-Untertitel.
  Timing proportional zur Wortlänge über die Stimmdauer (keine Wort-Erkennung). HyperFrames nicht eingebaut (bisheriger Weg stabil).
- Fehler → Frame unverändert (Dopamin-Ebene schaltet sich für das Video ab).

## Stufe 3 – Optik
| Kanal | Ergebnis |
|---|---|
| Lohn LOGIK | ✅ **Neuer Knet-Renderer** `kanaele/gehaltscheck.py`: 3D-Miniaturwelt im Clay-Look (5 Kulissen stadt/land/kueste/berge/industrie, three.js einmalig vorgerendert, Sättigung + Bloom + Tilt-Shift), neutrale erwachsene Knet-Block-Figur (4 Varianten) mit Squash-and-Stretch, Lohn-Leiter als wachsende Münztürme (Münzen fallen im 12-fps-Stop-Motion-Takt), alle Titel/Zahlen auf cremefarbenen Knet-Schildern, Münzregen am Ende. Keine Anime-Effekte. **Feste Stimme** `gehaltscheck.wav` (Variante A) in jedem Video, Sprechtext aus `sprechen` oder aus den Szenen (Zahlen ausgeschrieben, Fakten unverändert). Umgebung aus `umgebung` oder Thema. Fallback: `gehaltscheck_alt.py`. Generator: `shorts/branding/lohn3d/`. |
| Professor Clever | ✅ Teil 1: neuer Tafel-Hintergrund nach clever_neu.png (Wandpaneele, Lichteinfall, unscharfes Bücherregal, Tafel mit Schatten, Schiefer-Struktur, Wischspuren, Vignette). Intro, Name, Stimme, Layout unverändert. OFFEN: größerer Professor, Timer-Ring, "Frage x/5" in Kreide. |
| Du hast RECHT | ❌ OFFEN: HD-Pixel-Art (pixel_hd.py) + pixelfx; 3D-Spielzeug-A/B. Heute nur Sound, Dopamin, Untertitel. |
| FITWISE | ❌ OFFEN: 3D-Low-Poly-Coach (fitwise3d.html, braucht three.js-Render pro Szene). Heute nur Sound, Dopamin, Untertitel. |
| Kochen für LAU | Sound + Dopamin (Kanal noch nicht verbunden, nicht neu gerendert). |
Manim, pixelfx, Remotion/Blender: OFFEN (nicht angefangen, um heute nur Getestetes auszuliefern).

## Renderzeit pro Video (lokal, 1 CPU-Kern-Äquivalent, ohne echte Stimme)
| Kanal | vorher | nachher | Videolänge |
|---|---|---|---|
| jura (neu_ab_januar) | 8,3 s | 11,8 s | 19,6 s |
| gymfakten | – | 28,6 s | 18,2 s |
| gehaltscheck alt → Knet (mit Platzhalter-Stimme) | 21 s | 46 s | 21 s → 45 s |
| quizgang | – | 52–57 s | 69 s (ohne Stimme) |
| kochen (ohne Fotos, lokal kein Netz) | – | 77 s | 21 s |
Mehraufwand der Dopamin-Ebene ca. +40 % Bildzeit; in Actions dominiert weiter die Stimme (Qwen auf CPU).
Lautheit der Testrender: -14,0 bis -16,3 LUFS (QA-Fenster -17,5 bis -12,5).

## Vorher/Nachher
- Standbilder alle 2 s für jura, quizgang, gymfakten, gehaltscheck, kochen geprüft: Fortschrittsbalken lag zuerst auf den
  Kanal-Logos (y 196) → nach y 100 verschoben. Lohn-LOGIK-Schilder überlappten Untertitel/Namen → Münzturm-Boden auf y 1100,
  Namen umbrechen. Zahl-Szene: Wert-Schild überlappte die Frage → feste Position.
- Hörprobe: nur technisch geprüft (Pegel, kein Clipping, QA-Lautheit); echte Sounds statt Sinus-Klicks bei Tick/Swoosh/Pop,
  Münzen unter dem Kassen-Sound, Impact unter dem Urteils-Stempel.

## Neu gerenderte Videos (laufende Woche, noch nicht hochgeladen)
Sicherheitsregel in `shorts/stapel.py`: Bei Neu-Render (Eintrag in `gerendert/<kanal>.neu.txt`) bleibt das alte Video im
Lager, wenn das neue fehlschlägt oder die QA (Länge, Lautheit) nicht besteht.

| Kanal | neu gerendert (in Actions, mit Stimme) | Renderzeit pro Video (Actions) | Ergebnis |
|---|---|---|---|
| Du hast RECHT | 12/12 (2026-51_03 … _14) | 172–274 s (Ø ~235 s) | alle QA bestanden, im Lager ersetzt |
| FITWISE | 12/12 (05, 08–11, 13, 14, r02–r06) | 200–298 s (Ø ~230 s) | alle QA bestanden, im Lager ersetzt; r02 (15.12. 07:30) ist schon in neuer Fassung hochgeladen |
| Lohn LOGIK | 12/12 (03–14), Knet-Renderer + Stimme | 397–492 s (Ø ~434 s) | alle QA bestanden (37–45 s Länge), im Lager ersetzt. Danach Fuß-Schild ("pro Monat") unter die Münztürme verschoben (überdeckte kurz einen Wert) → zweiter Neu-Render 12/12, 297–373 s pro Video, alle QA bestanden, im Lager ersetzt (fertig 14.12. ~07:50 UTC) |
| Professor Clever | 12 versucht, 0 ersetzt | – | **Sicherheitsregel griff:** alle neuen Fassungen 62–73 s lang, QA-Grenze 50 s → alte Videos (66–79 s, ebenfalls über der Grenze) bleiben im Lager. Neuer Tafel-Look wirkt ab den nächsten Aufträgen. |
| Kochen für LAU | – | – | Kanal nicht verbunden, nicht neu gerendert |

**Für Regie/Qualität:** Die Quiz-Aufträge von KW 51 ergeben 62–79 s (Regelbuch-Ziel 35–45 s, QA max. 50 s). Kürzere
Fragen/Fakten nötig, sonst kann kein neues Quiz-Video die QA bestehen.
Upload-Slots der nächsten 24 h: alle belegt (hochgeladen oder im Lager), geprüft 14.12. ~06:45 UTC.

## Offene Stufen (Reihenfolge = Priorität für den Sonntags-Bau-Agenten)
1. Du hast RECHT: HD-Pixel-Art nach pixel_hd.py als Standard + pixelfx-Effekte (Hammer, Münzen, Blitz, Konfetti),
   3D-Spielzeug (toy_3d.png) als A/B-Test bei ca. jedem 5. Video (`"test": {"name": "stil_pixelhd_vs_3d"}`).
2. FITWISE: 3D-Low-Poly-Coach (fitwise3d.html) – Idee: wie bei Lohn LOGIK Posen/Bewegungsphasen einmalig mit three.js
   vorrendern (Sprite-Sheets), dann im Python-Renderer abspielen (kein Chrome in Actions nötig).
3. Professor Clever Teil 2: größerer Professor mit Schatten, Timer-Ring, "Frage x/5" in Kreide, Kommentar-Aufruf in der Blase.
4. Lohn LOGIK: Szenen Countdown "Schätz mal!", Ranking Platz 5 → 1, Berufs-Steckbrief; Berufs-Accessoires für Figuren.
5. Manim-Diagramme (quizgang kreis/balken, Lohn-Leiter), Openverse (Netzfreigabe nötig), kanal-eigene Fortschrittszähler.

