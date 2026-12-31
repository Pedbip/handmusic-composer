"""Compose music with hands, utensils and resonant objects."""

import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from body import FAMILIES, REAL, TAKES, choose, sample
from scipy.signal import resample_poly
from voices import HANDS, SURFACES, TOOLS, VOICES, synth

ASSETS = Path(__file__).resolve().parents[1] / "assets"
LIMITS = {
    "pitch": (-12, 12, 0),
    "damp": (0, 1, 0),
    "fill": (0, 1, 0),
    "duration": (0.04, 2, 0.36),
    "pan": (-1, 1, 0),
}
PPQ = 960


def number(value, key, lo, hi, integer=False):
    if (
        type(value) not in (int, float)
        or not lo <= value <= hi
        or (integer and type(value) != int)
    ):
        raise ValueError(f"{key} deve estar entre {lo} e {hi}: {value!r}")
    return value


def check(obj, allowed, where):
    if not isinstance(obj, dict):
        raise TypeError(f"{where}: esperado um objeto JSON")
    if extra := obj.keys() - set(allowed):
        raise ValueError(f"{where}: campo desconhecido {sorted(extra)}")


@dataclass
class Event:
    track: int
    name: str
    frame: int
    voice: str
    velocity: float
    gain: float
    seed: int
    options: dict


def schedule(score, rate, samples=(), body_only=False):
    check(
        score,
        (
            "title",
            "bpm",
            "beats",
            "seed",
            "swing",
            "humanize_ms",
            "room",
            "tracks",
            "body_only",
        ),
        "partitura",
    )
    if type(score.get("body_only", False)) is not bool:
        raise ValueError("body_only deve ser true ou false")
    body_only = body_only or score.get("body_only", False)
    if body_only and samples:
        raise ValueError(
            "O modo corporal usa somente o banco interno. Remova --samples."
        )
    bpm = number(score.get("bpm", 102), "bpm", 30, 300)
    beats = number(score.get("beats", 4), "beats", 1, 16, True)
    swing = number(score.get("swing", 0), "swing", 0, 1)
    jitter = number(score.get("humanize_ms", 0), "humanize_ms", 0, 40) / 1000
    number(score.get("room", 0.18), "room", 0, 1)
    seed = number(score.get("seed", 23), "seed", 0, 2**32 - 1, True)
    tracks = score.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("Indique pelo menos uma pista em tracks")
    events, bars_total = [], 0
    for i, track in enumerate(tracks, 1):
        check(track, ["name", "bars", "repeat", "gain", *LIMITS], f"pista {i}")
        name = track.get("name", f"Pista {i}")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Nome inválido na pista {i}")
        rng = np.random.default_rng([seed, i])
        bars = track.get("bars")
        if not isinstance(bars, list) or not bars:
            raise ValueError(f"{name}: faltam compassos em bars")
        repeat = number(track.get("repeat", 1), "repeat", 1, 256, True)
        gain = number(track.get("gain", 1), "gain", 0, 2)
        bars_total = max(bars_total, repeat * len(bars))
        if bars_total * beats * 60 / bpm > 900:
            raise ValueError("Divida a composição em trechos de até 15 minutos")
        counts = {}
        for b in range(len(bars) * repeat):
            bar = bars[b % len(bars)]
            where = f"{name}, compasso {b + 1}"
            if not isinstance(bar, list):
                raise TypeError(f"{where}: esperado um conjunto de toques")
            for note in bar:
                if not isinstance(note, list) or not 2 <= len(note) <= 4:
                    raise ValueError(f"{where}: use [tempo, timbre, força, opções]")
                beat, voice = note[:2]
                number(beat, where, 0, beats)
                if beat == beats:
                    raise ValueError(
                        f"{where}: coloque o toque no início do próximo compasso"
                    )
                if not isinstance(voice, str) or (
                    voice not in VOICES and voice not in REAL and voice not in samples
                ):
                    raise ValueError(
                        f"{where}: timbre desconhecido {voice!r}. Consulte --voices"
                    )
                velocity = number(note[2] if len(note) > 2 else 0.8, "velocity", 0, 1)
                settings = note[3] if len(note) > 3 else {}
                check(settings, LIMITS, where)
                opts = {
                    k: number(settings.get(k, track.get(k, default)), k, lo, hi)
                    for k, (lo, hi, default) in LIMITS.items()
                }
                if body_only and (voice not in REAL or opts["pitch"] != 0):
                    raise ValueError(
                        f"{where}: modo corporal exige gravações internas sem transposição ({voice})"
                    )
                if not velocity or not gain:
                    continue
                # Delay the off-sixteenth and leave the next eighth on its anchor.
                t = b * beats + beat + swing / 12 * (1 - abs(beat % 0.5 - 0.25) * 4)
                sec = t * 60 / bpm + rng.uniform(-jitter, jitter)
                frame = max(0, round(sec * rate))
                events.append(
                    Event(
                        i,
                        name,
                        frame,
                        voice if voice in samples else choose(voice, counts),
                        velocity,
                        gain,
                        int(rng.integers(2**32)),
                        opts,
                    )
                )
    if not events:
        raise ValueError("Nenhum toque audível")
    return sorted(events, key=lambda e: e.frame), round(
        bars_total * beats * rate * 60 / bpm
    )


