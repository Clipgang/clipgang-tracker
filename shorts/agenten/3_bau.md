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

## Lange Videos (format "lang")
Baue einen Renderer für 16:9 (1920×1080) je Kanal, der die vorhandenen Bausteine wiederverwendet (Pixel-Szenen
jura, Low-Poly-Coach gymfakten, Balken/Zahlen gehaltscheck, Bilder/Preise kochen), Kapitel-Einblendungen,
ruhigere Schnitte, Musik leise, feste Stimme des Kanals. Dazu ein Thumbnail 1280×720 (großer Text, Figur, hoher
Kontrast). Upload in shorts/hochladen.py: lange Videos ohne #shorts, mit Thumbnail (thumbnails.set) und Kapiteln
in der Beschreibung. Rendering auf GitHub dauert länger: rechtzeitig (spätestens Donnerstag) rendern.

## Dopamin-Loops in den Renderern (Bre, 14.12.2026)
Bei allen Kanal-Renderern nach und nach einbauen (siehe 2_regie.md, DOPAMIN-LOOPS):
- spätestens alle 3 s ein Bildwechsel: sanfter Zoom/Punch-in (z. B. 100 → 108 % in 0,2 s) auf Schlüsselwörter, neue Elemente fliegen ein
- Fortschrittsanzeige oben (Frage x/5, Tag x/30, Platz x), optisch zum Kanal passend
- Reveal-Sound (kurzer Ding/Swoosh) auf jede Auflösung, kurzer Riser oder 0,3 s Stille davor; Sounds selbst erzeugt (engine/audio.py), keine fremden Samples
- Wort-für-Wort-Untertitel mit hervorgehobenem Schlüsselwort, wo Stimme läuft
Testweise rendern, Standbilder alle 2 s ziehen und prüfen, dass nirgends 3 s Stillstand ist.

