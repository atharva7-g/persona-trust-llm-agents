"""Teaser voice-over with Kokoro (offline): audio/vo.wav, timings.json (line start/end, s) and teaser.srt.
Run: <venv with kokoro-onnx>/bin/python make_vo.py"""
import json, re
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
H = Path(__file__).parent
cfg = json.loads((H / "script.json").read_text())
TTS = Path("~/projects/videos/agent-video-toolkit/projects/prolog-meta/tts")
k = Kokoro(str(TTS / "kokoro-v1.0.onnx"), str(TTS / "voices-v1.0.bin"))
def spoken(s):
    for a, b in cfg["say"].items():
        s = re.sub(rf"\b{a}\b", b, s)
    return s
def trim(x, sr):
    i = np.where(np.abs(x) > 0.01)[0]
    return x[max(0, i[0] - int(.04 * sr)): i[-1] + int(.04 * sr)] if len(i) else x
sr, t, chunks, times = 24000, 0.6, [], []
chunks.append(np.zeros(int(t * sr), np.float32))
for line in cfg["lines"]:
    a, sr = k.create(spoken(line), voice=cfg["voice"], speed=cfg["speed"], lang="en-us")
    a = trim(a.astype(np.float32), sr); d = len(a) / sr
    times.append({"text": line, "start": round(t, 3), "end": round(t + d, 3)})
    chunks += [a, np.zeros(int(cfg["gap"] * sr), np.float32)]; t += d + cfg["gap"]
sf.write(H / "audio/vo.wav", np.concatenate(chunks), sr)
(H / "timings.json").write_text(json.dumps(times, indent=1))
f = lambda s: f"{int(s//3600):02d}:{int(s%3600//60):02d}:{int(s%60):02d},{int(round(s%1*1000)):03d}"
(H / "teaser.srt").write_text("\n".join(f"{i+1}\n{f(x['start'])} --> {f(x['end'])}\n{x['text']}\n" for i, x in enumerate(times)))
print(json.dumps(times, indent=1), "total", round(t, 2))
