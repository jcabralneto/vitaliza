"""Inferência em português para a demonstração da Vitaliza via API local."""
import json
import os
import re
from urllib.request import Request, urlopen


def gerar(cliente, *, simulacao=False):
    porta = int(os.environ.get("VITALIZA_PORTA_LLM", "51387"))
    from ofertas import INSTRUCOES, oferta_do_perfil
    oferta = oferta_do_perfil(cliente)
    if oferta is None:
        raise ValueError("Perfil fora do envio.")
    sistema = ("Você escreve um rascunho de notificação do aplicativo Vitaliza, para revisão humana. "
               "Escreva em português brasileiro, uma pergunta curta e gentil, de até 180 caracteres. "
               "Adapte o convite ao comportamento observado, sem afirmar necessidades ou motivações não medidas. "
               "Não revele score, risco, cancelamento, dados financeiros ou dados pessoais. "
               "Use somente a oferta indicada. Não prometa resultados. Retorne só o texto final.")
    exemplos = [
        ("user", "Oferta: aula de dança. Redija o convite."),
        ("assistant", "Que tal experimentar uma aula de dança no seu ritmo?"),
        ("user", "Oferta: plano de caminhada. Redija o convite."),
        ("assistant", "Quer experimentar um plano de caminhada que caiba na sua semana?"),
    ]
    dias = int(float(cliente['tempo_assinatura_dias']))
    fase = "primeiros 90 dias de assinatura" if dias < 90 else "assinatura com pelo menos 90 dias; não tratar como recém-chegado"
    contexto = {"persona_chave_herdada": cliente['persona'],
                "score_expiracao_60d": float(cliente['score']),
                "atividades_mes_fechado": int(float(cliente['atividades'])),
                "tempo_assinatura_dias": dias, "fase_observada": fase}
    contexto["grupo_de_risco"] = cliente["grupo"]
    entrada = ("Contexto estruturado para orientar o texto (não reproduzir score ou números): "
               + json.dumps(contexto, ensure_ascii=False)
               + ". " + INSTRUCOES[oferta])
    mensagens = [{"role": papel, "content": texto} for papel, texto in
                 [("system", sistema), *exemplos, ("user", entrada)]]
    endpoint_openai = "https://api.openai.com/v1/chat/completions"
    endpoint = os.environ.get("VITALIZA_LLM_URL")
    if endpoint is None:
        endpoint = endpoint_openai if os.getenv("OPENAI_API_KEY") else f"http://127.0.0.1:{porta}/v1/chat/completions"
    modelo_padrao = "gpt-4o-mini" if endpoint == endpoint_openai else "vitaliza-qwen"
    corpo = dict(model=os.environ.get("VITALIZA_LLM_MODELO", modelo_padrao), messages=mensagens, temperature=0, seed=11, max_tokens=70)
    headers = {"Content-Type": "application/json"}
    chave = os.environ.get("VITALIZA_LLM_API_KEY")
    if endpoint == endpoint_openai:
        chave = chave or os.environ.get("OPENAI_API_KEY")
        if not chave:
            raise ValueError("Configure a chave da OpenAI no ambiente local.")
    if chave:
        headers["Authorization"] = f"Bearer {chave}"
    req = Request(endpoint,
                  data=json.dumps(corpo).encode(), headers=headers)
    with urlopen(req, timeout=45) as resposta:
        dados = json.load(resposta)
    texto = dados["choices"][0]["message"]["content"].strip().strip('"“”').strip()
    normalizado = texto.casefold()
    termos = {"desafio": ("desafio",), "pausa": ("pausa", "sessenta dias"),
              "atendimento": ("um mês grátis", "relig", "renovação"), "push": ("app",)}
    proibidos = ["desconto", "cupom", "garantid", "cancelamento", "score", "risco", "churn"]
    for outra, palavra in (("desafio", "desafio"), ("pausa", "pausa"), ("atendimento", "grátis")):
        if oferta != outra:
            proibidos.append(palavra)
    if (len(texto) > 180 or texto.count("?") != 1 or not texto.endswith("?")
            or re.search(r"\d", normalizado)
            or any(palavra in normalizado for palavra in proibidos)
            or not all(termo in normalizado for termo in termos[oferta])):
        raise ValueError("O texto gerado requer revisão editorial.")
    return {"cliente": cliente, "mensagem": texto, "briefing": sistema + "\n\n" + entrada,
            "origem": "API de inferência configurada localmente",
            "modelo": dados["model"], "uso": dados.get("usage", {}), "prompt_completo": mensagens}
