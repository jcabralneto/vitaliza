# Evidências da revisão V2

10/12/2026. Preparado com Codex por solicitação de John. Propostas ainda sem aprovação do grupo. Referência do case e escopo financeiro dependem de confirmação do professor.

## 1. O que mudou após a devolutiva

A V1 começava a leitura dos segmentos por risco e contribuição. A V2 descreve o uso, incorpora a exploração anterior ao agrupamento e mantém churn como desdobramento. A justificativa da mudança é a devolutiva fornecida por John; não se inventou autoavaliação ou fala de integrante.

O executivo mantém seis slides, como pede o roteiro da final. As tabelas detalhadas saem da apresentação e ficam nos anexos. A V1, o ZIP anterior e as fontes V1 foram preservados por comparação de hashes.

## 2. Fontes, população e referência pendente

Originais do curso e enunciado local sustentam 14.753 pagantes no corte. O roteiro Board Deck v2 cita 27.901, CAC de R$ 142 e orçamento de R$ 600 mil; o enunciado local usa CAC de R$ 118. Não se demonstrou que nossa carteira seja uma amostra aleatória da população do roteiro. Nenhuma regra foi alterada apenas para forçar concordância. Pendências P01/P02.

Em setembro, 714 de 14.319 pagantes iniciais expiraram: 4,99%. O valor associado à última cobrança líquida equivalente dessas saídas foi R$ 20.797,77/mês. Isso não é LTV nem perda futura garantida. O fechamento de 14.753 tem outro instante e não é o denominador do churn do mês.

## 3. Exploração e segmentos

Exploracao_e_segmentacao.md explica as escolhas; o notebook homônimo documenta a sequência. Foram reexecutados tratamento, exploração, varredura e agrupamento. Quatro partições e contagens coincidem com a S5; silhueta baixa permanece uma limitação. Rótulos descritivos são propostas, não aprovação autoral de Kiril ou colegas.

| Persona histórica | Pessoas | Em alerta | Score médio 60d | Contrib./mês |
| --- | --- | --- | --- | --- |
| Adormecidos | 2.783 | 736 | 13,8% | R$ 18,56 |
| Novatos | 2.862 | 736 | 12,2% | R$ 25,65 |
| Rotina em casa | 4.315 | 873 | 11,3% | R$ 24,14 |
| Rua e ritmo | 4.793 | 809 | 9,9% | R$ 23,85 |

Score médio é previsão em 60 dias, não churn observado da persona. A segmentação de sobreviventes em setembro não autoriza calcular seu churn passado diretamente. Se o roteiro exigir esse desfecho por segmento, é necessário reconstruir perfis em cortes anteriores e observar saída depois de cada corte.

## 4. Modelo, threshold e público

Regressão logística binária com plano, canal, tempo de assinatura, atividades do mês fechado e aproximação de aniversário anual. Treino: 84.633 observações assinante-corte, em sete cortes de março/2025 a março/2026. Threshold: 20,67%, percentil 80 da validação de maio. Teste em agosto: 971 das 1469 saídas entre 3112 alertas; precisão 31,2%, recall 66,1%, AUC 0,872.

O threshold é herdado; não foi otimizado por lucro nem apresentado como deliberação em aula. A frase de 24/11 e a calibração de 26/11 não foram localizadas. Precisam de fonte real do grupo.

O recorte herdado contém 736 pessoas da persona Novatos acima do score. Dessas, 75 têm pelo menos 90 dias de assinatura; 661 têm menos de 90. A V2 não altera silenciosamente a regra para manter os mesmos resultados. Filtro de onboarding requer decisão, reexecução e atualização conjunta de ROI e exemplos. P04/P05.

Não se demonstraram aqui calibração da probabilidade individual, comparação com árvores/ensembles ou ganho de texto/imagem. Esses requisitos técnicos devem ser conciliados com o escopo final confirmado; não foram marcados como concluídos.

## 5. Experimento e finanças

A campanha original sorteou 14.120 pessoas. A análise mantém a alocação original, sem filtrar clique, abertura ou sobrevivência em setembro. No controle: 195/3.579 expirações em 30 dias. No desafio: 181/3.515. Ganho pontual de 0,30 p.p., com intervalo exploratório de -0,74 a 1,34 p.p. Esse efeito não foi medido especificamente na nova coorte.

