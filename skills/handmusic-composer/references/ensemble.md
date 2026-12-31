# Arrange a band

The [Window Seats score](../assets/nine.json) uses ten parts from nine libraries. The pen and the chord synth are independent Stylophone parts. Every player uses its own renderer. The selected score can use multiple native tracks, layers, models, patches and articulations. The demo is one arrangement.

## Locate the players

Run `python scripts/handmusic.py --libraries` from the installed skill, or `python compose.py --companions` from the repository. Check each path before running trusted code. A marketplace listing alone does not install a skill. Install only the requested players from their Pedbip marketplaces. For example, use `codex plugin marketplace add Pedbip/stylophone-composer` followed by `codex plugin add stylophone-composer@pedbip-stylophone`. The LIVEN marketplace uses `pedbip-liven`.

The renderer recognizes local Composer workspace checkouts, sibling skill folders, project and user skill folders and Pedbip plugin caches under Codex and Claude. It honors CODEX_HOME and CLAUDE_CONFIG_DIR. Override an installation with `--library handpan="/path/to/handpan-composer"` or `--composer-dir handpan="/path/to/handpan-composer"`. Repeat for each path. Pass the checkout or skill directory. Paths to executables stay out of music files.

Python engines use the current environment. Install scripts/requirements.txt and check the selected companions for additional dependencies. Chiptune needs Node.js 18+ on PATH. Use installed SKILL.md and references/score.md for each player. Follow native catalog IDs, pitch ranges, polyphony, sample requirements and technique limits. The links below open the corresponding score guides.

