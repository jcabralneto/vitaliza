"""Gera e executa cadernos com saídas reais, sem usar base processada externa."""
from pathlib import Path
import contextlib
import io
import json
import os
import sys

ROOT=Path(os.environ.get('VITALIZA_ENTREGA','Entrega_S10_V2')).resolve()
TECH=ROOT/'tecnologia'
sys.path.insert(0,str(TECH))


def criar(nome,partes):
    cells=[];ctx={};previous=Path.cwd();os.chdir(TECH)
    try:
        for i,(titulo,code) in enumerate(partes,1):
            cells.append(dict(cell_type='markdown',id=f'titulo-{i}',metadata={},source=[titulo]))
            buf=io.StringIO()
            with contextlib.redirect_stdout(buf):exec(code,ctx)
            outputs=[]
            if buf.getvalue():outputs=[dict(output_type='stream',name='stdout',text=buf.getvalue().splitlines(True))]
            cells.append(dict(cell_type='code',id=f'etapa-{i}',metadata={},execution_count=i,source=code.splitlines(True),outputs=outputs))
    finally:os.chdir(previous)
    nb=dict(nbformat=4,nbformat_minor=5,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}},cells=cells)
    (TECH/nome).write_text(json.dumps(nb,ensure_ascii=False,indent=1))


criar('Exploracao_e_segmentacao.ipynb',[
 ('# 1. Preparar os originais em pasta nova\nDefina VITALIZA_ORIGINAIS para a pasta autorizada dos 12 arquivos. Nenhum original é alterado. O notebook refaz a preparação, sem usar os processados de outra sessão.',
  "from pathlib import Path\nimport os, sys, tempfile, json\nfrom reproduzir import preparar, segmentar\noriginais=Path(os.environ['VITALIZA_ORIGINAIS'])\ntrabalho=Path(tempfile.mkdtemp(prefix='vitaliza-notebook-'))\nhashes=preparar(originais,trabalho)\nprint('Originais conferidos:',len(hashes))\n"),
 ('# 2. Explorar antes de agrupar\nQuantis, ausências, zeros, extremos, categorias, histogramas e correlações são calculados antes do ajuste. A representação das ausências é documentada; não altera o que foi observado.',
  "import clusterizacao_s5 as cl\nfrom exploracao import explorar\nbase,contexto=cl.carregar()\nf,x,tratamentos=cl.preparar(base,contexto)\ndestino=Path.cwd().parent/'anexos/exploracao'\nresumo_eda=explorar(base,contexto,f,destino)\nprint(json.dumps(resumo_eda,ensure_ascii=False,indent=2))\nimport pandas as pd\nprint(pd.read_csv(destino/'variaveis_antes_do_kmeans.csv').to_string(index=False))\n"),
 ('# 3. Reavaliar k e refazer as partições\nVarredura de 2 a 8, com 20 reamostras. k=4 e os nomes históricos são herdados para comparar com a V1; novo aceite do grupo permanece pendente. Estabilidade alta não elimina a baixa separação entre grupos.',
  "resultado=segmentar(trabalho,destino,varredura=True)\nprint(json.dumps(resultado,ensure_ascii=False,indent=2))\nprint(pd.read_csv(destino/'personas_comportamento.csv').to_string(index=False))\nos.environ['VITALIZA_S5_WORK']=str(trabalho)\n")])

codigo=(TECH/'analise.py').read_text().replace('out = Path(__file__).resolve().parent','out = Path.cwd()')
marks=['train = pd.concat','val=snapshot','camp=read',"f['elegivel']","(out/'resultados.json')"]
bounds=[0]+[codigo.index(m) for m in marks]+[len(codigo)]
titulos=['Reconstruir assinaturas e sinais no corte','Treinar a regressão com cortes históricos',
         'Avaliar em datas posteriores; importar segmentos reproduzidos','Analisar o experimento pela alocação original',
         'Cruzar perfis, risco e contribuição; quantificar limite de onboarding','Exportar a simulação e os resultados']
criar('Analise_Vitaliza.ipynb',[(f'# {i+1}. {titulo}\nPré-requisito: executar Exploracao_e_segmentacao.ipynb ou reproduzir.py e definir VITALIZA_S5_WORK. Saídas futuras de outubro/novembro não são observadas.',codigo[bounds[i]:bounds[i+1]]) for i,titulo in enumerate(titulos)])
