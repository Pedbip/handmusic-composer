# HandMusic Composer 3.0.0

**An AI agent skill for composing original body percussion with real recordings.** Write a rhythm for hand claps, finger snaps, chest hits, thigh pats and bare feet. The offline player and Python renderer include 56 recorded one-shots. The default demo uses only body recordings. In ensemble mode you can write for all nine Pedbip Composer libraries and pair any part with the Stylophone synth.

[Hear all nine players](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/window-seats.mp3) · [Arrange a band](#arrange-the-nine-composer-libraries) · [Chord guide](#how-chords-work) · [Agent instructions](skills/handmusic-composer/SKILL.md)

[Listen to Pé no chão](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/corpo.mp3) · [Hands only](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/so-maos.mp3) · [Hear all 56 takes](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/tomadas.mp3) · [Download the offline player](https://github.com/Pedbip/handmusic-composer/raw/refs/heads/main/HandMusic.html) · [Sources and credits](skills/handmusic-composer/references/recordings.md)

> Use $handmusic-composer to write 30 seconds of body percussion. Begin with one person clapping. Let finger snaps answer on the right. Add thigh pats, chest hits and barefoot steps after eight seconds. Use only recorded body sounds. Export WAV, MP3, MIDI and the editable score.

## Play without installing

Download HandMusic.html and open it locally. **Body only** starts with real recordings. Press Play or Space. Keys 1–7 preview the tracks. Choose a track name to change its sound in both bars. Cycle takes for variation or select a fixed take. Tap cells to switch between a regular hit, an accent and a rest. Adjust the tempo, swing and monitor volume. Save the two-bar loop as WAV or export JSON for Python. The separate synthesis library enables objects, surfaces and pitch changes. Multi-instrument arrangements use Python.

[Score reference](skills/handmusic-composer/references/score.md) · [Take order](previews/tomadas.csv) · [Hands-only score](skills/handmusic-composer/assets/so-maos.json)

## Recorded sounds

| Gesture | Score ID | Takes |
|---|---|---:|
| Hand claps | `@palma`, `@resposta`, `@forte` | 16 |
| Finger snaps | `@estalo` | 7 |
| Chest hits and finger taps | `@peito`, `@dedos` | 12 |
| Thigh pats | `@coxa` | 8 |
| Barefoot steps and landings | `@passo`, `@salto` | 13 |

Family names rotate through takes per track. Use a numbered trigger such as `@peito-03` for a fixed sound. Set `"body_only": true` or pass `--body-only` to enforce the recorded palette. This rejects synthetic sounds, external banks and pitch changes. The demo uses no added room reflections. Use only the first two rows for hands alone. The feet recordings include natural contact with the floor.

The 56 cuts come from nine CC0 sound effects. [Credits, processing notes and license links](skills/handmusic-composer/references/recordings.md) are included in the standalone skill. The original 342 synthetic hand and tabletop sounds remain available for earlier scores.

## Get started with an AI agent

Choose one installation method per agent. Start a new session after installation. Use Python 3.10+ for audio rendering. The included HTML player works without Python.

### Codex marketplace

~~~sh
codex plugin marketplace add Pedbip/handmusic-composer
codex plugin add handmusic-composer@pedbip-handmusic
codex plugin list --marketplace pedbip-handmusic
~~~

### Claude Code marketplace

Run these commands in Claude Code chat.

~~~text
/plugin marketplace add Pedbip/handmusic-composer
/plugin install handmusic-composer@pedbip-handmusic
/reload-plugins
~~~

### Skills CLI

~~~sh
npx skills add Pedbip/handmusic-composer --skill handmusic-composer -a codex
npx skills add Pedbip/handmusic-composer --skill handmusic-composer -a claude-code
~~~

### Manual ZIP

Download the [standalone skill ZIP](https://github.com/Pedbip/handmusic-composer/releases/download/v3.0.0/handmusic-composer-v3.0.0.zip). Extract the handmusic-composer folder under .agents/skills/ for Codex or .claude/skills/ for Claude Code. The folder contains SKILL.md, scripts, references and assets. Use the [full checkout](https://github.com/Pedbip/handmusic-composer/archive/refs/tags/v3.0.0.zip) for the HTML player and installer.

### First render

After a skill install, ask the agent to find the installed SKILL.md, install scripts/requirements.txt in a local virtual environment and run scripts/handmusic.py with `--demo --body-only --mp3 --out output/corpo`. Expect 27.69 seconds and 190 hits. The skill runs offline after setup.

### Git and Python

~~~sh
git clone https://github.com/Pedbip/handmusic-composer.git
cd handmusic-composer
python setup.py --test
python compose.py --demo --out output/corpo --mp3 --stems --rate 48000
python compose.py --body-only --voices
python compose.py --audition "@coxa" --body-only --out output/coxa --mp3
python compose.py --make-bank body --rate 48000 --out output/kit
python compose.py --score skills/handmusic-composer/assets/so-maos.json --out output/hands --mp3
~~~

The installer creates .venv-handmusic. To register a local copy, use `python setup.py --agent codex` or `python setup.py --agent claude`. Add `--user` for all your projects. The installer preserves differing copies.

## Write a score

Save as beat.json and run `python compose.py --score beat.json --out output/beat --mp3 --stems`.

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

The browser exports a looping stereo 16-bit WAV. Python writes a stereo 24-bit WAV, MIDI triggers, CSV with the resolved sample names and a JSON copy. Add --mp3 for compressed audio and --stems for separate tracks. Choose a fresh output prefix to preserve earlier takes. The Python score may include timing variation and natural decay beyond the bar.

## Performance controls

Write each hit as `[beat, voice, velocity, options]`. Velocity defaults to 0.8 and ranges from 0 to 1. Zero skips the hit. Supply velocity when including options. Two events at the same beat form a layered accent. HandMusic has no pitched chord buttons. See [ensemble scoring](skills/handmusic-composer/references/ensemble.md) to add harmony.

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

## Arrange the nine Composer libraries

[Listen to Window Seats](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/window-seats.mp3) · [Open its score](skills/handmusic-composer/assets/nine.json) · [Download MIDI](previews/window-seats.mid) · [Hear body percussion with a synth double](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/body-cross.mp3)

In *Window Seats*, the foot and chest set the pulse. A handpan answers the claps. The pen enters in bar two, followed by the touch instruments. The Theremin takes the last phrase. The two Stylophone parts separate the Bright Pink synth chords from the pen melody. The ten parts share a 100 BPM clock.

> Use $handmusic-composer to arrange eight bars with recorded claps, a D Kurd handpan and a soft Stylophone pad. Keep the first two bars sparse. Let the synth answer the last handpan strike. Export the mix, separate stems, MIDI and editable JSON.

Install the players you need from their own marketplaces. Check discovery with `--libraries`. The host uses the selected libraries' native scripts and sounds. The standalone HandMusic package includes the percussion library. Chiptune needs Node.js 18+ and the other engines run in the current Python environment.

| Engine and repository | Marketplace | Example pairing |
|---|---|---|
| [handmusic](https://github.com/Pedbip/handmusic-composer) | `pedbip-handmusic` | Trigger one bass note on each foot attack. Split feet from claps into two parts for selective doubling. |
| [handpan](https://github.com/Pedbip/handpan-composer) | `pedbip-handpan` | Use a quiet pluck on selected fields. Put pitches missing from the scale on a separate pad. |
| [liven-ambient](https://github.com/Pedbip/liven-ambient-composer) | `pedbip-liven` | Leave the drone in its own octave. Add a gated high chord and allow the layer to decay. |
| [kaossilator](https://github.com/Pedbip/kaossilator-composer) | `pedbip-kaossilator` | Sustain a root under a pitch sweep. For drum programs specify a fixed trigger pitch. |
| [chiptune](https://github.com/Pedbip/chiptune-composer) | `pedbip-chiptune` | Keep fast pulses above a slow bass. Let bent notes finish before doubling in unison. |
| [seaboard](https://github.com/Pedbip/seaboard-composer) | `pedbip-seaboard` | Support a moving lead with held chords. Leave space for pitch bends. |
| [theremin](https://github.com/Pedbip/theremin-composer) | `pedbip-theremin` | Let the synth state the target harmony before the hand approaches it. |
| [omnichord](https://github.com/Pedbip/omnichord-composer) | `pedbip-omnichord` | Place synth extensions above the plate. Avoid duplicating automatic bass. |
| [stylophone](https://github.com/Pedbip/stylophone-composer) | `pedbip-stylophone` | Alternate the pen and synth. A pen moves through contacts. Polyphonic synth voices can sound a whole chord. |

~~~sh
python compose.py --libraries
python compose.py --band-demo --out output/window --stems --mp3 --rate 48000
python compose.py --band-demo --players handmusic --double 1 --trigger 50 --out output/body-cross --mp3
python compose.py --band-demo --players handpan --double 1 --synth-voice pluck --out output/steel --mp3
python compose.py --ensemble band.json --out output/band --mp3 --stems
~~~

Use this two-player example for band.json. The first part uses only recorded hands. The second supplies harmony. Remove the synth and render the percussion score with `--body-only` for a strictly human performance.

~~~json
{
  "title": "Two replies",
  "bpm": 100,
  "beats": 4,
  "chords": ["Dm7", {"chord":"Gm7","inversion":1}, "A7/C#", "Dm"],
  "parts": [
    {"engine":"handmusic","score":{"body_only":true,"room":0,"tracks":[
      {"name":"Hands","repeat":4,"bars":[[[0,"@palma"],[1.5,"@estalo",0.6],[3,"@resposta"]]]}
    ]}},
    {"engine":"stylophone","db":-8,"synth":{"voice":"pad","attack":0.15,"release":0.6}}
  ]
}
~~~

Set `bpm` once. Each part uses a native `score` object or filename, or the Stylophone `synth` shorthand. Set `start` in beats, `db` for gain and `pan` for stereo position. Use a constant tempo and separate parts for each instrument. `--players` preserves entry times. `--double 1` adds a synth playing the first selected part's MIDI note attacks, durations and velocities. Body hits trigger D3 by default. Set `--trigger` to any MIDI note from 0 to 127. Continuous expression stays with the original instrument. The [ensemble guide](skills/handmusic-composer/references/ensemble.md) explains the timing and controls for every engine, path overrides and MIDI ports.

The ensemble writes a stereo WAV, type 1 MIDI, expanded JSON and a parts directory with native files and timeline.json. Add `--stems` to sum the numbered stereo files from zero at unity gain, including the last release. Use a fresh prefix on every run.

## How chords work

HandMusic is unpitched percussion. A clap and a chest hit together make one accent. The MIDI number selects a sample. The **Stylophone synth** supplies pitches when you want chords. For example, Dm7 contains D, F, A and C. The root sets the tonal center of the chord, the minor third gives its minor quality, the fifth reinforces the root and the minor seventh adds a fourth color. Play a chest hit with the root and a clap after the chord to separate their attacks.

Choose a synth voice with `--synth-voice` when doubling or set `voice` in a synth part.

| Voice | What it does |
|---|---|
| cross | Short dual-oscillator buzz with a pronounced attack. Bright Pink is the default |
| blip | Starts high and drops rapidly into a percussive click |
| sub | Sine bass with upper harmonics that fade. Use single roots for clarity |
| pad | Paired saw waves with chorus and a soft onset for sustained harmony |
| arp | Plays the pitches in sequence, restarting on each chord. Set step and gate to shape the pulse |
| pluck | Brief FM bell that leaves space after the attack |
| saw | Saturated saw pair for a stronger lead |

Each entry in `chords` lasts one bar with a short gap before the next attack. Use `null` for a rest. Write native Stylophone bars for multiple changes per bar. The synth voices play notes together except for arp. The pen visits individual contacts.

Use `python compose.py --chords Dm7` to see an exact canonical spelling or `python compose.py --chords` for all [756 voicings in 12 roots](skills/handmusic-composer/references/chords.csv). The lookup table uses sharps. The renderer also accepts flat roots such as Bb. The default root octave is 3. Each number below is a semitone distance from the root, so the formula works in any key. Values above 12 place extensions in the upper octave. Note names use enharmonic sharps.

- `{"chord":"Cmaj7","octave":3,"inversion":1}` moves C3 above the other notes to make E3 G3 B3 C4.
- `"C/E"` places E2 below C3 and removes the upper E. Choose a slash bass or a nonzero inversion.
- `{"set":145}` selects C, E and G using bits 0, 4 and 7 of a 12-bit mask. Any nonempty mask from 1 to 4095 works.
- `{"keys":[1,5,8]}` uses physical contact numbers for F3 A3 C4. Set shift to move by octaves.

### All 63 chord qualities

| Symbol in C | Semitones | Notes | Construction and sound |
|---|---|---|---|
| `C` | 0 4 7 | C3 E3 G3 | Major third and perfect fifth establish a major triad |
| `Cm` | 0 3 7 | C3 D#3 G3 | Lower the third by one semitone for a minor triad |
| `C5` | 0 7 | C3 G3 | Root and fifth leave the major or minor quality open |
| `Cdim` | 0 3 6 | C3 D#3 F#3 | Minor third and flat fifth form a compact diminished triad |
| `Caug` | 0 4 8 | C3 E3 G#3 | Raise the fifth to stack two major thirds |
| `Csus2` | 0 2 7 | C3 D3 G3 | Replace the third with a second for an open suspension |
| `Csus4` | 0 5 7 | C3 F3 G3 | Replace the third with a fourth that can fall to the third |
| `Csus2sus4` | 0 2 5 7 | C3 D3 F3 G3 | Keep both suspensions and omit the third |
| `C6` | 0 4 7 9 | C3 E3 G3 A3 | Add a major sixth to the major triad for a softer ending |
| `Cm6` | 0 3 7 9 | C3 D#3 G3 A3 | Add a major sixth above a minor triad for contrast |
| `C69` | 0 4 7 9 14 | C3 E3 G3 A3 D4 | Major sixth and ninth widen a major triad without a seventh |
| `Cm69` | 0 3 7 9 14 | C3 D#3 G3 A3 D4 | Minor third against a natural sixth and ninth |
| `Cadd9` | 0 4 7 14 | C3 E3 G3 D4 | Place a ninth above a major triad without a seventh |
| `Cmadd9` | 0 3 7 14 | C3 D#3 G3 D4 | Place a ninth above a minor triad without a seventh |
| `Cadd11` | 0 4 7 17 | C3 E3 G3 F4 | Add a high fourth above a major triad, retaining the third |
| `Cmadd11` | 0 3 7 17 | C3 D#3 G3 F4 | Add an eleventh above the minor triad for a broader top |
| `Cadd#11` | 0 4 7 18 | C3 E3 G3 F#4 | Raise the eleventh to avoid the natural fourth rubbing against the third |
| `Cadd2` | 0 2 4 7 | C3 D3 E3 G3 | Place the second beside the major third in the lower octave |
| `Cmadd2` | 0 2 3 7 | C3 D3 D#3 G3 | Place the second a semitone below the minor third |
| `C7` | 0 4 7 10 | C3 E3 G3 A#3 | Major triad with a minor seventh. The third and seventh create dominant tension |
| `Cmaj7` | 0 4 7 11 | C3 E3 G3 B3 | Major triad with a major seventh just below the octave |
| `Cm7` | 0 3 7 10 | C3 D#3 G3 A#3 | Minor triad with a minor seventh for a gentle four-note sound |
| `CmMaj7` | 0 3 7 11 | C3 D#3 G3 B3 | Minor triad with a major seventh for a sharper pull toward the root |
| `Cdim7` | 0 3 6 9 | C3 D#3 F#3 A3 | Stack three minor thirds to form a symmetric diminished seventh |
| `Cm7b5` | 0 3 6 10 | C3 D#3 F#3 A#3 | Add a minor seventh to the diminished triad for a half-diminished sound |
| `Caug7` | 0 4 8 10 | C3 E3 G#3 A#3 | Raise the fifth of a dominant seventh |
| `CaugMaj7` | 0 4 8 11 | C3 E3 G#3 B3 | Pair an augmented triad with a major seventh |
| `C7b5` | 0 4 6 10 | C3 E3 F#3 A#3 | Flatten the fifth of a dominant seventh |
| `Cmaj7b5` | 0 4 6 11 | C3 E3 F#3 B3 | Place a flat fifth under a major seventh |
| `C7sus4` | 0 5 7 10 | C3 F3 G3 A#3 | Replace the dominant third with a fourth for a suspended resolution |
| `C7sus2` | 0 2 7 10 | C3 D3 G3 A#3 | Replace the dominant third with a second |
| `Cmaj7sus4` | 0 5 7 11 | C3 F3 G3 B3 | Combine a suspended fourth and a major seventh |
| `C7b9` | 0 4 7 10 13 | C3 E3 G3 A#3 C#4 | Add a flat ninth a semitone above the octave of a dominant chord |
| `C7#9` | 0 4 7 10 15 | C3 E3 G3 A#3 D#4 | Sound a sharp ninth above the dominant major third |
| `C7#11` | 0 4 7 10 18 | C3 E3 G3 A#3 F#4 | Add a raised eleventh while keeping the perfect fifth |
| `C7b13` | 0 4 7 10 20 | C3 E3 G3 A#3 G#4 | Add a lowered thirteenth above the dominant seventh |
| `Cmaj7#11` | 0 4 7 11 18 | C3 E3 G3 B3 F#4 | Add a raised eleventh to a major seventh for a bright upper register |
| `C7b5b9` | 0 4 6 10 13 | C3 E3 F#3 A#3 C#4 | Lower both the fifth and ninth of a dominant ninth |
| `C7b5#9` | 0 4 6 10 15 | C3 E3 F#3 A#3 D#4 | Lower the fifth and raise the ninth of a dominant ninth |
| `C7#5b9` | 0 4 8 10 13 | C3 E3 G#3 A#3 C#4 | Raise the fifth and lower the ninth of a dominant ninth |
| `C7#5#9` | 0 4 8 10 15 | C3 E3 G#3 A#3 D#4 | Raise both the fifth and ninth of a dominant ninth |
| `C9sus4` | 0 5 7 10 14 | C3 F3 G3 A#3 D4 | Suspend the third of a dominant ninth to the fourth |
| `C9b5` | 0 4 6 10 14 | C3 E3 F#3 A#3 D4 | Lower the fifth of a dominant ninth |
| `C9#5` | 0 4 8 10 14 | C3 E3 G#3 A#3 D4 | Raise the fifth of a dominant ninth |
| `C9#11` | 0 4 7 10 14 18 | C3 E3 G3 A#3 D4 F#4 | Extend the dominant ninth with a raised eleventh |
| `Cmaj9#11` | 0 4 7 11 14 18 | C3 E3 G3 B3 D4 F#4 | Add a raised eleventh above a major ninth |
| `Cm9b5` | 0 3 6 10 14 | C3 D#3 F#3 A#3 D4 | Add a natural ninth above a half-diminished chord |
| `C13sus4` | 0 5 7 10 14 21 | C3 F3 G3 A#3 D4 A4 | Keep the suspended fourth, ninth and thirteenth while omitting the third |
| `C13b9` | 0 4 7 10 13 17 21 | C3 E3 G3 A#3 C#4 F4 A4 | Lower the ninth of the full dominant thirteenth |
| `C13#11` | 0 4 7 10 14 18 21 | C3 E3 G3 A#3 D4 F#4 A4 | Raise the eleventh of the full dominant thirteenth |
| `Cmaj13#11` | 0 4 7 11 14 18 21 | C3 E3 G3 B3 D4 F#4 A4 | Raise the eleventh above the major seventh, ninth and thirteenth |
| `C9` | 0 4 7 10 14 | C3 E3 G3 A#3 D4 | Extend the dominant seventh with a natural ninth |
| `C11` | 0 4 7 10 14 17 | C3 E3 G3 A#3 D4 F4 | Add a natural eleventh above the dominant ninth, retaining the third |
| `C13` | 0 4 7 10 14 17 21 | C3 E3 G3 A#3 D4 F4 A4 | Add a thirteenth above the full dominant eleventh |
| `Cmaj9` | 0 4 7 11 14 | C3 E3 G3 B3 D4 | Major seventh plus a natural ninth |
| `Cmaj11` | 0 4 7 11 14 17 | C3 E3 G3 B3 D4 F4 | Add the natural eleventh to the major ninth for a close third and fourth color |
| `Cmaj13` | 0 4 7 11 14 17 21 | C3 E3 G3 B3 D4 F4 A4 | Complete the major eleventh with a high major sixth |
| `Cm9` | 0 3 7 10 14 | C3 D#3 G3 A#3 D4 | Add a ninth above a minor seventh |
| `Cm11` | 0 3 7 10 14 17 | C3 D#3 G3 A#3 D4 F4 | Extend the minor ninth with a natural eleventh |
| `Cm13` | 0 3 7 10 14 17 21 | C3 D#3 G3 A#3 D4 F4 A4 | Add a natural thirteenth to the minor eleventh |
| `CmMaj9` | 0 3 7 11 14 | C3 D#3 G3 B3 D4 | Add a ninth above the minor triad and major seventh |
| `CmMaj11` | 0 3 7 11 14 17 | C3 D#3 G3 B3 D4 F4 | Add an eleventh above the minor-major ninth |
| `CmMaj13` | 0 3 7 11 14 17 21 | C3 D#3 G3 B3 D4 F4 A4 | Complete the minor-major eleventh with a natural thirteenth |

## Development

Run `python setup.py --test` for the offline percussion tests and score validation. With all nine skills installed, use the project environment to run `python skills/handmusic-composer/scripts/verify_ensemble.py`. It checks every chord against Stylophone, each engine paired with a synth, all seven synth voices across those pairings, and the complete mix including the MIDI ports and stem sum.

Run build_catalog.py using the project environment after changing voices or player.html.in. Optional browser tests use Playwright and accept a Chromium executable path in test_web_audio.py.
