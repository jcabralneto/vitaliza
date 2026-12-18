# Método e evidências — Vitaliza V1

Case V1 para revisão conjunta. O modelo com renovação vem do #59. As tabelas agregadas foram integradas no #51.

## 1. Explorar antes de agrupar

Preparação oficial preservada: exclusão de contas de teste, reconstrução do histórico, normalização de fusos e deduplicação. Os 9.383 treinos duplicados são tratados pela regra existente. Nenhum arquivo bruto foi alterado.

As tabelas de exploração descrevem candidatas e oito dimensões com ausências, zeros, percentis, caudas e correlações. Frequência e posts consideram exposição ao cadastro; ausência de treino não vira automaticamente erro. Há 759 sem treino em 90 dias, 177 sem treino observado em 2026 e 1.938 com tendência incompleta. A taxa de dias ativos é dividida por min(90, dias desde cadastro + 1).

Fontes: notebook 08; src/exploracao_assinantes_s5.py; anexos/exploracao/variaveis_antes_do_kmeans.csv, categorias_assinantes.csv, redundancias.csv e tratamentos.csv. Histogramas completos em Exploracao_visual.html.

## 2. Pessoas e limites dos segmentos

| Segmento | Pessoas | Comportamento observado | Limite de interpretação |
|---|---|---|---|
| Distantes | 2.783 | Mediana de 2 dias ativos/90 e 36,75 dias de recência | Pouco uso não prova rejeição ao contato |
| Engajados em vídeo | 4.315 | 24 dias ativos/90 e 85,7% de vídeo | Vídeo não demonstra localização |
| Engajados ao ar livre | 4.793 | 26 dias ativos/90 e 19,2% de vídeo | Nome não prova motivação |
| Recém-chegados | 2.862 | 38 dias de assinatura e 32,4% de frequência relativa | 492 já têm ao menos 90 dias |

K-Means de Leonardo mantido: oito dimensões, imputação registrada, log, corte p1/p99 e padronização. k=4 combina estabilidade (ARI médio 0,990) e tamanho dos grupos; não maximiza a silhueta. Silhueta 0,169 indica separação fraca. Ward na amostra de 6.000 tem ARI 0,630 contra K-Means: há concordância parcial, não validação de uma verdade única.

Fontes: src/clusterizacao_s5.py; anexos/exploracao/personas_comportamento.csv, varredura_k.csv, centros_padronizados.csv e resumo.json. Gráficos: cotovelo.svg, silhueta.svg e centros.svg.

## 3. Saída como desdobramento

Em setembro, 714 dos 14.319 pagantes iniciais expiraram (4,99%); isso difere de renovação desligada e do churn médio de referência. Última cobrança aprovada anterior à expiração, líquida e mensalizada, soma R$20.797,77: valor associado, não receita futura perdida garantida.

A regressão usa o estado da renovação disponível antes de cada corte. O treino vai de março de 2025 a março de 2026, com validação em maio e teste em agosto de 2026. Uma pessoa pode aparecer em mais de um corte.

O modelo com renovação capturou 1.046 de 1.469 saídas em 60 dias com 2.640 alertas no teste de agosto. O limiar da validação temporal é 15,48% e a AUC de teste é 0,9095 no geral e 0,7925 entre quem ainda renova. A regressão estima a saída. O efeito de cada intervenção precisa de comparação com um grupo de controle.

| Grupo de risco | Pagantes no corte |
|---|---|
| Renovação desligada, vence em breve | 705 |
| Renovação desligada, vence depois | 1.550 |
| Não acordar | 722 |
| Renovação ligada, em risco | 2.071 |
| Demais | 9.705 |

## 4. Retorno por ação

| Ação | Custo esperado | Saldo sem efeito | Saldo com efeito de 30 dias | Saldo com efeito de 52 dias |
|---|---|---|---|---|
| desafio | R$ 446,92 | R$ -446,92 | R$ 2.795,47 | R$ 6.755,96 |
| WhatsApp | R$ 985,90 | R$ -985,90 | R$ 1.552,16 | R$ 1.552,16 |
| atendimento | R$ 3.287,86 | R$ -3.287,86 | R$ -3.287,86 | R$ -3.287,86 |
| total sem o cupom | R$ 4.720,68 | R$ -4.720,68 | R$ 1.059,76 | R$ 5.020,26 |
| cupom, resgate de 10% | R$ 1.086,30 | R$ -1.086,30 | R$ -24,78 | R$ 1.172,32 |
| cupom, resgate de 100% | R$ 10.782,00 | R$ -10.782,00 | R$ -9.720,48 | R$ -8.523,38 |

Os saldos estimam três meses de contribuição após permanência e doze após religação anual. O cenário de WhatsApp usa o efeito observado em e-mail e push, uma hipótese para esse canal. O custo máximo com cupom e mês grátis é R$ 19.067,82, equivalente a 47,67% do teto.

Fontes. Notebook 09, src/modelo_renovacao_s10.py, modelo_teste.csv, grupos.csv, retorno_por_acao.csv e teto.csv em saidas/s5/retorno_grupos/.
