# Ambiente e entrada

## Dependências por função

Use Python 3.10 ou superior, FFmpeg e ffprobe 7.1+ no PATH, com libx264 e filtros usuais. `verificar.py` informa o executável de Python, os programas encontrados e as bibliotecas. Se já funcionam, preserve o ambiente. Se necessário, crie um venv no projeto e instale `python -m pip install -r "S/requirements.txt"` usando o Python dele. No Windows ele fica em `.venv/Scripts/python.exe`, no macOS/Linux em `.venv/bin/python`. Não altere configurações globais. Valide com um clipe antes de processamento caro.

| Recurso | Quando usar | Se faltar |
|---|---|---|
| yt-dlp | Link direto ou página de vídeo permitida | Instale no venv e deixe o executável no PATH da sessão, ou use o arquivo |
| faster-whisper | Tempos por palavra, CPU int8 | Use transcrição local existente, senão marque fala pendente e continue |
| Demucs | Distinguir voz e fundo em mix complexa | Analise o mix e não atribua LUFS a fontes isoladas |
| Node e HyperFrames | Grafismos complexos ou projeto existente | Use camadas equivalentes no editor disponível e demonstre o resultado |
| Pillow e NumPy | Pranchas e medidas | Instale requirements.txt |
| Node 20+, Chrome/Edge/Chromium e pacotes de motion | Cenas com `motion` no plano | Instale como indicado abaixo ou use composição equivalente |

Para ativar o render local de movimento execute `npm ci --ignore-scripts --prefix "S/motion"` uma vez. O lockfile fixa GSAP, Three.js e Playwright Core. O pacote não instala um navegador. O render abre um processo Chromium sem interface com contexto isolado e intercepta as solicitações da página para servir os módulos locais. Se necessário defina `SOPH_CHROME` com o caminho do executável. Para 3D verifique suporte WebGL 2. Execute `python "S/tests/test_motion.py" -v` para validar a instalação em cenas curtas. Sem motion o fluxo Python e FFmpeg continua disponível. Não instale o motor para uma análise simples.

Verifique as versões dos opcionais que for usar. Se instalar for necessário, use a distribuição oficial e respeite permissões locais. Modelos podem ser grandes. O script de análise usa apenas modelos de fala já baixados. Havendo autorização, prepare o modelo num ambiente compatível antes de executar. Exemplo com faster-whisper instalado:

```sh
python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
```

## Ingestão

1. Identifique o arquivo primário. Leia o formato, duração, taxa, rotação, cores, proporção de pixel e faixa de áudio. Se houver várias faixas, escolha a correta e faça uma cópia de estudo com a faixa selecionada. Os scripts usam o primeiro vídeo útil e o primeiro áudio.
2. Para URL, aceite somente o vídeo indicado, com acesso e uso permitidos. O script usa yt-dlp sem configuração externa e sem playlist. Prefere até 1080 linhas, incluindo áudio disponível. Vídeo vertical ou formato restrito pode exigir arquivo original para ler detalhes. Não recorra a cookies privados, cópias alternativas ou contorno de DRM.
3. Não confunda captura de interface do player com edição. Anote barras, recortes, compressão e marca de plataforma separadamente. Para HDR, rotação incomum, pixels não quadrados ou material entrelaçado, produza cópia de monitoramento adequada e documente a transformação. Preserve o master.
4. Para vídeos longos processe as pranchas por intervalos e registre em `COBERTURA.md` quais páginas, intervalos densos, trechos de áudio e originais foram vistos. Não descarte o meio do vídeo. O padrão gera uma miniatura por segundo e todas as dos primeiros 120 s. `--denso 0` desliga só as páginas densas. `--denso DURAÇÃO` cobre todos os quadros. `--passo 0.25` adensa o panorama. A varredura numérica continua em todos os quadros.
5. Cada operação cria diretório versionado. Se falhar, diagnostique antes de repetir. Reaproveite o arquivo em `entrada/` se já baixado. Ausência de `medidas.json` indica análise incompleta. Não envie mídia, pranchas, cache, endereços privados ou relatórios do projeto para o repositório da skill.

Fontes técnicas de instalação e uso: [Claude Code](https://code.claude.com/docs/en/skills), [FFmpeg](https://ffmpeg.org/download.html), [yt-dlp](https://github.com/yt-dlp/yt-dlp), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [Demucs](https://github.com/facebookresearch/demucs).
