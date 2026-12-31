"""Run each installed Composer in its own process and mix on a shared beat grid."""

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import mido
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SKILL = Path(__file__).resolve().parents[1]
ENGINES = {
    "handmusic": ("HandMusic", "handmusic.py"),
    "handpan": ("Handpan", "handpan.py"),
    "liven-ambient": ("LivenAmbient", "liven.py"),
    "kaossilator": ("Kaossilator", "kaossilator.py"),
    "chiptune": ("Chiptune", "chip.cjs"),
    "seaboard": ("Seaboard", "seaboard.py"),
    "theremin": ("Theremin", "theremin.py"),
    "omnichord": ("Omnichord", "omni.py"),
    "stylophone": ("Stylophone", "stylo.py"),
}
SYNTHS = ("cross", "blip", "sub", "pad", "arp", "pluck", "saw")
PPQ = 960


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, obj):
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def candidates(engine):
    folder = engine + "-composer"
    if engine == "handmusic":
        yield SKILL
        return
    # Also support sibling repository checkouts in a Composer workspace.
    for parent in (Path.cwd(), *Path.cwd().parents, *SKILL.parents):
        if (
            parent / "HandMusic/handmusic-composer/skills/handmusic-composer/SKILL.md"
        ).is_file():
            workspace = parent / ENGINES[engine][0]
            yield workspace / "GitHub" / folder / "skills" / folder
            yield workspace / folder / "skills" / folder
            break
    yield SKILL.parent / folder
    codex = Path(os.getenv("CODEX_HOME", Path.home() / ".codex"))
    claude = Path(os.getenv("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    for root in (
        Path.cwd() / ".agents",
        Path.cwd() / ".claude",
        codex,
        Path.home() / ".agents",
        claude,
    ):
        yield root / "skills" / folder
    market = "pedbip-" + ("liven" if engine == "liven-ambient" else engine)
    for root in (codex, claude):
        cache = root / "plugins/cache"
        yield from sorted(
            cache.glob(f"{market}/{folder}/*/skills/{folder}"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )


def libraries(overrides):
    explicit = {}
    for item in overrides:
        engine, sep, directory = item.partition("=")
        if engine not in ENGINES or not sep or not directory:
            raise ValueError(
                "Use --library engine=path with an engine from --libraries"
            )
        path = Path(directory).expanduser().resolve()
        explicit[engine] = [path, path / "skills" / (engine + "-composer")]
    result = {}
    for name, (_, script) in ENGINES.items():
        for root in explicit.get(name, candidates(name)):
            if (root / "SKILL.md").is_file() and (root / "scripts" / script).is_file():
                result[name] = (root / "scripts" / script).resolve()
                break
        if name in explicit and name not in result:
            raise ValueError(
                f"{name}: missing SKILL.md or scripts/{script} at {explicit[name][0]}"
            )
    return result


def validate(obj, fields, where):
    if not isinstance(obj, dict):
        raise TypeError(f"{where} must be an object")
    if unknown := obj.keys() - set(fields):
        raise ValueError(f"{where}: unsupported fields {sorted(unknown)}")


def numeric(value, low, high, field):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"{field} must be between {low} and {high}")
    return value


def synth_score(settings, chords, beats):
    if not isinstance(settings, dict) or settings.get("voice", "cross") not in SYNTHS:
        raise ValueError(f"synth requires a Stylophone synth voice from {SYNTHS}")
    if not isinstance(chords, list) or not chords:
        raise ValueError("Supply one entry per bar in chords for the synth")
    if "bars" in settings or "follow" in settings:
        raise ValueError("Use a native Stylophone score for written bars or follow")
    track = {"voice": "cross", **settings}
    if track["voice"] == "cross":
        track.setdefault("sample", "bright-pink")
    bars = []
    for entry in chords:
        if entry is None:
            bars.append([])
            continue
        if isinstance(entry, str):
            entry = {"chord": entry}
        if not isinstance(entry, dict) or not (
            "chord" in entry or "set" in entry or "keys" in entry
        ):
            raise ValueError(
                "Each chord must be a symbol, a Stylophone voicing object or null"
            )
        bars.append([[0, entry, beats * 0.86, 0.72]])
    track["bars"] = bars
    return {"output": "studio", "echo": 0, "tail": 1.5, "tracks": [track]}


def plan(obj, directory, players=None):
    validate(obj, ("title", "bpm", "beats", "chords", "parts"), "ensemble")
    bpm = numeric(obj.get("bpm"), 30, 300, "bpm")
    beats = obj.get("beats", 4)
    if type(beats) != int or not 1 <= beats <= 12:
        raise ValueError("beats must be an integer between 1 and 12")
    if not isinstance(obj.get("parts"), list) or not obj["parts"]:
        raise ValueError("Provide a nonempty list of parts")
    wanted = (
        {name.strip() for name in players.split(",")} if players is not None else None
    )
    parts = []
    for part in obj["parts"]:
        validate(part, ("engine", "score", "synth", "start", "db", "pan"), "part")
        name = part.get("engine")
        if not isinstance(name, str) or name not in ENGINES:
            raise ValueError(f"Unknown engine {name!r}")
        if wanted and name not in wanted:
            continue
        if ("synth" in part) == ("score" in part):
            raise ValueError(f"{name}: choose exactly one of score or synth")
        if "synth" in part:
            if name != "stylophone":
                raise ValueError("Use a separate stylophone part for synth")
            score = synth_score(part["synth"], obj.get("chords"), beats)
        else:
            score = part["score"]
            if isinstance(score, str):
                score = read(directory / score)
            if not isinstance(score, dict):
                raise ValueError(f"{name}: expected a native score or JSON path")
            score = dict(score)
        if (
            score.setdefault("bpm", bpm) != bpm
            or score.get("tempoMap")
            or score.get("speed", 1) != 1
        ):
            raise ValueError(
                f"{name}: use the shared constant BPM, no tempo map or playback speed change"
            )
        if name in ("handmusic", "chiptune", "stylophone", "omnichord", "handpan"):
            meter = "beats" if name in ("handmusic", "chiptune") else "meter"
            if score.setdefault(meter, beats) != beats:
                raise ValueError(f"{name}: conflicting {meter}")
        if name in ("omnichord", "handpan") and any(
            isinstance(b, dict) and ("bpm" in b or "endBpm" in b)
            for b in score.get("bars", [])
        ):
            raise ValueError("Bar tempo changes are not supported inside an ensemble")
        if any(
            k in score for k in ("omnichord", "stylophone", "ensemble", "band", "parts")
        ):
            raise ValueError(
                "Use one independent engine per part, without nested duets"
            )
        parts.append(
            {
                "engine": name,
                "score": score,
                "start": numeric(part.get("start", 0), 0, 3600, "start"),
                "db": numeric(part.get("db", 0), -60, 12, "db"),
                "pan": numeric(part.get("pan", 0), -1, 1, "pan"),
            }
        )
    if wanted and (missing := wanted - {p["engine"] for p in parts}):
        raise ValueError(f"Players absent from this score: {sorted(missing)}")
    if "chords" in obj and not any("synth" in x for x in obj["parts"]):
        raise ValueError("The top-level chords list requires a synth part")
    return bpm, beats, parts


def native(part, script, folder):
    folder.mkdir()
    score = folder / "input.json"
    save(score, part["score"])
    if part["engine"] == "chiptune":
        node = shutil.which("node")
        if not node:
            raise ValueError("Chiptune requires Node.js 18+")
        cmd = [node, str(script), "render", str(score), str(folder / "chip")]
        wav, mid = folder / "chip/mix.wav", folder / "chip/notas.mid"
    else:
        cmd = [
            sys.executable,
            "-B",
            str(script),
            "--score",
            str(score),
            "--out",
            str(folder / "take"),
        ]
        wav, mid = folder / "take.wav", folder / "take.mid"
    run = subprocess.run(
        cmd,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    if run.returncode or not wav.exists() or not mid.exists():
        raise ValueError(
            f"{part['engine']} render failed: {(run.stderr or run.stdout)[-1600:]}"
        )
    return wav, mid


def append_midi(master, path, name, offset, bpm, first_port):
    """Keep MPE zones and drum channels intact by assigning separate MIDI ports."""
    source = mido.MidiFile(path)
    ports = {}
    for track in source.tracks:
        if not any(not msg.is_meta for msg in track):
            continue
        result = master.add_track(name)
        tick = last = 0
        port = 0
        active = None
        for msg in track:
            tick += msg.time
            if msg.type == "midi_port":
                port = msg.port
            if msg.is_meta:
                continue
            new_port = ports.setdefault(port, first_port + len(ports))
            if new_port > 127:
                raise ValueError("Too many MIDI ports")
            now = round(offset * PPQ + tick * PPQ / source.ticks_per_beat)
            if new_port != active:
                result.append(
                    mido.MetaMessage("midi_port", port=new_port, time=now - last)
                )
                active = new_port
                last = now
            result.append(msg.copy(time=now - last))
            last = now
    for track in source.tracks:
        for event in track:
            if (
                event.type == "set_tempo"
                and abs(mido.tempo2bpm(event.tempo) - bpm) > 0.01
            ):
                raise ValueError(f"{name}: native MIDI tempo differs from {bpm}")
    return first_port + len(ports)


def double_score(path, engine, bpm, beats, voice, trigger):
    """Translate note gates from one native MIDI into editable Stylophone synth bars."""
    source = mido.MidiFile(path)
    gates = {}
    for track in source.tracks:
        now = 0
        held = {}
        for msg in track:
            now += msg.time
            if msg.type not in ("note_on", "note_off"):
                continue
            key = (msg.channel, msg.note)
            if msg.type == "note_on" and msg.velocity:
                held.setdefault(key, []).append((now, msg.velocity))
            elif held.get(key):
                start, velocity = held[key].pop(0)
                on = round(start * PPQ / source.ticks_per_beat)
                off = round(now * PPQ / source.ticks_per_beat)
                if trigger is not None:
                    pitch = trigger
                elif engine == "handmusic" or (
                    msg.channel == 9 and engine != "seaboard"
                ):
                    pitch = 50
                else:
                    pitch = msg.note
                old_end, old_vel = gates.get((on, pitch), (0, 0))
                gates[on, pitch] = max(old_end, off, on + 1), max(old_vel, velocity)
    if not gates:
        raise ValueError(f"{engine}: no complete MIDI notes to double")
    # One gate per pitch. Coalesce unisons and release before the next attack.
    following = {}
    bar_ticks = beats * PPQ
    final = max(stop for stop, _ in gates.values())
    bars = [[] for _ in range(math.ceil(final / bar_ticks))]
    for (on, pitch), (off, vel) in sorted(gates.items(), reverse=True):
        end = min(off, following.get(pitch, off))
        following[pitch] = on
        bar, pos = divmod(on, bar_ticks)
        bars[bar].append([pos / PPQ, pitch, (end - on) / PPQ, round(vel / 127, 5)])
    for bar in bars:
        bar.reverse()
    track = {"voice": voice, "bars": bars}
    if voice == "cross":
        track["sample"] = "bright-pink"
    return {
        "bpm": bpm,
        "meter": beats,
        "output": "studio",
        "tail": 1.5,
        "echo": 0,
        "tracks": [track],
    }


def render(obj, directory, base, args, paths):
    bpm, beats, parts = plan(obj, directory, args.players)
    required = {part["engine"] for part in parts}
    if args.double is not None:
        if not 1 <= args.double <= len(parts):
            raise ValueError(
                "--double takes a one-based part number after --players filtering"
            )
        required.add("stylophone")
    missing = sorted(required - paths.keys())
    if missing:
        raise ValueError(
            f"Install the following Composer skills or use --library engine=path: {missing}"
        )
    rate = args.rate
    base = base.resolve()
    base.parent.mkdir(parents=True, exist_ok=True)
    folder = Path(str(base) + "-parts")
    if folder.exists() or any(
        Path(str(base) + ext).exists() for ext in (".json", ".wav", ".mid", ".mp3")
    ):
        raise ValueError(f"Use a fresh --out prefix. {base} is in use")
    midi = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    conductor = midi.add_track("Ensemble")
    conductor.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    conductor.append(mido.MetaMessage("time_signature", numerator=beats))
    port = 0
    length = 0
    report = []
    with TemporaryDirectory(dir=base.parent) as temp:
        work = Path(temp)
        for i, part in enumerate(parts, 1):
            engine = part["engine"]
            name = f"{i:02}-{engine}"
            wav, mid = native(part, paths[engine], work / name)
            if i == args.double:
                doubled = double_score(
                    mid, engine, bpm, beats, args.synth_voice or "cross", args.trigger
                )
                parts.append(
                    {
                        "engine": "stylophone",
                        "score": doubled,
                        "start": part["start"],
                        "db": -9,
                        "pan": 0,
                    }
                )
            audio, sr = sf.read(wav, always_2d=True, dtype="float32")
            if sr != rate:
                audio = resample_poly(audio, rate, sr, axis=0)
            if audio.shape[1] == 1:
                audio = np.repeat(audio, 2, axis=1)
            if audio.shape[1] != 2 or not np.isfinite(audio).all() or not np.any(audio):
                raise ValueError(f"{name}: invalid or silent audio")
            pan = part["pan"]
            audio *= 10 ** (part["db"] / 20) * np.array(
                [min(1, 1 - pan), min(1, 1 + pan)]
            )
            at = round(part["start"] * 60 * rate / bpm)
            length = max(length, at + len(audio))
            sf.write(work / (name + ".wav"), audio, rate, subtype="FLOAT")
            report.append(
                {
                    "part": name,
                    "start_frame": at,
                    "frames": len(audio),
                    "first_port": port,
                }
            )
            port = append_midi(midi, mid, name, part["start"], bpm, port)
        master = np.zeros((length, 2), dtype=np.float32)
        peak = 0
        for item in report:
            buf = sf.read(work / (item["part"] + ".wav"), dtype="float32")[0]
            peak = max(peak, np.max(abs(buf)))
            start = item["start_frame"]
            master[start : start + len(buf)] += buf
        gain = 0.84 / max(peak, np.max(abs(master)))
        master *= gain
        conductor.append(
            mido.MetaMessage("end_of_track", time=round(length / rate * bpm / 60 * PPQ))
        )
        prefix = str(base)
        for item in report:
            path = work / (item["part"] + ".wav")
            if args.stems:
                buf = sf.read(path, dtype="float32")[0]
                stem = np.zeros_like(master)
                start = item["start_frame"]
                stem[start : start + len(buf)] = buf * gain
                sf.write(path, stem, rate, subtype="PCM_24")
            else:
                path.unlink()
        save(
            work / "timeline.json",
            {"rate": rate, "frames": length, "gain": float(gain), "parts": report},
        )
        midi.save(prefix + ".mid")
        sf.write(prefix + ".wav", master, rate, subtype="PCM_24")
        if args.mp3:
            sf.write(prefix + ".mp3", master, rate, compression_level=0.15)
        save(
            Path(prefix + ".json"),
            {
                "title": obj.get("title", "Ensemble"),
                "bpm": bpm,
                "beats": beats,
                "parts": parts,
            },
        )
        work.rename(folder)
    print(
        f"{base} | {len(parts)} parts | {length / rate:.3f} s | {rate} Hz | peak {20 * np.log10(abs(master).max()):.2f} dBFS"
    )
