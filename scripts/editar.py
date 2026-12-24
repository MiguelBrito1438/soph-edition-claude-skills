"""Storyboard, prévia e render do mesmo plano. Cortes secos, zoom, camadas e áudio."""
from __future__ import annotations

import argparse
from html import escape
import math
from pathlib import Path
from shutil import copyfile
from base import ff, fresh, media, read, write
from movimento import preparar


def number(x, lo, hi, label):
    if type(x) not in (int, float) or not math.isfinite(x) or not lo <= x <= hi:
        raise ValueError(f"{label} deve estar entre {lo} e {hi}.")
    return x


def local(root, name):
    f = (root / name).resolve(strict=True)
    if not f.is_file() or f.suffix.lower() not in {
        ".mov", ".mkv", ".mp4", ".m4v", ".webm", ".png", ".jpg", ".jpeg",
        ".wav", ".flac", ".m4a", ".aac", ".mp3", ".ogg"}:
        raise ValueError(f"Mídia local inválida: {f.name}")
    return f


def plan(root, data):
    src = local(root, data["bruto"])
    info = media(src)
    if info["cor"] in ("smpte2084", "arib-std-b67") or info["sar"] not in ("1:1", None, "N/A"):
        raise ValueError("Prepare uma cópia SDR com pixels quadrados ou use um fluxo de cor dedicado.")
    if info["audio"] and abs(info["inicio_audio"]-info["inicio_video"]) > .04:
        raise ValueError("Alinhe os streams numa cópia antes de montar.")
    fps = info["fps_medio"]
    number(fps, 1, 240, "FPS")
    w, h = info["largura"], info["altura"]
    if w%2 or h%2:
        raise ValueError("Prepare uma cópia com dimensões pares.")
    total = 0
    scenes = []
    for i, s in enumerate(data["cenas"], 1):
        start = number(s["de"], 0, info["duracao"], "de")
        end = number(s["ate"], start, info["duracao"], "ate")
        count = round(end*fps)-round(start*fps)
        if count < 1 or not s["motivo"].strip():
            raise ValueError(f"Cena {i} sem quadro ou motivo.")
        z0, z1 = [number(v, 1, 4, "zoom") for v in s.get("zoom", [1, 1])]
        x, y = [number(v, 0, 1, "posicao") for v in s.get("posicao", [.5, .5])]
        layer = local(root, s["camada"]) if s.get("camada") else None
        curva = s.get("curva_zoom")
        if curva is not None:
            if not isinstance(curva, list) or not 3 <= len(curva) <= 21:
                raise ValueError("curva_zoom precisa de 3 a 21 escalas igualmente espaçadas.")
            for valor in curva:
                number(valor, 1, 4, "curva_zoom")
            if "zoom" in s:
                raise ValueError("Escolha zoom ou curva_zoom.")
        scenes.append(dict(i=i, pos=total, n=count, start=round(start*fps)/fps, layer=layer, curva=curva,
                           z0=z0, z1=z1, x=x, y=y, motivo=s["motivo"]))
        total += count
    if not scenes:
        raise ValueError("Plano vazio.")
    return src, info, scenes, total


