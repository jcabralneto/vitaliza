"""Contratos de decisão e contexto; testes não aprovam o conteúdo pelo grupo."""
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
import app_vitaliza as app
import inferencia


class Response:
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self):return json.dumps({'choices':[{'message':{'content':'Que tal experimentar um desafio no seu ritmo?'}}], 'model':'teste','usage':{}}).encode()


class TestContratos(unittest.TestCase):
    def test_perfis_bloqueados_nao_chamam_modelo(self):
        for grupo in ['Controle','Fora do piloto']:
            with patch('inferencia.gerar') as gerar:
                with self.assertRaisesRegex(ValueError,'bloqueado'):app.generate(dict(grupo=grupo),'local')
                gerar.assert_not_called()

    def test_perfil_inexistente(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'perfis.csv';p.write_text('perfil_id,persona,grupo,score,atividades,tempo_assinatura_dias\n', encoding="utf-8")
            with patch.object(app,'PERFIS',p):
                with self.assertRaisesRegex(ValueError,'inexistente'):app.customer('V99999')

    def test_contexto_vai_ao_prompt_e_muda_com_o_perfil(self):
        chamadas=[]
        def fake(req,timeout):chamadas.append(json.loads(req.data));return Response()
        primeiro=dict(persona='Novatos',grupo='Convite',score='0.22',atividades='4',tempo_assinatura_dias='27')
        segundo={**primeiro,'score':'0.44','atividades':'0','tempo_assinatura_dias':'120'}
        with patch('inferencia.urlopen',side_effect=fake):
            inferencia.gerar(primeiro);inferencia.gerar(segundo)
        a=chamadas[0]['messages'][-1]['content'];b=chamadas[1]['messages'][-1]['content']
        self.assertNotEqual(a,b)
        self.assertIn('"score_expiracao_60d": 0.22',a)
        self.assertIn('"atividades_mes_fechado": 4',a)
        self.assertIn('não tratar como recém-chegado',b)

    def test_rejeita_texto_que_expoe_score(self):
        class Bad(Response):
            def read(self):return json.dumps({'choices':[{'message':{'content':'Seu score é 22, quer um desafio?'}}],'model':'teste'}).encode()
        with patch('inferencia.urlopen',return_value=Bad()):
            with self.assertRaisesRegex(ValueError,'revisão editorial'):
                inferencia.gerar(dict(persona='Novatos',grupo='Convite',score='0.22',atividades='4',tempo_assinatura_dias='27'))


class TestDemonstracaoSintetica(unittest.TestCase):
    def test_perfis_passam_pelo_modelo_e_cobrem_os_cinco_grupos(self):
        from demo_sintetica import consultar

        esperados = {
            "D00001": "Renovação desligada, vence em breve",
            "D00002": "Renovação desligada, vence depois",
            "D00003": "Não acordar",
            "D00004": "Renovação ligada, em risco",
            "D00005": "Demais",
        }
        with patch.object(app, "DEMO_SINTETICA", True):
            perfis = {codigo: app.customer(codigo) for codigo in esperados}
            self.assertEqual({codigo: perfil["grupo"] for codigo, perfil in perfis.items()}, esperados)
            self.assertGreater(perfis["D00004"]["score"], perfis["D00005"]["score"])
            # Mudar a probabilidade emitida pelo modelo muda a decisão, sem editar o perfil.
            with patch("demo_sintetica.pontuar_logistica", return_value=[0.01]) as pontuar:
                self.assertEqual(consultar("D00004")["grupo"], "Demais")
                pontuar.assert_called_once()
            with self.assertRaisesRegex(ValueError, "inexistente"):
                app.customer("V00060")

    def test_so_desafio_pode_usar_a_api(self):
        with patch.object(app, "DEMO_SINTETICA", True), patch("inferencia.urlopen") as abrir:
            abrir.return_value = Response()
            for codigo in ("D00001", "D00002", "D00003", "D00005"):
                with self.subTest(codigo=codigo), self.assertRaisesRegex(ValueError, "bloqueado"):
                    app.generate(app.customer(codigo), "local")
            abrir.assert_not_called()
            resposta = app.generate(app.customer("D00004"), "local")
            self.assertEqual(resposta["mensagem"], "Que tal experimentar um desafio no seu ritmo?")
            abrir.assert_called_once()
            briefing = json.loads(abrir.call_args.args[0].data)["messages"][-1]["content"]
            self.assertIn('"grupo_de_risco": "Renovação ligada, em risco"', briefing)
            self.assertNotIn("D00004", briefing)
            self.assertNotIn("user_id", briefing)


if __name__=='__main__':unittest.main()
