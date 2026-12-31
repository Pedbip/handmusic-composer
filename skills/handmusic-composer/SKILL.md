---
name: handmusic-composer
description: Compose, arrange, explain and render original body percussion, hands-only grooves, recorded claps, finger snaps, chest hits, thigh pats and bare feet. Also use for tabletop synthesis, personal WAV kits, MIDI, stems and multi-instrument scores combining HandMusic, Handpan, LIVEN Ambient, Kaossilator, Chiptune, Seaboard, Theremin, Omnichord and the Stylophone pen or synth. Look up chords and double any part on the synth.
---

# HandMusic Composer · v3.0.0

## Choose the playing setup

| Request | Starting point | Sound boundary |
|---|---|---|
| Hands only | [Hands](assets/so-maos.json) | Use only `@palma`, `@resposta`, `@forte`, `@estalo` and their numbered takes. Enforce body-only and check every resolved ID |
| Body percussion, no instruments | [Body](assets/corpo.json) or [two bars](assets/passo.json) | Add chest `@peito`, finger taps on chest `@dedos`, thighs `@coxa`, barefoot steps `@passo` and landings `@salto`. Feet include natural floor contact |
| Hand models, tables or utensils | [Kitchen](assets/cozinha.json) and [voice guide](references/score.md) | Use synthetic voices only when requested. Keep this library separate from recorded body scores |
| A private sampling project | [Personal files](references/score.md#personal-wav-files) | Load the user's WAV directory with `--samples` in a solo render. Keep it separate from factory recordings |
| Band, accompaniment or harmony | [Window Seats](assets/nine.json) and [ensemble guide](references/ensemble.md) | Select the requested players. A recorded HandMusic part can sit inside an instrumental mix. Describe that mix accurately |

For recorded percussion set `"body_only":true`, use `"room":0` for a dry sound and pass `--body-only` on solo renders. The flag alone also permits chest, thighs and feet. Never add accompaniment to a hands-only or body-only request. Check the [recording sources](references/recordings.md) when explaining provenance.

## Plan time before writing hits

1. Choose tempo, bar count and players. A bar lasts `beats × 60 / bpm` seconds. Count repeated bars and allow for the last decay. For a solo performer leave time to move between gestures. Two clapping hands cannot also strike the chest at the same instant.
2. Start with one recurring gesture. Shift the reply by a sixteenth or leave it out once every two bars. Let a quiet pickup lead into a strong landing. Use fixed takes for a recognizable accent and rotating families for repeated hits. Keep the seed stable while editing.
3. Read the [score reference](references/score.md) for all ranges, gestures and exports. A bar contains `[beat,voice,velocity,options]` events. Beat 0 is the downbeat. Velocity defaults to 0.8. Use empty bars for rests. Set track repeat and gain, then adjust per-hit pan. Try 4–9 ms of timing variation. Set swing and humanize_ms to zero for exact sync. Reserve pitch, damp, fill and duration for their supported modes.
4. For a band, check `--libraries` and read each selected skill's installed SKILL.md and references/score.md. Agree on meter, BPM, tuning, harmony and lead handoffs. Write native scores, use one bass line at a time and leave room for ringing notes. Preserve all requested articulations in the native parts.

## Choose harmony and synthesis

Body hits have no fixed musical scale. Simultaneous hits make a layered accent. For pitched harmony read the [756 canonical chord voicings](references/chords.csv) or run `--chords Dm7`. Read the [synth controls and routing](references/ensemble.md) before using chord symbols, sets, inversions or slash bass. Use a separate Stylophone synth chord part, write independent synth bars or add `--double 1` to follow the first selected part. Use `--trigger 50` for a D3 pulse. HandMusic MIDI notes select samples. Never treat those IDs as a melody.

For a small ensemble, try Handpan fields over a LIVEN drone, Kaossilator touches answering Chiptune pulses, or Omnichord sweeps behind a Seaboard or Theremin melody. Let the Stylophone pen take an exposed phrase. Its synth can accompany any selection of these players. Use only the requested engines and tell the user if an installation is missing. Keep editable parts for missing engines.

## Render and check

Use Python 3.10+ in a virtual environment. From an installed skill, point the commands at its scripts and assets. Keep output in the user's working directory. From a repository use `python setup.py --test` and replace `python scripts/handmusic.py` with `python compose.py`. Prefix example paths with `skills/handmusic-composer/` in the checkout.

~~~sh
python -m pip install -r scripts/requirements.txt
python scripts/handmusic.py --body-only --voices
python scripts/handmusic.py --audition "@peito" --body-only --out output/chest
python scripts/handmusic.py --score assets/so-maos.json --body-only --out output/hands --mp3 --stems --rate 48000
python scripts/handmusic.py --demo --body-only --out output/body --mp3
python scripts/handmusic.py --make-bank body --rate 48000 --out output/kit
python scripts/handmusic.py --libraries
python scripts/handmusic.py --band-demo --players handpan --double 1 --synth-voice pluck --out output/pair --mp3
python scripts/handmusic.py --ensemble assets/nine.json --out output/band --stems --mp3 --rate 48000
~~~

Choose a fresh output prefix. Verify the solo CSV against the requested palette, especially hands-only restrictions. For ensembles inspect each part, timeline.json, offsets and MIDI ports. Listen for clipped attacks, repeated identical samples, masked accents, pitch clashes and cut tails. Check the loudest passage and final release. Deliver the audio and editable score together. Include MIDI and aligned stems when requested. For sampler playback, supply the bank and use the CSV's channel and note mapping.
