"""Leitura das evidências agregadas usadas na entrega S10."""

import json

import pandas as pd

from levantar_personas_s5 import NOMES, NOMES_DECIDIDOS


def carregar_evidencias(raiz):
    pasta = raiz / "saidas" / "s5" / "retorno_grupos"
    caminho_modelo = raiz / "dados" / "saidas" / "s10" / "modelo_renovacao.json"
    renovacao = json.loads(caminho_modelo.read_text(encoding="utf-8"))["logistica_renovacao"]
    return {
        # Decisão de 16/12 (#50): a AUC de quem ainda renova aparece ao lado da geral.
        "auc_quem_renova": renovacao["renovam"]["auc"],
        "modelo": pd.read_csv(pasta / "modelo_teste.csv", encoding="utf-8").iloc[0],
        "grupos": pd.read_csv(pasta / "grupos.csv", encoding="utf-8", index_col="grupo"),
        "acoes": pd.read_csv(pasta / "retorno_por_acao.csv", encoding="utf-8", index_col="acao"),
        "teto": pd.read_csv(pasta / "teto.csv", encoding="utf-8", index_col="item"),
        "ganhos": pd.read_csv(pasta / "ganhos_agosto.csv", encoding="utf-8"),
    }


ROTULOS_SEGMENTOS = {nome: NOMES_DECIDIDOS[codigo] for codigo, nome in NOMES.items()}
