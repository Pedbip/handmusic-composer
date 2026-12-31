---
name: handmusic-composer
description: Compose original body percussion from real claps, finger snaps, chest hits, thigh pats and bare feet. Use for percussão corporal, palmas, estalos, peito, coxas, pés, WAV kits, MIDI and stems. Also supports synthetic tabletop grooves when explicitly requested.
---

# HandMusic Composer

Para percussão corporal, comece com [Pé no chão](assets/corpo.json). Para pedidos só com as mãos, use [Só mãos](assets/so-maos.json) e limite os eventos a @palma, @resposta, @forte e @estalo. Use body_only true e room 0 para uma faixa seca de gravações reais. O motor alterna as tomadas por pista. Para repetir uma amostra específica, indique o número, como @coxa-02. Confira o [guia de partitura](references/score.md) e as [fontes](references/recordings.md). Use --body-only --voices para consultar os nomes.

O banco corporal já está incluído. Não precisa de --samples. Para peito use @peito ou @dedos, para coxa @coxa e para pés @passo ou @salto. Considere o número de pessoas ao combinar gestos. Dê tempo para mudar a posição das mãos em arranjos para uma pessoa. Para tocar superfícies ou utensílios quando solicitados, use o modo de síntese separado e [Cozinha](assets/cozinha.json).

No projeto, use python setup.py se necessário, depois python compose.py --score musica.json --body-only --out output/tomada --mp3 --stems --rate 48000. Para a skill avulsa, use Python 3.10+ em ambiente virtual com scripts/requirements.txt e execute scripts/handmusic.py com os mesmos argumentos. Mantenha as saídas no diretório de trabalho do usuário com um prefixo novo. O exemplo --demo usa somente o corpo.

Confira o CSV para verificar quais amostras tocaram, o nível, a duração e o final da mixagem. Entregue áudio e JSON editável. MIDI contém os disparos. Para uso em um sampler, exporte as gravações com --make-bank body --rate 48000 e consulte a tabela CSV.
