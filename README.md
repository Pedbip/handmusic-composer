# HandMusic Composer 2.0.0

**An AI agent skill for composing original body percussion with real recordings.** Write a rhythm for hand claps, finger snaps, chest hits, thigh pats and bare feet. The offline player and Python renderer include 56 recorded one-shots. No instruments or utensils play in the default demo.

[Listen to Pé no chão](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/corpo.mp3) · [Hands only](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/so-maos.mp3) · [Hear all 56 takes](https://raw.githubusercontent.com/Pedbip/handmusic-composer/main/previews/tomadas.mp3) · [Download the offline player](https://github.com/Pedbip/handmusic-composer/raw/refs/heads/main/HandMusic.html) · [Sources and credits](skills/handmusic-composer/references/recordings.md)

> Use $handmusic-composer to write 30 seconds of body percussion. Begin with one person clapping. Let finger snaps answer on the right. Add thigh pats, chest hits and barefoot steps after eight seconds. Use only recorded body sounds. Export WAV, MP3, MIDI and the editable score.

## Tocar sem instalar

Baixe HandMusic.html e abra no navegador. **Só corpo** inicia com gravações reais. Clique em Tocar. Os números 1 a 7 tocam as pistas. Selecione o nome da pista e escolha um gesto. A opção alternada percorre as tomadas em ordem. A opção fixa repete o mesmo som. Cada clique na grade alterna entre normal, acento e pausa. Salve o loop em WAV ou exporte o JSON para o motor Python. A opção de síntese e utensílios fica em uma biblioteca separada.

[Guia da partitura em português](skills/handmusic-composer/references/score.md) · [Escutar as tomadas em ordem](previews/tomadas.csv) · [Partitura de Só mãos](skills/handmusic-composer/assets/so-maos.json)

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

Download the [standalone skill ZIP](https://github.com/Pedbip/handmusic-composer/releases/download/v2.0.0/handmusic-composer-v2.0.0.zip). Extract the handmusic-composer folder under .agents/skills/ for Codex or .claude/skills/ for Claude Code. The folder contains SKILL.md, scripts, references and assets. Use the [full checkout](https://github.com/Pedbip/handmusic-composer/archive/refs/tags/v2.0.0.zip) for the HTML player and installer.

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

## Development

Run `python setup.py --test` to check both libraries. Use the environment interpreter to run build_catalog.py after changing audio or player.html.in. Optional browser tests use Playwright and accept a Chromium executable path in test_web_audio.py.
