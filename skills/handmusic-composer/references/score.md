# Partitura HandMusic 2.0

Um tempo vale uma semínima. Cada compasso em bars é uma lista de eventos. O primeiro tempo é 0. No 4/4, o último passo de uma grade de 16 é 3.75. Use um compasso vazio [] para uma pausa. Cada pista começa junto com a primeira. Pistas mais curtas ficam em silêncio quando acabam.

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

O evento tem a forma `[tempo, "timbre", força, opções]`. Força e opções são opcionais. A força padrão é 0.8, entre 0 e 1. Use 0 para omitir o toque. Para incluir opções, informe também a força.

| Campo | Intervalo e efeito |
|---|---|
| title | Título opcional |
| bpm, beats | 30 a 300 BPM, 1 a 16 tempos inteiros por compasso. Padrões 102 e 4 |
| seed | Inteiro de 0 a 4294967295. O padrão 23 fixa as variações por pista |
| swing | 0 a 1. Atrasa a segunda semicolcheia de cada par em até 1/12 de tempo |
| humanize_ms | Variação aleatória de 0 a 40 ms para cada lado. Padrão 0 |
| room | Reflexões estéreo de 0 a 1. Padrão 0.18 |
| tracks | Lista de pistas. Cada uma aceita name, bars, repeat, gain e as opções abaixo |
| repeat | Total de execuções dos compassos da pista, de 1 a 256 |
| gain | Ganho linear da pista entre 0 e 2. Padrão 1 |

O evento prevalece sobre a pista nas opções a seguir.

| Opção | Aplicação |
|---|---|
| pan | −1 à esquerda, 0 no centro e 1 à direita |
| pitch | Transposição de −12 a 12 semitons. Aceita frações |
| damp | 0 a 1. Encurta a ressonância nas superfícies, palmas e batidas no corpo |
| fill | 0 a 1. Simula a água no recipiente atingido baixando as frequências e diminuindo a sustentação. O ajuste também pode colorir outras superfícies |
| duration | 0.04 a 2 segundos. Padrão 0.36. Controla fricção, raspagens, assobio, sequência dos dedos e virada do copo. O som pode ressoar depois do gesto |

## Gravações corporais

Use "body_only" com valor true na raiz ou passe --body-only. O modo recusa síntese, transposição e bancos externos. Para áudio seco, use "room" com valor 0. Cada pista percorre as tomadas de cada família em ordem. A tabela CSV indica qual arquivo tocou. Um sufixo de dois dígitos seleciona uma tomada fixa. Use @palma-03, por exemplo.

- Só mãos — @palma, @resposta, @forte, @estalo.
- Peito — @peito, @dedos. A segunda família contém dedos batendo no peito.
- Coxas — @coxa.
- Pés descalços — @passo, @salto. O som inclui o contato com o chão.

Use --make-bank body --rate 48000 para exportar os 56 WAVs, ou --make-bank "@peito" para uma família. Consulte [as fontes](recordings.md). O modo corporal preserva a afinação. As gravações aceitam força, ganho e pan. Os parâmetros fill, damp e duration são para síntese.

## Timbres sintéticos opcionais

Estes nomes sem @ continuam disponíveis nas partituras antigas, fora do modo corporal.

Use o nome simples nos 22 sons diretos.

- Estalos e toques — snap, snap_low, snap_high, double_snap, thumb_pop, finger_flick, nails.
- Palmas — clap, flat_clap, cup_clap, mute_clap, flam, crowd, finger_clap, fist_clap, hand_pop.
- Fricção e sopro — finger_rub, palm_rub, hand_whistle.
- Corpo — chest, thigh, cheek.

Para os demais use `gesto:alvo`, como `roll:wood` ou `fork_scrape:plate`.

- Mão — finger, thumb, nail, knuckle, palm, slap, fist, edge, roll, drag, scratch.
- Utensílio — fork, fork_scrape, spoon, knife, chopstick, plastic_cup, glass_cup, cup_flip, cup_slide. Os dois últimos simulam o copo plástico.
- Alvo — wood, stone, bamboo, metal, glass, plastic, cardboard, book, glass_cup, plastic_cup, paper_cup, bottle, mug, plate, pan, can. Use glass para uma mesa de vidro e glass_cup para um copo de vidro.

## Gravações próprias

Fora do modo corporal, use `--samples samples` para carregar os WAVs de até 5 segundos da pasta indicada. Nomes externos têm prioridade sobre os internos. Um arquivo samples/anel.wav vira o timbre `@anel`. O áudio é convertido para mono e aceita força, ganho, pan e pitch. A transposição também altera a duração da gravação. Guarde os WAVs junto ao projeto para renderizar novamente. O JSON contém a referência pelo nome.

## Arquivos

O WAV estéreo de 24 bits preserva o decaimento final. O arranjo pode ter até 15 minutos antes da cauda. Com --stems, some os WAVs numerados e room.wav em ganho unitário desde o zero. Pistas sem toques e sala zerada não geram arquivo. O MIDI contém disparos para um sampler. Atribua as amostras seguindo channel e note no CSV de cada projeto. Afinação, técnica, efeitos e intensidade exata ficam no JSON e no áudio. O WAV entregue pelo navegador é um loop de dois compassos em 16 bits. O motor Python varia os ataques e inclui a cauda.
