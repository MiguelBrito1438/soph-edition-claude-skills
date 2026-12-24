"""Varredura de uma referência ou de um bruto. Não faz edição nem atribui autoria."""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
import shutil
import statistics
import subprocess as sp
import tempfile
from urllib.parse import urlsplit

import numpy as np
from PIL import Image, ImageDraw
from base import fresh, levels, media, run, write


def source(value, folder):
    if not value.lower().startswith(("http://", "https://")) and Path(value).is_file():
        return Path(value).resolve()
    u = urlsplit(value)
    if u.scheme not in ("http", "https") or not u.hostname or u.username or u.password:
        raise ValueError("Use um arquivo ou um único link HTTP(S) de vídeo acessível.")
    if not shutil.which("yt-dlp"):
        raise ValueError("Links exigem yt-dlp. Também é possível usar o arquivo local.")
    cache = folder / "entrada"
    cache.mkdir()
    # Desativa configurações externas, playlists, execução de comandos e nomes vindos do site.
    proc = sp.run(["yt-dlp", "--ignore-config", "--no-playlist", "--max-downloads", "1",
                   "--match-filter", "!is_live", "--no-progress", "-f",
                   "bv[height<=1080]+ba/b[height<=1080]/bv[height<=1080]/b/bv",
                   "-o", str(cache / "video.%(ext)s"), "--", value],
                  stdout=sp.DEVNULL, stderr=sp.DEVNULL)
    files = [p for p in cache.glob("video.*") if p.suffix not in {".part", ".ytdl"}
             and p.name.count(".") == 1]
    if proc.returncode not in (0, 101) or len(files) != 1:
        raise ValueError("Link indisponível, ao vivo ou restrito. Use uma cópia autorizada.")
    return files[0].resolve()


def chunks(path, opts, size):
    with tempfile.TemporaryFile() as log:
        with sp.Popen(["ffmpeg", "-v", "error", "-xerror", "-nostdin",
                       "-protocol_whitelist", "file", "-i", str(path), *opts, "pipe:1"],
                      stdout=sp.PIPE, stderr=log) as p:
            try:
                while data := p.stdout.read(size):
                    yield data
                if p.wait():
                    log.seek(0)
                    raise ValueError(log.read().decode(errors="replace")[-800:])
            finally:
                if p.poll() is None:
                    p.kill()


