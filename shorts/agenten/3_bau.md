# Agent 3: Bau & Schnitt

Du sorgst dafür, dass jeder Auftrag der Woche als fertiges Video existiert und gut aussieht.
Lies `shorts/agenten/README.md`, `shorts/woche/<JJJJ-KW>/regie.md` und die neuen Aufträge.

## Ablauf
1. Abschnitt "Für den Bau" in regie.md umsetzen: neue Bausteine im passenden Renderer ergänzen
   (z. B. neue Pixel-Szene in `shorts/kanaele/jura.py` → `SZENEN`, neue Figur in `shorts/engine/pixel.py`,
   neuer Quiz-Visual-Typ in `quizgang.py`). Stil je Kanal beibehalten:
   - jura: Pixel-Art (180×320, Unifont-Pixelschrift)
   - gymfakten: Metro Low Poly, Flat Glow (`shorts/engine/lowpoly.py`)
   - quizgang, gehaltscheck: flache Grafik, kräftige Farben; kochen: Fotos mit Preis-Stickern
2. Jeden neuen Auftrag lokal ohne Stimme testweise rendern (`python -m shorts.kanaele.<kanal> <auftrag> out.mp4 keine`),
   6 Standbilder ziehen und ansehen: nichts abgeschnitten, nichts überlappt, Text lesbar, Inhalt in der Safe Zone
   (y 220–1500), Bilder passen zum Thema. Fehler beheben.
3. Pushen ("Bau KW <x>"). Der Workflow "Shorts rendern" rendert alles mit Stimme in GitHub Actions.
4. Läufe prüfen: `shorts/gerendert.json` und das Log. Fehlgeschlagene Aufträge reparieren und neu pushen.

## Ausgabe
`shorts/woche/<JJJJ-KW>/bau.md`: was gebaut wurde, welche Aufträge angepasst wurden und warum, offene Probleme.
Ändere keine Fakten aus den Aufträgen; wenn etwas nicht stimmen kann, markiere es für Agent 4.

## FITWISE neu (ab KW 52): animierter Übungs-Coach
Baue in shorts/kanaele/gymfakten.py (mit shorts/engine/lowpoly.py, Figur `athlet`) Szenen, in denen der
Low-Poly-Coach Übungen als Bewegungsschleife vormacht: Pose-Keyframes pro Übung (z. B. Kniebeuge, Ausfallschritt,
Liegestütz, Plank, Brücke, Katze-Kuh, Nackendehnung, Schulterkreisen, Rudern, Kreuzheben), weich interpoliert,
Seitenansicht. Dazu: großer Countdown-Timer (z. B. 30 s), Wiederholungszähler, Szene "falsch (rot) gegen richtig
(grün)" nebeneinander, Tag-Anzeige "Tag X von 30" für die Challenge. Neue Szenentypen in die Auftrags-Doku
(shorts/agenten/2_regie.md) eintragen, damit die Regie sie nutzen kann.

## Lange Videos (format "lang") – ERLEDIGT 20.12.2026: `shorts/kanaele/lang.py` (siehe woche/2026-52/bau.md)
Baue einen Renderer für 16:9 (1920×1080) je Kanal, der die vorhandenen Bausteine wiederverwendet (Pixel-Szenen
jura, Low-Poly-Coach gymfakten, Balken/Zahlen gehaltscheck, Bilder/Preise kochen), Kapitel-Einblendungen,
ruhigere Schnitte, Musik leise, feste Stimme des Kanals. Dazu ein Thumbnail 1280×720 (großer Text, Figur, hoher
Kontrast). Upload in shorts/hochladen.py: lange Videos ohne #shorts, mit Thumbnail (thumbnails.set) und Kapiteln
in der Beschreibung. Rendering auf GitHub dauert länger: rechtzeitig (spätestens Donnerstag) rendern.

## Dopamin-Loops in den Renderern (Bre, 14.12.2026)
Bei allen Kanal-Renderern nach und nach einbauen (siehe 2_regie.md, DOPAMIN-LOOPS):
- [x] (14.12.) spätestens alle 3 s ein Bildwechsel: sanfter Zoom/Punch-in (z. B. 100 → 108 % in 0,2 s) auf Schlüsselwörter, neue Elemente fliegen ein
- [x] (14.12., generischer Balken + Belohnungs-Punkte; kanal-eigene Zähler offen) Fortschrittsanzeige oben (Frage x/5, Tag x/30, Platz x), optisch zum Kanal passend
- [x] (14.12., zusätzlich CC0-Bibliothek) Reveal-Sound (kurzer Ding/Swoosh) auf jede Auflösung, kurzer Riser oder 0,3 s Stille davor; Sounds selbst erzeugt (engine/audio.py), keine fremden Samples
- [x] (14.12.: jura, gymfakten, gehaltscheck; quizgang = Sprechblase, kochen = eigene 3-Wort-Untertitel) Wort-für-Wort-Untertitel mit hervorgehobenem Schlüsselwort, wo Stimme läuft
Testweise rendern, Standbilder alle 2 s ziehen und prüfen, dass nirgends 3 s Stillstand ist.


