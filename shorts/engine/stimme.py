"""Kostenlose deutsche Stimmen, lokal erzeugt (in GitHub Actions, CPU).

Varianten:
  qwen             Qwen3-TTS (Apache 2.0): pro Kanal wird eine eigene Stimme per Beschreibung
                   entworfen (VoiceDesign) und dann für alle Sätze geklont -> gleichbleibende Stimme
  chatterbox_echt  Chatterbox Multilingual (MIT), geklont von echten Aufnahmen der
                   Thorsten-Voice-Datenbank (CC0, ausdrücklich für Sprachsynthese freigegeben)
  chatterbox       Chatterbox Standardstimme
  piper            Piper de_DE-thorsten-high (schnell, Rückfallebene)

Ergebnis immer: numpy-Array, mono, 44,1 kHz. Text wird vorher sprechfreundlich gemacht.
"""
import os
import re
import subprocess
import tempfile
import urllib.request
import wave

import numpy as np

SR = 44100
FESTE_STIMMEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "stimmen")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache")
PIPER_BASIS = "https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/high/"
_modelle = {}

# Stimmen-Design pro Kanal (Qwen VoiceDesign)
STIMMEN = {
    "kochen": "A young German woman in her mid-twenties. Warm, friendly, relaxed voice, casual and "
              "conversational like talking to a good friend in the kitchen. Natural standard German, "
              "lively but not rushed.",
    # Gym: ruhiger als die erste Version (07.12.2026: "etwas überdreht, gefühlt schreit er")
    # FITWISE: feste Stimme = Variante A aus dem Vergleich vom 16.12.2026 (ruhiger Trainer, natürliche Einstellungen)
    "gymfakten": "A German man in his late twenties with a calm, grounded and warm voice, like an experienced personal "
                 "trainer talking to one client. Relaxed natural pace, small smile in the voice, soft natural pauses, "
                 "never hyped or shouting, natural standard German without accent.",
    # FITWISE: Stimmvergleich 16.12.2026 (Bre wählt A, B oder C)
    "gymfakten_a": "A German man in his late twenties with a calm, grounded and warm voice, like an experienced personal "
                   "trainer talking to one client. Relaxed natural pace, small smile in the voice, soft natural pauses, "
                   "never hyped or shouting, natural standard German without accent.",
    "gymfakten_b": "A German woman in her early thirties with a warm, clear and motivating voice, like a friendly "
                   "physiotherapist explaining an exercise. Calm, confident, natural conversational rhythm, standard "
                   "German without accent, no acting.",
    "gymfakten_c": "A young German man in his mid-twenties, relaxed and positive like a gym buddy giving a good tip, "
                   "casual and natural, lively melody but not loud, natural pauses, casual standard German.",
    "jura": "A German man around thirty with a calm, friendly and trustworthy voice, like a popular explainer "
            "podcast host. Natural conversational rhythm, clear standard German without accent.",
    "jura_a": "A German woman in her late twenties with a warm, clear and natural voice, like a friendly radio "
              "presenter. Relaxed conversational pace, precise articulation, standard German without accent, "
              "no theatrical acting.",
    "jura_b": "A German man around thirty with a calm, friendly and trustworthy voice, like a popular explainer "
              "podcast host. Natural conversational rhythm, clear standard German without accent.",
    "jura_c": "A young German woman in her early twenties, bright, lively and natural voice, speaks like she is "
              "telling a friend something surprising, casual standard German, not exaggerated.",
    "gehaltscheck": "A German man around thirty, curious and lively voice like the host of a popular "
                    "knowledge podcast, natural standard German, engaging rhythm.",
    # Lohn LOGIK: Stimmvergleich 14.12.2026 (Bre wählt A, B oder C)
    "gehaltscheck_a": "A German man in his early thirties with a calm, clear and trustworthy voice, like a respected "
                      "business news anchor explaining money in plain words. Confident, matter-of-fact, relaxed pace, "
                      "slight smile in the voice, natural standard German without accent.",
    "gehaltscheck_b": "A German woman around thirty with a clear, confident and friendly voice, like a popular finance "
                      "explainer on social media. Direct, modern, a bit witty, natural conversational rhythm, "
                      "standard German without accent.",
    "gehaltscheck_c": "A young German man in his mid-twenties, energetic but not shouting, curious and slightly "
                      "cheeky like a creator revealing surprising salary facts to a friend. Natural pauses, lively "
                      "melody, casual standard German.",
    # Rate MAL: Professor Clever (Strichmännchen-Moderator, ab 07.12.2026)
    # Stimme C aus dem Vergleich vom 07.12.2026 (von Bre ausgewählt)
    "quizgang": "A German professor around sixty with a warm, slightly raspy, deep voice, humorous and charismatic "
                "like a famous quiz show host, strong melody in his speech, dramatic little pauses, gets excited "
                "and proud when revealing an answer, natural standard German.",
    "quizgang_a": "An older German university professor in his sixties, very expressive and animated, wide pitch "
                  "variation, playful and theatrical, enthusiastic like a beloved TV science presenter, sometimes "
                  "dramatic, clear standard German.",
    "quizgang_b": "An older German university professor in his sixties, very expressive and animated, wide pitch "
                  "variation, playful and theatrical, enthusiastic like a beloved TV science presenter, sometimes "
                  "dramatic, clear standard German.",
    "quizgang_c": "A German professor around sixty with a warm, slightly raspy, deep voice, humorous and charismatic "
                  "like a famous quiz show host, strong melody in his speech, dramatic little pauses, gets excited "
                  "and proud when revealing an answer, natural standard German.",
    "standard": "A young German speaker with a natural, friendly and clear voice, standard German.",
}
AUSSPRACHE = {"Currypulver": "Körrypulver", "Curry": "Körry", "Dal": "Daal", "Schoenfeld": "Schönfeld",
              "Contreras": "Kontreras", "Mealprep": "Miel-Präp", "Workout": "Wörkaut", "Gym": "Dschimm"}
