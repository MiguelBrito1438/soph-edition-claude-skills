"""Monta pistas de arquivos autorizados já existentes, sem síntese ou normalização."""
from __future__ import annotations

import argparse
from pathlib import Path
from base import ff, fresh, levels, read, write
from editar import local, number

RATE = 48000
GROUPS = ("voz", "musica", "efeitos", "ambiente")


def arrange(root, events, samples, dest):
    inputs, filters, labels = [], [], []
    for i, event in enumerate(events):
        f = local(root, event["arquivo"])
        offset = number(event["evento"], 0, samples/RATE+.001, "evento")
        delay = number(event.get("deslocamento_ms", 0), -60000, 60000, "deslocamento_ms")
        point = number(event.get("marco", 0), 0, 86400, "marco")
        gain = number(event.get("ganho_db", 0), -120, 30, "ganho_db")
        pos = round((offset+delay/1000-point)*RATE)
        if pos >= samples:
            raise ValueError(f"Entrada após o fim: {f.name}")
        inputs.extend(["-i", f])
        filters.append(f"[{i}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=stereo,"
                       f"atrim=start_sample={max(0, -pos)},asetpts=PTS-STARTPTS,"
                       f"volume={gain}dB,adelay={max(0, pos)}S:all=1[e{i}]")
        labels.append(f"[e{i}]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0:duration=longest,"
                   f"apad,atrim=end_sample={samples}[track]")
    graph = dest.with_suffix(".txt")
    graph.write_text(";\n".join(filters), encoding="ascii")
    ff("-loglevel", "error", "-xerror", *inputs, "-/filter_complex", graph,
       "-map", "[track]", "-c:a", "pcm_f32le", "-rf64", "auto", dest)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plano", type=Path)
    args = ap.parse_args()
    data = read(args.plano)
    root = args.plano.resolve().parent
    samples = round(number(data["duracao"], .001, 86400, "duracao")*RATE)
    events = data["eventos"]
    if not events or any(e["pista"] not in GROUPS for e in events):
        raise ValueError("Use eventos nas pistas voz, musica, efeitos e/ou ambiente.")
    dest = fresh(root/"entrega", "som")
    write(dest/"mapa.json", data)
    tracks = []
    for name in GROUPS:
        items = [e for e in events if e["pista"] == name]
        if items:
            wav = dest/f"{name}.wav"
            arrange(root, items, samples, wav)
            tracks.append(dict(arquivo=wav.name, evento=0))
    mix = dest/"soma.wav"
    arrange(dest, tracks, samples, mix)
    info = levels(mix)
    write(dest/"niveis.json", info)
    print(mix, info)
    if info["dBTP"] is not None and info["dBTP"] > -1:
        print("REVER: ajuste o ganho da soma antes da codificação.")


if __name__ == "__main__":
    main()
