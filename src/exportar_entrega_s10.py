"""Exporta somente evidências agregadas e documentos da proposta S10."""
from pathlib import Path
import html
import json
import re
import shutil
from xml.sax.saxutils import escape
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab
from evidencias_entrega_s10 import NOMES_DECIDIDOS, carregar_evidencias
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'saidas/s10'
ANEXOS=OUT/'anexos'
VERDE=colors.HexColor('#14684f')
for name,file in [('Vera','Vera.ttf'),('VeraBold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/file)))
pdfmetrics.registerFontFamily('Vera',normal='Vera',bold='VeraBold',italic='Vera',boldItalic='VeraBold')
styles=getSampleStyleSheet()
for name in ['Normal','BodyText','Heading1','Heading2','Title']:
    styles[name].fontName='Vera';styles[name].textColor=colors.HexColor('#15382f')
styles['BodyText'].fontSize=9.5;styles['BodyText'].leading=14
styles['Heading1'].fontSize=18;styles['Heading1'].leading=24
styles['Heading2'].fontSize=12;styles['Heading2'].leading=17
styles.add(ParagraphStyle(name='Cell',fontName='Vera',fontSize=7.4,leading=10,textColor=colors.HexColor('#15382f')))

def p(s,style='BodyText'):
    s=escape(s)
    s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    s=s.replace('`','')
    return Paragraph(s,styles[style])

def numero_br(valor, casas=2):
    return f'{valor:,.{casas}f}'.replace(',', '_').replace('.', ',').replace('_', '.')

def markdown_pdf(text,path):
    story=[]; lines=text.splitlines();i=0
    while i<len(lines):
        s=lines[i].strip();i+=1
        if not s:continue
        if s=='<!-- pagebreak -->':story.append(PageBreak());continue
        if s.startswith('|'):
            rows=[s]
            while i<len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip());i+=1
            rows=[r for r in rows if not re.fullmatch(r'[| :\-]+',r)]
            data=[[p(c.strip(),'Cell') for c in r.strip('|').split('|')] for r in rows]
            if not data:continue
            n=len(data[0]); widths=[(A4[0]-84)/n]*n
            t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e1eee3')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#b6c9bc')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
            story.extend([t,Spacer(1,10)]);continue
        if s.startswith('# '):story.append(p(s[2:],'Heading1'))
        elif s.startswith('## '):story.append(p(s[3:],'Heading2'))
        else:story.append(p(s.lstrip('- ')))
    def footer(c,doc):
        c.setFont('Vera',7);c.setFillColor(VERDE)
        c.drawString(42,25,'Vitaliza | Case V1 | Proposta para revisão conjunta')
        c.drawRightString(A4[0]-42,25,str(doc.page))
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=35,bottomMargin=42,title=path.stem,author='John; preparação assistida por Codex; revisão humana pendente').build(story,onFirstPage=footer,onLaterPages=footer)

def line_chart(frame,column,title,path):
    vals=frame[column].astype(float);lo,hi=float(vals.min()),float(vals.max());span=hi-lo or 1
    xs=[65+i*75 for i in range(len(vals))];ys=[235-(v-lo)/span*160 for v in vals]
    body=[f'<text x="45" y="35" font-size="19">{escape(title)}</text>', '<path d="M65 65V235H535" fill="none" stroke="#839b8d"/>']
    body.append('<polyline points="'+' '.join(f'{x},{y:.2f}' for x,y in zip(xs,ys))+'" fill="none" stroke="#14684f" stroke-width="3"/>')
    for x,y,k,v in zip(xs,ys,frame.k,vals):
        body.extend([f'<circle cx="{x}" cy="{y:.2f}" r="4" fill="#14684f"/>',f'<text x="{x}" y="257" text-anchor="middle">k={k}</text>',f'<text x="{x}" y="{y-12:.2f}" text-anchor="middle">{v:.3f}</text>'])
    path.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 610 285" role="img" aria-label="'+escape(title)+'"><rect width="610" height="285" fill="#faf9f0"/><g fill="#15382f" font-family="Arial,sans-serif" font-size="12">'+''.join(body)+'</g></svg>', encoding="utf-8")