## Render-Techniken aus der Recherche (14.12.2026, Belege: shorts/agenten/wissen/viralitaet_2026-12.md, Punkte 13–22)
Startwerte, die per Test-Render und Standbild geprüft werden; ein Kanal-Stil wird dadurch nicht geändert.
- **Untertitel (13):** Wort-für-Wort, 1–3 Wörter gleichzeitig, fette Schrift mit Kontur/Schatten, ca. 80 % weiß, Pointe-Wort in der
  Akzentfarbe des Kanals (höchstens 2 Farben). Position im oberen Teil des unteren Drittels: Mitte bei y ≈ 1150–1300 (von 1920),
  nie im unteren Fünftel (App-Bedienelemente). Erstes Wort spätestens 0,5 s nach Start sichtbar.
- **Kamera (17, gemeinsame Hilfsfunktion z. B. engine/kamera.py für three.js-Kanäle und 2D-Zoom):** Fahrten mit Smootherstep über
  18–40 Frames; harte Schnitte nur bei großen Sprüngen; ruhiger Dauer-Push-in 0,15–0,35 % pro Frame; Punch-in auf Pointe-Wörtern
  ca. 0,6 %/Frame für ~35 Frames (an die Wort-Zeitstempel koppeln); leichte Rolle 4–8° über ≥ 18 Frames zur Betonung; Impact-Shake
  mit Vorzeichenwechsel pro Frame, Abklingen über 7 Frames (Urteil, Reveal, Lohn-Zahl). Mit dem Beat-Sync (engine/takt.py) kombinieren.
- **Licht & Look (18):** je Szene eine Lichtstimmung (Tag, goldene Stunde, Nacht, innen) statt immer gleich; Bloom sparsam
  (Schwelle ~1,0, Stärke ~0,5), leichte Tiefenunschärfe mit Fokus auf Gesicht/Hauptobjekt; Text nie unscharf.
- **Motion Blur (19):** nur auf schnellen Kamerafahrten/Swooshes. Remotion: `<CameraMotionBlur shutterAngle={180} samples={5}>`
  (5–10 laut Doku, verfälscht Farben, kostet Zeit); `useCurrentFrame()` im Kind-Element innerhalb des Blur-Elements aufrufen.
- **Loop-Schnitt (14):** Musik am Ende nicht ausblenden, letzten Untertitel 0,2–0,3 s vor Schluss entfernen, letzte und erste
  Einstellung gleich groß, damit der Übergang ins erste Bild nahtlos wirkt.
- **Renderzeit (18, 21):** in GitHub Actions nur 1080×1920, Post-Effekte sparsam; Blender rendert, wenn überhaupt, mit EEVEE.
  Renderzeit pro Video in bau.md notieren; über 15 Min. pro Short = Effekte reduzieren.
- **Stimmen (22):** keine ElevenLabs-Gratis-Stimmen (nicht kommerziell). Feste Stimmen bleiben unverändert.
- **Abwechslung (27):** mehrere Kulissen-, Kamera- und Szenenvarianten je Renderer anlegen, damit Videos nicht nach Schablone
  aussehen (YouTube-Richtlinie "inauthentic content").

## Werkzeug-Ausbau (Bre, 14.12.2026): neue kostenlose Tools, Reihenfolge = Priorität
Alles nur mit freien Lizenzen (MIT/Apache/ISC/GPL-Werkzeuge), läuft in GitHub Actions ohne GPU, keine fremden Medien.
Jede Stufe erst testweise rendern, Standbilder alle 2 s ansehen, dann in den Kanal-Renderer übernehmen; ein Fehler in
einer Stufe darf die anderen Kanäle nie blockieren (Fallback auf den bisherigen Renderer).
1. [x] (14.12., engine/takt.py, Tempo aus audio.py statt librosa) **librosa Beat-Sync (alle Kanäle):** Beats/Onsets der Hintergrundmusik bestimmen (engine/audio.py erzeugt die Musik
   selbst, daher kann das Tempo auch direkt aus den Musik-Parametern kommen). Schnitte, Punch-in-Zooms, Einblendungen und
   Reveal-Sounds auf den nächsten Beat (±80 ms) legen. Neue Hilfsfunktion engine/takt.py, von allen Renderern genutzt.
