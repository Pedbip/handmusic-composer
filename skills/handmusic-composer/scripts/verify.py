"""Offline signal and file tests. No hardware, browser or external samples needed."""

import csv
import json
import sys
from pathlib import Path

import ensemble
import mido
import numpy as np
import soundfile as sf
from body import FAMILIES, ROOT, TAKES, sample
from handmusic import ASSETS, load_samples, render, schedule
from voices import VOICES, synth


def verify(out):
    demo = ensemble.read(ASSETS / "nine.json")
    bpm, beats, parts = ensemble.plan(demo, ASSETS)
    assert (bpm, beats, len(parts)) == (100, 4, 10)
    assert {p["engine"] for p in parts} == set(ensemble.ENGINES)
    assert parts[1]["score"]["tracks"][0]["bars"][0][0][1] == {"chord": "Dm7"}
    assert len(ensemble.plan(demo, ASSETS, "handmusic")[2]) == 1
    with (ASSETS.parent / "references/chords.csv").open() as f:
        assert len({r["symbol"] for r in csv.DictReader(f)}) == 756
    for invalid in [
        {"engine": "handmusic", "score": {"bpm": 110}},
        {"engine": "handpan", "score": {"bars": [{"endBpm": 140}]}},
        {"engine": "chiptune", "score": {"speed": 2}},
        {"engine": "stylophone", "synth": {"voice": "unknown"}},
        {"engine": "unknown", "score": {}},
    ]:
        try:
            ensemble.plan({"bpm": 100, "parts": [invalid]}, ASSETS)
        except ValueError:
            continue
        raise AssertionError(invalid)

    out.mkdir(parents=True, exist_ok=True)
    assert set(FAMILIES) == {
        "@palma",
        "@forte",
        "@estalo",
        "@resposta",
        "@coxa",
        "@peito",
        "@dedos",
        "@salto",
        "@passo",
    }
    assert len(TAKES) == 56
    assert {"@" + p.stem for p in ROOT.glob("*.wav")} == set(TAKES)
    for key, data in TAKES.items():
        assert data["license"] == "CC0-1.0" and data["url"].startswith(
            "https://freesound.org/people/"
        )
        assert data["author"] in data["url"]
        for rate in (44100, 48000):
            x = sample(key, rate)
            assert (
                np.isfinite(x).all()
                and 0.1 < abs(x).max() < 1.05
                and abs(x[-1]) < 0.001
            )
    for family, keys in FAMILIES.items():
        assert keys
        loop = {
            "body_only": True,
            "tracks": [{"bars": [[[0, family]]], "repeat": len(keys) + 1}],
        }
        ev, _ = schedule(loop, 48000)
        assert [e.voice for e in ev] == keys + keys[:1]
    for bad, overrides in [
        (["clap"], {}),
        (["fork:wood"], {}),
        (["@peito", 0.9, {"pitch": 2}], {}),
        (["@palma"], {"@palma-01": None}),
        (["@other"], {"@other": None}),
    ]:
        try:
            schedule(
                {"body_only": True, "tracks": [{"bars": [[[0, *bad]]]}]},
                48000,
                overrides,
            )
        except ValueError:
            continue
        raise AssertionError(bad)
    for path in ["corpo", "so-maos", "passo", "tomadas"]:
        score = json.loads((ASSETS / (path + ".json")).read_text(encoding="utf-8"))
        assert score["body_only"]
        ev, _ = schedule(score, 48000)
        assert all(e.voice in TAKES and e.options["pitch"] == 0 for e in ev)
    print(
        len(TAKES),
        "real samples passed, including round robin and body-only validation",
    )
    for voice in VOICES:
        x = synth(voice, seed=19)
        assert np.isfinite(x).all() and 0.05 < np.max(abs(x)) <= 1, voice
        assert abs(x[-1]) < 1e-5, voice
    for key in ("snap", "clap", "fork:wood", "roll:plastic_cup", "cup_flip:stone"):
        x = synth(key, seed=8)
        assert np.array_equal(x, synth(key, seed=8))
        assert not np.array_equal(x, synth(key, seed=9))

    def centroid(voice, **opts):
        data = synth(voice, **opts)
        power = abs(np.fft.rfft(data)) ** 2
        return np.average(np.fft.rfftfreq(len(data), 1 / 44100), weights=power)

    assert centroid("fork:wood") < centroid("fork:stone")

    def resonance(fill):
        x = synth("fork:glass_cup", fill=fill)
        return np.argmax(abs(np.fft.rfft(x))) * 44100 / len(x)

    assert 770 < resonance(0) < 810
    assert 560 < resonance(1) < 590
    assert centroid("snap_high") > centroid("snap_low")
    for asset in ASSETS.glob("*.json"):
        score = ensemble.read(asset)
        if "parts" in score:
            ensemble.plan(score, asset.parent)
        else:
            schedule(score, 44100)
    folder = out / "samples"
    folder.mkdir(exist_ok=True)
    sf.write(folder / "mesa.wav", synth("fist:wood", rate=32000), 32000)
    samples = load_samples(folder)
    score = {
        "bpm": 120,
        "swing": 0.6,
        "tracks": [
            {
                "name": "Mãos",
                "repeat": 2,
                "bars": [[[0, "snap"], [0.25, "clap", 0.8, {"pan": -1}]]],
            },
            {
                "name": "Objetos",
                "bars": [
                    [[0, "@mesa", 0.9, {"pitch": -3}]],
                    [[3.75, "fork:glass_cup"]],
                ],
            },
        ],
    }
    rate = 48000
    events, frames = schedule(score, rate, samples)
    assert events[2].frame == 7200 and frames == 192000
    render(score, out / "check", rate, True, True, samples)
    master, sr = sf.read(out / "check.wav")
    assert sr == rate and len(master) > frames and master.shape[1] == 2
    assert sf.info(out / "check.wav").subtype == "PCM_24"
    assert 0.5 < abs(master).max() < 0.86
    assert abs(master[-100:]).max() < 1e-5
    stems = [sf.read(out / f"check-stems/{x}.wav")[0] for x in ("1", "2", "room")]
    np.testing.assert_allclose(sum(stems), master, atol=1e-6)
    mp3, sr = sf.read(out / "check.mp3")
    assert sr == rate and abs(len(mp3) - len(master)) < 2048 and np.std(mp3) > 0.001
    midi = mido.MidiFile(out / "check.mid", charset="utf8")
    assert sum(m.type == "note_on" for m in midi) == len(events)
    with (out / "check.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
        assert len(rows) == len(events) and rows[2]["name"] == "Mãos"
    assert json.loads((out / "check.json").read_text(encoding="utf-8")) == score
    for note in (
        [0, "bad"],
        [4, "snap"],
        [-1, "clap"],
        [0, "clap", 1.1],
        [0, "clap", 0.7, {"pitch": 14}],
    ):
        try:
            schedule({"tracks": [{"bars": [[note]]}]}, rate)
        except ValueError:
            continue
        raise AssertionError(note)
    print(
        len(VOICES),
        "voices OK. Timing, materials, WAV input, exports, stems and validation passed.",
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
