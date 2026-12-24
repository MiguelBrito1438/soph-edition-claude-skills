"""Testes do contrato editorial, da renderização offline e da correção de registro."""
import sys
import subprocess
import tempfile
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from base import read, write, ff, media
from movimento import validar, regras

SAMPLE = dict(id="produto", sinais=["volume","rotacao"], evidencia="Quina lateral aparece no giro.",
              amostras=[[0,[.36,.25,.28,.5]],[.5,[.36,.25,.28,.5]],[1,[.36,.25,.28,.5]]])
MOVE = dict(de=0, ate=.85, para=dict(ry=0), curva=[.3,0,.2,1])
BOX = dict(tipo="caixa",cor="#b84429",papel="principal",profundidade=.14,arredondar=.04)
SCENE = dict(regra="produto",grupo=dict(ry=-12,movimentos=[MOVE]),elementos=[BOX])


class Guardas(unittest.TestCase):
    def test_sem_volume(self):
        with self.assertRaisesRegex(ValueError,"volume"):
            validar(SCENE,dict(SAMPLE,sinais=[]))

    def test_sem_aderecos(self):
        for chave in ("bloom","neon","particulas","loop","shake","glitch"):
            with self.subTest(chave=chave),self.assertRaisesRegex(ValueError,"não suportados"):
                validar({**SCENE,chave:True},SAMPLE)

    def test_exige_evidencia(self):
        for m in (dict(camera=dict(z=5)),dict(rastro=.7),dict(foco=dict(abertura=.01,distancia=4)),
                  dict(elementos=[dict(BOX,metal=.94)]),dict(elementos=[dict(BOX,sombra=True)]),
                  dict(grupo=dict(movimentos=[dict(MOVE,curva=[.2,0,.2,1.3])]))):
            with self.subTest(config=m),self.assertRaises(ValueError):
                validar({**SCENE,**m},SAMPLE)

    def test_somente_um_foco(self):
        with self.assertRaisesRegex(ValueError,"principal"):
            validar(dict(SCENE,elementos=[BOX,BOX]),SAMPLE)

    def test_sem_animacao_secundaria(self):
        with self.assertRaisesRegex(ValueError,"secundário"):
            validar(dict(SCENE,elementos=[BOX,dict(BOX,papel="apoio",movimentos=[MOVE])]),SAMPLE)

    def test_tempos_de_evidencia(self):
        regra = dict(estado="medido", exemplos_s=[0], movimento=SAMPLE)
        with self.assertRaisesRegex(ValueError,"tempos"):
            regras(dict(referencia=dict(duracao=.4),regras=[regra]))
        with self.assertRaisesRegex(ValueError,"duplicado"):
            regras(dict(referencia=dict(duracao=2),regras=[regra,regra]))


class Render(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        ff("-f","lavfi","-i","color=c=white:s=320x180:r=12:d=2","-c:v","libx264",self.root/"v.mp4")

    def render(self,motion,ref,modo="final",fail=False):
        root=self.root
        write(root/"r.json",dict(referencia=dict(duracao=2),regras=[
            dict(estado="medido",exemplos_s=[0],movimento=ref)]))
        write(root/"p.json",dict(bruto="v.mp4",perfil="r.json",cenas=[
            dict(de=0,ate=1,motivo="Controle",motion=motion,curva_zoom=[1,1.02,1.03])]))
        proc=subprocess.run([sys.executable,str(ROOT/"scripts/editar.py"),str(root/"p.json"),modo],
                            capture_output=True,encoding="utf-8",errors="replace")
        if fail:
            self.assertNotEqual(proc.returncode,0)
            self.assertIn("corrija a composi",proc.stderr)
        else:
            self.assertEqual(proc.returncode,0,proc.stderr)
        dest=root/"entrega"/(modo+"-v1")
        self.assertEqual((dest/"video.mp4").exists(),not fail and modo!="storyboard")
        if not fail and modo!="storyboard":
            self.assertAlmostEqual(media(dest/"video.mp4")["duracao"],1,places=3)
        return read(dest/"motion-001/comparacao.json")

    def test_three_gsap(self):
        rel=self.render(SCENE,SAMPLE)
        self.assertEqual(rel["motor"],"3D")
        self.assertFalse(rel["revisar"])
        folder=self.root/"entrega/final-v1/motion-001"
        self.assertNotEqual((folder/"prova-0.png").read_bytes(),(folder/"prova-2.png").read_bytes())

    def test_storyboard_sem_render_longo(self):
        self.render(SCENE,SAMPLE,"storyboard")
        folder=self.root/"entrega/storyboard-v1"
        self.assertTrue((folder/"tela-0001.jpg").is_file())
        self.assertTrue((folder/"motion-001/camada.png").is_file())
        self.assertFalse((folder/"motion-001/camada.mov").exists())

    def test_referencia_e_resultado(self):
        from comparar_motion import comparar
        self.render(SCENE,SAMPLE,"previa")
        page=comparar(self.root/"v.mp4",self.root/"entrega/previa-v1",self.root/"estudo")
        self.assertTrue(page.is_file())
        self.assertEqual(len(read(page.parent/"indice.json")),3)

    def test_ajuste_2d(self):
        rect=dict(tipo="retangulo",papel="principal",x=.53,y=.5,largura=.28,altura=.5,cor="#222222")
        rel=self.render(dict(regra="produto",elementos=[rect]),dict(SAMPLE,sinais=[]))
        self.assertEqual(rel["motor"],"2D")
        self.assertLess(rel["selecionado"][0]["erro"],rel["antes"][0]["erro"])
        self.assertLess(rel["ajuste"]["x"],-.01)

    def test_paralaxe(self):
        rect=dict(tipo="retangulo",papel="principal",x=.5,y=.5,largura=.28,altura=.5,cor="#222222")
        m=dict(regra="produto",elementos=[rect,dict(rect,papel="apoio",largura=.12,z=1,cor="#ffffff")],
               paralaxe=dict(movimentos=[dict(de=0,ate=1,curva="linear",para=dict(x=.065))]))
        rel=self.render(m,dict(SAMPLE,sinais=["paralaxe"]))
        self.assertEqual(rel["motor"],"2.5D")
        folder=self.root/"entrega/final-v1/motion-001"
        self.assertNotEqual((folder/"prova-0.png").read_bytes(),(folder/"prova-2.png").read_bytes())

    def test_bloqueia_desvio(self):
        m=dict(regra="produto",elementos=[dict(tipo="texto",texto="ABC",altura=.1,papel="principal")])
        rel=self.render(m,dict(SAMPLE,sinais=[]),fail=True)
        self.assertTrue(rel["revisar"])


if __name__=="__main__":
    unittest.main()
