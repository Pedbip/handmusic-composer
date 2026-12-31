# HandMusic score reference

A beat is a quarter note. All tracks start together. A track plays its whole sequence of bars `repeat` times and then falls silent. An empty bar `[]` is a rest. The final sixteenth of a 4/4 bar is 3.75. Write the next downbeat at 0 in the next bar.

~~~json
{
  "body_only": true,
  "room": 0,
  "bpm": 104,
  "humanize_ms": 7,
  "tracks": [
    {"name": "Steps", "repeat": 4, "bars": [[[0, "@passo"], [2.5, "@passo", 0.74]]]},
    {"name": "Hands", "repeat": 4, "bars": [[[0.5, "@peito"], [1, "@palma"], [1.75, "@coxa"], [3, "@estalo"]]]}
  ]
}
~~~

Write each hit as `[beat, voice, velocity, options]`. Velocity defaults to 0.8 and ranges from 0 to 1. Zero skips the hit. Supply velocity when including options. Two events at the same beat form a layered accent. HandMusic has no pitched chord buttons. See [ensemble scoring](ensemble.md) to add harmony.

| Field | Scope and effect |
|---|---|
| title | Optional score title |
| body_only | Boolean, default false for custom scores. Enforce built-in, untransposed recordings |
| bpm, beats | 30–300 BPM and 1–16 whole beats per bar. Defaults 102 and 4 |
| seed | Integer 0–4294967295, default 23. Repeat timing and synthesis variations per track |
| swing | 0–1, default 0. Delay the second sixteenth in each pair by up to 1/12 beat while keeping eighth notes anchored |
| humanize_ms | 0–40 ms of random variation in either direction, default 0. Negative starts clamp to zero |
| room | 0–1 stereo reflections, default 0.18. Use 0 for dry recordings |
| tracks | Nonempty list of objects. Each needs a nonempty bars array. Optional name identifies a track in the CSV |
| repeat | Track playback count, 1–256, default 1 |
| gain | Linear track gain, 0–2, default 1 |

Event options override track defaults. For example, `[1.75,"fork:glass_cup",0.6,{"fill":0.7,"damp":0.2}]` strikes a partly filled glass. This requires synthesis.

| Option | Effect |
|---|---|
| pan | −1 left to +1 right, default 0. Equal power |
| pitch | −12 to +12 semitones, including fractions, default 0. Changing recorded playback speed changes duration too |
| damp | 0–1, default 0. Shorten modeled resonances |
| fill | 0–1, default 0. Simulate water loading a vessel, lowering modes and shortening sustain. Also colors other modeled targets |
| duration | 0.04–2 seconds, default 0.36. Sets gesture length for friction, scrapes, whistle, rolls and cup motion. Resonance can outlast the gesture |

## Recorded body library

Set `body_only` to true or pass `--body-only`. Both reject synthetic hits, external audio and transposition. Recorded audio uses velocity, gain and pan. The synthesis controls damp, fill and duration have no effect on recordings. Unnumbered families rotate in order independently per track. A numbered hit such as `@palma-03` always uses one take. Read the output CSV for resolved IDs.

| Gesture | Family | Use |
|---|---|---|
| Clap | `@palma` | Main pulse |
| Answering clap | `@resposta` | Reply on an offbeat |
| Strong clap | `@forte` | Section accent |
| Snap | `@estalo` | Light subdivision |
| Chest hit | `@peito` | Low pulse |
| Fingers on chest | `@dedos` | Quieter pickup |
| Thigh pat | `@coxa` | Dry middle register |
| Barefoot step | `@passo` | Ground the downbeat |
| Barefoot landing | `@salto` | Mark a break or ending |

For hands alone, restrict the score to the first four families. Foot recordings include natural floor contact. Export 56 WAVs with `--make-bank body --rate 48000`, a family with `--make-bank "@peito"`, or one take with its numbered ID. See [recording credits](recordings.md).

## Optional synthesized library

Use the following unprefixed IDs outside body-only mode. The 22 direct voices work without a target.

- Finger sounds include `snap`, `snap_low`, `snap_high`, `double_snap`, `thumb_pop`, `finger_flick` and `nails`.
- Hand contacts include `clap`, `flat_clap`, `cup_clap` (cupped palms), `mute_clap`, `flam`, `crowd`, `finger_clap`, `fist_clap` and `hand_pop`.
- Sustained gestures include `finger_rub`, `palm_rub` and `hand_whistle`.
- Modeled body hits include `chest`, `thigh` and `cheek`.

Combine any of 20 gestures with any of 16 targets using `gesture:target`, for example `roll:wood` or `fork_scrape:plate`.

- Hand gestures are finger, thumb, nail, knuckle, palm, slap, fist, edge, roll, drag and scratch.
- Object gestures are fork, fork_scrape, spoon, knife, chopstick, plastic_cup, glass_cup, cup_flip and cup_slide. The last two use a plastic cup.
- Targets are wood, stone, bamboo, metal, glass, plastic, cardboard, book, glass_cup, plastic_cup, paper_cup, bottle, mug, plate, pan and can. Use glass for a glass table and glass_cup for a tumbler.

Use `--voices [FILTER]` or `--sounds [FILTER]` to search by ID or label. Use `--audition VOICE` to hear four velocities. For `--make-bank`, hands selects the 22 direct models, a material selects its 20 contacts, a modeled ID selects one hit, and all combines the 56 recordings and 342 models. With `--body-only`, all selects the 56 recordings. Bank exports include bank.json. The output argument is a directory in bank mode.

## Personal WAV files

Outside body-only mode, pass `--samples samples` with a solo render. Place WAV files of at most five seconds directly in that directory. A file named ring.wav becomes `@ring`. External names take precedence over factory IDs. The renderer converts to mono, resamples and applies velocity, gain, pan and pitch. Keep personal files with the private project. JSON stores names only.

## Exports

Use a new `--out` prefix and `--rate 44100` (default) or `--rate 48000`. Solo scores can last 15 minutes before decay. Python writes 24-bit stereo WAV including the tail, editable JSON, CSV and MIDI at 960 ticks per beat. Add `--mp3` for listening. With `--stems`, sum the numbered tracks and room.wav from time zero at unity. Silent tracks and a dry room produce no stem.

MIDI carries sampler triggers. Assign the CSV channel and note to the indicated WAV for this score. The mapping follows first use and skips channel 10. Transposition, technique, audio effects and exact intensity live in JSON and audio. The browser exports a looping two-bar 16-bit WAV. Its compact previews differ from the full Python render.
