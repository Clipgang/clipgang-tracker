# Stand Werkzeuge & Optik (Merkliste)

Bres Wunsch (14.12.2026): **Stück für Stück**, pro Lauf nur einen offenen Punkt angehen, um das Limit zu schonen.
**Bre, 14.12.2026: erst ein Projekt komplett fertig machen, dann das nächste anfangen** (Du hast RECHT zuerst, FITWISE erst danach).
Wer einen Punkt erledigt, verschiebt ihn nach "Fertig" (mit Datum und Commit) und nimmt den nächsten erst im nächsten Lauf.
Details zu jedem Punkt: `3_bau.md` (Werkzeug-Ausbau, Render-Techniken) und `shorts/woche/2026-51/bau_werkzeuge.md`.

## Fertig
- 14.12.2026 Sound-Bibliothek `shorts/assets/sfx/` (67 CC0-Sounds, Wyzowl SFX Kit), `audio.sfx(name)`, Lizenzen in LIZENZEN.json.
- 14.12.2026 Beat-Sync `engine/takt.py` (Tempo aus der eigenen Musik, Reveals auf dem Schlag).
- 14.12.2026 Dopamin-Ebene `engine/dopamin.py` in allen Renderern: Punch-in, kein Stillstand > 3 s, Fortschrittsbalken,
  Wort-für-Wort-Untertitel (jura, gymfakten, gehaltscheck; y 1385).
- 14.12.2026 Lohn LOGIK: Knet-Renderer (Miniaturwelt, Knet-Figuren, Münztürme), feste Stimme Variante A.
- 14.12.2026 Professor Clever Teil 1: neue Kreidetafel mit Raumtiefe.
- 14.12.2026 Du hast RECHT Teil 1: `engine/pixelfx.py` (eigener Code statt pixelfx-JS): Licht-Pass (Glut um Fenster/Lampen,
  gerasterte Vignette), Impact-Shake beim Urteil (7 Frames), Partikel je Urteil (Illegal: Funken, bei Bußgeld Münzregen mit
  Münz-Sound; Legal: Konfetti; sonst Blitz + Ausrufezeichen). In jura.py eingebaut, Fehler schalten nur die Effekte ab.
  Testrender 20 s für 24,6 s Video. KW-51-Videos 03–14 zum Neu-Render eingetragen.
- 14.12.2026 Du hast RECHT Teil 2: HD-Figuren in `engine/pixel.py` (Licht links, Schattenseite rechts, 1-px-Kontur, Augen mit
  Glanzpunkt über Musterzeichen "e"; Sprites gecacht), Himmel in 7 Stufen mit Bayer-Rasterung, Gerichtshammer beim Urteil
  (pixelfx "hammer"), Vignette weicher. Testrender Böller, Essen am Steuer, Paket Nachbar ok. KW 51 erneut zum Neu-Render.
- 14.12.2026 Wissen: `wissen/viralitaet_2026-12.md`, Regeln in 2_regie/3_bau/4_qualitaet, Hypothesen in allen Regelbüchern.

- 20.12.2026 Lange Videos: `kanaele/lang.py` (16:9, 1080p, Kapitel, Satz-Untertitel, echter Timer bei FITWISE, Ranking-Leiste bei Lohn LOGIK, Wochenleiste bei Kochen, Thumbnail 1280x720, Zeitmarken). Neue Szenen: jura treppenhaus/baum_strasse/drei_dinge, FITWISE liegestuetz_falsch, Quiz zahlenstrahl, Kochen summe.vergleich.
- 16.12.2026 Du hast RECHT Teil 3: Mimik je Phase (pixel.STIMMUNG: neutral, nachdenklich bei der Abstimmung, beim Urteil
  froh/geschockt/nachdenklich je Effekt-Art; Brauen + Mund auf HD-Sprites), Parallax-Ebene `pixel.ferne()` (ferne Skyline
  driftet 1 px/s hinter allen Außenszenen, Wolken schneller), strasse() mit gerastertem Himmel. Wald-Szene ohne Skyline.
  Testrender Böller + Schnee-Sturz ok (24,6 s, je ~35 s Renderzeit lokal). Offene KW-Videos zum Neu-Render eingetragen.

- 16.12.2026 Du hast RECHT: offene KW-51-Videos mit Open/Closed Loops neu getextet. 3D-Spielzeug-A/B gestrichen (Bre: "passt so").
- 16.12.2026 FITWISE 3D: neuer Renderer `kanaele/gymfakten.py` (alter als `gymfakten_alt.py`, springt bei Fehlern ein).
  Vorgerendert mit three.js (Quellen `branding/fitwise3d/`, Assets `assets/fitwise/`): Low-Poly-Coach mit IK, 15 Animationen
  à 32 Frames; 5 Kulissen (studio, gym, park, schlafzimmer, kueche) mit gleicher Kamera; 29 eigene 3D-Icons. Neue Szenen:
  Übung (Checks, Wiederholungen/Timer, falsch→richtig), Statistik (Balken, Ring, Vergleich), Punkt-Karten mit Icon/Foto,
  Teaser-Karte, Open-Loop-Chip, Tag-Zähler, Konfetti/Funken, Shake, Blitz, Lichtstaub. Untertitel y 905 (über dem Coach).
  Neue Übungen = neue Animation in `branding/fitwise3d/fw_coach.html` + `node fw_render.js fw_coach.html <ordner> alle 32 <name>`.
- 16.12.2026 Professor Clever: Zeitbudget max. 44 s (Wissenssatz fällt von Stufe 1 an weg), Countdown 0,7-s-Takt mit
  Kreide-Ring, Kreidestaub bei der Auflösung, Schatten, sichtbarer Open Loop (`loops.chip`). Offene KW-51-Quiz neu gerendert.
- 16.12.2026 Lohn LOGIK: Münzregen + Wackler + Münz-Sound bei jeder Zahl-Auflösung, Open-Loop-Chip, Teaser-Schild.
- 16.12.2026 Kochen für LAU: Open-Loop-Chip, Teaser-Sticker, Konfetti + Wackler bei Preisen, Stimme mit natürlichen Einstellungen.
- 16.12.2026 Bre: Schrift darf sich nie überdecken. FITWISE begrenzt Bildtext auf y ≤ 880 (Untertitel ab 890).

## Offen (Reihenfolge = Priorität)
3. Professor Clever Teil 2: größerer Professor mit Schatten, Timer-Ring, "Frage x/5" in Kreide, Punkte-Kreise.
4. Kamera-Hilfsfunktion `engine/kamera.py` mit den Werten aus 3_bau.md (Smootherstep-Fahrten, Punch-in auf Pointe-Wörter, Shake).
5. Untertitel-Position nach Recherche testen (y ≈ 1150–1300 statt 1385), Loop-Schnitt ohne Musik-Fade-out.
6. Manim für animierte Balken/Rankings (Lohn LOGIK, Professor Clever).
7. Remotion/Blender-Pipeline (Story-Shorts, Highlight-Szenen); Lizenz in LIZENZEN.md festhalten.
8. Openverse-Sounds (aus der Bau-Umgebung gesperrt, braucht anderen Weg).
9. Prüfen, ob "Shorts Series" und KI-Kennzeichnung per API gehen (sonst Bre in Studio).
