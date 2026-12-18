"""Leitura das evidências agregadas usadas na entrega S10."""

import pandas as pd

from levantar_personas_s5 import NOMES, NOMES_DECIDIDOS


def carregar_evidencias(raiz):
    pasta = raiz / "saidas" / "s5" / "retorno_grupos"
    return {
        "modelo": pd.read_csv(pasta / "modelo_teste.csv", encoding="utf-8").iloc[0],
        "grupos": pd.read_csv(pasta / "grupos.csv", encoding="utf-8", index_col="grupo"),
        "acoes": pd.read_csv(pasta / "retorno_por_acao.csv", encoding="utf-8", index_col="acao"),
        "teto": pd.read_csv(pasta / "teto.csv", encoding="utf-8", index_col="item"),
        "ganhos": pd.read_csv(pasta / "ganhos_agosto.csv", encoding="utf-8"),
    }


ROTULOS_SEGMENTOS = {nome: NOMES_DECIDIDOS[codigo] for codigo, nome in NOMES.items()}
