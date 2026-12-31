"""Optional integration suite. Install all nine Composer skills first."""

import csv
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import ensemble as band
import mido
import numpy as np
import soundfile as sf


def check(base, expected):
    mixed, rate = sf.read(str(base) + ".wav")
    assert rate == 48000 and 0 < abs(mixed).max() < 1
    folder = Path(str(base) + "-parts")
    report = band.read(folder / "timeline.json")
    assert len(report["parts"]) == expected
    total = np.zeros_like(mixed)
    for part in report["parts"]:
        data, sr = sf.read(folder / (part["part"] + ".wav"))
        assert sr == rate and np.any(data) and not np.any(data[: part["start_frame"]])
        total += data
    assert abs(total - mixed).max() < 2e-6
    midi = mido.MidiFile(str(base) + ".mid")
    assert abs(midi.length - len(mixed) / rate) < 0.01
    assert (
        len({e.port for t in midi.tracks for e in t if e.type == "midi_port"})
        >= expected
    )
    assert sf.info(str(base) + ".mp3").frames > 0


def run():
    paths = band.libraries([])
    assert paths.keys() == band.ENGINES.keys(), set(band.ENGINES) - paths.keys()
    sys.path.insert(0, str(paths["stylophone"].parent))
    import harmony

    with (band.SKILL / "references/chords.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len({r["symbol"] for r in rows}) == 756
    for row in rows:
        pitches = harmony.voicing({"chord": row["symbol"]})
        assert row["notes"].split() == list(map(harmony.name, pitches))
        assert list(map(int, row["intervals"].split())) == [
            n - pitches[0] for n in pitches
        ]
    print("Verified 756 voicings")
    demo = band.read(band.SKILL / "assets/nine.json")
    with TemporaryDirectory() as folder:
        for i, name in enumerate([*band.ENGINES, None]):
            base = Path(folder) / (name or "all")
            args = SimpleNamespace(
                players=name,
                rate=48000,
                mp3=True,
                stems=True,
                double=1 if name else None,
                trigger=50 if name == "handmusic" else None,
                synth_voice=band.SYNTHS[i % len(band.SYNTHS)],
            )
            band.render(demo, band.SKILL, base, args, paths)
            check(base, 10 if not name else 3 if name == "stylophone" else 2)
            if name:
                parts = band.read(Path(str(base) + ".json"))["parts"]
                assert parts[-1]["start"] == parts[0]["start"]
                assert parts[-1]["score"]["tracks"][0]["voice"] == args.synth_voice
    print("Verified all nine engines, seven synth voices, aligned stems and MIDI")


if __name__ == "__main__":
    run()