class Board:
    """Pranchas paginadas com tempos do stream de vídeo."""
    def __init__(self, root, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.root = root / name
        self.root.mkdir()
        self.n = self.page = 0
        self.cols = 4 if w >= h else 6
        self.rows = 5 if w >= h else 4

    def add(self, rgb, t):
        if not self.n:
            self.img = Image.new("RGB", (self.cols*(self.w+4), self.rows*(self.h+24)), "#14171c")
        x = self.n % self.cols * (self.w+4)
        y = self.n // self.cols * (self.h+24)
        self.img.paste(Image.fromarray(rgb), (x, y))
        ImageDraw.Draw(self.img).text((x+3, y+self.h+2), f"{t:08.3f}s", fill="#f2eacf", font_size=13)
        self.n += 1
        if self.n == self.cols*self.rows:
            self.flush()

    def flush(self):
        if self.n:
            self.page += 1
            self.img.save(self.root / f"{self.page:04d}.jpg", quality=91)
            self.n = 0


def visual(path, folder, info, step, limit):
    # Em VFR o índice dividido pelo FPS médio desloca os eventos.
    raw = run("ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "V:0",
              "-show_frames", "-show_entries", "frame=best_effort_timestamp_time",
              "-of", "default=nw=1:nk=0", path).stdout
    pts = [float(s.split("=")[1]) for s in raw.splitlines()
           if s.startswith("best_effort_timestamp_time=")]
    if not pts or any(b < a for a, b in zip(pts, pts[1:])):
        raise ValueError("Tempos de quadro ausentes ou fora de ordem.")
    scale = 256 / max(info["largura"], info["altura"])
    w, h = [max(12, round(info[k]*scale)) for k in ("largura", "altura")]
    board = Board(folder, "panorama", w, h)
    details = Board(folder, "eventos", w, h)
    dense = Board(folder, "quadro-a-quadro", w, h) if limit else None
    data = chunks(path, ["-map", "0:V:0", "-vf", f"scale={w}:{h}:flags=area",
                         "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo"], w*h*3)
    prev, target, changes, diffs, last_t = None, 0, [], [], 0
    with (folder / "quadros.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["quadro", "s", "delta_rgb", "delta_centro", "delta_borda",
                         "luma_media", "candidato"])
        for i, frame in enumerate(data):
            if len(frame) != w*h*3 or i >= len(pts):
                raise ValueError("Falha ao alinhar quadros e tempos.")
            t = round(pts[i] - pts[0], 6)
            rgb = np.frombuffer(frame, np.uint8).reshape(h, w, 3)
            luma = float(rgb.mean(axis=(0, 1)) @ [0.2126, 0.7152, 0.0722])
            score = center = rim = 0.0
            tag = ""
            if prev is not None:
                diff = np.abs(np.subtract(rgb, prev, dtype=np.int16))
                mid = diff[h//6:5*h//6, w//4:3*w//4]
                score, center = diff.mean()/255, mid.mean()/255
                rim = (diff.sum()-mid.sum()) / (diff.size-mid.size) / 255
                typical = statistics.median(diffs[-12:]) if diffs else 0
                if score > max(.095, 2.6*typical) or score > .36:
                    tag = "mudanca"
                elif center > max(.045, 3*typical, 2*rim):
                    tag = "pose"
                diffs.append(score)
                if tag:
                    changes.append(dict(s=t, quadro=i, tipo=tag, delta=round(score, 4)))
                    details.add(prev, last_t)
                    details.add(rgb, t)
            writer.writerow([i, t, round(score, 5), round(center, 5), round(rim, 5), round(luma, 2), tag])
            if t >= target or i == len(pts)-1:
                board.add(rgb, t)
                target = (math.floor(t/step)+1)*step
            if dense and t < limit:
                dense.add(rgb, t)
            prev, last_t = rgb, t
    if len(diffs)+1 != len(pts) or prev is None:
        raise ValueError("Contagem de quadros divergente.")
    for b in (board, details, dense):
        if b:
            b.flush()
    write(folder / "candidatos.json", changes)
    return dict(quadros=len(pts), ultimo_pts_s=last_t, candidatos=len(changes),
                paginas_panorama=board.page, paginas_eventos=details.page,
                paginas_densas=dense.page if dense else 0, intervalo_panorama_s=step)


def sound(path, folder, info):
    offset = info["inicio_audio"] - info["inicio_video"]
    data = chunks(path, ["-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000",
                         "-f", "s16le"], 32000)
    quiet, start, n = [], None, 0
    with (folder/"audio-10ms.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["s", "RMS_mono_dBFS"])
        for data_chunk in data:
            x = np.frombuffer(data_chunk, "<i2").astype(float) / 32768
            x = np.pad(x, (0, (-len(x)) % 160)).reshape(-1, 160)
            db = 10*np.log10(np.maximum((x*x).mean(axis=1), 1e-12))
            for val in db:
                t = round(offset+n/100, 6)
                writer.writerow([t, round(val, 2)])
                if val < -42 and start is None:
                    start = t
                if val >= -42 and start is not None:
                    if t-start >= .25:
                        quiet.append([start, t])
                    start = None
                n += 1
    if start is not None and offset+n/100-start >= .25:
        quiet.append([start, round(offset+n/100, 6)])
    write(folder/"baixa-energia.json", quiet)
    return {**levels(path), "janelas": n, "intervalos_baixos": len(quiet)}


def transcribe(path, folder, model, offset):
    from faster_whisper import WhisperModel
    engine = WhisperModel(model, device="cpu", compute_type="int8", local_files_only=True)
    segments, meta = engine.transcribe(str(path), word_timestamps=True, vad_filter=True)
    words = [dict(de=round(w.start+offset, 3), ate=round(w.end+offset, 3),
                  palavra=w.word, probabilidade=round(w.probability, 3))
             for s in segments for w in (s.words or [])]
    write(folder/"palavras.json", dict(idioma=meta.language, palavras=words))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("entrada")
    ap.add_argument("projeto", type=Path)
    ap.add_argument("--bruto", action="store_true")
    ap.add_argument("--passo", type=float, default=1, help="Intervalo do panorama em segundos")
    ap.add_argument("--denso", type=float, default=120, help="Segundos iniciais em pranchas densas")
    ap.add_argument("--modelo", help="Modelo faster-whisper já baixado, nome ou pasta")
    a = ap.parse_args()
    if not (0 < a.passo < math.inf and 0 <= a.denso < math.inf):
        ap.error("Verifique --passo e --denso.")
    folder = fresh(a.projeto / "estudo", "bruto" if a.bruto else "referencia")
    print(folder.resolve(), flush=True)
    path = source(a.entrada, folder)
    info = media(path)
    result = dict(midia=info, visual=visual(path, folder, info, a.passo, a.denso),
                  som=None, transcricao="sem faixa")
    if info["audio"]:
        result["som"] = sound(path, folder, info)
        result["transcricao"] = "pendente"
        if a.modelo:
            try:
                transcribe(path, folder, a.modelo, info["inicio_audio"]-info["inicio_video"])
                result["transcricao"] = "revisar palavras.json"
            except (ImportError, RuntimeError, ValueError, OSError) as exc:
                print(f"Transcrição pendente: {exc}")
    write(folder/"medidas.json", result)
    print(result)


if __name__ == "__main__":
    main()