def load_samples(folder):
    if folder is None:
        return {}
    if not folder.is_dir():
        raise ValueError("--samples precisa de uma pasta de WAVs")
    samples = {}
    for p in folder.glob("*.wav"):
        with sf.SoundFile(p) as f:
            if not 0 < len(f) <= f.samplerate * 5:
                raise ValueError(f"Use um WAV de até 5 s: {p}")
            samples["@" + p.stem] = (f.read(always_2d=True).mean(axis=1), f.samplerate)
    return samples


def stroke(e, rate, samples):
    opts = e.options.copy()
    pan = (opts.pop("pan") + 1) * math.pi / 4
    if e.voice in samples or e.voice in TAKES:
        if e.voice in samples:
            audio, src = samples[e.voice]
            audio = resample_poly(audio, rate, src)
        else:
            audio = sample(e.voice, rate)
        if opts["pitch"]:
            speed = 2 ** (opts["pitch"] / 12)
            audio = np.interp(
                np.arange(0, len(audio), speed), np.arange(len(audio)), audio
            )
        audio = audio * e.velocity
    else:
        audio = synth(e.voice, rate, e.seed, e.velocity, **opts)
    return audio[:, None] * (np.array([math.cos(pan), math.sin(pan)]) * e.gain)


def mix(events, frames, rate, room, samples, split=False):
    # One shared gain preserves the balance when importing stems into a DAW.
    size = frames + rate * (11 if samples else 6)
    buses = {}
    end = frames
    for e in events:
        key = e.track if split else 0
        if key not in buses:
            buses[key] = np.zeros((size, 2), dtype=np.float32)
        x = stroke(e, rate, samples)
        finish = e.frame + len(x)
        buses[key][e.frame : finish] += x
        end = max(end, finish)
    end += round(rate * 0.15) if room else 0
    buses = {k: v[:end] for k, v in buses.items()}
    master = sum(buses.values())
    if room:
        wet = np.zeros_like(master)
        for ms, level in [
            (13, 0.44),
            (21, 0.34),
            (32, -0.27),
            (47, 0.23),
            (59, 0.18),
            (83, -0.11),
            (107, 0.08),
            (137, 0.05),
        ]:
            delay = round(rate * ms / 1000)
            wet[delay:] += room * level * master[:-delay, ::-1]
        buses["room"] = wet
        master += wet
    peak = np.max(abs(master))
    if not np.isfinite(peak) or peak < 1e-8:
        raise ValueError("Mixagem sem sinal válido")
    scale = 0.84 / max(peak, *(np.max(abs(v)) for v in buses.values()))
    return master * scale, {key: v * scale for key, v in buses.items()} if split else {}


def write_sequence(base, score, events, frames, rate):
    bpm = score.get("bpm", 102)
    midi = mido.MidiFile(type=1, ticks_per_beat=PPQ, charset="utf8")
    tempo = mido.bpm2tempo(bpm)
    meta = midi.add_track("HandMusic")
    meta.append(mido.MetaMessage("set_tempo", tempo=tempo))
    meta.append(mido.MetaMessage("time_signature", numerator=score.get("beats", 4)))
    ticks = lambda frame: round(mido.second2tick(frame / rate, PPQ, tempo))
    meta.append(mido.MetaMessage("end_of_track", time=ticks(frames)))
    # Each distinct trigger gets its own key. Reserve channel 10 for GM drums.
    keys, tracks = {}, {}
    with Path(str(base) + ".csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "seconds",
                "track",
                "name",
                "voice",
                "velocity",
                "channel",
                "note",
                "seed",
                *LIMITS,
            ]
        )
        for e in events:
            k = keys.setdefault(e.voice, len(keys))
            channel = k // 88
            if channel >= 9:
                channel += 1
            if channel > 15:
                raise ValueError("MIDI aceita até 1320 timbres distintos")
            note = 21 + k % 88
            w.writerow(
                [
                    f"{e.frame / rate:.6f}",
                    e.track,
                    e.name,
                    e.voice,
                    e.velocity,
                    channel + 1,
                    note,
                    e.seed,
                    *e.options.values(),
                ]
            )
            tick = ticks(e.frame)
            queue = tracks.setdefault(e.track, (e.name, []))[1]
            duration = (
                e.options["duration"]
                if e.voice in ("hand_whistle", "palm_rub", "finger_rub")
                else 0.065
            )
            for kind, at, vel in [
                ("note_on", tick, max(1, round(127 * e.velocity))),
                ("note_off", tick + max(1, ticks(rate * duration)), 0),
            ]:
                queue.append(
                    (at, mido.Message(kind, note=note, channel=channel, velocity=vel))
                )
    for name, queue in tracks.values():
        track = midi.add_track(name)
        last = 0
        for at, message in sorted(queue, key=lambda x: x[0]):
            track.append(message.copy(time=at - last))
            last = at
    midi.save(str(base) + ".mid")


