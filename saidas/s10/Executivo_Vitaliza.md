# Vitaliza — executivo para revisão

Case V1 para revisão conjunta

## Conhecer os assinantes vem primeiro

Os 14.753 pagantes no corte de 30/09/2026 apresentam quatro padrões de uso. A segmentação combina frequência, intensidade, recência, tendência, modalidade, atividade social e tempo de assinatura. Os grupos apoiam hipóteses de serviço; não demonstram motivos pessoais.

| Padrão observado | Pessoas | Evidência central |
|---|---|---|
| Distantes | 2.783 (18,9%) | Mediana de 2 dias ativos em 90 e recência de 36,75 dias |
| Engajados em vídeo | 4.315 (29,2%) | 24 dias ativos/90 e 85,7% de vídeo |
| Engajados ao ar livre | 4.793 (32,5%) | 26 dias ativos/90 e 19,2% de vídeo |
| Recém-chegados | 2.862 (19,4%) | 38 dias de assinatura e frequência relativa de 32,4% |

Os nomes seguem a decisão do grupo. Entre os Recém-chegados, 492 pessoas já têm pelo menos 90 dias de assinatura. Os dados de treino em vídeo registram a modalidade. O local do treino permanece desconhecido.

## O que a exploração acrescentou

A preparação já tratava problemas reais, incluindo 9.383 treinos duplicados. O complemento mostra distribuição, ausências, extremos e relações entre variáveis antes do agrupamento. Frequência é ajustada à janela de cadastro. Há 759 pessoas sem treino em 90 dias e 1.938 com janela insuficiente para comparar tendência.

Os grupos são estáveis nas reamostras (ARI médio 0,990), mas pouco separados (silhueta 0,169). A concordância parcial com Ward (ARI 0,630) reforça que se trata de uma leitura exploratória de comportamentos contínuos. O número de grupos não deve ser defendido apenas por uma métrica.

Fontes: notebook 08; src/clusterizacao_s5.py; anexos/exploracao/personas_comportamento.csv, exploracao_resumo.json, varredura_k.csv e resumo.json.

<!-- pagebreak -->

# Retenção: decisão ainda condicional

## Prever saída não mede efeito de contato

Em setembro, 714 dos 14.319 pagantes iniciais expiraram: churn de 4,99% no mês. As últimas cobranças líquidas mensalizadas associadas somam R$20,8 mil, sem equivaler a perda futura garantida. Renovação desligada é outro indicador.

O modelo com renovação capturou 1.046 de 1.469 saídas em 60 dias com 2.640 alertas no teste de agosto. O limiar da validação temporal é 15,48% e a AUC de teste é 0,9095 no geral e 0,7925 entre quem ainda renova.

## Custo e retorno do piloto

Sem cupom, a rodada custa R$ 4.720,68. O saldo estimado é R$ 1.059,76 com o efeito de 30 dias e R$ 5.020,26 com o efeito de 52 dias. No pior caso de gasto com cupom e mês grátis, o custo chega a R$ 19.067,82 de um teto de R$ 40.000,00.

O atendimento entra como custo enquanto o teste de religação estiver pendente. O resultado do WhatsApp depende de validar o efeito nesse canal. O app prepara rascunhos para revisão humana. A oferta de WhatsApp aguarda definição.

Fontes. Notebook 09 e tabelas agregadas em saidas/s5/retorno_grupos/.
