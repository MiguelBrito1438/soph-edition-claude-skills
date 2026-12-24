# Escuta e mixagem

## Mapa da referência

1. Confira `medidas.json`, `audio-10ms.csv`, `baixa-energia.json` e `palavras.json` quando existir. O CSV é RMS mono do mix, reduzido para 16 kHz. Abaixo de −42 dBFS por ao menos 250 ms é apenas candidato a baixa energia. Fontes estéreo podem cancelar no mono. Não meça agudos nessa redução. Confira o original. Sem faixa, registre a ausência. Faixa digitalmente silenciosa é um caso distinto.
2. Ouça os primeiros 120 s e valide todas as seções restantes, inclusive alterações de música, clímax e último segundo. Se a instalação não permite escuta, use sinais mensuráveis e declare escuta pendente. Não invente timbre, intenção ou fala. Se houver Demucs com modelo disponível, separe em cópia de trabalho com `demucs --two-stems=vocals --float32 --clip-mode clamp -o "E/separacao" "arquivo"`. Verifique clipping, vazamento e soma contra o original. Se houver alteração de ganho, não use essa separação para afirmar níveis relativos exatos.
3. Confira palavras em nomes, números, negativas e trechos de baixo reconhecimento. Em J/L-cuts marque qual fonte começa e termina antes ou depois da imagem. Diferencie pausa de locução, silêncio do ambiente, redução musical, ataque de efeito e perda provocada pela separação.
4. Em `ESTILO-AUDIO.md`, por seção, registre tempo visual, palavra, início e pico do som, deslocamentos assinados, banda, duração, ataque, cauda, dinâmica e função. Deslocamento = 1000 × (tempo do som − tempo da imagem). Negativo significa antecipação. Conte eventos por minuto e trocas mudas. Exija outra ocorrência para assumir um efeito sutil recorrente.
5. Para medir efeito, filtre a banda relevante em áudio de taxa integral, calcule RMS a cada 10 ms, localize pico e compare com mediana de RMS da fala ativa na mesma banda. Em dB use 20 × log10(pico_RMS / mediana_RMS). Informe banda, janela, fonte e contaminação. Não confunda com pico de amostra ou dBTP.
6. Para música, se existir, separe abertura e base, pulso estimado, timbre, pausas, retomadas e grave. Compare LUFS integrados de voz e música em intervalos idênticos de fala ativa sem efeito ou cauda. Use `ffmpeg -ss 8 -t 12 -i "pista.wav" -af ebur128=peak=true -f null -` em cada pista. Diferença em LU = música menos voz. Repita em outras seções. Sem isolamento confiável marque estimativa. Não replique o nível do exemplo da aula às cegas.

## Seleção e aplicação

- Crie tabela de necessidades com função, timbre, duração, prioridade e três termos de busca em inglês por item realmente necessário. Não use efeitos para preencher todas as trocas. Um gesto contínuo pode pedir apenas som de sala. Escute arquivos autorizados do projeto e confira licença. Não faça busca paga ou download sem decisão apropriada. Não gere música ou efeitos por código. Mantenha material da referência fora da mixagem.
- Registre em `FONTES.md` nome, origem, licença, uso, ajustes e pendências. Faça comparações em volume equivalente, mantendo arquivos originais intactos. Em cópias trate silêncio inicial, excesso de subgrave, aspereza ou cauda que cobre a frase. Confira o som tratado isolado e no contexto.
- Monte a pista de voz da nova gravação nos tempos de saída. Preserve pausas intencionais e ambiente. Para cada efeito use posição do arquivo = evento visual + deslocamento desejado − tempo do ataque ou pico dentro do arquivo. Se começar antes de zero, recorte a parte anterior sem mover o pico. Exemplo com evento em 5,00 s, pico desejado 40 ms depois e pico interno em 0,18 s resulta em entrada em 4,86 s.
- Guarde voz, música e efeitos autorizados em pistas alinhadas com a mesma origem, duração e taxa de 48 kHz. Ajuste ganhos relativos e automações antes do ganho geral. Para montar, use o editor disponível ou FFmpeg com `atrim`, `asetpts`, `adelay`, `volume`, `afade` e `amix=inputs=N:normalize=0`. Some em ponto flutuante. Não normalize cada pista. Preserve uma cópia da voz limpa. Acrescente players locais para as pistas e candidatos tratados ao storyboard.
- Exporte o mix completo em WAV. Ajuste a soma uma única vez com ganho comum e teto de pico. Se usar loudnorm, meça na primeira passagem e informe valores medidos na segunda. Confira se a dinâmica se manteve. Meça novamente o AAC do MP4. Ponto de partida da aula é −14 LUFS-I ±0,3 e no máximo −1 dBTP. Adapte ao destino e à naturalidade. Em clipe curto, silêncio intencional ou dinâmica dramática, registre o motivo do desvio.

## Montador local de pistas

Use `python "S/scripts/mixar.py" "P/sons.json"`. Obtenha a duração de saída em `timeline.json` do primeiro storyboard. O arquivo de voz pode ser a escuta desse storyboard se contiver apenas a voz já montada. Prepare cada arquivo com os cortes, fades e automações necessários antes de mixar. Exemplo com pontos fictícios:

```json
{
  "duracao":12.5,
  "eventos":[
    {"pista":"voz","arquivo":"tratados/voz.wav","evento":0},
    {"pista":"efeitos","arquivo":"tratados/impacto.wav","evento":5,"deslocamento_ms":40,"marco":0.18,"ganho_db":-8}
  ]
}
```

As pistas aceitas são `voz`, `musica`, `efeitos` e `ambiente`. O campo `evento` é o instante da imagem em segundos na saída. `marco` é o tempo em segundos do ponto de sincronismo dentro do arquivo. `deslocamento_ms` define quanto esse ponto antecede ou segue a imagem. `ganho_db` é o ajuste do arquivo, não uma diferença já medida em relação à voz. O script soma arquivos até o fim deles ou da timeline, corta o que antecede o zero, produz WAVs estéreo de 48 kHz e mede `soma.wav` em `entrega/som-vN/`. Confira o resultado, em especial o corte das caudas. Se precisar de tratamento final, faça-o sobre a soma e aponte o campo `mix` do plano para o WAV resultante. Refaça o storyboard com a mixagem correta.
