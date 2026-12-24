# Perfil portátil

Se houver movimento gráfico ou 3D, inclua nas regras o campo `movimento` descrito em [direção de movimento](movimento.md). O compilador valida IDs, tempos e caixas e emite versão 2 quando esse campo existe. Perfis anteriores continuam funcionando no fluxo básico. Para usar o novo motor em um perfil antigo, volte às evidências e meça o que falta.

O Claude escreve `anotacoes.json` após inspecionar as imagens e o som. O compilador calcula estatísticas, não inventa decisões. Tempos em segundos decimais, intervalos fechados no início e abertos no fim. Exemplo fictício de 6 s para mostrar o formato, sem valores padrão de estilo:

```json
{
  "segmentos": [
    {"de":0,"ate":2,"tipo":"rosto","corte":false,"funcao":"Apresentar a pergunta"},
    {"de":2,"ate":3,"tipo":"rosto_peca","corte":false,"funcao":"Localizar o objeto"},
    {"de":3,"ate":6,"tipo":"tela","corte":true,"funcao":"Mostrar o teste"}
  ],
  "regras": [
    {"eixo":"cortes","estado":"medido","quando":"começa a demonstração","acao":"cortar direto para a tela","excecao":"não trocar ao surgir o rótulo","exemplos_s":[3]},
    {"eixo":"zoom","estado":"ausente","quando":"durante todo o trecho","acao":"manter escala","excecao":"reavaliar se outro formato exigir recorte","exemplos_s":[]},
    {"eixo":"grafismos","estado":"medido","quando":"o objeto é indicado","acao":"mostrar rótulo lateral por 1 s","excecao":"ocultar durante a prova","exemplos_s":[2]},
    {"eixo":"camera","estado":"medido","quando":"a pessoa fala","acao":"olhos a 37% da altura","excecao":"tela ocupa o quadro na prova","exemplos_s":[0.5,1.5]},
    {"eixo":"cor","estado":"estimado","quando":"há rótulo","acao":"usar branco quente próximo de #F6F4EA","excecao":"ajustar por contraste","exemplos_s":[2.5]},
    {"eixo":"texto","estado":"estimado","quando":"nomeia objeto","acao":"uma linha sem serifa com altura de 5%","excecao":"não cobrir o objeto","exemplos_s":[2.2]},
    {"eixo":"som","estado":"incerto","quando":"na troca de tela","acao":"não acrescentar efeito até verificar","excecao":"validar no original","exemplos_s":[3]}
  ]
}
```

- `segmentos` cobre de zero até `medidas.json → midia.duracao` sem lacuna ou sobreposição. Quebre quando muda a classe, a função ou o plano. `corte` significa troca editorial de plano no início do segmento, mesmo entre dois rostos. Uma animação interna pode criar segmento sem corte. Para transição gradual marque um limite representativo e anote a faixa real em campo adicional.
- Escolha uma classe primária entre `rosto`, `rosto_peca`, `grafico`, `tela`, `broll`, `outro`. Tela com rosto em PiP continua tela se a ação principal está nela. Documente camadas secundárias em separado. Percentuais são de tempo, não de contagem.
- Inclua quantas regras cada eixo exigir. Dê contexto aplicável a outra gravação e parâmetros com unidade. Use campos adicionais como `secao`, `parametros`, `amostras`, `recorrencia`, `evidencia` ou `confianca` nas regras para conservar detalhes. O compilador mantém as regras e descarta os segmentos do perfil portátil. Não deixe parâmetros essenciais só no relatório.
- `medido` tem valor verificável. `estimado` tem evidência parcial. `ausente` exige inspeção suficiente. `incerto` preserva dúvidas ou falta de acesso. Exemplo isolado não define frequência universal. Não grave nome de pessoa, caminho absoluto, URL privada, conteúdo literal, frame ou áudio nas regras.
- Calcule à parte por seção as distribuições que a média global encobre. Se o primeiro minuto terminar no meio de um plano, a estatística do minuto conta só a parte exibida. O perfil contém a duração real dos planos completos em campo separado.
- Compare perfil e resultado em janelas equivalentes. Se a referência troca de plano depois de demonstrar um objeto, faça a troca na demonstração nova. Aplicar o mesmo segundo pode quebrar a cena. Justifique diferenças por conteúdo, suporte ou pedido.
