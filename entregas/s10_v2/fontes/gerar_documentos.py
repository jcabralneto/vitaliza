"""Documentação V2 derivada de resultados reais, com pendências preservadas."""
from pathlib import Path
from html import escape
import json
import os
import csv
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether

R=Path(os.environ.get('VITALIZA_ENTREGA','Entrega_S10_V2'));A=R/'anexos';T=R/'tecnologia'
d=json.loads((T/'resultados.json').read_text())
e=json.loads((A/'exploracao/segmentacao_resumo.json').read_text())
def br(n,k=2):return f'{n:,.{k}f}'.replace(',','_').replace('.',',').replace('_','.')
def tabela(rows):return '\n'.join('| '+' | '.join(str(v) for v in r)+' |' for r in rows)

docs={}
docs['Exploracao_e_segmentacao.md']=f'''# Exploração dos assinantes antes de agrupar

Revisão técnica V2 de 10/12/2026; validação humana do grupo pendente. População: 14.753 pagantes em 30/09/2026, conforme os originais disponíveis. Não se demonstrou equivalência com a amostra de 4.000 ou a população de 27.901 citadas pelo roteiro v2.

## 1. O que foi lido antes do K-Means

A exploração foi executada depois da preparação e antes do ajuste. Para as candidatas numéricas e as dimensões corrigidas por exposição, foram calculados nulos, zeros, distintos, mínimo, p1, p25, mediana, p75, p99, máximo e média. São {e['exploracao']['variaveis_lidas']} descrições numéricas, com origem identificada para distinguir candidatas e dimensões derivadas.

Categorias de plano, canal, nível declarado e dias planejados estão em categorias_assinantes.csv, com denominador e categoria não informada. Histogramas de frequência, recência, vídeo e tempo de assinatura estão em Exploracao_visual.html. Caudas inteiras aparecem nas estatísticas; os extremos não foram excluídos da população.

## 2. Ausências e exposição mudam a interpretação

{tabela([['Achado','Pessoas','Consequência'],['---','---','---'],['Sem treino em 90 dias',e['exploracao']['sem_treino_90d'],'Intensidade e proporção de vídeo são indefinidas; não viram comportamento zero'],['Sem treino observado em 2026',e['exploracao']['sem_treino_2026'],'Recência é censurada; 273 dias é limite inferior para o algoritmo'],['Cadastro com exposição menor que 90 dias',e['exploracao']['exposicao_menor_90'],'Frequência é dias ativos / min(90, dias de cadastro + 1)'],['Janela de tendência incompleta',e['exploracao']['tendencia_incompleta'],'Variação neutralizada no algoritmo; não interpretar crescimento artificial']])}

A matriz Spearman das candidatas identifica {e['exploracao']['pares_redundantes']} pares com correlação absoluta de pelo menos 0,80. O arquivo redundancias.csv mostra os pares. A exploração sustenta a redução do peso repetido de volume, sem afirmar que correlação prove causalidade.

## 3. Uma dimensão por conceito

{tabela([['Conceito','Variável e tratamento'],['---','---'],['Frequência','Taxa de dias ativos, corrigida pela exposição'],['Intensidade','Minutos por treino; mediana para ausência estrutural, depois log1p'],['Recência','Dias desde último treino; limite inferior para ausência, depois log1p'],['Tendência','Treinos 30 dias menos 30 dias anteriores; neutra se janela incompleta'],['Modalidade','Proporção de vídeo; mediana para ausência estrutural'],['Produção social','Posts por 90 dias de exposição; log1p'],['Rede','Seguidores no corte; log1p'],['Relacionamento','Tempo de assinatura; log1p']])}

Após isso, corte nos percentis 1 e 99 e padronização. tratamentos.csv registra regras e quantidades. As distribuições da exploração antecedem essas transformações. Plano, canal, receita e renovação não entram na distância; descrevem os grupos depois. Nível e dias planejados são declarados no cadastro, não comportamento observado.

## 4. O que a reexecução mostrou

Os quatro grupos têm 2.783, 4.315, 4.793 e 2.862 pessoas, preservando todos os pagantes. A varredura k=2 a 8 usou a sequência aleatória do código de Leonardo e 20 reamostras. Para k=4: silhueta {br(e['k4']['silhueta'],3)}, ARI médio {br(e['k4']['ari_medio'],3)} e mínimo {br(e['k4']['ari_min'],3)}. A estabilidade é de reamostragem; não demonstra estabilidade ao longo do tempo. A baixa silhueta pede leitura como cortes de um contínuo.

k=4 foi herdado da S5 para manter comparabilidade. A revisão não criou um novo aceite do grupo nem afirma que as personas sejam tipos naturais.

## 5. Como ler os perfis sem inventar pessoas

Baixa atividade: mediana de 2 dias ativos em 90. Predominância de vídeo: mediana de 24 dias ativos e 85,7% de vídeo. Predominância ao ar livre: 26 dias ativos e 19,2% de vídeo. Menor tempo de assinatura: mediana de 38 dias e maior frequência relativa, 32,4% dos dias disponíveis. Os nomes são propostas descritivas; as chaves históricas permanecem.

Vídeo não comprova localização. Menor tempo no centro do grupo não significa que todos sejam recém-chegados. Baixa atividade não comprova efeito negativo de contato. Nenhuma biografia, motivação atual ou causa de churn foi atribuída a pessoas sem evidência.

## 6. Reprodução e autoria

Entradas e ordem: tecnologia/reproduzir.py; etapas do notebook Exploracao_e_segmentacao.ipynb. Estatísticas completas: anexos/exploracao. Preparação original de John e K-Means de Leonardo foram preservados com adaptação de caminhos. Código de origem da clusterização: revisão 24bb9f604a985a2547f398190322b0282d9cff10 do repositório coletivo. Recálculo e organização V2: Codex a pedido de John. Revisão humana das interpretações e nomes permanece pendente.
'''

