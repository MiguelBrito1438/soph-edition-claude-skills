# soph edition claude skills

**Dê ao Claude Code uma referência por arquivo ou link.** A skill reconstrói como a montagem funciona e salva um perfil que você pode reaplicar a uma gravação nova. A análise começa sem questionário e sem exigir um segundo vídeo.

## Instalação

Com o Git instalado, execute o comando abaixo no PowerShell ou em um terminal que expanda `$HOME`. O repositório público permite instalar a skill sem fazer login no GitHub.

```sh
git clone https://github.com/MiguelBrito1438/soph-edition-claude-skills.git "$HOME/.claude/skills/soph-edition-claude-skills"
```

Se preferir, [baixe o ZIP](https://github.com/MiguelBrito1438/soph-edition-claude-skills/archive/refs/heads/main.zip), extraia a pasta e retire o sufixo `-main` do nome. Mova a pasta para `~/.claude/skills/` e confira se o arquivo ficou em `~/.claude/skills/soph-edition-claude-skills/SKILL.md`. Para limitar a instalação a um projeto, use `.claude/skills/` na raiz dele. Veja a [documentação do Claude Code](https://code.claude.com/docs/en/skills).

Tenha Python 3.10+, FFmpeg e ffprobe 7.1+ no PATH. No ambiente Python escolhido, use `python` ou `python3` conforme o sistema.

```sh
python -m pip install -r "$HOME/.claude/skills/soph-edition-claude-skills/requirements.txt"
python "$HOME/.claude/skills/soph-edition-claude-skills/scripts/verificar.py"
```

Para links, instale também `yt-dlp` e disponibilize-o no PATH. Para fala, use `faster-whisper` com modelo local. Demucs e HyperFrames são opcionais para separação e composições avançadas. Veja [ambiente e modelos](references/ambiente.md).

## Movimento 2D, paralaxe e 3D

A Soph 2.0 escolhe o recurso por cena. GSAP controla o tempo. Three.js entra quando o vídeo mostra volume e mudança de perspectiva. O FFmpeg compõe a camada transparente com a gravação. Um vídeo só de cortes não precisa do módulo de movimento.

Para usar o módulo, tenha Node.js 20 ou superior e Chrome, Edge ou Chromium com WebGL 2. Instale as dependências e rode os testes a partir da pasta da skill.

```sh
cd "$HOME/.claude/skills/soph-edition-claude-skills"
npm ci --ignore-scripts --prefix motion
python tests/test_motion.py -v
```

Para testar com uma câmera 3D original em uma pasta nova, rode os comandos abaixo na mesma pasta. O exemplo usa um fundo sintético e produz um MP4 de quatro segundos sem áudio.

```sh
python examples/camera.py "$HOME/soph-demo"
python scripts/editar.py "$HOME/soph-demo/plano.json" final
python scripts/conferir.py "$HOME/soph-demo/entrega/final-v1/video.mp4"
```

Consulte o [guia de direção de movimento](references/movimento.md) para ver como medir a referência e configurar as cenas. A [revisão visual](references/revisao.md) exige justificativa para efeitos. O motor compara posição e tamanho da camada nas amostras, tenta um ajuste limitado e bloqueia o render final quando a diferença ainda é grande. A avaliação de ritmo, composição e naturalidade continua dependendo de revisão visual.

## Comece no Claude Code

Abra o Claude Code na pasta do seu projeto. Escolha **uma** das entradas abaixo. Troque o exemplo pelo arquivo ou link que você tem autorização para usar.

```text
/soph-edition-claude-skills "referencia.mp4"
```

```text
/soph-edition-claude-skills https://exemplo.com/video.mp4
```

Você recebe pranchas com tempos, mapa de edição, análise visual e sonora e um `perfil.json`. O perfil registra quando usar cada técnica, com parâmetros, exceções e grau de certeza. O aprendizado fica salvo em arquivos e pode passar de uma conversa para outra.

Quando quiser editar, indique o material de destino. Você pode usar a mesma conversa ou informar o caminho do perfil.

```text
/soph-edition-claude-skills Use o perfil que acabamos de criar em "gravacao.mp4". Mostre o storyboard com áudio antes de renderizar.
```

```text
/soph-edition-claude-skills Aplique "perfil.json" a "bruto.mp4". Faça a montagem completa com os materiais locais autorizados, confira a prévia e entregue o MP4.
```

## O que acontece nos sete passos

| Etapa | Resultado |
|---|---|
| 1. Entrada | Diagnóstico e leitura de um arquivo ou URL |
| 2. Imagem | Cortes, zoom, movimento, câmera, texto e cor com evidências temporais |
| 3. Som | Pausas, relação com a fala, níveis e perfil reutilizável |
| 4. Montagem | Plano de cenas, camadas, pistas e storyboard navegável |
| 5. Prévia | Até 30 segundos para conferir ritmo, legibilidade e sincronismo |
| 6. Entrega | MP4 versionado, medições, imagens de conferência e relatório |
| 7. Reuso | Decisões aprovadas e perfil para a próxima edição |

Com uma única referência o fluxo vai até o perfil e sua documentação. A criação de um novo vídeo requer conteúdo de destino. Os scripts percorrem os quadros e calculam medidas. O Claude interpreta evidências, decide cortes e prepara as camadas. Montagens complexas podem exigir composição externa. Links privados, DRM, mídia sem permissão ou limitações de reprodução podem impedir partes do estudo.

A [revisão de naturalidade](references/revisao.md) exige verificar continuidade, artefatos, legendas e som. Não há garantia de imitação perfeita ou de ausência absoluta de artefatos. Nenhuma mídia da referência acompanha o pacote.

## Verificação local

Na raiz do repositório, rode `python tests/test_fluxo.py -v`. Os testes usam vídeo de controle temporário e, se houver yt-dlp, um servidor HTTP local. Não precisam de conta de streaming. São testes dos scripts e não avaliam a interpretação criativa de um modelo.

O fluxo adapta o método dos sete passos e a organização da skill Estilo Kallaway. As escolhas visuais e sonoras vêm de cada referência. Leia [SKILL.md](SKILL.md) para ver o procedimento completo.
