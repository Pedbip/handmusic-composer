"""Rebuild the offline sequencer from the Python voices and the two-bar score."""

import base64
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills/handmusic-composer"
sys.path.insert(0, str(SKILL / "scripts"))
from body import FAMILIES, REAL, TAKES, sample
from voices import HANDS, SURFACES, TOOLS, VOICES, synth


def build():
    clips = {}
    for voice in [*TAKES, *VOICES]:
        mono = (
            sample(voice, 24000)
            if voice in TAKES
            else synth(voice, 24000, seed=45, velocity=1)
        )
        # Trim the inaudible end of long resonances. Store mono PCM, little endian.
        end = np.flatnonzero(abs(mono) > 0.00025)[-1] + 1
        pcm = np.rint(mono[:end] * 29000).astype("<i2")
        clips[voice] = base64.b64encode(pcm).decode("ascii")
    data = {
        "hands": HANDS,
        "real": REAL,
        "families": FAMILIES,
        "body": json.loads((SKILL / "assets/passo.json").read_text(encoding="utf-8")),
        "tools": {k: v[0] for k, v in TOOLS.items()},
        "surfaces": {k: v[0] for k, v in SURFACES.items()},
        "clips": clips,
        "loop": json.loads((SKILL / "assets/cozinha.json").read_text(encoding="utf-8")),
    }
    html = (ROOT / "player.html.in").read_text(encoding="utf-8")
    target = ROOT / "HandMusic.html"
    target.write_text(
        html.replace("__LIBRARY__", json.dumps(data, ensure_ascii=False)),
        encoding="utf-8",
    )
    print(target, len(clips), "timbres", target.stat().st_size, "bytes")


if __name__ == "__main__":
    build()
