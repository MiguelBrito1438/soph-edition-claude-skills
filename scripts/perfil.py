"""Verifica e resume as anotações feitas pelo Claude sobre uma única referência."""
from __future__ import annotations
import argparse
import math
import statistics
from pathlib import Path
from base import fresh, read, write
from movimento import regras

CLASSES = ("rosto", "rosto_peca", "grafico", "tela", "broll", "outro")
EIXOS = ("cortes", "zoom", "grafismos", "camera", "cor", "texto", "som")


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def summarize(scenes, stop):
    totals = dict.fromkeys(CLASSES, 0.)
    lengths, clean, longest = [], 0., 0.
    for scene in scenes:
        if scene["de"] >= stop:
            break
        length = min(stop, scene["ate"]) - scene["de"]
        totals[scene["tipo"]] += length
        lengths.append(length)
        clean = clean+length if scene["tipo"] == "rosto" else 0.
        longest = max(longest, clean)
    return dict(percentual={k: round(100*v/stop, 2) for k, v in totals.items()},
                maior_rosto_limpo_s=round(longest, 4), segmentos=len(lengths),
                mediana_segmento_s=round(statistics.median(lengths), 4))


def compile_profile(study, notes):
    info = read(study/"medidas.json")["midia"]
    d = info["duracao"]
    end, shots = 0., []
    for i, scene in enumerate(notes["segmentos"], 1):
        check(abs(scene["de"]-end) < .0001 and scene["ate"] > scene["de"],
              f"Segmento {i} com lacuna, sobreposição ou duração inválida.")
        check(scene["tipo"] in CLASSES and scene["funcao"].strip(), f"Classifique o segmento {i}.")
        check(isinstance(scene["corte"], bool), "corte deve ser booleano")
        if scene["corte"]:
            check(end > 0, "O primeiro quadro não conta como corte.")
            shots.append(end)
        end = scene["ate"]
    check(abs(end-d) < .001, "Cubra até a duração de medidas.json.")
    rules = notes["regras"]
    for axis in EIXOS:
        check(any(x["eixo"] == axis for x in rules), f"Falta examinar {axis}.")
    for r in rules:
        check(r["eixo"] in EIXOS and r["estado"] in ("medido","estimado","ausente","incerto"),
              "Eixo ou estado inválido.")
        check(all(r[x].strip() for x in ("quando", "acao", "excecao")), "Regra incompleta.")
        times = r["exemplos_s"]
        check(all(math.isfinite(t) and 0 <= t < d for t in times), "Exemplo fora do vídeo.")
        check(times or r["estado"] in ("incerto", "ausente"), "Regra sem evidência.")
    bounds = [0., *shots, d]
    durations = [b-a for a, b in zip(bounds, bounds[1:])]
    profile = dict(versao=1, referencia={k: info[k] for k in ("largura", "altura", "fps", "duracao")},
                total=summarize(notes["segmentos"], d),
                primeiro_minuto=summarize(notes["segmentos"], min(d, 60.)),
                cortes_por_minuto=round(60*len(shots)/d, 3),
                duracao_planos_s=dict(min=min(durations), mediana=statistics.median(durations),
                                      max=max(durations)), regras=rules)
    if regras(profile):
        profile["versao"] = 2
    return profile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("estudo", type=Path)
    p.add_argument("anotacoes", type=Path)
    args = p.parse_args()
    profile = compile_profile(args.estudo, read(args.anotacoes))
    dest = fresh(args.estudo, "perfil")
    write(dest/"perfil.json", profile)
    print(dest/"perfil.json")


if __name__ == "__main__":
    main()