def build(root, data, info, src, scenes, left, right, dest, storyboard):
    fps, rate = info["fps_medio"], info["fps"]
    w, h = info["largura"], info["altura"]
    length = (right-left)/fps
    inputs, filters, labels = [], [], []
    sound = bool(info["audio"]) and not data.get("mix")
    idx = 0
    marks = []
    for s in scenes:
        first = max(0, left-s["pos"])
        last = min(s["n"], right-s["pos"])
        if first >= last:
            continue
        i, n = s["i"], last-first
        rel = (s["pos"]+first-left)/fps
        marks.append(dict(cena=i, inicio=rel, fim=rel+n/fps, motivo=s["motivo"]))
        inputs += ["-ss", f"{s['start']+first/fps:.9f}", "-t", f"{(n+2)/fps:.9f}", "-i", src]
        base = idx
        idx += 1
        video = f"[{base}:V:0]setpts=PTS-STARTPTS,fps={rate},tpad=stop_mode=clone:stop=1,trim=end_frame={n}"
        if s["curva"] or s["z0"] != 1 or s["z1"] != 1:
            # Progresso global da cena, inclusive quando a prévia começa durante o zoom.
            p = f"((on+{first})/{max(s['n']-1, 1)})"
            z = f"{s['z0']}+({s['z1']-s['z0']})*{p}*{p}*(3-2*{p})"
            if s["curva"]:
                vals = s["curva"]
                z = str(vals[0])+"".join(
                    f"+({b-a})*clip({p}*{len(vals)-1}-{k},0,1)"
                    for k, (a, b) in enumerate(zip(vals, vals[1:])))
            video += (f",format=yuv444p,zoompan=z='{z}':x='(iw-iw/zoom)*{s['x']}':"
                      f"y='(ih-ih/zoom)*{s['y']}':d=1:s={w}x{h}:fps={rate}")
        if s["layer"]:
            still = s["layer"].suffix.lower() in {".png", ".jpg", ".jpeg"}
            if not still:
                inputs += ["-ss", str(first/fps)]
            inputs += ["-i", s["layer"]]
            filters += [video+f"[base{i}]", f"[{idx}:V:0]setpts=PTS-STARTPTS,scale={w}:{h},format=rgba[fg{i}]"]
            video = f"[base{i}][fg{i}]overlay=eof_action=" + ("repeat" if still else "pass")
            idx += 1
        filters.append(video+f",setsar=1,format=yuv420p[v{i}]")
        if sound:
            filters.append(f"[{base}:a:0]aresample=48000,asetpts=PTS-STARTPTS,apad,"
                           f"atrim=duration={n/fps:.9f}[a{i}]")
        labels.append(f"[v{i}]" + (f"[a{i}]" if sound else ""))
    filters.append("".join(labels)+f"concat=n={len(labels)}:v=1:a={int(sound)}[picture]"
                   + ("[audio]" if sound else ""))
    if data.get("mix"):
        track = local(root, data["mix"])
        inputs += ["-ss", str(left/fps), "-t", str(length), "-i", track]
        filters.append(f"[{idx}:a:0]asetpts=PTS-STARTPTS[audio]")
        sound = True
    if storyboard:
        indices = [round(m["inicio"]*fps)+int((round((m["fim"]-m["inicio"])*fps)-1)*.55)
                   for m in marks]
        expr = "+".join(f"eq(n,{j})" for j in indices)
        filters.append(f"[picture]select='{expr}'[board]")
    graph = dest/"filtros.txt"
    graph.write_text(";\n".join(filters), encoding="ascii")
    cmd = ["-loglevel", "error", "-xerror", "-filter_complex_threads", "2", *inputs,
           "-/filter_complex", graph]
    if storyboard:
        cmd += ["-map", "[board]", "-fps_mode", "vfr", "-q:v", "2", dest/"tela-%04d.jpg"]
        if sound:
            cmd += ["-map", "[audio]", "-ar", "48000", "-c:a", "pcm_s24le", dest/"escuta.wav"]
    else:
        cmd += ["-map", "[picture]", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                "-r", rate, "-pix_fmt", "yuv420p"]
        if sound:
            cmd += ["-map", "[audio]", "-ar", "48000", "-c:a", "aac", "-b:a", "256k"]
        cmd += ["-movflags", "+faststart", dest/"video.mp4"]
    ff(*cmd)
    write(dest/"timeline.json", dict(duracao=length, fps=rate, largura=w, altura=h,
                                     audio=sound, inicio=left/fps, cenas=marks))
    if storyboard:
        page(dest, marks, sound)


def page(dest, marks, sound):
    rows = []
    for i, m in enumerate(marks, 1):
        image = f"tela-{i:04d}.jpg"
        if not (dest/image).is_file():
            raise ValueError(f"Falta a imagem {i}. Confira a duração da mídia.")
        btn = (f'<button onclick="ouvir({m["inicio"]},{m["fim"]})">Ouvir cena</button>'
               if sound else "")
        rows.append(f'<article><a href="{image}"><img src="{image}" alt="Cena {i}"></a>'
                    f'<h2>{i:02d} · {m["inicio"]:.2f} – {m["fim"]:.2f} s</h2>'
                    f'<p>{escape(m["motivo"])}</p>{btn}</article>')
    player = '''<audio id="mix" controls src="escuta.wav"></audio>
    <script>const el=document.getElementById("mix");
    function ouvir(a,b){el.currentTime=a;el.ontimeupdate=()=>{if(el.currentTime>=b){
    el.pause();el.ontimeupdate=null}};el.play()}</script>''' if sound else "<p>Sem faixa de áudio</p>"
    (dest/"index.html").write_text('''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>Soph · Storyboard</title>
    <style>body{background:#171918;color:#f4efe7;font:16px system-ui;margin:4vw}
    main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:2rem}
    img{width:100%;height:300px;object-fit:contain;background:#101110}h2{font:16px monospace;color:#d8ed99}
    button{padding:.7rem 1rem;border:none;background:#d8ed99;color:#151812;cursor:pointer}
    audio{max-width:100%;margin-bottom:2rem}</style><h1>Soph / Storyboard</h1>'''
    +player+"<main>"+"".join(rows)+"</main></html>", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plano", type=Path)
    ap.add_argument("modo", choices=("storyboard", "previa", "final"))
    ap.add_argument("--inicio", type=float, default=0.)
    a = ap.parse_args()
    data = read(a.plano)
    root = a.plano.resolve().parent
    src, info, scenes, total = plan(root, data)
    fps = info["fps_medio"]
    if a.inicio and a.modo != "previa":
        ap.error("--inicio só na prévia.")
    left = round(number(a.inicio, 0, (total-1)/fps, "inicio")*fps)
    right = min(total, left+round(30*fps)) if a.modo == "previa" else total
    dest = fresh(root/"entrega", a.modo)
    print(dest, flush=True)
    copyfile(a.plano, dest/"plano-usado.json")
    movimentos = preparar(root, data, scenes, info, dest, a.modo, left, right)
    if movimentos:
        write(dest/"movimentos.json", movimentos)
    build(root, data, info, src, scenes, left, right, dest, a.modo == "storyboard")


if __name__ == "__main__":
    main()
