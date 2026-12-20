"""Transcribe a 16 kHz mono WAV with faster-whisper; prints "[mm:ss] text" lines.
Usage: python transcribe.py a.wav [model]   (model default: small)
Reads audio via `wave` + numpy because faster-whisper's file input hits a PyAV metadata_errors bug.
"""
import sys, wave
import numpy as np
from faster_whisper import WhisperModel

path, model = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "small")
with wave.open(path) as w:
    assert w.getframerate() == 16000 and w.getnchannels() == 1, "convert first: ffmpeg -i in -ac 1 -ar 16000 a.wav"
    audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel(model, device="cpu", compute_type="int8").transcribe(audio)
for s in segs:
    print(f"[{int(s.start // 60):02d}:{int(s.start % 60):02d}] {s.text.strip()}")