A conta herdada é de 368 tratados: R$ 400 de preparação/revisão mais R$ 0,01 e-mail e R$ 0,02 IA por pessoa. Custo R$ 411,04. Contribuição mensal média dos elegíveis: R$ 31,30. Três meses adicionais são hipótese. Saldo central -R$ 307,67 e ROI -74,9%; ganho de equilíbrio 1,19 p.p. Receita após taxas e contribuição após servir são medidas diferentes.

ROI_Vitaliza.xlsx foi copiado sem mudar bytes, fórmulas ou premissas. Cobre só a coorte incremental, sem plano completo de engenharia/infraestrutura. Não prova o retorno de R$ 600 mil. A escolha de um piloto de aprendizado e seus custos dependem do grupo; P02/P06.

Com 368 pessoas em cada braço e taxa próxima à do controle de agosto, a meia largura normal aproximada do intervalo de 95% para uma diferença perto de zero é 3,28 p.p. É ilustração da imprecisão, não cálculo formal de poder. O grupo precisa definir efeito mínimo, amostra e regra de decisão; resultado inconclusivo não prova ausência de benefício.

## 6. Briefing e exemplos do aplicativo

O servidor verifica elegibilidade antes de gerar. O prompt V2 recebe persona, score, atividades do mês e dias de assinatura. Perfis com 90 dias ou mais não devem ser tratados automaticamente como recém-chegados. Score é contexto interno e não deve aparecer na mensagem. O texto não pode inventar causa, localização, gratuidade ou resultado garantido.

Inferência real com o briefing V2: Então, você gostaria de experimentar um desafio guiado de treino? Modelo: vitaliza-qwen. A geração foi executada localmente; revisão editorial humana pendente.

V00060 é exemplo de convite, V00047 de controle e V00001 de fora do piloto. Os IDs de demonstração podem ser conferidos localmente no mapeamento restrito. O arquivo completo não acompanha o Git público nem o ZIP; o grupo pode conferir três correspondências no ambiente autorizado. O sorteio é demonstrativo, sem envio.

## 7. Autoria, revisão e decisões

Preparação e finanças S5: John. Clusterização: Leonardo. Personas históricas: Kiril com Claude. Qualidade S5: Claudinne. Revisão técnica V2: Codex a pedido de John. Evidências de colaboração da S5 incluem PRs 5, 6, 7 e 9 no repositório coletivo; o PR 7 recebeu aprovação de Leonardo. Isso não comprova revisão da V2 por todos.

O Anexo A distingue operações técnicas e decisões a deliberar. O Anexo B registra usos conhecidos da IA, mudanças e campos para conferência humana. Nem teste automatizado nem merge técnico substituem esse aceite. Não se preencheram falas, defensores ou aprovações inexistentes.

## 8. Rastreabilidade das afirmações

| Afirmação | Fonte de reprodução |
| --- | --- |
| Ausências, extremos e correlações | Exploracao_e_segmentacao.ipynb, etapas 1/2; exploracao/*.csv |
| Contagens e perfil de uso | Exploracao_e_segmentacao.ipynb, etapa 3; personas_comportamento.csv |
| Threshold, precisão, recall e AUC | Analise_Vitaliza.ipynb, etapas 2/3; resultados.json |
| Experimento de agosto | Analise_Vitaliza.ipynb, etapa 4; resultados.json/campanha |
| 75 elegíveis com 90 dias ou mais | Analise_Vitaliza.ipynb, etapas 3/5; resultados.json |
| Valor associado às saídas de setembro | Analise_Vitaliza.ipynb, etapa 5; liquido_perdido_set |
| Custo, saldo e equilíbrio | ROI_Vitaliza.xlsx: Premissas B16/B18, Cenarios C7/C8 |
| Personalização do briefing | tecnologia/inferencia.py e mensagem_gerada.json, se presente |

## 9. Entropia editorial antes da entrega

Revisão qualitativa, sem nota estatística artificial. Dispersão: um ponto de entrada em LEIA_ME e um registro canônico de pendências. Redundância: números repetidos em slide e anexo servem à leitura independente; não contam como novas evidências. Ambiguidade: score versus churn, vídeo versus local, novato versus tempo individual e orçamento do piloto versus plano completo foram separados. Hierarquia: comportamento antes de risco e valor. Autoridade: fatos, hipóteses e propostas identificados; nenhum aceite coletivo foi fabricado. Legibilidade dos PDFs e consistência dos arquivos devem constar do registro de validação.
