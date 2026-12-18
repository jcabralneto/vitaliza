"""Ofertas disponíveis para rascunho. Seleção de tratados e disparo ficam fora do app."""
DESAFIO = "Renovação ligada, em risco"
VENCE_BREVE = "Renovação desligada, vence em breve"


def oferta_do_perfil(cliente):
    if cliente["grupo"] == DESAFIO:
        return "desafio"
    if cliente["grupo"] == VENCE_BREVE:
        return {"mensal": "pausa", "anual": "atendimento"}.get(cliente.get("plano"))
    if cliente["grupo"] == "Demais":
        return "push"
    return None


INSTRUCOES = {
    "desafio": "Convide para um desafio de treino no próprio ritmo.",
    "pausa": "Pergunte se quer conhecer a pausa da assinatura por até sessenta dias.",
    "atendimento": "Pergunte se quer saber sobre um mês grátis ao religar a renovação automática.",
    "push": "Faça um convite breve para explorar o app, sem incentivo comercial.",
}