IMMER = {"Zeichen 315": "Zeichen dreihundertfünfzehn", "pro Portion": "pro Por-tion"}
REF_TEXT = ("Hallo und herzlich willkommen! Heute schauen wir uns etwas an, das wirklich jeder kennt, "
            "und ich erkläre dir in wenigen Sekunden, worauf es ankommt.")


# Wie eine Stimme erzeugt wird: "direkt" = VoiceDesign spricht jeden Satz selbst (lebendiger),
# sonst wird die entworfene Stimme geklont ("ref" = Referenztext, "base" = Modellgröße).
REF_LEBHAFT = ("Na, da bist du ja! Wunderbar! Heute wird es richtig spannend. Ich verrate dir etwas, das kaum "
               "jemand weiß, und du wirst staunen. Aha, wusste ich es doch!")
MODUS = {
    # Natürlicher: großes Modell, weiche Satzenden, natürliche Pausen, leichter Raumklang
    "quizgang": {"ref": REF_LEBHAFT, "base": "1.7B", "am_stueck": True, "raum": True},
    "jura": {"base": "0.6B", "am_stueck": True, "raum": True},   # 1.7B verhaspelt sich mit der Jura-Referenz
    "quizgang_a": {"direkt": True},
    "gehaltscheck_a": {"base": "0.6B", "am_stueck": True, "raum": True},
    # Lohn LOGIK: feste Stimme = Variante A (Bre, 14.12.2026), gleiche Einstellungen wie beim Stimmvergleich
    "gehaltscheck": {"base": "0.6B", "am_stueck": True, "raum": True},
    "gehaltscheck_b": {"base": "0.6B", "am_stueck": True, "raum": True},
    "gehaltscheck_c": {"base": "0.6B", "am_stueck": True, "raum": True},
    "gymfakten": {"base": "0.6B", "am_stueck": True, "raum": True},
    "gymfakten_a": {"base": "0.6B", "am_stueck": True, "raum": True},
    "gymfakten_b": {"base": "0.6B", "am_stueck": True, "raum": True},
    "gymfakten_c": {"base": "0.6B", "am_stueck": True, "raum": True},
    # Kochen für LAU: natürlicher (16.12.2026), gleiche Einstellungen wie Du hast RECHT
    "kochen": {"base": "0.6B", "am_stueck": True, "raum": True},
    "quizgang_b": {"ref": REF_LEBHAFT, "base": "1.7B"},
    "quizgang_c": {"ref": REF_LEBHAFT, "base": "1.7B"},
}


