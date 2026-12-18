"""Perfis inventados e regras provisórias para demonstrar a issue #57."""
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from modelo_renovacao_s10 import (  # noqa: E402
    FEATURES_RENOVACAO,
    ajustar_logistica,
    pontuar_logistica,
)

GRUPO_DESAFIO = "Renovação ligada, em risco"
LIMIAR_DEMO = 0.5
CAMPOS = ("mensal", "loja", "tempo_assinatura_dias", "atividades", "anual_perto", "desligada")

# Treino fictício separado dos perfis de demonstração. O último campo é a saída simulada.
TREINO = (
    (True, True, 40, 0, False, True, True),
    (True, False, 180, 1, False, True, True),
    (False, True, 355, 0, True, True, True),
    (False, False, 240, 0, False, True, True),
    (True, True, 70, 0, False, False, True),
    (True, False, 200, 1, False, False, True),
    (False, True, 330, 1, True, False, True),
    (False, True, 260, 0, False, False, False),
    (False, False, 220, 0, False, False, False),
    (True, False, 250, 18, False, False, False),
    (True, True, 160, 22, False, False, False),
    (False, False, 180, 26, False, False, False),
    (False, True, 210, 15, False, False, False),
    (False, False, 340, 24, True, False, False),
)

EXEMPLOS = (
    ("D00001", "Renovação desligada, vence em breve"),
    ("D00002", "Renovação desligada, vence depois"),
    ("D00003", "Não acordar"),
    ("D00004", GRUPO_DESAFIO),
    ("D00005", "Demais"),
)
PERFIS = (
    ("D00001", "Recém-chegados", True, True, 60, 1, False, True),
    ("D00002", "Engajados em vídeo", False, False, 200, 10, False, True),
    ("D00003", "Distantes", False, True, 260, 0, False, False),
    ("D00004", "Distantes", True, False, 85, 0, False, False),
    ("D00005", "Engajados ao ar livre", False, True, 250, 20, False, False),
)


def _variaveis(quadro):
    return quadro.assign(
        idade_log=np.log1p(quadro.tempo_assinatura_dias),
        uso_log=np.log1p(quadro.atividades),
        desligada_mensal=quadro.desligada & quadro.mensal,
        desligada_anual_perto=quadro.desligada & ~quadro.mensal & quadro.anual_perto,
        desligada_anual_longe=quadro.desligada & ~quadro.mensal & ~quadro.anual_perto,
    )


def _grupos_demo(quadro):
    # Espelha a ordem da #54 só para o ensaio. A integração usará o classificador compartilhado.
    return np.select(
        [
            quadro.desligada & (quadro.mensal | quadro.anual_perto),
            quadro.desligada,
            ~quadro.mensal & ~quadro.anual_perto & quadro.atividades.eq(0),
            quadro.score.ge(LIMIAR_DEMO),
        ],
        [rotulo for _, rotulo in EXEMPLOS[:-1]],
        default=EXEMPLOS[-1][1],
    )


@lru_cache(maxsize=1)
def _pesos_demo():
    treino = _variaveis(pd.DataFrame(TREINO, columns=[*CAMPOS, "saiu"]))
    return ajustar_logistica(treino, FEATURES_RENOVACAO)


def consultar(codigo):
    perfil = next((perfil for perfil in PERFIS if perfil[0] == codigo), None)
    if perfil is None:
        raise ValueError("Perfil inexistente.")
    quadro = _variaveis(pd.DataFrame([perfil[2:]], columns=CAMPOS))
    quadro["score"] = pontuar_logistica(quadro, FEATURES_RENOVACAO, _pesos_demo())
    return {
        "persona": perfil[1],
        "grupo": str(_grupos_demo(quadro)[0]),
        "score": float(quadro.score.iloc[0]),
        "atividades": int(quadro.atividades.iloc[0]),
        "tempo_assinatura_dias": int(quadro.tempo_assinatura_dias.iloc[0]),
    }
