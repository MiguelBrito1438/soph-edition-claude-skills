# Leitura visual de ponta a ponta

## Construir evidência

Abra `medidas.json`, `panorama/`, `quadro-a-quadro/`, `eventos/`, `candidatos.json` e `quadros.csv`. Panorama é um índice. Eventos mostra pares anterior/atual. O CSV registra a diferença absoluta RGB média normalizada no quadro, centro e bordas, e luma aproximada de 0 a 255. A comparação usa miniaturas. Pode ignorar uma troca sutil e marcar um flash como corte. O tempo zero é o primeiro quadro apresentado. O índice começa em zero.

1. Percorra as páginas densas em ordem, agrupando quadros estáveis. Nos primeiros 120 s ou no vídeo inteiro se menor, revise quadro a quadro. Depois percorra todos os intervalos do panorama e todos os eventos. Localize picos locais menores no CSV, trechos estáticos com fala interrompida, movimentos graduais, textos breves e planos com fundo idêntico. Reabra cada dúvida em sequência densa. Expanda a cobertura se o estilo mudar. Em edição rápida, use páginas densas até o fim.
2. Para cada virada, examine pelo menos dois quadros de cada lado no original. Para uma janela em segundos, crie uma pasta vazia e use `ffmpeg -n -ss 12.3 -i "video.mp4" -t 0.6 -map 0:V:0 -fps_mode passthrough "janela/%05d.png"`. Para um índice exato, use `ffmpeg -n -i "video.mp4" -vf "select=eq(n\,48)" -frames:v 1 "quadro48.png"`. Confira o PTS pelo CSV. Use a imagem original para texto e cor.
3. Marque intervalos contínuos com função editorial. Distinguir abertura, contexto, prova, explicação, pausa e desfecho ajuda a localizar mudanças de ritmo. Em peça puramente visual use ação, direção, energia e composição. Não imponha um gancho ou uma chamada final ausentes.
4. Documente áreas não verificáveis. Para material longo, consolide lotes em disco antes de avançar e compare intervalos distantes. Registre a primeira e última evidência de cada padrão. Uma ocorrência única pode ser uma exceção deliberada.

## Quatro pilares

**Cortes.** Mapeie origem → destino, instante, duração anterior, palavra/gesto e deslocamento em ms. Compare mãos, ombros, posição do queixo e continuidade do olhar com fundo estável. Diferencie jump cut, mudança de escala contínua, entrada de peça, troca de plano, whip, oclusão e dissolvência. Flash que retorna à mesma ação não implica dois cortes. J-cut exige ouvir a próxima fonte antes da imagem. L-cut exige a continuação da anterior. Não deduza nenhum dos dois apenas pela onda. Compare mediana, faixa, rajadas e maior pausa por seção, inclusive planos longos.

**Zoom e câmera.** Adote o enquadramento mais aberto comparável como 100%. Meça a distância entre dois pontos fixos do mesmo plano de fundo em pelo menos início, 25%, 50%, 75% e fim. Escala relativa = 100 × distância atual / distância-base. Crescimento indica aproximação. Confira se foi o sujeito que andou, paralaxe ou troca de lente. Se não houver marcos estáveis, classifique a escala como incerta. Registre início, fim, velocidade, centro, direção, corte instantâneo ou curva aproximada. Compare a curva linear e uma suavizada com as amostras antes de sugerir cubic-bezier. Guarde amostras quando nenhuma se ajustar.

**Motion graphics.** Separe elementos em primeiro plano, atrás do sujeito, ao lado e telas integrais. Meça caixa x/y/largura/altura em frações do quadro, máscara, oclusão, profundidade, direção, deslocamento, entrada, sustentação legível e saída. Isole microanimações internas, perspectiva, foco, sombras e brilho. Extraia várias amostras de áreas uniformes em SDR para cor hexadecimal aproximada. Separe cor do design da iluminação captada. Anote contraste, saturação, textura, grão e comportamento dos pretos. Não deduza LUT ou fonte exata por semelhança.

**Composição.** Registre tipo predominante e camadas simultâneas. Meça linha dos olhos, espaço lateral, margem da cabeça e respiro de legendas. Em PiP verifique forma, recorte, borda, sombra, rosto no início/meio/fim, trajetória e transição de volta. Em gravação de tela confira o destino do cursor e a primeira leitura na escala de celular. Se mudar a proporção da entrega, preserve a hierarquia ajustando a composição e refaça as medidas.

## Tipografia e linguagem

Compare família provável, alternativas disponíveis, peso, caixa, largura, altura de maiúscula/altura do quadro, entrelinha, espaçamento, contorno, fundo e destaque. Conte palavras por tela. Cronometre quando a informação pode ser lida e se antecipa ou acompanha uma sílaba. Separe legenda literal, conceito e rótulo de interface. Anote os momentos sem texto e a função do silêncio visual.

## Entrega

Em `ESTILO-VISUAL.md`, abra com até 15 linhas sobre regras dominantes. Dê para cada regra tempos, caminho da imagem, gatilho, parâmetro, exceção, grau de certeza e como transferir. Inclua mapa detalhado do primeiro minuto, estatísticas de `perfil.json` e diferenças entre seções. Faça `PRANCHA-VISUAL.html` local com miniaturas selecionadas, tempos e legendas de evidência, usando links relativos para imagens do estudo. Sem CSS ou scripts remotos. Escapar conteúdo externo.

Priorize imagens reais pertinentes do projeto. Se faltarem, use uma demonstração fiel identificada como tal, desde que não invente resultado. Use palavras econômicas e diagramas quando esclarecem. Se a referência é sóbria, respeite a ausência de adereços.
