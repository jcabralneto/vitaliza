"""Pontuação local do modelo de renovação a partir dos artefatos da S10."""
import json
from math import isfinite
from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from retorno_grupos_s5 import classificar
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
        indicadores = ["mensal", "anual_perto", "desligada_mensal", "desligada_anual_perto", "desligada_anual_longe"]
        if any(variaveis[nome] not in (0, 1) for nome in indicadores):
            raise ValueError("Indicador de renovação inválido.")
        mensal = bool(variaveis["mensal"])
        quadro = pd.DataFrame([{
            "mensal": mensal,
            "plano": "mensal" if mensal else "anual",
            "atividades": int(float(perfil["atividades"])),
            "anual_perto": bool(variaveis["anual_perto"]),
            "desligada": any(variaveis[nome] for nome in indicadores[2:]),
        }])
        grupo = classificar(quadro, lambda _: score, limiar).grupo.iat[0]
    except (OSError, KeyError, TypeError, ValueError) as erro:
        raise DadosModeloInvalidos("Dados do modelo indisponíveis. Execute a reprodução S10.") from erro
    return score, score >= limiar, grupo
