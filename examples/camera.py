"""Cena de demonstração original. Geometria e metas de layout, sem mídia externa."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from base import ff, write

INK = "#20201e"
IVORY = "#e3daca"
ORANGE = "#d04e27"


def camera():
    shapes = []
    def add(tipo,x,y,z,cor,**kw):
        shapes.append(dict(tipo=tipo,papel="parte",x=x,y=y,z=z,cor=cor,**kw))

    def box(x,y,z,w,h,d,r,col,**kw):
        add("caixa",x,y,z,col,largura=w,altura=h,profundidade=d,arredondar=r,**kw)

    def disc(x,y,z,r,d,col,**kw):
        add("cilindro",x,y,z,col,raio=r,profundidade=d,**kw)

    box(0,0,0,1.75,1.08,.50,.11,IVORY)
    shapes[0]["papel"]="principal"
    box(0,-.126,.011,1.76,.735,.51,.08,"#33332f")
    box(-.705,-.122,.254,.26,.728,.145,.065,"#292925")
    for i in range(9):
        box(-.795+.022*i,-.12,.327,.009,.59,.009,.003,"#47443d")
    # Janela do visor, lâmpada e botão de disparo.
    box(.61,.377,.246,.326,.168,.038,.025,INK)
    box(.61,.377,.269,.264,.114,.015,.019,"#344547")
    box(.631,.386,.278,.172,.086,.01,.008,"#132224")
    box(-.593,.366,.253,.34,.108,.019,.01,"#b7ad9b")
    for i in range(11):
        box(-.742+.03*i,.366,.268,.014,.076,.009,.004,"#fff9e8")
    disc(.304,.371,.254,.051,.02,ORANGE)
    disc(-.56,.56,0,.162,.082,INK,rx=90)
    disc(-.56,.623,0,.128,.054,ORANGE,rx=90)
    disc(.54,.556,0,.193,.065,"#625e54",rx=90)
    disc(.54,.60,0,.18,.046,IVORY,rx=90)
    # Barril e anéis coaxiais. A profundidade aparece durante o giro do conjunto.
    for z,r,d,col in [
        (.26,.472,.07,"#161613"),(.325,.452,.088,"#777366"),(.39,.445,.105,INK),
        (.448,.429,.025,"#4b4a43"),(.48,.417,.054,"#1f201e"),(.515,.409,.018,"#a7a394"),
        (.533,.399,.023,"#242421"),(.548,.326,.013,"#4b4944"),(.558,.312,.018,"#101213"),
        (.568,.267,.015,"#344144"),(.577,.238,.013,"#1b282d"),(.586,.194,.012,"#10171a"),
        (.594,.157,.012,"#0c1116")]:
        disc(.037,-.083,z,r,d,col)
    for r,col in [(.38,"#736b59"),(.349,"#65605a"),(.283,"#676256"),(.222,"#52645e")]:
        add("anel",.037,-.083,.586 if r<.25 else .568,col,raio=r,tubo=.003)
    disc(-.047,-.005,.603,.043,.003,"#626d6e")
    disc(.097,-.161,.603,.019,.003,"#405355")
    return shapes


def exemplo():
    elementos = camera()
    elementos.extend([
        dict(tipo="texto",papel="apoio",texto="SOPH   /   EDIÇÃO  02",fonte="Arial",
             peso=700,x=.205,y=.345,altura=.023,cor=ORANGE),
        dict(tipo="texto",papel="apoio",texto="Óptica",fonte="Georgia",peso=400,
             x=.205,y=.474,altura=.131,cor=INK),
        dict(tipo="retangulo",papel="apoio",x=.205,y=.585,largura=.219,altura=.0025,cor=INK),
        dict(tipo="texto",papel="apoio",texto="ESTUDO DE MOVIMENTO",fonte="Arial",
             peso=600,x=.205,y=.634,altura=.021,cor=INK)
    ])
    return dict(regra="camera-produto", elementos=elementos,
                luz=dict(x=-4,y=6,z=5,intensidade=2.6,ambiente=1.68),
                grupo=dict(x=.52,rx=9,ry=-32,rz=-5,escala=.985,movimentos=[
                    dict(de=0,ate=.84,para=dict(rx=3,ry=9,rz=0,x=.53),curva=[.4,.08,.16,1])]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta",type=Path)
    parser.add_argument("--rapido", action="store_true")
    a=parser.parse_args()
    a.pasta.mkdir(parents=True,exist_ok=False)
    size,rate,duration=("800x450",12,1) if a.rapido else ("1280x720",30,4)
    ff("-f","lavfi","-i",f"color=c=0xf5f1e7:s={size}:r={rate}:d={duration}",
       "-c:v","libx264",a.pasta/"base.mp4")
    # Metas autorais do ensaio. Em um trabalho real, meça a referência entregue.
    metas = [[.095,.174,.82,.67],[.095,.169,.823,.645],[.095,.162,.816,.643],
             [.095,.162,.813,.64],[.095,.162,.813,.64]]
    regra = dict(estado="estimado",exemplos_s=[0,1,2],movimento=dict(
        id="camera-produto", sinais=["volume","rotacao"],
        evidencia="Exercício original de volume e giro com tipografia imóvel.",
        amostras=[[i*.99,caixa] for i,caixa in enumerate(metas)]))
    write(a.pasta/"perfil.json",dict(versao=2,referencia=dict(duracao=4),regras=[regra]))
    write(a.pasta/"plano.json",dict(bruto="base.mp4",perfil="perfil.json",cenas=[
        dict(de=0,ate=duration,motivo="Revelar a profundidade da objetiva.",motion=exemplo())]))


if __name__ == "__main__":
    main()