| Engine | How to write the part | How to pair it with the synth |
|---|---|---|
| [handmusic](https://github.com/Pedbip/handmusic-composer/blob/main/skills/handmusic-composer/references/score.md) | Use local bars of `[beat,voice,velocity,options]`. Set `body_only` for recorded percussion. Read recording credits and check the resolved CSV. | Trigger one bass note on each foot attack. Split feet from claps into two parts for selective doubling. |
| [handpan](https://github.com/Pedbip/handpan-composer/blob/main/skills/handpan-composer/references/score.md) | Choose the instrument, face and scale from library.md and accessories.md. Write track bars of `[beat,field,velocity,technique]`. Check the field map for handpan, Hang, pantam and tongue drum. | Use a quiet pluck on selected fields. Put pitches missing from the scale on a separate pad. |
| [liven-ambient](https://github.com/Pedbip/liven-ambient-composer/blob/main/skills/liven-ambient-composer/references/score.md) | Choose drone, pad, atmos or noise layers. For straight steps, local beat = (step number − 1) × step size. Read instrument.md for divisions, chains, motion, locks and DICE. | Leave the drone in its own octave. Add a gated high chord and allow the layer to decay. |
| [kaossilator](https://github.com/Pedbip/kaossilator-composer/blob/main/skills/kaossilator-composer/references/score.md) | Read panel.md and performance.md. Choose program, key, scale, register, gate and loop. Set `at` and `dur` in beats. Use fixed `x` and `y` or `xy` points in relative beats. | Sustain a root under a pitch sweep. For drum programs specify a fixed trigger pitch. |
| [chiptune](https://github.com/Pedbip/chiptune-composer/blob/main/skills/chiptune-composer/references/score.md) | Select a catalog ID in bank.md. Use numeric `bars` and notes `[start,duration,pitch,velocity,bend]` in beats. Preserve the native chip, FM, BeepBox or JummBox settings. | Keep fast pulses above a slow bass. Let bent notes finish before doubling in unison. |
| [seaboard](https://github.com/Pedbip/seaboard-composer/blob/main/skills/seaboard-composer/references/score.md) | Select a model and tone from gear.md and roli.md. Use `at`, `note`, `dur` with Strike, Press, Glide, Slide and Lift as supported. GRAND lacks Slide. Keep the original MPE port. | Support a moving lead with held chords. Leave space for pitch bends. |
| [theremin](https://github.com/Pedbip/theremin-composer/blob/main/skills/theremin-composer/references/score.md) | Use model, tone and phrases. Place each phrase with `at` and `dur` in beats. Pitch and volume points use normalized time 0–1 within the phrase. Shape vibrato and fade before large moves. | Let the synth state the target harmony before the hand approaches it. |
| [omnichord](https://github.com/Pedbip/omnichord-composer/blob/main/skills/omnichord-composer/references/score.md) | Choose a model, then read models.md, panel.md and score.md. Match chord buttons, strumplate sweeps, rhythm, bass, pedal and memory to that model. Keep `panelOnly` for hardware arrangements. | Place synth extensions above the plate. Avoid duplicating automatic bass. |
| [stylophone](https://github.com/Pedbip/stylophone-composer/blob/main/skills/stylophone-composer/references/score.md) | Use `bass`, `classic` or `lead` for pen contacts, slides and vibrato. Read models.md, samples.md and score.md. Keep a separate part for independent synth stems. | Alternate the pen and synth. A pen moves through contacts. Polyphonic synth voices can sound a whole chord. |

## Write a shared score

Save as pair.json and run `python scripts/handmusic.py --ensemble pair.json --out output/pair --mp3 --stems`. In the checkout use `python compose.py` with the same arguments.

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

- Set one constant `bpm` in 30–300 and `beats` in 1–12 quarter notes per bar, default 4. Stay within each player's native range. HandMusic supplies missing bpm and matching beats or meter on bar-based engines. Write step lengths and phrase times explicitly. Avoid speed changes, tempo maps, bar ramps and nested ensemble or duet wrappers. Split tempo changes into separate renders.
- Each part names an `engine` and a `score` object or JSON filename relative to the arrangement. The alternative `synth` shorthand is for Stylophone only. Set `start` in quarter beats from zero (0–3600), `db` in −60 to +12 and `pan` in −1 to +1. Defaults are zero. Pan attenuates the opposite channel. Repeat an engine for independent entries and stems. Keep the tuning consistent across native parts.
- Use `--players handmusic,handpan` or `--only handmusic,handpan` to render all instances of the named engines at their written offsets. Use a fresh output prefix. `--score` recognizes a HandMusic arrangement with parts as well as solo scores. `--ensemble` explicitly selects an arrangement. External HandMusic banks are available in solo mode.
- Use `body_only` inside a HandMusic part to keep that part acoustic. The global `--body-only` flag rejects all ensembles, including synth doubling. Use solo mode for an exclusively human performance.

## Three ways to play the Stylophone synth

1. **Chord changes.** Add `{"engine":"stylophone","synth":{"voice":"cross"}}` and a top-level `chords` list. Each entry starts on the next local bar at velocity 0.72 and lasts 86% of that bar. Use null for a rest. The list controls shorthand synth parts only. Write the other players against the same changes. Add track settings such as cutoff or release inside synth.
2. **Independent part.** Use `{"engine":"stylophone","score":{"tracks":[{"voice":"pluck","bars":[[[0,"D3",0.5,0.7],[2,{"chord":"Dm7"},1.5,0.55]]]}]}}`. Events use beat, pitch, length and level. A pitch can be a note, MIDI number, voicing object or array. Use several events per bar for faster changes. Use independent native parts when two voices need separate stem files.
3. **Double a performance.** Use `--double 1` for the first part after filtering. A solo HandMusic file also accepts `--score beat.json --double 1`. A new synth part uses the original entry time, −9 dB trim and the source MIDI attacks, durations and velocities. Use `--synth-voice sub` to change the default cross. Use `--trigger 50` to play every attack at D3, or choose another MIDI note from 0–127. HandMusic and channel 10 percussion default to 50. Seaboard channel 10 retains its pitch. Simultaneous unisons merge and a new attack releases the previous note of that pitch. Continuous bends, slides, touch curves and effects remain in the native performance. Change the expanded output JSON for manual edits or additional layers.

| Voice | Behavior and useful controls |
|---|---|
| cross | Short digital buzz. Bright Pink is the default. For a programmed oscillator use a native score with ratio 0.25–8, mod 0–4, decay 0.001–4 s and sustain 0–1 |
| blip | Quick pitch drop and hollow click. Use short separated attacks |
| sub | Sine bass with fading harmonics. Write a single low note for a clean foundation |
| pad | Paired saws with chorus. Allow attack and release space |
| arp | Cycle pitches in written order, restarting on each event. Step 0.0625–4 beats, gate 0.1–1 |
| pluck | Short FM bell. Leave a gap after metal hits |
| saw | Saturated twin saw. Reduce the level under expressive leads |

Native synth controls include cutoff 60–16000 Hz, attack 0.001–4 s, release 0.01–5 s and detune 0–40. Consult the installed Stylophone guide for sample-specific controls. The shortcut uses studio output, zero echo and a 1.5-second tail.

## Chord spelling

See [all 756 voicings](chords.csv). The lookup command uses canonical, case-sensitive symbols with sharp roots. The renderer also accepts flats and native aliases. Each interval is a semitone distance above the root in the selected octave (default 3). An inversion lifts the lowest note above the rest once per step. A slash bass places that pitch at or below the root and removes upper duplicates of the bass pitch class. Choose one method per chord. `{"set":145,"octave":3}` selects C3, E3 and G3. Set masks range from 1 to 4095, starting with bit 0 for C. `{"keys":[1,5,8],"shift":0}` uses the 24 contacts starting on F3 and allows octave shifts from −4 to +4. Keep all resulting notes in MIDI 0–127.

## Export and listen

Use `--band-demo` for the full example. Inspect the expanded JSON, stereo 24-bit WAV and type 1 MIDI at 960 ticks per beat. Each source gets independent MIDI ports so MPE channels remain available. Some DAWs ignore port events. In that case import the individual native files on separate ports and apply each part's start offset. The numbered subdirectories under `<out>-parts` preserve native inputs, local audio and MIDI. The timeline.json file records frames, gain and ports.

Add `--mp3` for a listening copy and `--stems` for aligned stereo WAVs at the root of that folder. They include the offset, pan, trim and shared gain. Sum them from zero at unity. Native subdirectory audio is unaligned. The longest release determines the end. Verify the first entry, busiest measure and final decay. With all nine engines installed, run `python scripts/verify_ensemble.py` to exercise each synth pairing and the full mix.