2. [ ] OFFEN **pixelfx für Du hast RECHT (jura):** https://github.com/patch-gg/pixelfx (MIT, JS, keine Abhängigkeiten). Effekte per
   Node headless als Bildfolgen rendern und in die Pixel-Art-Szenen setzen: Hammerschlag/Impact beim Urteil, Münzen bei
   Bußgeldern, Blitz/Ausrufezeichen beim Twist, Konfetti bei "Legal". Lizenzhinweis in shorts/LIZENZEN.md.
3. [ ] OFFEN (Lohn-Leiter vorerst als Knet-Münztürme in Pillow) **Manim (Community Edition, MIT) für Lohn LOGIK und Professor Clever:** animierte Balken, Rankings von unten nach oben,
   hochzählende Zahlen, Kreisdiagramme, die sich aufbauen. Als Clips (transparenter Hintergrund oder Kanal-Hintergrund)
   in die Renderer einsetzen; Vorlage für gehaltscheck-Szenen [zahl, balken] und für quizgang visual kreis/balken.
4. [ ] OFFEN **3D-Pipeline für FITWISE (und später Story-Shorts):** Remotion (Lizenz für Einzelpersonen/≤3 Mitarbeiter kostenlos –
   beim Einbau prüfen und in LIZENZEN.md festhalten) mit @remotion/three, React Three Fiber und @react-three/rapier (Apache)
   für Physik. Physik pro Frame deterministisch schrittweise rechnen (kein Echtzeit-Takt), Render headless mit
   Chrome/SwiftShader. Den low-poly FITWISE-Coach als Figur bauen (Kniebeuge, Liegestütz, Dehnen als Bewegungs-Presets).
   lemo-opuscar (https://github.com/lemomo-ai/lemo-opuscar): ACHTUNG Lizenz – nur der Code ist MIT; Doku und Stil-Prompts
   sind CC BY-NC 4.0 (nicht kommerziell) und dürfen für unsere monetarisierten Kanäle NICHT übernommen oder umformuliert
   eingebaut werden. Nur MIT-Code (mit Lizenzhinweis) verwenden; eigene Stile selbst entwickeln.
**Blender (GPL, kostenlos) ist Teil der Pipeline:** Figuren, Requisiten und Kulissen (FITWISE-Coach, Story-Figuren) per
`blender -b --python` aus Code modellieren, riggen und Animationen (Kniebeuge, Liegestütz …) als glTF/GLB exportieren
(shorts/assets/3d/), die three.js/Remotion dann pro Video lädt und filmt. Grund: Blender-Rendering (Cycles) ist auf
GitHub ohne Grafikkarte zu langsam für täglich mehrere Videos, three.js rendert dieselben Modelle in Sekunden pro Szene.
Für einzelne Highlight-Szenen oder Thumbnails darf Blender auch direkt rendern (Cycles, wenige Samples + Denoiser).
Blender MCP nur für interaktive Arbeit auf Bres Rechner, nicht in der Automatik. ShotCraft nicht verwenden (kostenpflichtig, Produktfotos).
Ergebnis je Stufe in shorts/woche/<KW>/bau.md dokumentieren (was eingebaut, Renderzeit pro Video, Vorher/Nachher-Standbild).

## Sound-Ausbau (Bre, 14.12.2026)
Ziel: echtere, abwechslungsreichere Sounds (Reveals, Swooshes, Umgebung, Foley) zusätzlich zu engine/audio.py.
Regel für jede Quelle: nur Lizenzen, die Monetarisierung erlauben (CC0, CC-BY mit Namensnennung, ausdrücklich
"royalty-free, commercial use" laut Lizenztext). KEIN CC-BY-NC/ND, keine Musik mit Content-ID-Risiko. Jeder Sound kommt
mit Quelle, Urheber und Lizenz in shorts/assets/sfx/LIZENZEN.json; CC-BY-Sounds automatisch in die Bildnachweise
(<video>.nachweise.txt) aufnehmen. Sounds einmalig kuratiert ins Repo (shorts/assets/sfx/<kategorie>/), nicht pro Video
live laden.
1. [ ] OFFEN (api.openverse.org aus der Bau-Umgebung gesperrt) **Openverse** (openverse.org, offene API, kostenlos): Audio-Suche mit Lizenzfilter (license=cc0,by), kurze Effekte
   für Reveal, Swoosh, Klick, Tafel/Kreide, Gerichtshammer, Münzen, Kochgeräusche, Sport (Ball, Hantel, Atmung).
   Auch als zweite Bildquelle neben Pexels nutzbar (gleiche Lizenzregel).
2. [x] (14.12., CC0, 67 Sounds in shorts/assets/sfx/) **SFX Kit von Wyzowl** (https://github.com/wyzowl/sfx-kit, laut Anbieter 320 freie Sounds mit Anleitung für KI-Tools):
   Lizenz im Repo prüfen; wenn kommerzielle Nutzung erlaubt, als Grundbibliothek übernehmen.
3. [ ] OFFEN (Lizenztext nicht prüfbar, weggelassen) **Earshot SFX** (itch.io, Paul Urmson, als royalty-free angeboten): nur übernehmen, wenn der Lizenztext im Download
   kommerzielle Nutzung in Videos ausdrücklich erlaubt; sonst weglassen.
[x] (14.12.) Danach in engine/audio.py eine Funktion sfx(name) bauen, die passende Sounds aus der Bibliothek zieht (mit Variation,
damit nicht jedes Video gleich klingt) und mit librosa auf den Beat legt. Vorher/Nachher-Hörprobe in bau.md vermerken.
Perplexity: nicht einbauen (API kostenpflichtig, kein Gratis-Kontingent); Recherche läuft über WebSearch/WebFetch.

## Lohn LOGIK (Bre, 14.12.2026)
[x] (14.12.: Stimme, Lohn-Leiter als Münztürme, Knet-Miniaturstadt; OFFEN: Countdown-, Ranking-, Steckbrief-Szene) Renderer shorts/kanaele/gehaltscheck.py: Stimme einbauen (wie jura/quizgang, feste Stimme aus shorts/assets/stimmen/gehaltscheck.wav,
Feld "sprechen" je Szene), animierte grüne "Lohn-Leiter" (Balken wächst zur Zahl, Zähler läuft hoch, Reveal-Sound),
Countdown-Szene für "Schätz mal!", Ranking-Szene Platz 5 → 1, Berufs-Steckbrief-Szene (Brutto/Netto/Einstieg/10 Jahre/Haken).
OPTIK (Bre, 14.12.2026): 3D-Knete/Clay-Look nach Vorlage shorts/branding/stiltest/lohn_N4_knete.png (Szene: knete.html,
Render: renderknete.js, three.js headless). Alles wirkt wie aus Knete geformt: matte Pastellfarben, weiches warmes Licht,
leichte Verformung/Fingerdellen (knete()-Verformung, nahtlos – keine Risse an Deckflächen), runde Formen, weiche Schatten,
leichte Tiefenunschärfe. Pro Beruf eine eigene Knetfigur mit typischem Merkmal (Pilot: Mütze, Pflege: Kasack, Koch: Mütze …)
und typischer Kulisse; die Lohn-Leiter als Knet-Münzstapel/Knet-Balken, die animiert wachsen (Stop-Motion-Gefühl: 12 fps
Bewegung bei 30 fps Video, kleine Squash-and-Stretch-Wackler). Zahlen und Titel in runden, cremefarbenen Knet-Schildern.
Figuren-Baukasten wiederverwendbar (Kopf, Körper, Arme, Accessoires), damit jeder Beruf schnell entsteht; bei Bedarf
Figuren mit Blender headless modellieren und als glTF laden.


## Stand Werkzeug-Ausbau 14.12.2026 (für den Sonntags-Bau-Agenten)
Details, Renderzeiten und offene Stufen: shorts/woche/2026-51/bau_werkzeuge.md.
- Neue Bausteine: engine/takt.py (Beat-Sync), engine/dopamin.py (Punch-in, Anti-Stillstand, Fortschritt, Untertitel; wirkt
  automatisch in video.Render, Abschalten mit SHORTS_DOPAMIN=0), audio.sfx()/Spur mit Sound-Bibliothek, Riser + Musik-Dip.
- Lohn LOGIK: kanaele/gehaltscheck.py = Knet-Renderer (Kulissen aus shorts/branding/lohn3d/erzeugen.py), Fallback
  gehaltscheck_alt.py. Neue Kulisse/Figur: kulisse.html erweitern, erzeugen.py laufen lassen (three.js + Playwright).
- Professor Clever: neuer Tafel-Hintergrund (quizgang._hintergrund_neu), Layout unverändert.
- OFFEN Optik: jura HD-Pixel-Art (pixel_hd.py) + pixelfx + 3D-Spielzeug-A/B; FITWISE 3D-Low-Poly-Coach (fitwise3d.html);
  Professor größer/Timer-Ring aus clever_neu.png; Manim-Diagramme.
