# Direção de movimento e renderização por evidência

Leia este guia ao estudar grafismos, câmera ou animação e antes de montar cenas com `motion`. A melhor decisão pode ser manter o quadro imóvel. Preserve uma montagem seca quando for a linguagem da referência.

## 1. Escolha o recurso mínimo por cena

| Evidência que você confirmou | Decisão | Erro comum |
|---|---|---|
| Só muda a escala do plano, sem aparecer lateral ou alterar perspectiva | `zoom` ou `curva_zoom` no FFmpeg | Simular deslocamento de câmera em 3D |
| Texto, linhas, elementos de interface, recorte opaco | 2D com GSAP e Canvas, trajetória vetorial SVG | Extrudar letras sem razão |
| Dois planos deslizam em velocidades relativas, cada um conserva a própria forma | 2.5D com `paralaxe` e imagens já separadas | Distorcer uma foto para fingir volume |
| O giro expõe uma lateral, oculta uma peça ou altera a projeção de superfícies | 3D com Three.js, luz e câmera em perspectiva | Adotar órbita ou reflexo como decoração |
| Plano ao vivo com câmera complexa, interação com o corpo, reflexo real ou oclusão por cabelo | Resolva a máscara, tracking e composição no editor apropriado | Sobrepor um objeto flutuante sem contato |

O motor reconhece o modo pelo plano de cada cena. Uma geometria sólida aciona Three.js. Sem sólidos, `paralaxe` aciona 2.5D. O restante usa 2D. O plano que omite `motion` continua no fluxo original. Não ative um modo mais complexo para exibir recursos da ferramenta.

## 2. Registrar a linguagem da referência

Marque no mínimo início, ponto intermediário e fim. Prefira amostras em 0%, 25%, 50%, 75%, 100% e nos instantes de maior velocidade, mudança de direção e repouso. Evite o primeiro quadro do plano seguinte. Separe a ação que motiva o movimento, o que ganha atenção, o que fica parado e o tempo para leitura. Compare a trajetória a velocidade normal e em sequência de quadros.

Adicione o campo `movimento` a uma regra de `anotacoes.json` no formato de [perfil.md](perfil.md). Conserve os campos normais, inclusive `estado` medido ou estimado e `exemplos_s`. Esta regra de exemplo descreve um deslocamento horizontal de uma tarja 2D.

```json
{
  "eixo":"grafismos",
  "quando":"um detalhe é nomeado",
  "acao":"deslizar a tarja até o objeto e manter o quadro estável",
  "excecao":"omitir se cobrir a informação",
  "estado":"medido",
  "exemplos_s":[2.1,2.6],
  "movimento":{
    "id":"tarja",
    "evidencia":"A borda esquerda avança, a largura permanece constante. O fundo não se move.",
    "sinais":[],
    "amostras":[[2,[0.10,0.65,0.30,0.10]],[2.5,[0.20,0.65,0.30,0.10]],[3,[0.30,0.65,0.30,0.10]]]
  }
}
```

As amostras são pares `[segundo_da_referencia, [esquerda, topo, largura, altura]]` em frações do quadro inteiro. Use `null` no lugar da caixa se o grafismo estiver invisível. O intervalo entre a primeira e a última amostra é mapeado para a cena de destino. Componha o trecho de modo a respeitar o instante principal da fala. A caixa abrange **toda a camada animada**, inclusive partes imóveis e rótulos no mesmo motion, excluindo o fundo da gravação. Use entre 3 e 60 instantes em ordem, pelo menos dois visíveis. Se uma legenda muda de largura por causa de um nome diferente, preserve a leitura, registre a adaptação e use uma meta proporcional ao novo layout em uma cópia documentada do perfil. Não edite medições só para passar na comparação.

### Sinais que exigem evidência

Escreva em `evidencia` o que viu, quando viu e como descartou explicações mais simples. Use apenas sinais sustentados pelas amostras. Se faltar comprovação, omita o recurso. Não copie a lista inteira.

