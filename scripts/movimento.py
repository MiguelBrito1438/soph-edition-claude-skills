"""Contrato de movimento, escolha do motor e render isolado de cada camada."""
from __future__ import annotations

import base64
from copy import deepcopy
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from base import read, write, media

ENGINE = Path(__file__).resolve().parents[1] / "motion"
SINAIS = {"volume", "paralaxe", "perspectiva", "camera", "rotacao", "reflexo",
          "antecipacao", "overshoot", "rastro", "foco", "secundario", "sombra", "stagger"}
VOLUME = {"caixa", "cilindro", "anel", "esfera"}
PLANO = {"texto", "retangulo", "imagem", "traco"}
POSE = {"x", "y", "z", "rx", "ry", "rz", "escala", "opacidade", "revelar"}
GEOMETRIA = {"largura", "altura", "profundidade", "raio", "tubo", "arredondar"}
CAMPOS = {"tipo", "cor", "papel", "arquivo", "texto", "fonte", "peso", "caminho",
          "espessura", "metal", "rugosidade", "movimentos", "sombra"} | GEOMETRIA | POSE


def exigir(ok, msg):
    if not ok:
        raise ValueError("Motion: "+msg)


def num(n, a=-100, b=100):
    return type(n) in (int, float) and math.isfinite(n) and a <= n <= b


def campos(obj, validos):
    exigir(isinstance(obj, dict), "esperado objeto JSON")
    extra = set(obj)-validos
    exigir(not extra, f"campos não suportados: {sorted(extra)}")


def regra(r, duracao):
    """Amostras do mesmo assunto na referência, em tempos reais."""
    m = r["movimento"]
    campos(m, {"id", "sinais", "amostras", "evidencia"})
    exigir(r["estado"] in ("medido", "estimado") and r["exemplos_s"], "regra sem evidência")
    exigir(isinstance(m["id"], str) and m["id"].strip(), "id da regra vazio")
    exigir(isinstance(m["evidencia"], str) and m["evidencia"].strip(), "descreva a evidência visual")
    exigir(isinstance(m["sinais"], list) and set(m["sinais"]) <= SINAIS, "sinal desconhecido")
    amostras = m["amostras"]
    exigir(isinstance(amostras, list) and 3 <= len(amostras) <= 60, "use de 3 a 60 amostras")
    anterior, visiveis = -1, 0
    for t, caixa in amostras:
        exigir(num(t, 0, duracao) and anterior < t < duracao, "tempos de referência inválidos")
        anterior = t
        if caixa is not None:
            x, y, w, h = caixa
            exigir(all(num(v, 0, 1) for v in caixa) and w*h > 0 and x+w <= 1.00001
                   and y+h <= 1.00001, "caixa fora do quadro")
            visiveis += 1
    exigir(visiveis >= 2, "inclua pelo menos duas caixas visíveis")
    return m


def regras(perfil):
    saida = {}
    for item in perfil["regras"]:
        if "movimento" in item:
            m = regra(item, perfil["referencia"]["duracao"])
            exigir(m["id"] not in saida, "id de movimento duplicado")
            saida[m["id"]] = m
    return saida