def render(score, base, rate=44100, mp3=False, stems=False, samples=None):
    samples = samples or {}
    events, frames = schedule(score, rate, samples)
    master, buses = mix(events, frames, rate, score.get("room", 0.18), samples, stems)
    base.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(base) + ".wav", master, rate, subtype="PCM_24")
    if mp3:
        sf.write(str(base) + ".mp3", master, rate, compression_level=0.15)
    if stems:
        folder = Path(str(base) + "-stems")
        folder.mkdir(exist_ok=True)
        for k, v in buses.items():
            sf.write(folder / f"{k}.wav", v, rate, subtype="PCM_24")
    write_sequence(base, score, events, frames, rate)
    Path(str(base) + ".json").write_text(
        json.dumps(score, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"{base} | {len(events)} toques | {len(master) / rate:.3f} s | {rate} Hz | pico {20 * np.log10(np.max(abs(master))):.2f} dBFS"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--demo", action="store_true")
    action.add_argument("--score", type=Path)
    action.add_argument("--voices", "--sounds", nargs="?", const="", metavar="FILTRO")
    action.add_argument("--audition", metavar="TIMBRE")
    action.add_argument("--make-bank", metavar="body|hands|all|MATERIAL|TIMBRE")
    parser.add_argument(
        "--body-only",
        action="store_true",
        help="Only unpitched recordings from the built-in body library",
    )
    parser.add_argument("--samples", type=Path)
    parser.add_argument("--out", type=Path, default=Path("output/take"))
    parser.add_argument("--rate", type=int, choices=(44100, 48000), default=44100)
    parser.add_argument("--mp3", action="store_true")
    parser.add_argument("--stems", action="store_true")
    args = parser.parse_args()
    try:
        if args.voices is not None:
            for key, label in (REAL if args.body_only else {**REAL, **VOICES}).items():
                if args.voices.casefold() in (key + " " + label).casefold():
                    print(f"{key:28} {label}")
            return
        if args.make_bank:
            key = args.make_bank
            if key == "body" or key == "all" and args.body_only:
                bank = TAKES
            elif key in FAMILIES:
                bank = FAMILIES[key]
            elif key in TAKES:
                bank = [key]
            elif args.body_only:
                raise ValueError("Use --make-bank body ou uma família de gravações")
            elif key == "all":
                bank = {**TAKES, **VOICES}
            elif key == "hands":
                bank = HANDS
            elif key in SURFACES:
                bank = [f"{tool}:{key}" for tool in TOOLS]
            elif key in VOICES:
                bank = [key]
            else:
                raise ValueError(
                    "Banco desconhecido. Use body, hands, all, um material ou um timbre"
                )
            args.out.mkdir(parents=True, exist_ok=True)
            files = {}
            for voice in bank:
                filename = voice.removeprefix("@").replace(":", "-") + ".wav"
                files[voice] = filename
                sf.write(
                    args.out / filename,
                    sample(voice, args.rate)
                    if voice in TAKES
                    else synth(voice, args.rate, seed=23),
                    args.rate,
                    subtype="PCM_24",
                )
            (args.out / "bank.json").write_text(
                json.dumps(files, indent=2), encoding="utf-8"
            )
            print(len(files), "WAVs", args.out)
            return
        if args.audition:
            score = {
                "bpm": 84,
                "tracks": [
                    {
                        "bars": [
                            [
                                [i, args.audition, v]
                                for i, v in enumerate((0.32, 0.55, 0.78, 1))
                            ]
                        ]
                    }
                ],
            }
        else:
            path = ASSETS / "corpo.json" if args.demo else args.score
            score = json.loads(path.read_text(encoding="utf-8-sig"))
        if args.body_only:
            if not isinstance(score, dict):
                raise ValueError("Partitura inválida")
            score["body_only"] = True
        render(
            score, args.out, args.rate, args.mp3, args.stems, load_samples(args.samples)
        )
    except (TypeError, ValueError, OSError, sf.LibsndfileError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
