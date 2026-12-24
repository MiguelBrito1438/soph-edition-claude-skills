"""Utilitários locais de mídia. Tempos em segundos, intervalos [início, fim)."""
from __future__ import annotations

import json
import math
import re
import subprocess
from fractions import Fraction
from pathlib import Path


def run(*args):
    result = subprocess.run([str(x) for x in args], capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(result.stderr[-1800:] or f"Falhou: {args[0]}")
    return result


def ff(*args):
    return run("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-n", *args)


def write(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2,
                                    allow_nan=False) + "\n", encoding="utf-8")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def media(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Forneça um arquivo de mídia.")
    obj = json.loads(run("ffprobe", "-v", "error", "-protocol_whitelist", "file",
                         "-show_format", "-show_streams", "-of", "json", path).stdout)
    v = next((s for s in obj["streams"] if s["codec_type"] == "video"
              and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in obj["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        raise ValueError("Sem vídeo decodificável.")
    d = float(v.get("duration") or obj["format"].get("duration") or 0)
    if not math.isfinite(d) or d <= 0:
        raise ValueError("Duração desconhecida. Use uma cópia local com duração válida.")
    rate = v.get("avg_frame_rate", "0/0")
    if rate in ("0/0", "0/1"):
        rate = v["r_frame_rate"]
    fps = float(Fraction(rate))
    if fps <= 0:
        raise ValueError("Taxa inválida.")
    rot = next((s["rotation"] for s in v.get("side_data_list", []) if "rotation" in s), 0)
    w, h = v["width"], v["height"]
    if rot % 180:
        w, h = h, w
    return dict(largura=w, altura=h, rotacao=rot, fps=rate, fps_medio=fps,
                duracao=d, codec=v["codec_name"], cor=v.get("color_transfer"),
                sar=v.get("sample_aspect_ratio"), audio=a["codec_name"] if a else None,
                duracao_audio=float(a["duration"]) if a and a.get("duration") else None,
                inicio_video=float(v.get("start_time", 0)),
                inicio_audio=float(a.get("start_time", 0)) if a else None)


def levels(path):
    log = ff("-i", path, "-map", "0:a:0", "-vn", "-af",
             "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-").stderr
    match = re.search(r'\{\s*"input_i".*?\}', log, re.S)
    if not match:
        raise ValueError("Sem relatório loudnorm.")
    obj = json.loads(match.group())
    def number(s):
        x = float(s)
        return x if math.isfinite(x) else None
    return {k: number(obj[f]) for k, f in
            (("LUFS_I", "input_i"), ("dBTP", "input_tp"), ("LRA", "input_lra"))}


def fresh(folder, stem):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    for i in range(1, 10000):
        p = folder / f"{stem}-v{i}"
        try:
            p.mkdir()
            return p
        except FileExistsError:
            continue
    raise ValueError("Excesso de versões.")
