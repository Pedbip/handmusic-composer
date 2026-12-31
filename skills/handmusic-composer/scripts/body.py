"""Factory library of unpitched acoustic body sounds."""

import json
from functools import lru_cache
from pathlib import Path

import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[1] / "assets" / "body"
META = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
LABELS = META["families"]
TAKES = {"@" + key: item for key, item in META["takes"].items()}
FAMILIES = {
    "@" + k: [name for name, m in TAKES.items() if m["family"] == k] for k in LABELS
}
REAL = {"@" + k: label for k, label in LABELS.items()}
REAL.update(
    {k: LABELS[m["family"]] + " " + k.rsplit("-", 1)[-1] for k, m in TAKES.items()}
)


@lru_cache(maxsize=256)
def sample(voice, rate):
    audio, source = sf.read(ROOT / (voice[1:] + ".wav"))
    if source != rate:
        audio = resample_poly(audio, rate, source)
    audio.setflags(write=False)
    return audio


def choose(voice, counts):
    if voice not in FAMILIES:
        return voice
    options = FAMILIES[voice]
    idx = counts.get(voice, 0)
    counts[voice] = (idx + 1) % len(options)
    return options[idx]
