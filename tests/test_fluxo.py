"""Teste integrado com vídeo de controle local, sem baixar mídia ou modelos."""
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from base import ff, media, read, write
from perfil import compile_profile, EIXOS


class TestFluxo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.path = p = Path(cls.temp.name)
        cls.video = p/"teste.mp4"
        ff("-f", "lavfi", "-i", "color=red:s=160x90:r=24:d=1",
           "-f", "lavfi", "-i", "color=blue:s=160x90:r=24:d=1",
           "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0", "-c:v", "libx264", cls.video)
        cls.study = p/"estudo"/"referencia-v1"
        cls.call("analisar", cls.video, p)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @staticmethod
    def call(script, *args):
        subprocess.run([sys.executable, str(ROOT/"scripts"/(script+".py")), *map(str, args)],
                       check=True, stdout=subprocess.DEVNULL)

    def test_mix_e_silencio(self):
        p = self.path/"audio"
        p.mkdir()
        shutil.copyfile(self.video, p/"teste.mp4")
        ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "2", p/"silencio.wav")
        write(p/"sons.json", dict(duracao=2, eventos=[
            dict(pista="ambiente", arquivo="silencio.wav", evento=0),
            dict(pista="voz", arquivo="silencio.wav", evento=.1, marco=.3)]))
        self.call("mixar", p/"sons.json")
        mix = p/"entrega/som-v1"
        self.assertIsNone(read(mix/"niveis.json")["LUFS_I"])
        self.assertTrue((mix/"voz.wav").is_file())
        write(p/"mix.json", dict(bruto="teste.mp4", mix="entrega/som-v1/soma.wav",
                                 cenas=[dict(de=0, ate=2, motivo="Controle")]))
        self.call("editar", p/"mix.json", "final")
        final = p/"entrega/final-v1/video.mp4"
        self.assertEqual(media(final)["duracao_audio"], 2.)
        from conferir import audit
        self.assertIn("Silêncio ou nível integrado indisponível", audit(final, None)["avisos"])

    def test_corte(self):
        self.assertEqual(read(self.study/"medidas.json")["visual"]["quadros"], 48)
        self.assertEqual([c["s"] for c in read(self.study/"candidatos.json")], [1.0])

    def test_perfil(self):
        notes = dict(segmentos=[dict(de=0, ate=1, tipo="grafico", corte=False, funcao="A"),
                                dict(de=1, ate=2, tipo="tela", corte=True, funcao="B")],
                     regras=[dict(eixo=e, estado="incerto", exemplos_s=[], quando="teste",
                                  acao="conferir", excecao="sem material") for e in EIXOS])
        profile = compile_profile(self.study, notes)
        self.assertEqual(profile["cortes_por_minuto"], 30)
        self.assertEqual(profile["total"]["percentual"]["tela"], 50)
        notes["segmentos"][1]["de"] = 1.05
        with self.assertRaises(ValueError):
            compile_profile(self.study, notes)

    def test_edicao(self):
        p = self.path
        plan = p/"plano.json"
        write(plan, dict(bruto="teste.mp4", cenas=[
            dict(de=0, ate=.75, motivo="Abrir <A>", zoom=[1, 1.12]),
            dict(de=1, ate=2, motivo="Terminar")]))
        self.call("editar", plan, "storyboard")
        html = (p/"entrega/storyboard-v1/index.html").read_text(encoding="utf-8")
        self.assertIn("&lt;A&gt;", html)
        self.assertEqual(html.count("<article>"), 2)
        self.call("editar", plan, "previa", "--inicio", .25)
        self.assertAlmostEqual(media(p/"entrega/previa-v1/video.mp4")["duracao"], 1.5, places=2)
        self.call("editar", plan, "final")
        final = p/"entrega/final-v1/video.mp4"
        self.assertAlmostEqual(media(final)["duracao"], 1.75, places=2)
        self.call("conferir", final)

    @unittest.skipUnless(shutil.which("yt-dlp"), "yt-dlp opcional")
    def test_url_local(self):
        handler = functools.partial(SimpleHTTPRequestHandler, directory=str(self.path))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                self.call("analisar", f"http://127.0.0.1:{server.server_port}/teste.mp4",
                          self.path/"web", "--denso", 0)
                info = read(self.path/"web/estudo/referencia-v1/medidas.json")
                self.assertEqual(info["visual"]["quadros"], 48)
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
