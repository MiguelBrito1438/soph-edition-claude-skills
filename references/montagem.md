# Do perfil à entrega

## Decidir antes de renderizar

1. Transcreva o bruto se houver fala, assista às ações e inventarie os materiais reais, inclusive imagens que só a pessoa possui. Abra cada arquivo. Em material pré-cortado mantenha continuidade de tempos. Em bruto longo diferencie erro, repetição, pausa dramática e respiração. Registre cortes propostos, efeito sobre o sentido e tempos. Após aprovar ou decidir em modo delegado, reconstrua os tempos de saída pelo material retido.
2. Alinhe as funções da referência às novas ideias. Para cada cena documente o que muda, por que muda, qual regra se aplica, o que o público precisa ver ou ouvir e por quanto tempo. Se não houver evidência para uma intervenção, conserve o plano. Não force o mesmo número de cortes. Uma frase curta pode não comportar uma revelação de três etapas.
3. Use um único `plano.json` versionado por projeto. Exemplo executável com bruto de pelo menos 9 s, em segundos de origem:

```json
{
  "bruto":"bruto.mp4",
  "cenas":[
    {"de":0,"ate":3.2,"motivo":"Manter o plano até o gesto","zoom":[1,1],"som":"ambiente"},
    {"de":3.6,"ate":6.1,"motivo":"Acompanhar a aproximação ao detalhe","zoom":[1,1.08],"posicao":[0.4,0.55]},
    {"de":6.1,"ate":9,"motivo":"Sustentar a leitura antes de sair","zoom":[1.08,1.08],"posicao":[0.4,0.55]}
  ]
}
```

### Campos executados pelo script

| Campo | Interpretação |
|---|---|
| bruto | Arquivo local relativo ao plano ou absoluto. Nunca a referência salvo autorização explícita de remontagem |
| cenas | Ordem da saída. Cada intervalo de origem [de, ate) é quantizado ao quadro |
| motivo | Texto curto mostrado no storyboard |
| zoom | Escala inicial e final entre 1 e 4. Curva suave fixa. Para corte instantâneo use valores iguais na cena seguinte |
| curva_zoom | Em vez de zoom, 3 a 21 escalas medidas em intervalos uniformes para interpolação por quadro |
| perfil | Caminho no topo do plano para o perfil com evidências. Necessário quando uma cena tem motion |
| motion | Objeto ou arquivo JSON da cena. Escolha motion ou camada. Consulte [direção de movimento](movimento.md) |
| posicao | Fração horizontal e vertical da folga do recorte, de 0 a 1. [0.5,0.5] centraliza |
| camada | Opcional por cena. PNG transparente, imagem integral ou vídeo já composto do tamanho da saída. Começa junto à cena e usa só a imagem. Use vídeo com alfa para movimento sobre o bruto. Imagem estática fica até o fim da cena |
| mix | Opcional no topo. Arquivo local de áudio da timeline de saída **completa**, incluindo voz. Substitui todo o áudio do bruto. Sem mix usa o áudio dos trechos originais quando presente |

Inclua também fala, regra, transição, gráficos, tempo de leitura, arquivo de design, som, deslocamento e ganho como dados editoriais. **Esses campos descritivos não são renderizados automaticamente.** Converta-os em camadas e mix reais. Valide o resultado. Nunca diga que um efeito foi aplicado só por estar escrito no JSON.

### Composições fora do montador básico

O montador executa cortes secos, zoom, sobreposição e montagem sonora básica em SDR. O módulo opcional executa motions 2D, paralaxe e 3D. A entrega usa FPS constante e H.264 4:2:0. Para VFR irregular, tracking, estabilização, máscaras complexas, cor avançada ou transições que dependem de planos vizinhos, construa uma composição própria seguindo o perfil. Prefira projeto já existente. Para HyperFrames, consulte a ajuda da versão instalada, crie o projeto fora da skill e valide a composição antes de renderizar. Use apenas fontes e recursos disponíveis com permissão.

- Defina duração e dimensões reais, camadas de fundo, sujeito, inserção, texto e efeitos. Interpole os valores medidos no tempo da cena. Vincule animações à linha do tempo para permitir captura determinística em qualquer quadro. Não dependa de relógio da página.
- Para demonstração de tela, mantenha clique, resposta visual, foco e tempo de leitura. Para PiP ou rótulos rastreados, teste a trajetória inteira. Para texto confira caixa real incluindo sombra e perspectiva. Em tela integral use o plano novo ou composição original. Não use frames da referência.
- Exporte camada no tamanho final, ou faça um intermediário já composto para cenas complexas. Evite aplicar o zoom duas vezes. Em transições que usam vizinhos, inclua as sobras de ambos os planos e desconte a sobreposição uma única vez. Para J/L-cuts gere o mix separado.
- Num projeto muito longo, renderize blocos com número de entradas compatível com o sistema, preservando o quadro de saída em cada junção. Una blocos de imagem compatíveis e aplique o mix integral uma única vez.

## Executar e conferir

```sh
python "S/scripts/editar.py" "P/plano.json" storyboard
python "S/scripts/editar.py" "P/plano.json" previa --inicio 0
python "S/scripts/conferir.py" "P/entrega/previa-v1/video.mp4"
python "S/scripts/editar.py" "P/plano.json" final
python "S/scripts/conferir.py" "P/entrega/final-v1/video.mp4"
```

Execute uma etapa por vez conforme o fluxo principal. Ajuste versão e início. Cada pasta recebe cópia do plano e `timeline.json` com tempos de saída. O storyboard captura um quadro por cena em 55% da duração aproximada e permite ouvir o mix por cena se presente. Acrescente imagens extras se a cena contiver estados distintos. Adicione tabela com tempos, fala e decisões, players de pistas e comparação de candidatos se aplicável. A escuta HTML é aproximada. Faça sincronismo no MP4.

`conferir.py` decodifica todo o vídeo, mede áudio, compara formato, duração, presença de áudio e FPS com a timeline, extrai começo, meio, fim e vizinhança de emendas. Saída 2 indica avisos para investigar, saída 0 indica que as verificações automáticas aplicáveis passaram. Nenhuma delas substitui a inspeção visual e sonora. Use `--lufs` e `--pico` para outro destino. Inspecione também cada mudança de camada e entrada sonora.

Em `RELATORIO.md` indique versão, mídia entregue, cobertura, fontes, medidas, comparação com perfil, alterações aprovadas e limitações. Inclua pistas realmente disponíveis. Não alegue separação perfeita. Em ajustes mantenha as demais telas e compare antes/depois no mesmo trecho.
