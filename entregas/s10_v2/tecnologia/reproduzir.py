"""Reprodução portátil a partir dos originais autorizados; nunca altera os brutos."""
from pathlib import Path
import argparse
import contextlib
import hashlib
import io
import json
import os
import runpy
import sys
import tempfile
import numpy as np
import pandas as pd

TECH=Path(__file__).resolve().parent


def preparar(originais, trabalho):
    originais=Path(originais).resolve(); trabalho=Path(trabalho).resolve()
    nomes=['usuarios.csv','assinaturas.csv','eventos_assinatura.csv','pagamentos.csv','uso_mensal.csv',
        'onboarding.csv','feed_posts.csv','amizades.csv','tickets_suporte.csv','pesquisa_saida.csv','atividades.parquet','campanha_ago26.csv']
    faltam=[n for n in nomes if not (originais/n).is_file()]
    if faltam: raise FileNotFoundError('Originais ausentes: '+', '.join(faltam))
    hashes={n:hashlib.sha256((originais/n).read_bytes()).hexdigest() for n in nomes}
    bruto=trabalho/'dados/brutos';bruto.mkdir(parents=True,exist_ok=True)
    for nome in nomes:
        alvo=bruto/nome
        if alvo.is_symlink():
            if alvo.resolve()!=originais/nome: raise ValueError('Origem divergente: '+str(alvo))
        elif alvo.exists():raise ValueError('A pasta de trabalho deve ser nova: '+str(alvo))
        else: alvo.symlink_to(originais/nome)
    os.environ['VITALIZA_S5_WORK']=str(trabalho)
    sys.path.insert(0,str(TECH/'s5'))
    import preparar_diagnostico_s5 as prep
    with (trabalho/'preparacao.log').open('w') as log, contextlib.redirect_stdout(log): prep.main()
    assert all(hashlib.sha256((originais/n).read_bytes()).hexdigest()==v for n,v in hashes.items())
    (trabalho/'hashes_originais.json').write_text(json.dumps(hashes,indent=2))
    return hashes


def segmentar(trabalho, destino, varredura=True):
    # Exploração vem antes do ajuste. Implementação de Leonardo preservada em s5/.
    sys.path.insert(0,str(TECH/'s5'))
    import clusterizacao_s5 as cl
    from exploracao import explorar
    base, contexto=cl.carregar();f,x,decisoes=cl.preparar(base,contexto)
    exploracao=explorar(base,contexto,f,destino)
    pd.DataFrame(decisoes).to_csv(destino/'tratamentos.csv',index=False)
    x.corr(method='spearman').to_csv(destino/'correlacoes_apos_tratamento.csv')
    z=cl.padronizar(x)
    if varredura:
        scan=cl.varrer_k(z)
        scan.to_csv(destino/'varredura_k.csv',index=False)
    else: scan=None
    rotulos=cl.ajustar(z,4)
    ordem=pd.Series(f.taxa_dias_ativos_90d.values).groupby(rotulos).mean().sort_values().index
    rotulos=pd.Series(rotulos).map({old:new for new,old in enumerate(ordem)}).to_numpy()
    perfil,detalhado=cl.perfil(f,contexto,rotulos)
    assert perfil.assinantes.sum()==14753
    perfil.to_csv(destino/'perfil_segmentos.csv')
    # Nomes herdados são chaves de compatibilidade, não nova aprovação do grupo.
    nomes={0:'Adormecidos',1:'Rotina em casa',2:'Rua e ritmo',3:'Novatos'}
    etiquetas=detalhado[['user_id','segmento']].copy();etiquetas['persona']=etiquetas.segmento.map(nomes)
    base_valor=contexto.merge(etiquetas,on='user_id',validate='one_to_one')
    base_valor['liquido_equivalente_mes']=base_valor.receita_liquida_mensal_equivalente_proxy
    base_valor['contribuicao_equivalente_mes']=base_valor.liquido_equivalente_mes-4.2
    caminho=Path(trabalho)/'dados/processados/s5_integracao_personas';caminho.mkdir(parents=True,exist_ok=True)
    base_valor.to_csv(caminho/'base_valor_personas_corte.csv',index=False)
    com=base_valor.merge(f[['user_id','taxa_dias_ativos_90d','recencia_dias','proporcao_video_90d']],on='user_id',validate='one_to_one',suffixes=('_base',''))
    descritivo=com.groupby('persona').agg(pessoas=('user_id','size'),dias_ativos_90d=('dias_ativos_90d','median'),
        taxa_dias_ativos_90d=('taxa_dias_ativos_90d','median'),recencia_dias=('recencia_dias','median'),
        proporcao_video_90d=('proporcao_video_90d','median'),tempo_assinatura_dias=('tempo_assinatura_dias','median'))
    descritivo['percentual']=descritivo.pessoas/len(com)*100
    descritivo.to_csv(destino/'personas_comportamento.csv')
    result=dict(exploracao=exploracao,segmentos=perfil.assinantes.to_dict(),
        escolha_k='k=4 herdado da S5; nova avaliação e nomes dependem do grupo',
        separacao='Baixa silhueta: cortes exploratórios de um contínuo, não tipos naturais')
    if scan is not None:result['k4']=scan.set_index('k').loc[4].to_dict()
    (destino/'segmentacao_resumo.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    return result


def executar(originais, trabalho, varredura=True):
    trabalho=Path(trabalho);trabalho.mkdir(parents=True,exist_ok=True)
    destino=TECH.parent/'anexos/exploracao';destino.mkdir(exist_ok=True,parents=True)
    preparar(originais,trabalho)
    segmentar(trabalho,destino,varredura)
    os.environ['VITALIZA_ORIGINAIS']=str(Path(originais).resolve())
    os.environ['VITALIZA_S5_WORK']=str(trabalho.resolve())
    runpy.run_path(str(TECH/'analise.py'),run_name='__main__')
    runpy.run_path(str(TECH/'gerar_interface.py'),run_name='__main__')
    # Somente um resumo sem identificadores acompanha a distribuição.
    (TECH.parent/'anexos/Reproducao_verificada.json').write_text(json.dumps(dict(
        preparacao='executada a partir dos originais',exploracao='anterior ao agrupamento',
        kmeans='reexecutado',varredura_completa=varredura,originais_preservados=True,
        revisao_humana='pendente; recálculo automatizado não equivale a aceite do grupo'),ensure_ascii=False,indent=2))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--originais',required=True,help='Pasta dos 12 arquivos autorizados do curso')
    ap.add_argument('--trabalho',help='Pasta nova para intermediários individuais; não publicar')
    ap.add_argument('--sem-varredura',action='store_true',help='Só ajuste k=4; não substitui a varredura completa')
    args=ap.parse_args()
    trabalho=Path(args.trabalho) if args.trabalho else Path(tempfile.mkdtemp(prefix='vitaliza-s5-'))
    executar(args.originais,trabalho,not args.sem_varredura)