def main():
    ANEXOS.mkdir(parents=True,exist_ok=True);dest=ANEXOS/'exploracao';dest.mkdir(exist_ok=True)
    for source in (ROOT/'dados/saidas/s5_exploracao').iterdir():
        if source.suffix in ('.csv','.json','.html','.svg'):shutil.copy2(source,dest/source.name)
    for name in ['perfil_segmentos.csv','varredura_k.csv','centros_padronizados.csv','resumo.json','ponte_linhas.csv']:
        shutil.copy2(ROOT/'dados/saidas/s5_leo'/name,dest/name)
    perfis=pd.read_csv(dest/'perfil_segmentos.csv')
    perfis.insert(1,'persona',perfis.segmento.map(NOMES_DECIDIDOS))
    perfis.to_csv(dest/'personas_comportamento.csv',index=False)
    k=pd.read_csv(dest/'varredura_k.csv')
    line_chart(k,'inercia','Inércia por número de grupos',dest/'cotovelo.svg')
    line_chart(k,'silhueta','Silhueta por número de grupos',dest/'silhueta.svg')
    z=pd.read_csv(dest/'centros_padronizados.csv',index_col=0)
    cells=[]
    for i,(segment,row) in enumerate(z.iterrows()):
        cells.append(f'<text x="14" y="{85+i*45}">Grupo {segment}</text>')
        for j,(name,value) in enumerate(row.items()):
            shade='#b2d9c2' if value>=0 else '#edcf9f'
            cells.append(f'<rect x="{115+j*105}" y="{60+i*45}" width="102" height="38" fill="{shade}"/><text x="{165+j*105}" y="{85+i*45}" text-anchor="middle">{value:.2f}</text>')
    legend=''.join(f'<text x="15" y="{300+j*23}">{j+1}. {escape(name)}</text>' for j,name in enumerate(z.columns))
    header=''.join(f'<text x="{165+j*105}" y="45" text-anchor="middle">{j+1}</text>' for j in range(len(z.columns)))
    (dest/'centros.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 500" role="img" aria-label="Centros nas oito dimensões padronizadas"><rect width="980" height="500" fill="#faf9f0"/><g font-family="Arial,sans-serif" font-size="16" fill="#15382f">'+header+''.join(cells)+legend+'</g></svg>', encoding="utf-8")
    r=json.loads((ROOT/'dados/saidas/s10/resultados.json').read_text(encoding="utf-8"));(ANEXOS/'resultados_agregados.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n', encoding="utf-8")
    evidencias = carregar_evidencias(ROOT)
    modelo = evidencias["modelo"]
    acoes = evidencias["acoes"]
    total = acoes.loc["total sem o cupom"]
    pior_caso = evidencias["teto"].loc["custo do mês com o cupom no pior caso"]
    linhas_grupos = "\n".join(
        f"| {nome} | {numero_br(grupo.pessoas, 0)} |"
        for nome, grupo in evidencias["grupos"].iterrows()
    )
    linhas_acoes = "\n".join(
        f"| {nome} | R$ {numero_br(acao.custo_fixo)} | R$ {numero_br(acao.resultado_zero)} | "
        f"R$ {numero_br(acao['resultado_30 dias'])} | R$ {numero_br(acao['resultado_52 dias'])} |"
        for nome, acao in acoes.rename(index={"whatsapp": "WhatsApp"}).iterrows()
    )
    resumo_modelo = (
        f"O modelo com renovação capturou {numero_br(modelo.saidas_capturadas, 0)} de "
        f"{numero_br(modelo.saidas_60d, 0)} saídas em 60 dias com "
        f"{numero_br(modelo.alertas, 0)} alertas no teste de agosto. "
        f"O limiar da validação temporal é {numero_br(100 * modelo.limiar, 2)}% "
        f"e a AUC de teste é {numero_br(modelo.auc, 4)} no geral "
        f"e {numero_br(evidencias['auc_quem_renova'], 4)} entre quem ainda renova."
    )
    method=f'''# Método e evidências — Vitaliza V1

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

{resumo_modelo} A regressão estima a saída. O efeito de cada intervenção precisa de comparação com um grupo de controle.

| Grupo de risco | Pagantes no corte |
|---|---|
{linhas_grupos}

## 4. Retorno por ação

| Ação | Custo esperado | Saldo sem efeito | Saldo com efeito de 30 dias | Saldo com efeito de 52 dias |
|---|---|---|---|---|
{linhas_acoes}

Os saldos estimam três meses de contribuição após permanência e doze após religação anual. O cenário de WhatsApp usa o efeito observado em e-mail e push, uma hipótese para esse canal. O custo máximo com cupom e mês grátis é R$ {numero_br(pior_caso.valor)}, equivalente a {numero_br(pior_caso.uso_pct)}% do teto.

Fontes. Notebook 09, src/modelo_renovacao_s10.py, modelo_teste.csv, grupos.csv, retorno_por_acao.csv e teto.csv em saidas/s5/retorno_grupos/.
'''
    (ANEXOS/'Metodo_e_evidencias.md').write_text(method, encoding="utf-8")
    markdown_pdf(method,ANEXOS/'Metodo_e_evidencias.pdf')
    executivo=f'''# Vitaliza — executivo para revisão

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

{resumo_modelo}

## Custo e retorno do piloto

Sem cupom, a rodada custa R$ {numero_br(total.custo_fixo)}. O saldo estimado é R$ {numero_br(total['resultado_30 dias'])} com o efeito de 30 dias e R$ {numero_br(total['resultado_52 dias'])} com o efeito de 52 dias. No pior caso de gasto com cupom e mês grátis, o custo chega a R$ {numero_br(pior_caso.valor)} de um teto de R$ {numero_br(pior_caso.limite)}.

O atendimento entra como custo enquanto o teste de religação estiver pendente. O resultado do WhatsApp depende de validar o efeito nesse canal. O app prepara rascunhos para revisão humana. A oferta de WhatsApp aguarda definição.

Fontes. Notebook 09 e tabelas agregadas em saidas/s5/retorno_grupos/.
'''
    (OUT/'Executivo_Vitaliza.md').write_text(executivo, encoding="utf-8")
    markdown_pdf(executivo,OUT/'Executivo_Vitaliza.pdf')
    for name in ['anexo_a_decisoes_s10','anexo_b_ia_s10']:
        markdown_pdf((ROOT/'docs/entregas'/f'{name}.md').read_text(encoding="utf-8"),ANEXOS/f'{name}.pdf')
    print('Exportados executivo, método, anexos e exploração agregada, sem registros individuais.')

if __name__=='__main__':main()