| Sinal | Evidência necessária |
|---|---|
| `volume` | Uma face lateral, interseção ou mudança de perspectiva confirma um objeto tridimensional |
| `rotacao` | A orientação muda ou há inclinação efetivamente visível |
| `camera` | O conjunto da cena muda de ponto de vista. Diferencie giro do produto |
| `paralaxe` | Pelo menos duas camadas identificáveis têm deslocamentos diferentes |
| `reflexo`, `sombra` | Material e origem de luz explicam o comportamento observado |
| `rastro`, `foco` | Borrão ligado à velocidade ou desfoque ligado à distância, além da compressão |
| `antecipacao`, `overshoot` | Recuo antes da ação ou ultrapassagem mensurável do destino |
| `stagger`, `secundario` | Entradas escalonadas ou reação subordinada ao evento principal |

O compilador aceita também `perspectiva` como descrição. Esse sinal sozinho não libera volumes. A existência de um nome na lista é uma declaração do editor. O código não reconhece a intenção da referência por conta própria.

## 3. Escrever o plano

Execute `perfil.py` e use o novo perfil. O exemplo abaixo corresponde à tarja acima. Ajuste `bruto`, o arquivo do perfil e o intervalo da gravação.

```json
{
  "bruto":"bruto.mp4",
  "perfil":"perfil.json",
  "cenas":[{
    "de":0,"ate":1,"motivo":"Conduzir o olhar ao detalhe verbalizado.",
    "motion":{
      "regra":"tarja",
      "elementos":[{
        "tipo":"retangulo","papel":"principal","cor":"#B44220",
        "largura":0.30,"altura":0.10,"x":0.25,"y":0.70,
        "movimentos":[{"de":0,"ate":1,"para":{"x":0.45},"curva":"linear"}]
      }]
    }
  }]
}
```

`motion` aceita um objeto ou o caminho de um JSON com esse objeto. Todos os caminhos são relativos à pasta do plano. Não combine com `camada` na mesma cena. Arquivos devem ser locais. O render usa a duração e as dimensões da cena. Para zoom de gravação sem motion, `curva_zoom:[1,1.015,1.063,1.091,1.1]` interpola de 3 a 21 escalas uniformemente espaçadas entre o primeiro e o último quadro. Use alternativa a `zoom`. Não aplique duas vezes o mesmo movimento.

### Biblioteca de componentes

