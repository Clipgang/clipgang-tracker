"""Stimmvergleich FITWISE: drei neu entworfene Stimmen (A, B, C) als MP3, nur Stimme und mit Musik."""
import os, subprocess, sys
import soundfile as sf
sys.path.insert(0, os.getcwd())
from shorts.engine import stimme, audio  # noqa: E402

TEXT = ("Du sitzt den ganzen Tag? Dann mach das hier, dauert nur eine Minute. Füße hüftbreit, Hüfte nach hinten, "
        "Rücken gerade. Und jetzt langsam runter, und wieder hoch. Gut so! Den wichtigsten Punkt zeige ich dir gleich, "
        "den machen nämlich fast alle falsch.")
os.makedirs("stimmtest", exist_ok=True)
for v in ("a", "b", "c"):
    k = f"gymfakten_{v}"
    neu = stimme._qwen(stimme.sprechbar(TEXT), k)
    sp = audio.Spur(len(neu) / audio.SR + 1.0)
    sp.stimme(0.4, neu)
    sp.schreibe(f"/tmp/{k}_mix.wav", musik_seed=11, musik_gain=0.3)
    mix, _ = sf.read(f"/tmp/{k}_mix.wav", dtype="float32")
    for name, x in (("nur_Stimme", neu), ("mit_Musik", mix.mean(axis=1))):
        wav = f"/tmp/{k}_{name}.wav"
        sf.write(wav, x, stimme.SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16",
                        "-b:a", "160k", f"stimmtest/FITWISE_Stimme_{v.upper()}_{name}.mp3"], check=True)
    ref = os.path.join(stimme.FESTE_STIMMEN, f"{k}.wav")
    if os.path.exists(ref):
        os.makedirs("stimmtest/referenz", exist_ok=True)
        subprocess.run(["cp", ref, ref.replace('.wav', '.txt'), "stimmtest/referenz/"], check=False)
    print("fertig", k)
