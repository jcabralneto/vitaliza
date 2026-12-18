"""Pontuação local do modelo de renovação a partir dos artefatos da S10."""
import json
from math import isfinite
from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from modelo_renovacao_s10 import FEATURES_RENOVACAO, pontuar_logistica  # noqa: E402


class DadosModeloInvalidos(ValueError):
    """Os insumos locais do modelo estão ausentes ou precisam ser regenerados."""


def prever(perfil, caminho_modelo):
    try:
        with caminho_modelo.open(encoding="utf-8") as arquivo:
            modelo = json.load(arquivo)
        coeficientes = modelo["coeficientes"]
        pesos = [float(coeficientes[nome]) for nome in ("intercepto", *FEATURES_RENOVACAO)]
        limiar = float(modelo["logistica_renovacao"]["limiar"])
        # O CSV grava os indicadores como zero ou um, na mesma escala usada no treino.
        variaveis = {nome: float(perfil[nome]) for nome in FEATURES_RENOVACAO}
        if not 0 <= limiar <= 1 or not all(map(isfinite, [*pesos, *variaveis.values()])):
            raise ValueError("Parâmetros ou variáveis fora do domínio.")
        score = float(pontuar_logistica(pd.DataFrame([variaveis]), FEATURES_RENOVACAO, pesos)[0])
    except (OSError, KeyError, TypeError, ValueError) as erro:
        raise DadosModeloInvalidos("Dados do modelo indisponíveis. Execute a reprodução S10.") from erro
    return score, score >= limiar
