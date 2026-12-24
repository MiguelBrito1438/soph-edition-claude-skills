"""Pranchas privadas de referência e resultado. Execute após a prévia ou o final."""
from __future__ import annotations

import argparse
from fractions import Fraction
from pathlib import Path
from base import ff, fresh, media, read, write


def comparar(origem, entrega, estudo):
    ref = origem.resolve(strict=True)
    duracao = media(ref)["duracao"]
    video = (entrega/"video.mp4").resolve(strict=True)
    fps = Fraction(read(entrega/"timeline.json")["fps"])
    destino = fresh(estudo, "comparacao")
    escala = ("scale=640:480:force_original_aspect_ratio=decrease,"
              "pad=640:480:(ow-iw)/2:(oh-ih)/2:color=0x181817,setsar=1")
    indice = []
    for m in read(entrega/"movimentos.json"):
        rel = read(entrega/m["relatorio"])
        for k, prova in enumerate(rel["selecionado"]):
            frame = m["quadro_zero"]+prova["index"]
            if not 0 <= frame < m["total"]:
                continue  # Fora do intervalo exportado da prévia.
            t = prova["s"]
            if not 0 <= t < duracao:
                raise ValueError("Referência não cobre a amostra solicitada.")
            nome = f"cena-{m['cena']:03d}-{k:02d}.png"
            # Busca um pouco antes do PTS de saída para não pular o quadro por arredondamento.
            saida = float(frame / fps)
            ff("-v", "error", "-ss", f"{max(t-.00001, 0):.8f}", "-i", ref,
               "-ss", f"{max(saida-.00001, 0):.8f}", "-i", video,
               "-filter_complex", f"[0:V:0]{escala}[a];[1:V:0]{escala}[b];[a][b]hstack=inputs=2[v]",
               "-map", "[v]", "-frames:v", "1", destino/nome)
            if not (destino/nome).is_file():
                raise ValueError(f"Quadro indisponível em {t:.4f} s. Confira o PTS.")
            indice.append(dict(cena=m["cena"],referencia_s=t,saida_s=saida,quadro=frame,imagem=nome))
    if not indice:
        raise ValueError("Nenhuma amostra nessa prévia. Escolha uma janela que contenha o movimento.")
    write(destino/"indice.json",indice)
    linhas = [f'<figure><figcaption>Cena {a["cena"]} · referência {a["referencia_s"]:.3f} s'
              f' / edição {a["saida_s"]:.3f} s</figcaption><img src="{a["imagem"]}"'
              f' alt="Referência e versão editada"></figure>' for a in indice]
    (destino/"index.html").write_text(
        '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Comparação local</title>'
        '<style>body{background:#181817;color:#ede9df;font:16px system-ui;margin:4vw}'
        'img{width:100%;max-width:1280px}figure{margin:2rem 0}</style>'
        '<h1>Referência à esquerda · Edição à direita</h1>'
        +''.join(linhas)+'</html>',encoding="utf-8")
    return destino/"index.html"


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("referencia",type=Path)
    p.add_argument("entrega",type=Path)
    p.add_argument("estudo",type=Path)
    a=p.parse_args()
    print(comparar(a.referencia,a.entrega,a.estudo))
