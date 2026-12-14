# Stand Werkzeuge & Optik (Merkliste)

Bres Wunsch (14.12.2026): **Stück für Stück**, pro Lauf nur einen offenen Punkt angehen, um das Limit zu schonen.
Wer einen Punkt erledigt, verschiebt ihn nach "Fertig" (mit Datum und Commit) und nimmt den nächsten erst im nächsten Lauf.
Details zu jedem Punkt: `3_bau.md` (Werkzeug-Ausbau, Render-Techniken) und `shorts/woche/2026-51/bau_werkzeuge.md`.

## Fertig
- 14.12.2026 Sound-Bibliothek `shorts/assets/sfx/` (67 CC0-Sounds, Wyzowl SFX Kit), `audio.sfx(name)`, Lizenzen in LIZENZEN.json.
- 14.12.2026 Beat-Sync `engine/takt.py` (Tempo aus der eigenen Musik, Reveals auf dem Schlag).
- 14.12.2026 Dopamin-Ebene `engine/dopamin.py` in allen Renderern: Punch-in, kein Stillstand > 3 s, Fortschrittsbalken,
  Wort-für-Wort-Untertitel (jura, gymfakten, gehaltscheck; y 1385).
- 14.12.2026 Lohn LOGIK: Knet-Renderer (Miniaturwelt, Knet-Figuren, Münztürme), feste Stimme Variante A.
- 14.12.2026 Professor Clever Teil 1: neue Kreidetafel mit Raumtiefe.
- 14.12.2026 Wissen: `wissen/viralitaet_2026-12.md`, Regeln in 2_regie/3_bau/4_qualitaet, Hypothesen in allen Regelbüchern.

## Offen (Reihenfolge = Priorität)
1. FITWISE: 3D-Low-Poly-Coach, der Übungen vormacht (fitwise3d.html, three.js pro Szene), Timer, "Tag X von 30". ← als Nächstes
2. Du hast RECHT: HD-Pixel-Art (pixel_hd.py) + pixelfx-Effekte (Hammer, Münzen, Blitz, Konfetti); 3D-Spielzeug als A/B-Test.
3. Professor Clever Teil 2: größerer Professor mit Schatten, Timer-Ring, "Frage x/5" in Kreide, Punkte-Kreise.
4. Kamera-Hilfsfunktion `engine/kamera.py` mit den Werten aus 3_bau.md (Smootherstep-Fahrten, Punch-in auf Pointe-Wörter, Shake).
5. Untertitel-Position nach Recherche testen (y ≈ 1150–1300 statt 1385), Loop-Schnitt ohne Musik-Fade-out.
6. Manim für animierte Balken/Rankings (Lohn LOGIK, Professor Clever).
7. Remotion/Blender-Pipeline (Story-Shorts, Highlight-Szenen); Lizenz in LIZENZEN.md festhalten.
8. Openverse-Sounds (aus der Bau-Umgebung gesperrt, braucht anderen Weg).
9. Prüfen, ob "Shorts Series" und KI-Kennzeichnung per API gehen (sonst Bre in Studio).