- Todos os elementos recebem `tipo`, `papel`, posição e opcionalmente `cor`, `escala`, `opacidade`, `rz`, `movimentos`. Use uma cor CSS hexadecimal. Defina um único `principal`, as partes físicas como `parte` e rótulos ou detalhes como `apoio`. Os apoios não se movem sem evidência. Use `grupo` para mover uma montagem de sólidos como peça única.
- **2D.** Coordenada do centro `x,y` em frações da largura e altura com origem no topo esquerdo. `largura,altura` também são frações. `retangulo` aceita `arredondar` relativo à altura do vídeo. `imagem` usa `arquivo` PNG, JPEG ou WebP. Preserve a proporção real. `traco` usa `caminho` SVG em espaço de 100 por 100 e `espessura` nas mesmas unidades. `texto` recebe uma linha, `fonte` disponível no computador, `peso` numérico e `altura` para o corpo da fonte. `largura` limita o texto e acusa estouro. Confira se a fonte solicitada está instalada, pois o navegador pode substituí-la. `revelar` de 0 a 1 abre uma máscara horizontal. A ordem dos planos é a ordem de desenho.
- **2.5D.** Use duas ou mais camadas 2D com `z` diferentes e `paralaxe` no objeto motion. Esse controle aceita `x,y,movimentos`. O deslocamento de cada plano equivale a `z` vezes o deslocamento do controle. Exemplo com fundo em 0, assunto em 1 e movimento discreto de 3% da largura: `"paralaxe":{"movimentos":[{"de":0,"ate":0.8,"para":{"x":0.03},"curva":[0.25,0.1,0.25,1]}]}`. Confira bordas e áreas descobertas. Não invente fundo inexistente.
- **3D.** Centro do mundo em 0,0,0. Eixo Y para cima, Z positivo em direção à lente, câmera padrão em 0,0,4 olhando a origem. Em Z zero a altura visível é 2 unidades. `caixa` usa `largura,altura,profundidade,arredondar`. `cilindro` tem eixo Z, `raio,profundidade`. `anel` usa `raio,tubo`. `esfera` recebe `raio`. Caixa e cilindro admitem `arquivo` na frente. Parametrize `rugosidade` e `metal` de 0 a 1. `sombra:true` projeta sobre outros sólidos. Sem superfície receptora não há sombra de contato. Evite geometria coplanar. Planos 2D ficam à frente de todos os sólidos.
- **Câmera e iluminação.** `grupo` aceita posição, escala, rotações e movimentos. `camera` recebe posição `x,y,z` e movimentos, sempre orientada para a origem. Evite atravessar a origem ou o modelo. `luz` aceita posição da fonte direcional, `intensidade` e `ambiente`. Observe a direção das sombras da gravação. Para foco seletivo em 3D, `foco` aceita `distancia` em unidades de cena e `abertura` entre 0,001 e 0,15. Para borrão temporal, `rastro` é a fração da duração de um quadro entre 0 e 1. Esses efeitos usam múltiplas amostras e tornam o render mais caro. Comece sem eles.
- **Tempo.** Os campos `de,ate` dentro de movimentos são frações da cena entre 0 e 1. No nível da cena continuam em segundos do bruto. `para` contém os valores de destino. Rotações em graus. `curva` aceita `"linear"` ou quatro números de uma curva cúbica de Bézier. Use amostras observadas para aproximar a curva. Para escalonar, defina instantes diferentes por item. Não sobreponha dois movimentos na mesma propriedade. A linha do tempo do GSAP fica pausada e é posicionada pelo índice do quadro.

O [exemplo da câmera](../examples/camera.py) mostra um objeto composto e tipografia imóvel. É um exercício original com metas de layout próprias. Nunca importe seus valores para um cliente como se tivessem sido medidos.

## 4. Comparar, corrigir e entregar

Use os comandos de [montagem](montagem.md). Se houver motion, cada versão contém `motion-NNN/direcao.json`, imagens de prova, `comparacao.json` e, quando liberado, `camada.mov` com alfa em QuickTime Animation. Essa camada pode ocupar bastante espaço. A prévia preserva a trajetória da cena inteira mesmo quando começa no meio.

O motor mede o retângulo dos pixels com alfa a partir de 32/255. Compara posição e dimensões com as caixas medidas na referência. Se o maior erro passa de 1,2% e não excede 12% do quadro, tenta um ajuste global de até 6% na escala e 5% no deslocamento central. Só aceita melhora média superior a 0,1 ponto percentual sem piorar uma amostra em mais de 0,3 ponto. Um erro residual acima de 4% pede revisão na prévia e bloqueia o final. Esses limites operacionais não são uma nota de qualidade artística.

Quando tiver a referência, crie a comparação privada após a prévia e novamente no final:

```sh
python "S/scripts/comparar_motion.py" "REFERENCIA_LOCAL" "P/entrega/previa-v1" "P/estudo"
```

Abra a página e examine os pares. Confira rosto, leitura, reflexos, bordas, foco, profundidade, direção e velocidade na reprodução. Uma caixa coincidente não garante que o movimento está certo. Se houver diferença, identifique a causa, altere o plano ou substitua a técnica, exporte o mesmo trecho e compare novamente. Não faça mais de duas tentativas automáticas de revisão editorial sem uma melhora verificável. Se a referência não estiver disponível, use o perfil e identifique a limitação. Mantenha a prancha privada fora da entrega. Nunca ajuste os dados da referência para esconder falha.
