import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import retorno_grupos_s5 as r  # noqa: E402

LIMIAR = 0.5
ALTO = 0.9
BREVE, DEPOIS, NAO_ACORDAR, EM_RISCO, DEMAIS = r.GRUPOS

# Dados sintéticos, sem relação com o data room: cada linha isola uma regra da ordem.
CASOS = [
    # (caso, plano, desligada, anual_perto, atividades, score, grupo esperado)
    ("mensal, desligada, score alto", "mensal", True, False, 5, ALTO, BREVE),
    ("anual, desligada, perto do aniversário", "anual", True, True, 5, 0.1, BREVE),
    ("anual, desligada, longe do aniversário", "anual", True, False, 5, ALTO, DEPOIS),
    ("anual, desligada, sem treino, longe", "anual", True, False, 0, ALTO, DEPOIS),
    ("anual, renova, sem treino, longe, score alto", "anual", False, False, 0, ALTO, NAO_ACORDAR),
    ("anual, renova, sem treino, perto, score alto", "anual", False, True, 0, ALTO, EM_RISCO),
    ("anual, renova, com treino, longe, score alto", "anual", False, False, 5, ALTO, EM_RISCO),
    ("mensal, renova, sem treino, score alto", "mensal", False, False, 0, ALTO, EM_RISCO),
    ("renova, com treino, score igual ao limiar", "mensal", False, False, 5, LIMIAR, EM_RISCO),
    ("renova, com treino, score abaixo do limiar", "mensal", False, False, 5, 0.49, DEMAIS),
]


def quadro():
    f = pd.DataFrame(CASOS, columns=["caso", "plano", "desligada", "anual_perto", "atividades", "score", "esperado"])
    f["mensal"] = f.plano == "mensal"
    return f


class OrdemDasRegrasTest(unittest.TestCase):
    def setUp(self):
        self.f = r.classificar(quadro(), lambda f: f["score"], LIMIAR)

    def test_cada_caso_cai_no_grupo_esperado(self):
        for _, linha in self.f.iterrows():
            with self.subTest(caso=linha.caso):
                self.assertEqual(linha.grupo, linha.esperado)

    def test_cobre_os_cinco_grupos(self):
        self.assertEqual(set(self.f.grupo), set(r.GRUPOS))


if __name__ == "__main__":
    unittest.main()
