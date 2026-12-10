# Vitaliza - V2 para revisão do grupo

Revisão de 10/12/2026, solicitada por John e preparada com Codex. **Não aprovada pelo grupo nem pronta para submissão sem resolver as confirmações.** A pasta `Entrega_S10_V1`, o ZIP anterior e as fontes V1 permanecem preservados.

## Por onde começar

1. Abra `Board_Vitaliza.html` ou `Board_Vitaliza.pdf`: seis slides, com fatos e propostas identificados. Setas navegam; N mostra as notas.
2. Leia `PENDENCIAS_E_CONFIRMACOES.md`: referência do case, orçamento, nomes, elegibilidade, threshold, custos e revisão humana.
3. Consulte `anexos/Autoria_e_evidencias.pdf` para a ponte entre exploração, segmentos, modelo, campanha e recomendação.
4. Use os anexos A e B para registrar decisões e revisões reais. As operações técnicas já descritas não substituem esse processo.
5. `Mensagem_WhatsApp_grupo.txt` é um rascunho para John revisar e enviar; nenhum envio foi realizado.

## O que mudou

- Exploração numérica e categórica anterior ao ajuste do K-Means, com ausências, quantis, extremos e correlações; tabelas e histogramas em `anexos/exploracao/`.
- Descrição dos segmentos por comportamento, com chaves históricas mantidas e nomes descritivos apenas propostos. Vídeo não comprova treino em casa; pouca atividade não comprova ser sleeping dog.
- Destacados os elegíveis com pelo menos 90 dias de assinatura, sem alterar silenciosamente coorte, sorteio ou ROI.
- Briefing do gerador inclui persona, score, atividades e tempo de assinatura, sem permitir que score ou dados sensíveis apareçam no texto.
- Código da preparação e clusterização incluído no pacote para eliminar a dependência oculta do repositório local.
- Divergência entre enunciado e roteiro v2 exposta. A base de 14.753 não foi escalada nem declarada amostra de 27.901.

## Reproduzir a partir dos originais

Os dados individuais do curso não são enviados ao Git público. Tenha acesso autorizado aos 12 arquivos do data room. A pasta pode se chamar `Exhibits` ou `dados/brutos`; passe o caminho explicitamente. Não é necessário copiar uma base processada de outra sessão.

Na pasta `tecnologia`, crie um ambiente separado e instale `requirements.txt`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python reproduzir.py --originais /caminho/autorizado/Exhibits
```

Use Python 3.14 para reproduzir o ambiente desta revisão. O programa valida os arquivos, usa uma pasta temporária para intermediários e confere hashes dos originais. A reprodução completa refaz preparação, exploração, varredura k=2 a 8 com 20 reamostras, k=4, integração financeira e modelo/campanha. Nenhum original é alterado. O tempo depende do computador.

`Exploracao_e_segmentacao.ipynb` organiza preparação → exploração → agrupamento; `Analise_Vitaliza.ipynb` organiza previsão → experimento → sensibilidade econômica. Os notebooks não fabricam saídas quando um cálculo não foi executado. O script `reproduzir.py` é a entrada única da reprodução completa.

## Aplicativo e dados locais

`tecnologia/App_Vitaliza.html` permite consultar os perfis pseudonimizados da simulação. Controle e pessoas fora do piloto permanecem bloqueados. Todo texto é rascunho; não há envio de mensagens. A regra de elegibilidade é a da V1, sujeita à decisão do grupo.

Para geração ao vivo num Mac Apple Silicon, use `tecnologia/Abrir_no_Mac.command`. O serviço baixa modelo e runtime públicos no primeiro uso, verifica integridade e gera pela API local. O registro de execução informa separadamente se o briefing da V2 foi testado com o modelo real ou apenas por teste controlado. O exemplo da V1 fica em `tecnologia/historico`, identificado como histórico.

`mapeamento_ids_RESTRITO.csv` permite conferir os IDs originais localmente. Ele não acompanha o Git público nem o ZIP de revisão. A conferência de três exemplos pode ser compartilhada apenas no ambiente autorizado do grupo.

## Finanças e escopo

`anexos/ROI_Vitaliza.xlsx` foi preservado da V1, sem alteração de fórmulas ou premissas. Cobre a coorte demonstrativa, não o custo total de engenharia, infraestrutura ou o plano de R$ 600 mil do roteiro v2. Não foi feita conversão entre as duas referências.

O custo de R$ 411,04, o saldo central de -R$ 307,67 e o ganho de equilíbrio de 1,19 p.p. dependem de hipóteses herdadas. O efeito de agosto na campanha geral não foi demonstrado na nova coorte. O sorteio é demonstrativo; não houve execução operacional.

## Proveniência

Preparação: John; clusterização: Leonardo; personas históricas: Kiril com Claude; qualidade da S5: Claudinne. Código de clusterização recuperado da revisão `24bb9f604a985a2547f398190322b0282d9cff10` do repositório coletivo, com adaptação do diretório de trabalho. Alterações técnicas V2: Codex por solicitação de John. Não se atribuiu aceite aos colegas.

Os links de revisão da S5, o manifesto técnico e as pendências distinguem o que foi automatizado do que ainda precisa de confirmação humana. Nenhuma integração Git desta revisão equivale a aprovação autoral do grupo.