def validar_pose(obj, permitidos, sinais):
    def verificar(valores):
        campos(valores, permitidos)
        for k, v in valores.items():
            minimo, maximo = {"escala": (.001, 20), "opacidade": (0, 1),
                              "revelar": (0, 1)}.get(k, (-360, 360) if k.startswith("r") else (-30, 30))
            exigir(num(v, minimo, maximo), f"valor inválido em {k}")
            if k in ("rx", "ry", "rz") and v:
                exigir("rotacao" in sinais, "rotação sem evidência")
    verificar({k: v for k, v in obj.items() if k in POSE})
    ultimo = {}
    for a in obj.get("movimentos", []):
        campos(a, {"de", "ate", "para", "curva"})
        de, ate = a["de"], a["ate"]
        exigir(num(de, 0, 1) and num(ate, 0, 1) and de < ate, "intervalo inválido")
        verificar(a["para"])
        exigir(a["para"], "destino vazio")
        for k in a["para"]:
            exigir(ultimo.get(k, 0) <= de, f"movimentos de {k} em conflito")
            ultimo[k] = ate
        curva = a["curva"]
        if curva != "linear":
            x1, y1, x2, y2 = curva
            exigir(num(x1, 0, 1) and num(x2, 0, 1) and num(y1, -.4, 1.4)
                   and num(y2, -.4, 1.4), "curva cúbica inválida")
            if min(y1, y2) < 0:
                exigir("antecipacao" in sinais, "antecipação sem evidência")
            if max(y1, y2) > 1:
                exigir("overshoot" in sinais, "overshoot sem evidência")


def validar(m, ref):
    campos(m, {"regra", "elementos", "grupo", "camera", "luz", "paralaxe", "rastro", "foco"})
    sinais = set(ref["sinais"])
    itens = m["elementos"]
    exigir(1 <= len(itens) <= 100, "use entre 1 e 100 elementos")
    exigir(sum(o.get("papel") == "principal" for o in itens) == 1, "defina um único foco principal")
    volume = any(o["tipo"] in VOLUME for o in itens)
    modo = "3D" if volume else "2.5D" if "paralaxe" in m else "2D"
    if volume:
        exigir("volume" in sinais, "3D sem evidência de volume")
        exigir("paralaxe" not in m, "em 3D use a câmera física")
    else:
        exigir(not (set(m) & {"grupo", "camera", "luz", "foco"}), "parâmetro 3D em cena plana")
    if "paralaxe" in m:
        exigir("paralaxe" in sinais and len({o.get("z", 0) for o in itens}) > 1,
               "paralaxe exige evidência e profundidades distintas")
        campos(m["paralaxe"], {"x", "y", "movimentos"})
        validar_pose(m["paralaxe"], {"x", "y"}, sinais)
    if "rastro" in m:
        exigir("rastro" in sinais and num(m["rastro"], 0, 1), "rastro sem evidência ou fora de faixa")
    if "foco" in m:
        f = m["foco"]
        campos(f, {"distancia", "abertura"})
        exigir("foco" in sinais and num(f["distancia"], .1, 30) and num(f["abertura"], .001, .15),
               "foco sem evidência ou fora de faixa")
    if "luz" in m:
        campos(m["luz"], {"x", "y", "z", "intensidade", "ambiente"})
        exigir(all(num(v, 0 if k in ("ambiente", "intensidade") else -10, 10)
                   for k, v in m["luz"].items()), "luz inválida")
    for key in ("grupo", "camera"):
        if key not in m:
            continue
        if key == "camera":
            exigir("camera" in sinais, "câmera sem evidência")
        props = {"x", "y", "z"} if key == "camera" else {"x", "y", "z", "rx", "ry", "rz", "escala"}
        campos(m[key], props | {"movimentos"})
        validar_pose(m[key], props, sinais)
    for o in itens:
        campos(o, CAMPOS)
        tipo = o["tipo"]
        exigir(tipo in VOLUME | PLANO, f"componente não suportado: {tipo}")
        exigir(o["papel"] in ("principal", "parte", "apoio"), "papel inválido")
        if o["papel"] != "principal" and o.get("movimentos"):
            exigir(sinais & {"secundario", "stagger"}, "movimento secundário sem evidência")
        props = {"x", "y", "rz", "escala", "opacidade"}
        if tipo in VOLUME:
            props |= {"z", "rx", "ry"}
        else:
            props.add("revelar")
            if modo == "2.5D":
                props.add("z")
        validar_pose(o, props, sinais)
        for k in set(o) & (GEOMETRIA | {"espessura"}):
            exigir(num(o[k], 0 if k == "arredondar" else .00001, 30), f"dimensão inválida: {k}")
        exigir(num(o.get("metal", 0), 0, 1) and num(o.get("rugosidade", .7), 0, 1), "material inválido")
        if o.get("metal", 0) > .25 or o.get("rugosidade", .7) < .35:
            exigir("reflexo" in sinais, "acabamento espelhado sem evidência")
        if o.get("sombra"):
            exigir(tipo in VOLUME and "sombra" in sinais, "sombra sem evidência")
        if tipo == "texto":
            exigir(isinstance(o.get("texto"), str) and o["texto"].strip(), "texto vazio")
        if tipo == "traco":
            exigir(isinstance(o.get("caminho"), str) and o["caminho"].strip(), "traço SVG vazio")
        if tipo == "imagem":
            exigir("arquivo" in o, "imagem sem arquivo")
        if "arquivo" in o:
            exigir(tipo in {"imagem", "caixa", "cilindro"}, "textura incompatível")
    return modo