rows=[['Persona histórica','Pessoas','Em alerta','Score médio 60d','Contrib./mês'],['---']*5]
for p in d['personas']:rows.append([p['nome'],br(p['n'],0),br(p['alertas'],0),br(100*p['risco'],1)+'%','R$ '+br(p['contrib'])])
msg=json.loads((T/'mensagem_gerada.json').read_text()) if (T/'mensagem_gerada.json').is_file() else None
docs['Autoria_e_evidencias.md']=f'''# Evidências da revisão V2

10/12/2026. Preparado com Codex por solicitação de John. Propostas ainda sem aprovação do grupo. Referência do case e escopo financeiro dependem de confirmação do professor.

## 1. O que mudou após a devolutiva

A V1 começava a leitura dos segmentos por risco e contribuição. A V2 descreve o uso, incorpora a exploração anterior ao agrupamento e mantém churn como desdobramento. A justificativa da mudança é a devolutiva fornecida por John; não se inventou autoavaliação ou fala de integrante.

O executivo mantém seis slides, como pede o roteiro da final. As tabelas detalhadas saem da apresentação e ficam nos anexos. A V1, o ZIP anterior e as fontes V1 foram preservados por comparação de hashes.

## 2. Fontes, população e referência pendente

Originais do curso e enunciado local sustentam 14.753 pagantes no corte. O roteiro Board Deck v2 cita 27.901, CAC de R$ 142 e orçamento de R$ 600 mil; o enunciado local usa CAC de R$ 118. Não se demonstrou que nossa carteira seja uma amostra aleatória da população do roteiro. Nenhuma regra foi alterada apenas para forçar concordância. Pendências P01/P02.

Em setembro, 714 de 14.319 pagantes iniciais expiraram: 4,99%. O valor associado à última cobrança líquida equivalente dessas saídas foi R$ {br(d['liquido_perdido_set'])}/mês. Isso não é LTV nem perda futura garantida. O fechamento de 14.753 tem outro instante e não é o denominador do churn do mês.

## 3. Exploração e segmentos

Exploracao_e_segmentacao.md explica as escolhas; o notebook homônimo documenta a sequência. Foram reexecutados tratamento, exploração, varredura e agrupamento. Quatro partições e contagens coincidem com a S5; silhueta baixa permanece uma limitação. Rótulos descritivos são propostas, não aprovação autoral de Kiril ou colegas.

{tabela(rows)}

Score médio é previsão em 60 dias, não churn observado da persona. A segmentação de sobreviventes em setembro não autoriza calcular seu churn passado diretamente. Se o roteiro exigir esse desfecho por segmento, é necessário reconstruir perfis em cortes anteriores e observar saída depois de cada corte.

## 4. Modelo, threshold e público

Regressão logística binária com plano, canal, tempo de assinatura, atividades do mês fechado e aproximação de aniversário anual. Treino: {br(d['treino'],0)} observações assinante-corte, em sete cortes de março/2025 a março/2026. Threshold: {br(100*d['corte'])}%, percentil 80 da validação de maio. Teste em agosto: {d['teste']['acertos']} das {d['teste']['saidas']} saídas entre {d['teste']['alertas']} alertas; precisão {br(100*d['teste']['precisao'],1)}%, recall {br(100*d['teste']['recall'],1)}%, AUC {br(d['teste']['auc'],3)}.

O threshold é herdado; não foi otimizado por lucro nem apresentado como deliberação em aula. A frase de 24/11 e a calibração de 26/11 não foram localizadas. Precisam de fonte real do grupo.

O recorte herdado contém {d['elegiveis']} pessoas da persona Novatos acima do score. Dessas, {d['novatos_elegiveis_90_dias_ou_mais']} têm pelo menos 90 dias de assinatura; {d['novatos_elegiveis_menos_90_dias']} têm menos de 90. A V2 não altera silenciosamente a regra para manter os mesmos resultados. Filtro de onboarding requer decisão, reexecução e atualização conjunta de ROI e exemplos. P04/P05.

Não se demonstraram aqui calibração da probabilidade individual, comparação com árvores/ensembles ou ganho de texto/imagem. Esses requisitos técnicos devem ser conciliados com o escopo final confirmado; não foram marcados como concluídos.

## 5. Experimento e finanças

A campanha original sorteou 14.120 pessoas. A análise mantém a alocação original, sem filtrar clique, abertura ou sobrevivência em setembro. No controle: 195/3.579 expirações em 30 dias. No desafio: 181/3.515. Ganho pontual de 0,30 p.p., com intervalo exploratório de -0,74 a 1,34 p.p. Esse efeito não foi medido especificamente na nova coorte.

A conta herdada é de 368 tratados: R$ 400 de preparação/revisão mais R$ 0,01 e-mail e R$ 0,02 IA por pessoa. Custo R$ 411,04. Contribuição mensal média dos elegíveis: R$ {br(d['contrib'])}. Três meses adicionais são hipótese. Saldo central -R$ 307,67 e ROI -74,9%; ganho de equilíbrio 1,19 p.p. Receita após taxas e contribuição após servir são medidas diferentes.

ROI_Vitaliza.xlsx foi copiado sem mudar bytes, fórmulas ou premissas. Cobre só a coorte incremental, sem plano completo de engenharia/infraestrutura. Não prova o retorno de R$ 600 mil. A escolha de um piloto de aprendizado e seus custos dependem do grupo; P02/P06.

Com 368 pessoas em cada braço e taxa próxima à do controle de agosto, a meia largura normal aproximada do intervalo de 95% para uma diferença perto de zero é 3,28 p.p. É ilustração da imprecisão, não cálculo formal de poder. O grupo precisa definir efeito mínimo, amostra e regra de decisão; resultado inconclusivo não prova ausência de benefício.

## 6. Briefing e exemplos do aplicativo

O servidor verifica elegibilidade antes de gerar. O prompt V2 recebe persona, score, atividades do mês e dias de assinatura. Perfis com 90 dias ou mais não devem ser tratados automaticamente como recém-chegados. Score é contexto interno e não deve aparecer na mensagem. O texto não pode inventar causa, localização, gratuidade ou resultado garantido.

{'Inferência real com o briefing V2: '+msg['mensagem']+' Modelo: '+msg['modelo']+'. A geração foi executada localmente; revisão editorial humana pendente.' if msg else 'A geração real do briefing V2 ainda não foi registrada. O histórico da V1 foi separado e não vale como evidência nova.'}

V00060 é exemplo de convite, V00047 de controle e V00001 de fora do piloto. Os IDs de demonstração podem ser conferidos localmente no mapeamento restrito. O arquivo completo não acompanha o Git público nem o ZIP; o grupo pode conferir três correspondências no ambiente autorizado. O sorteio é demonstrativo, sem envio.

## 7. Autoria, revisão e decisões

Preparação e finanças S5: John. Clusterização: Leonardo. Personas históricas: Kiril com Claude. Qualidade S5: Claudinne. Revisão técnica V2: Codex a pedido de John. Evidências de colaboração da S5 incluem PRs 5, 6, 7 e 9 no repositório coletivo; o PR 7 recebeu aprovação de Leonardo. Isso não comprova revisão da V2 por todos.

O Anexo A distingue operações técnicas e decisões a deliberar. O Anexo B registra usos conhecidos da IA, mudanças e campos para conferência humana. Nem teste automatizado nem merge técnico substituem esse aceite. Não se preencheram falas, defensores ou aprovações inexistentes.

## 8. Rastreabilidade das afirmações

{tabela([['Afirmação','Fonte de reprodução'],['---','---'],['Ausências, extremos e correlações','Exploracao_e_segmentacao.ipynb, etapas 1/2; exploracao/*.csv'],['Contagens e perfil de uso','Exploracao_e_segmentacao.ipynb, etapa 3; personas_comportamento.csv'],['Threshold, precisão, recall e AUC','Analise_Vitaliza.ipynb, etapas 2/3; resultados.json'],['Experimento de agosto','Analise_Vitaliza.ipynb, etapa 4; resultados.json/campanha'],['75 elegíveis com 90 dias ou mais','Analise_Vitaliza.ipynb, etapas 3/5; resultados.json'],['Valor associado às saídas de setembro','Analise_Vitaliza.ipynb, etapa 5; liquido_perdido_set'],['Custo, saldo e equilíbrio','ROI_Vitaliza.xlsx: Premissas B16/B18, Cenarios C7/C8'],['Personalização do briefing','tecnologia/inferencia.py e mensagem_gerada.json, se presente']])}

## 9. Entropia editorial antes da entrega

Revisão qualitativa, sem nota estatística artificial. Dispersão: um ponto de entrada em LEIA_ME e um registro canônico de pendências. Redundância: números repetidos em slide e anexo servem à leitura independente; não contam como novas evidências. Ambiguidade: score versus churn, vídeo versus local, novato versus tempo individual e orçamento do piloto versus plano completo foram separados. Hierarquia: comportamento antes de risco e valor. Autoridade: fatos, hipóteses e propostas identificados; nenhum aceite coletivo foi fabricado. Legibilidade dos PDFs e consistência dos arquivos devem constar do registro de validação.
'''

