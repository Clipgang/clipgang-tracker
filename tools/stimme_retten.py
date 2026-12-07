"""Holt eine Stimme aus einem fertigen Vorschauvideo zurück und legt sie fest.

1. Demucs trennt Stimme und Musik/Sounds.
2. Der erste gesprochene Abschnitt (Hook) wird bis zur ersten längeren Pause ausgeschnitten.
3. Ergebnis: shorts/assets/stimmen/<kanal>.wav + .txt (Text dazu) -> ab jetzt wird genau diese Stimme geklont.
Aufruf: python tools/stimme_retten.py video.mp4 kanal "gesprochener Hook-Text" [start_sek]
"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

video, kanal, text = sys.argv[1], sys.argv[2], sys.argv[3]
start = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-t", "20", "-ac", "2", "-ar", "44100", "/tmp/roh.wav"],
               check=True)
subprocess.run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-o", "/tmp/demucs", "/tmp/roh.wav"],
               check=True)
voc, sr = sf.read("/tmp/demucs/htdemucs/roh/vocals.wav", dtype="float32")
voc = voc.mean(axis=1) if voc.ndim > 1 else voc
fen = int(0.02 * sr)
rms = np.array([np.sqrt(np.mean(voc[i:i + fen] ** 2)) for i in range(0, len(voc) - fen, fen)])
schwelle = max(1e-4, np.percentile(rms, 90) * 0.06)
i0 = int(start / 0.02)
while i0 < len(rms) and rms[i0] < schwelle:
    i0 += 1
i, still = i0, 0
while i < len(rms):
    still = still + 1 if rms[i] < schwelle else 0
    if still * 0.02 >= 0.27 and (i - i0) * 0.02 > 4:
        break
    i += 1
ende = i - still
stueck = voc[max(0, (i0 - 3) * fen):(ende + 5) * fen]
print(f"Abschnitt {i0 * 0.02:.2f}s bis {ende * 0.02:.2f}s ({len(stueck) / sr:.1f}s)")
ziel = os.path.join("shorts", "assets", "stimmen")
os.makedirs(ziel, exist_ok=True)
stueck = stueck / max(1e-6, np.max(np.abs(stueck))) * 0.9
sf.write(os.path.join(ziel, f"{kanal}.wav"), stueck, sr)
open(os.path.join(ziel, f"{kanal}.txt"), "w", encoding="utf-8").write(text)