def sprechbar(text, variante="qwen"):
    """Zeichen, die TTS-Modelle oft falsch lesen, ausschreiben."""
    t = text
    def _betrag(m):
        e, c = int(m.group(1)), int(m.group(2))
        return f"{c} Cent" if e == 0 else (f"{e} Euro {c}" if c else f"{e} Euro")
    t = re.sub(r"(\d+),(\d{2}) ?€", _betrag, t)
    ersetzen = [("€", " Euro"), ("§§", "Paragrafen"), ("§", "Paragraf "), ("&", " und "), ("=", " gleich "),
                ("%", " Prozent"), ("Abs.", "Absatz"), ("StVO", "Straßenverkehrsordnung"), ("z. B.", "zum Beispiel"),
                ("\"", ""), ("„", ""), ("“", ""), ("”", ""), ("‚", ""), ("‘", ""), ("»", ""), ("«", ""),
                ("...", "."), ("…", "."), (" - ", ", "), (" – ", ", ")]
    for a, b in ersetzen:
        t = t.replace(a, b)
    # Aussprache-Hilfen für Wörter, die TTS-Modelle falsch lesen (Agent 4 ergänzt die Liste)
    for a, b in (AUSSPRACHE if variante == "piper" else {}).items():
        t = re.sub(rf"\b{a}", b, t)
    for a, b in IMMER.items():
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def _saetze(text):
    teile = re.split(r"(?<=[.!?])\s+", text)
    return [s for s in teile if s.strip()]


def _wav_lesen(pfad, weich=False):
    ziel = pfad + ".44k.wav"
    # weich: Satzende nicht hart abschneiden (Ausklingen und Absenken der Stimme bleibt hörbar)
    filt = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse,"
            "silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.15,areverse") if weich else (
            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pfad, "-ac", "1", "-ar", str(SR),
                    "-af", filt, ziel], check=True)
    with wave.open(ziel) as w:
        roh = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if not len(roh):
        return np.zeros(0, dtype=np.float32)
    return roh / max(1e-4, np.max(np.abs(roh))) * 0.85