def preparar(root, data, scenes, info, dest, modo, left, right):
    if not any("motion" in s for s in data["cenas"]):
        return []
    exigir("perfil" in data, "informe o caminho do perfil no plano")
    mapa = regras(read(root/data["perfil"]))
    exigir(shutil.which("node") and all((ENGINE/"node_modules"/pkg).exists()
           for pkg in ("three","gsap","playwright-core")),
           "instale Node 20+ e rode npm ci --ignore-scripts na pasta motion da skill")
    relatorios = []
    for s, plano in zip(scenes, data["cenas"]):
        if "motion" not in plano or s["pos"] >= right or s["pos"]+s["n"] <= left:
            continue
        exigir(not s["layer"], "escolha motion ou camada na mesma cena")
        m = deepcopy(plano["motion"])
        if isinstance(m, str):
            m = read(root/m)
        ref = mapa.get(m["regra"])
        exigir(ref, "regra de movimento ausente no perfil")
        motor = validar(m, ref)
        exigir(s["n"] >= 3, "use pelo menos três quadros para um motion")
        pasta = dest/f"motion-{s['i']:03d}"
        pasta.mkdir()
        write(pasta/"direcao.json", dict(motor=motor, motion=m, referencia=ref))
        for o in m["elementos"]:
            if "arquivo" in o:
                p = (root/o.pop("arquivo")).resolve(strict=True)
                ext = p.suffix.lower()
                exigir(ext in (".png", ".jpg", ".jpeg", ".webp") and p.is_file(), "use imagem local")
                mime = "jpeg" if ext in (".jpg", ".jpeg") else ext[1:]
                o["src"] = "data:image/"+mime+";base64,"+base64.b64encode(p.read_bytes()).decode()
        job = dict(motion=m, referencia=ref, motor=motor, w=info["largura"], h=info["altura"],
                   fps=info["fps"], n=s["n"], final=modo == "final",
                   quadro_storyboard=int((s["n"]-1)*.55) if modo=="storyboard" else None)
        with TemporaryDirectory() as tmp:
            jobfile = Path(tmp)/"job.json"
            write(jobfile, job)
            subprocess.run(["node", str(ENGINE/"render.mjs"), str(jobfile), str(pasta.resolve())],
                           check=True)
        rel = read(pasta/"comparacao.json")
        relatorios.append(dict(cena=s["i"], motor=motor, revisar=rel["revisar"],
                                quadro_zero=s["pos"]-left, total=right-left,
                                relatorio=f"{pasta.name}/comparacao.json"))
        if rel["revisar"]:
            print(f"REVER cena {s['i']}: {pasta/'comparacao.json'}")
            exigir(modo != "final", "corrija a composição antes da entrega final")
        if modo == "storyboard":
            s["layer"] = (pasta/"camada.png").resolve(strict=True)
            continue
        s["layer"] = pasta/"camada.mov"
        saida = media(s["layer"])
        exigir(abs(saida["duracao"]*info["fps_medio"]-s["n"]) < .51, "duração de camada divergente")
    return relatorios