for nome,texto in docs.items():(A/nome).write_text(texto,encoding='utf-8')

styles=getSampleStyleSheet()
styles.add(ParagraphStyle('bodyv2',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=9,textColor=colors.HexColor('#15382f')))
styles.add(ParagraphStyle('cellv2',fontName='Helvetica',fontSize=8,leading=11,spaceAfter=0,textColor=colors.HexColor('#15382f')))
styles['Heading1'].textColor=colors.HexColor('#14684f');styles['Heading2'].textColor=colors.HexColor('#14684f')
styles['Heading2'].keepWithNext=False
def pdf_markdown(path):
    story=[];lines=path.read_text().splitlines();i=0
    while i<len(lines):
        line=lines[i].strip();i+=1
        if not line:continue
        quebras={
            'Anexo_A_Diario_de_decisoes':'## Deliberações do grupo ainda não registradas',
            'Anexo_B_Uso_de_IA_e_revisao_humana':'## Conferência humana a preencher pelos integrantes',
            'Exploracao_e_segmentacao':'## 3. Uma dimensão por conceito',
            'PENDENCIAS_E_CONFIRMACOES':'## O que é fato, hipótese e proposta',
        }
        if line==quebras.get(path.stem):story.append(PageBreak())
        if line.startswith('|'):
            rows=[line]
            while i<len(lines) and lines[i].strip().startswith('|'):rows.append(lines[i].strip());i+=1
            rows=[[v.strip() for v in l.strip('|').split('|')] for l in rows]
            rows=[r for r in rows if not all(set(v)<=set('-: ') for v in r)]
            widths=[(A4[0]-90)/len(rows[0])]*len(rows[0])
            data=[[Paragraph(escape(c).replace('`',''),styles['cellv2']) for c in r] for r in rows]
            tb=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e2ece4')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#b6c9bc')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
            story.extend([tb,Spacer(1,12)]);continue
        if line.startswith('# '):style=styles['Title'];line=line[2:]
        elif line.startswith('## '):style=styles['Heading2'];line=line[3:]
        else:
            para=[line]
            while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','- ')):
                para.append(lines[i].strip());i+=1
            line=' '.join(para);style=styles['bodyv2']
        story.append(Paragraph(escape(line).replace('**','').replace('`',''),style))
    def footer(c,doc):
        c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#46645b'))
        c.drawString(45,27,'V2 em revisão - confirmação humana pendente - 10/12/2026')
        c.drawRightString(A4[0]-45,27,str(doc.page))
    doc=SimpleDocTemplate(str(path.with_suffix('.pdf')),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=42,bottomMargin=45,title=path.stem,author='Revisão técnica solicitada por John; aceite do grupo pendente')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

for path in [A/'Autoria_e_evidencias.md',A/'Exploracao_e_segmentacao.md',A/'Anexo_A_Diario_de_decisoes.md',A/'Anexo_B_Uso_de_IA_e_revisao_humana.md',R/'PENDENCIAS_E_CONFIRMACOES.md']:
    pdf_markdown(path)
