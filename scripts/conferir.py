"""Audita o arquivo exportado. Não certifica sincronia labial ou qualidade artística."""
import argparse
from pathlib import Path
from base import ff, fresh, levels, media, read, write


def audit(path, timeline, lufs=-14, peak=-1):
    info = media(path)
    issues = []
    tol = max(.045, 1.5/info["fps_medio"])
    ff("-v", "error", "-xerror", "-i", path, "-map", "0:V:0", "-map", "0:a:0?",
       "-f", "null", "-")
    loud = None
    if timeline:
        if abs(info["duracao"]-timeline["duracao"]) > tol:
            issues.append("Duração diferente da timeline")
        if any(info[k] != timeline[k] for k in ("altura", "largura")):
            issues.append("Dimensões divergentes")
        if bool(info["audio"]) != timeline["audio"]:
            issues.append("Presença de áudio divergente")
        from fractions import Fraction
        if abs(info["fps_medio"]-float(Fraction(timeline["fps"]))) > .01:
            issues.append("Taxa de quadros divergente")
    if info["audio"]:
        loud = levels(path)
        delta = info["inicio_audio"]-info["inicio_video"]
        if abs(delta) > tol:
            issues.append(f"Deslocamento inicial A/V de {delta:.3f} s")
        if info["duracao_audio"] is None:
            issues.append("Duração do áudio desconhecida")
        elif abs(delta+info["duracao_audio"]-info["duracao"]) > tol:
            issues.append("Finais de áudio e vídeo divergentes")
        if loud["LUFS_I"] is None:
            issues.append("Silêncio ou nível integrado indisponível")
        elif abs(loud["LUFS_I"]-lufs) > .3001:
            issues.append("Volume integrado fora do alvo")
        if loud["dBTP"] is not None and loud["dBTP"] > peak:
            issues.append("Pico real acima do teto")
    return dict(midia=info, niveis=loud, alvo_LUFS=lufs, teto_dBTP=peak,
                avisos=issues, timeline_verificada=bool(timeline))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--timeline", type=Path)
    ap.add_argument("--lufs", type=float, default=-14)
    ap.add_argument("--pico", type=float, default=-1)
    a = ap.parse_args()
    video = a.video.resolve(strict=True)
    file = a.timeline or video.with_name("timeline.json")
    timeline = read(file) if a.timeline or file.exists() else None
    report = audit(video, timeline, a.lufs, a.pico)
    dest = fresh(video.parent, "conferencia")
    write(dest/"relatorio.json", report)
    info = report["midia"]
    d, dt = info["duracao"], 1/info["fps_medio"]
    times = {0, d/2, max(0, d-2*dt)}
    for s in (timeline or {}).get("cenas", []):
        if s["inicio"]:
            times.update([max(0, s["inicio"]-dt), s["inicio"]])
    for i, t in enumerate(sorted(times)):
        image = dest/f"{i:04d}-{t:.4f}s.jpg"
        ff("-v", "error", "-ss", f"{t:.6f}", "-i", video, "-map", "0:V:0",
           "-frames:v", "1", "-q:v", "2", image)
        if not image.exists():
            report["avisos"].append(f"Sem quadro em {t:.4f} s")
    write(dest/"relatorio.json", report)
    print(dest, report)
    raise SystemExit(2 if report["avisos"] else 0)


if __name__ == "__main__":
    main()
