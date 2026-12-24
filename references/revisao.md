# Revisão obrigatória de naturalidade

Uma imperfeição isolada não identifica autoria. O objetivo é corrigir defeitos perceptíveis e escolhas automáticas sem função. Não prometa ausência absoluta de traços de IA. Não remova marcas de proveniência. Registre cada problema por intervalo, evidência, impacto, correção e verificação posterior.

## Evidência pesquisada

- [VBench, Huang et al., CVPR 2024](https://arxiv.org/abs/2311.17982) avalia dimensões distintas de qualidade temporal, entre elas estabilidade de sujeito e fundo, cintilação e fluidez de movimento. Aplicação editorial aqui proposta para planos sintetizados, interpolados, retocados e recortados.
- [Equipe de pesquisa da Descript sobre reconstrução de cortes](https://www.descript.com/blog/article/the-research-behind-descripts-seamless-video-edits) descreve desafios em fronteiras de edição, continuidade de voz, lábios, cabeça, olhar e enquadramento. É uma fonte técnica do fabricante, sem valor de prova de autoria.
- [W3C WAI sobre legendas automáticas](https://www.w3.org/WAI/media/av/captions/#automatic-captions-are-not-sufficient) explica como erros de reconhecimento podem inverter o sentido de uma fala. Confira a versão publicada palavra por palavra quando o áudio estiver disponível.
- [Adobe Premiere sobre detecção e remoção de pausas](https://helpx.adobe.com/uk/premiere/desktop/edit-projects/edit-video-using-text-based-editing/detect-and-delete-pauses-in-transcripts.html) documenta a automação em lote. A recomendação de preservar pausas expressivas é uma decisão editorial desta skill.

As perguntas de ritmo, gráficos e motivação abaixo são heurísticas de montagem derivadas do método de sete passos e da prática editorial. Não constituem um detector científico.

## Antes de transferir uma regra

Pergunte o que no conteúdo motivou a edição. Se um zoom ocorre em três revelações, confirme que não aparece também em pausas quaisquer. Busque um contraexemplo na seção seguinte. Se a referência realmente usa uma grade rígida, respeite-a. Não introduza atrasos aleatórios, ruído, tremores, erros ou assimetria para simular uma pessoa.

| Sinal para investigar | Teste | Correção preferida |
|---|---|---|
| Cortes regulares alheios ao raciocínio | Confronte os intervalos com gestos, ação e fim de frase | Reponha conclusão ou reação. Sustente silêncio que produz expectativa |
| Frase ofegante, perda de consoante ou mudança no ruído de sala | Ouça só a voz e depois a soma, antes e depois de cada emenda | Recupere margens no bruto. Ajuste no ambiente compatível e use microfusão se couber |
| Boca, dentes, olhar, mãos ou objetos mudam entre quadros | Veja em velocidade real e depois quadro a quadro na fronteira | Volte ao original, mude o ponto de corte ou cubra com material pertinente |
| Contorno pulsa, fundo respira, letras derretem | Observe pontos fixos e borda de máscaras durante o movimento | Refaça a máscara, reduza estabilização/interpolação ou use original sem tratamento |
| Zoom oscila, recorte persegue o rosto | Confira marcos do fundo e linha dos olhos | Corrija âncora, refaça trajetória ou mantenha escala |
| Imagem genérica contradiz a fala | Diga qual informação verificável cada plano acrescenta | Mostre o objeto correto, uma ilustração identificada ou volte ao sujeito |
| Texto parece modelo repetido | Compare com a referência em peso, largura, contraste e posição, inclusive acentos | Refaça composição, quebre por unidade de sentido e elimine decoração sem função |
| Legenda antecipada, nome ou valor errado | Compare áudio, texto e evidência na tela | Corrija negação, valores, unidades, falantes e sons relevantes. Evite revelar a resposta cedo |
| Efeito em toda palavra, grave excessivo, volume bombeando | Escute voz, fundo e mix nos mesmos pontos | Retire duplicatas, sincronize pelo pico real, ajuste a automação e preserve a dinâmica |
| Polimento excessivo de pele, cor ou voz | Compare o mesmo quadro e frase com o bruto | Reduza tratamento até recuperar textura, ambiente e timbre naturais |

## Restrições de direção para Three.js e GSAP

Estas regras valem também para composições personalizadas. Os bloqueios do motor são uma verificação complementar. Imagine a cena sem o efeito e identifique qual informação seria perdida. Se nada mudar, retire-o.

1. **Não invente uma estética tecnológica.** Sem partículas decorativas, neon, halos de bloom, grades futuristas, vidro flutuante, aberração cromática, glitch ou chuva de dados por padrão. O motor não fornece esses atalhos. Se um deles for comprovadamente parte da linguagem pedida, documente os quadros e reconstrua só o recurso necessário em composição específica.
2. **Evite o giro de vitrine automático.** Não orbite a câmera, incline cartões ou simule câmera de mão só para dar vida. Separe rotação do objeto, câmera e zoom. Respeite a perspectiva de origem, a continuidade do eixo, a direção da luz e a sensação de peso. Se não há volume comprovado, mantenha a cena plana.
3. **Preserve materiais reconhecíveis.** Não transforme papel em plástico, metal fosco em espelho ou tudo em vidro. Compare borda, rugosidade, escala e contraste com a gravação. Verifique contato, sombra e reflexos em movimento. Remova brilhos que não respondem à iluminação ou que cobrem letras.
4. **Dê tempo para ler.** Um foco principal por vez. Não deixe texto oscilando, respirando ou pulando em loop. Evite entradas em cascata, molas e overshoot em série. Cronometre a sustentação a partir do primeiro quadro legível, não desde o início do efeito.
5. **Verifique a física em sequência.** Inspecione deslizamento no contato, interseção de peças, superfícies piscando, contornos serrilhados, transparência incorreta e reflexo congelado. Compare sem desfoque antes de adicionar rastro ou foco. Não use blur, grão, tremor ou ruído para mascarar defeitos.
6. **Prove a escolha.** Em `DECISOES.md`, registre tempo de referência, função, técnica escolhida, recurso dispensado e por quê. Em dúvida compare uma versão contida e a mais complexa. Prefira a que reproduz a ação e a atenção do original com menos interferência. Um plano sem animação pode ser a decisão final.

## Critério de saída

1. Assista ao render em velocidade normal sem pausar. Depois confira sem som, escute sem imagem e revise emendas críticas em sequência de quadros. Se a ferramenta não reproduz, diga exatamente quais inspeções faltam. Não simule escuta.
2. Compare referência e entrega por função equivalente na abertura, parte central, mudança de energia e encerramento. Registre valores lado a lado para duração mediana de planos, distribuição de classes, amplitude de zoom, leitura, densidade de efeitos e balanço sonoro quando mensuráveis. Explique desvios que afetam a percepção.
3. Confira sincronismo no começo, meio e fim e depois de cada emenda importante. Teste proporção de destino e leitura reduzida. Valide final de caudas, último quadro e ausência de flashes ou preto acidental.
4. Corrija defeitos confirmados, exporte nova versão e repita os testes afetados. Falha de decodificação, fala truncada, fato inventado, erro de nome ou número, áudio deslocado ou artefato visual grave impedem classificar a versão como aprovada. Separe revisão concluída, pendente e decisão artística intencional.
