# Exploração dos assinantes antes de agrupar

Revisão técnica V2 de 10/12/2026; validação humana do grupo pendente. População: 14.753 pagantes em 30/09/2026, conforme os originais disponíveis. Não se demonstrou equivalência com a amostra de 4.000 ou a população de 27.901 citadas pelo roteiro v2.

## 1. O que foi lido antes do K-Means

A exploração foi executada depois da preparação e antes do ajuste. Para as candidatas numéricas e as dimensões corrigidas por exposição, foram calculados nulos, zeros, distintos, mínimo, p1, p25, mediana, p75, p99, máximo e média. São 30 descrições numéricas, com origem identificada para distinguir candidatas e dimensões derivadas.

Categorias de plano, canal, nível declarado e dias planejados estão em categorias_assinantes.csv, com denominador e categoria não informada. Histogramas de frequência, recência, vídeo e tempo de assinatura estão em Exploracao_visual.html. Caudas inteiras aparecem nas estatísticas; os extremos não foram excluídos da população.

## 2. Ausências e exposição mudam a interpretação

| Achado | Pessoas | Consequência |
| --- | --- | --- |
| Sem treino em 90 dias | 759 | Intensidade e proporção de vídeo são indefinidas; não viram comportamento zero |
| Sem treino observado em 2026 | 177 | Recência é censurada; 273 dias é limite inferior para o algoritmo |
| Cadastro com exposição menor que 90 dias | 2784 | Frequência é dias ativos / min(90, dias de cadastro + 1) |
| Janela de tendência incompleta | 1938 | Variação neutralizada no algoritmo; não interpretar crescimento artificial |

A matriz Spearman das candidatas identifica 15 pares com correlação absoluta de pelo menos 0,80. O arquivo redundancias.csv mostra os pares. A exploração sustenta a redução do peso repetido de volume, sem afirmar que correlação prove causalidade.

## 3. Uma dimensão por conceito

| Conceito | Variável e tratamento |
| --- | --- |
| Frequência | Taxa de dias ativos, corrigida pela exposição |
| Intensidade | Minutos por treino; mediana para ausência estrutural, depois log1p |
| Recência | Dias desde último treino; limite inferior para ausência, depois log1p |
| Tendência | Treinos 30 dias menos 30 dias anteriores; neutra se janela incompleta |
| Modalidade | Proporção de vídeo; mediana para ausência estrutural |
| Produção social | Posts por 90 dias de exposição; log1p |
| Rede | Seguidores no corte; log1p |
| Relacionamento | Tempo de assinatura; log1p |

Após isso, corte nos percentis 1 e 99 e padronização. tratamentos.csv registra regras e quantidades. As distribuições da exploração antecedem essas transformações. Plano, canal, receita e renovação não entram na distância; descrevem os grupos depois. Nível e dias planejados são declarados no cadastro, não comportamento observado.

## 4. O que a reexecução mostrou

Os quatro grupos têm 2.783, 4.315, 4.793 e 2.862 pessoas, preservando todos os pagantes. A varredura k=2 a 8 usou a sequência aleatória do código de Leonardo e 20 reamostras. Para k=4: silhueta 0,169, ARI médio 0,990 e mínimo 0,984. A estabilidade é de reamostragem; não demonstra estabilidade ao longo do tempo. A baixa silhueta pede leitura como cortes de um contínuo.

k=4 foi herdado da S5 para manter comparabilidade. A revisão não criou um novo aceite do grupo nem afirma que as personas sejam tipos naturais.

## 5. Como ler os perfis sem inventar pessoas

Baixa atividade: mediana de 2 dias ativos em 90. Predominância de vídeo: mediana de 24 dias ativos e 85,7% de vídeo. Predominância ao ar livre: 26 dias ativos e 19,2% de vídeo. Menor tempo de assinatura: mediana de 38 dias e maior frequência relativa, 32,4% dos dias disponíveis. Os nomes são propostas descritivas; as chaves históricas permanecem.

Vídeo não comprova localização. Menor tempo no centro do grupo não significa que todos sejam recém-chegados. Baixa atividade não comprova efeito negativo de contato. Nenhuma biografia, motivação atual ou causa de churn foi atribuída a pessoas sem evidência.

## 6. Reprodução e autoria

Entradas e ordem: tecnologia/reproduzir.py; etapas do notebook Exploracao_e_segmentacao.ipynb. Estatísticas completas: anexos/exploracao. Preparação original de John e K-Means de Leonardo foram preservados com adaptação de caminhos. Código de origem da clusterização: revisão 24bb9f604a985a2547f398190322b0282d9cff10 do repositório coletivo. Recálculo e organização V2: Codex a pedido de John. Revisão humana das interpretações e nomes permanece pendente.