def _np_wav(arr, sr):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        pfad = t.name
    pcm = (np.clip(arr, -1, 1) * 32767).astype(np.int16)
    with wave.open(pfad, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return pfad


def _verbinden(stuecke, pause=0.18):
    stille = np.zeros(int(pause * SR), dtype=np.float32)
    out = []
    for i, s in enumerate(stuecke):
        out.append(s)
        if i < len(stuecke) - 1:
            out.append(stille)
    return np.concatenate(out) if out else np.zeros(1, dtype=np.float32)


# ---------------- Piper ----------------
def _piper(text, pfad):
    if "piper" not in _modelle:
        os.makedirs(CACHE, exist_ok=True)
        for endung in (".onnx", ".onnx.json"):
            ziel = os.path.join(CACHE, "de_DE-thorsten-high" + endung)
            if not os.path.exists(ziel):
                urllib.request.urlretrieve(PIPER_BASIS + "de_DE-thorsten-high" + endung, ziel)
        from piper import PiperVoice
        _modelle["piper"] = PiperVoice.load(os.path.join(CACHE, "de_DE-thorsten-high.onnx"))
    stimme = _modelle["piper"]
    with wave.open(pfad, "wb") as w:
        if hasattr(stimme, "synthesize_wav"):
            stimme.synthesize_wav(text, w)
        else:
            stimme.synthesize(text, w)


# ---------------- Thorsten-Referenz (echte Aufnahmen, CC0) ----------------
def thorsten_echt():
    """Holt 3-4 echte Aufnahmen aus der Thorsten-Voice-Datenbank und hängt sie zu ~12 s zusammen."""
    ziel = os.path.join(CACHE, "referenz_thorsten_echt.wav")
    if os.path.exists(ziel):
        return ziel
    from huggingface_hub import hf_hub_download, list_repo_files
    repo = "Thorsten-Voice/TV-44kHz-Full"
    dateien = list_repo_files(repo, repo_type="dataset")
    wavs = [f for f in dateien if f.endswith(".wav") and "Neutral" in f]
    stuecke = []
    if wavs:
        for f in wavs[:40:10]:
            stuecke.append(_wav_lesen(hf_hub_download(repo, f, repo_type="dataset")))
    else:   # Datensatz als Parquet
        import io
        import pyarrow.parquet as pq
        pq_datei = next(f for f in dateien if f.endswith(".parquet") and "Neutral" in f)
        tabelle = pq.read_table(hf_hub_download(repo, pq_datei, repo_type="dataset")).to_pylist()
        for zeile in tabelle[:4]:
            audio = next(v for v in zeile.values() if isinstance(v, dict) and "bytes" in v)
            tmp = _np_wav(np.zeros(1), SR)
            with open(tmp, "wb") as fh:
                fh.write(audio["bytes"])
            stuecke.append(_wav_lesen(tmp))
    ref = _verbinden(stuecke, 0.3)[: SR * 14]
    os.makedirs(CACHE, exist_ok=True)
    os.replace(_np_wav(ref, SR), ziel)
    return ziel


# ---------------- Chatterbox ----------------
def _chatterbox(text, referenz=None):
    if "cb" not in _modelle:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _modelle["cb"] = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    m = _modelle["cb"]
    stuecke = []
    for satz in _saetze(text):     # Satzweise: verhindert abgeschnittene Enden
        kw = {"language_id": "de", "exaggeration": 0.4, "cfg_weight": 0.35, "temperature": 0.7}
        if referenz:
            kw["audio_prompt_path"] = referenz
        wav = m.generate(satz, **kw)
        stuecke.append(_wav_lesen(_np_wav(wav.squeeze().cpu().numpy(), m.sr)))
    return _verbinden(stuecke)


# ---------------- Qwen3-TTS ----------------
def _qwen(text, kanal, base_groesse=None, am_stueck=None):
    import torch
    from qwen_tts import Qwen3TTSModel
    cfg = MODUS.get(kanal, {})
    instruct = STIMMEN.get(kanal, STIMMEN["standard"])
    if "qwen_design" not in _modelle and (cfg.get("direkt") or not os.path.exists(
            os.path.join(FESTE_STIMMEN, f"{kanal}.wav"))):
        _modelle["qwen_design"] = Qwen3TTSModel.from_pretrained(
            "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    if cfg.get("direkt"):
        stuecke = []
        for satz in _saetze(text):
            wavs, sr = _modelle["qwen_design"].generate_voice_design(text=satz, language="German", instruct=instruct)
            stuecke.append(_wav_lesen(_np_wav(np.asarray(wavs[0], dtype=np.float32), sr)))
        return _verbinden(stuecke)
    key = "qwen_prompt_" + kanal
    ref_text = cfg.get("ref", REF_TEXT)
    groesse = base_groesse or cfg.get("base", "0.6B")
    base = "qwen_base_" + groesse
    key = key + "_" + groesse
    if key not in _modelle:
        # Feste Stimme: liegt eine Referenz im Repo, wird immer genau diese Stimme geklont.
        fest = os.path.join(FESTE_STIMMEN, f"{kanal}.wav")
        if os.path.exists(fest):
            import soundfile as sf
            ref, sr = sf.read(fest, dtype="float32")
            wavs = [ref]
            txt = fest[:-4] + ".txt"   # Text, der in der festen Referenz gesprochen wird
            if os.path.exists(txt):
                ref_text = open(txt, encoding="utf-8").read().strip()
            print(f"Stimme {kanal}: feste Referenz {fest}")
        else:
            wavs, sr = _modelle["qwen_design"].generate_voice_design(text=ref_text, language="German",
                                                                     instruct=instruct)
            ref_pfad = os.path.join(CACHE, f"referenz_{kanal}_qwen.wav")
            os.makedirs(CACHE, exist_ok=True)
            os.replace(_np_wav(np.asarray(wavs[0], dtype=np.float32), sr), ref_pfad)
            os.makedirs(FESTE_STIMMEN, exist_ok=True)
            import shutil
            shutil.copy(ref_pfad, fest)
            open(fest[:-4] + ".txt", "w", encoding="utf-8").write(ref_text)   # ab jetzt immer genau diese Stimme (Workflow committet sie)
            print(f"Stimme {kanal}: neu entworfen und festgelegt -> {fest}")
        if base not in _modelle:
            _modelle[base] = Qwen3TTSModel.from_pretrained(
                f"Qwen/Qwen3-TTS-12Hz-{groesse}-Base", device_map="cpu", dtype=torch.float32)
        _modelle[key] = _modelle[base].create_voice_clone_prompt(
            ref_audio=(np.asarray(wavs[0], dtype=np.float32), sr), ref_text=ref_text)
    am_stueck = cfg.get("am_stueck", False) if am_stueck is None else am_stueck
    # am_stueck: bis zu 3 Sätze in einem Rutsch sprechen lassen -> natürlicher Satzfluss und Pausen
    # Mehrere Sätze am Stück brechen mit kurzen Referenzen oft ab -> Satz für Satz, aber Satzenden weich lassen
    teile = _saetze(text)
    stuecke = []
    for satz in teile:
        # Sicherung: Verhaspelt sich das Modell (viel zu lang oder leer), wird der Satz neu erzeugt
        grenze = 1.5 + 0.11 * len(satz)
        bestes = None
        for versuch in range(3):
            try:   # Länge begrenzen, damit ein Verhaspler nicht minutenlang weiterläuft (letzter Versuch ohne)
                extra = {"max_new_tokens": int(grenze * 13) + 40} if versuch < 2 else {}
                wavs, sr = _modelle[base].generate_voice_clone(
                    text=satz, language="German", voice_clone_prompt=_modelle[key], **extra)
            except TypeError:
                wavs, sr = _modelle[base].generate_voice_clone(
                    text=satz, language="German", voice_clone_prompt=_modelle[key])
            x = _wav_lesen(_np_wav(np.asarray(wavs[0], dtype=np.float32), sr), weich=am_stueck)
            if 0.25 < len(x) / SR <= grenze:
                bestes = x
                break
            if bestes is None or not len(bestes) or (len(x) and abs(len(x) / SR - grenze / 2) < abs(len(bestes) / SR - grenze / 2)):
                bestes = x
            print(f"Satz neu erzeugt ({len(x) / SR:.1f}s, Grenze {grenze:.1f}s): {satz[:40]}")
        stuecke.append(bestes[: int(grenze * SR)])
    stuecke = [x for x in stuecke if len(x)]
    out = _verbinden(stuecke, pause=0.3 if am_stueck else 0.18)
    return raum(out) if cfg.get("raum") else out


def _bloecke(text, max_saetze=3, max_zeichen=220):
    bloecke, akt = [], []
    for satz in _saetze(text):
        if akt and (len(akt) >= max_saetze or len(" ".join(akt + [satz])) > max_zeichen):
            bloecke.append(" ".join(akt))
            akt = []
        akt.append(satz)
    if akt:
        bloecke.append(" ".join(akt))
    return bloecke


def raum(x, staerke=0.10, seed=3):
    """Leichter Raumklang + warme Höhenabsenkung, damit die Stimme weniger trocken/künstlich wirkt."""
    rng = np.random.default_rng(seed)
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 16)
    ir[: int(0.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    hall = np.convolve(x, ir)[: len(x)]
    weich = np.convolve(x, np.ones(3) / 3, mode="same")
    y = 0.85 * x + 0.15 * weich + staerke * hall
    return (y / (np.max(np.abs(y)) + 1e-9) * np.max(np.abs(x))).astype(np.float32)


def sprich(text, variante="qwen", kanal="standard"):
    text = sprechbar(text, variante)
    if variante == "qwen":
        return _qwen(text, kanal)
    if variante == "chatterbox_echt":
        return _chatterbox(text, thorsten_echt())
    if variante == "chatterbox":
        return _chatterbox(text)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        pfad = t.name
    _piper(text, pfad)
    return _wav_lesen(pfad)


def fuer_szenen(texte, variante, kanal):
    """Stimme für jede Szene (None, wenn kein Text oder keine Stimme gewünscht).
    Fällt eine Variante aus, wird Piper versucht, sonst ohne Stimme weitergemacht."""
    if not variante or variante == "keine":
        return [None] * len(texte)
    out = []
    for t in texte:
        if not t:
            out.append(None)
            continue
        try:
            out.append(sprich(t, variante, kanal))
        except Exception as e:
            print(f"Stimme '{variante}' fehlgeschlagen ({e}), versuche Piper")
            try:
                out.append(sprich(t, "piper", kanal))
            except Exception as e2:
                print(f"Piper auch fehlgeschlagen ({e2}), Szene ohne Stimme")
                out.append(None)
    return out


def sprechtext_pruefen(text):
    """Findet Stellen, an denen ein Sprecher stolpern würde. Leere Liste = sauber."""
    probleme = []
    if re.search(r"\d", text):
        probleme.append("Ziffern (Zahlen ausschreiben)")
    for zeichen in ("§", "€", "%", "=", "&", "\"", "„", "“", "/", "(", ")", "#"):
        if zeichen in text:
            probleme.append(f"Zeichen {zeichen}")
    if re.search(r"\b(z\.B|bzw|ca|usw|Abs|Nr|StVO|BGB|StGB)\b", text):
        probleme.append("Abkürzung")
    return probleme
