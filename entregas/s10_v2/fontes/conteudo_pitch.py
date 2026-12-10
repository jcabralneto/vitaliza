# Este trecho usa os auxiliares comuns preservados do gerador V1.
def aviso(dark=False):
    text(58,102,'V2 EM REVISÃO | PROPOSTAS SEM APROVAÇÃO DO GRUPO',15,'b',mint if dark else orange)

def fechar(fonte,nota,dark=False):
    out(fonte,nota,dark)

frame(1,'Diagnóstico','A base analisada tem 14.753 pagantes',True);aviso(True)
text(58,166,'A base analisada tem 14.753 pagantes',46,'h',white)
wrap(58,220,'Primeiro, entender como os assinantes usam a Vitaliza. Depois, relacionar esses padrões à saída e ao valor de uma intervenção.',1150,26,35,'r',white)
stat(58,390,'14.753','Pagantes no corte','Carteira reconstruída em 30/09/2026, sem contas de teste.')
stat(467,390,'714','Expirações em setembro','Entre 14.319 pagantes no início do mês: 4,99% de churn.')
stat(869,390,'R$ 20,8 mil','Valor mensal associado','Última cobrança líquida equivalente dos que saíram; não é perda futura garantida.')
wrap(58,595,'CONFIRMAR COM O PROFESSOR: o roteiro v2 usa outra população e CAC; não escalamos esta base.',1140,19,25,'b',mint)
fechar('Fontes: enunciado local; analise.py: snapshot e perda_set. Referência do roteiro v2 permanece pendente.',
 'O enunciado e os originais disponíveis sustentam 14.753 pagantes e CAC R$ 118. O roteiro do Board Deck v2 cita 27.901, CAC R$ 142 e R$ 600 mil. Não foi demonstrado que nossa base seja amostra daquela população. P01 e P02 devem ser resolvidos antes da submissão.',True)

frame(2,'Assinantes','Quatro padrões de uso orientam as hipóteses');aviso()
headline('Quatro padrões de uso orientam as hipóteses')
wrap(58,193,'Nomes descritivos propostos; chaves da S5 preservadas. Risco e valor entram depois do comportamento.',1150,21,28)
perfil={p['nome']:p for p in d['personas']}
rows=[]
for nome,rotulo,desc in [
 ('Adormecidos','Baixa atividade','2 dias ativos/90; recência de 36,8 dias.'),
 ('Rotina em casa','Predomínio de vídeo','24 dias ativos/90; 85,7% de vídeo.'),
 ('Rua e ritmo','Predomínio ao ar livre','26 dias ativos/90; 19,2% de vídeo.'),
 ('Novatos','Menor tempo de assinatura','38 dias de assinatura; frequência relativa 32,4%.')]:
    p=perfil[nome]
    rows.append((rotulo,br(p['n'])+' / '+br(100*p['n']/14753,1)+'%',desc,
                 br(100*p['risco'],1)+'% / R$ '+br(p['contrib'],2)))
table(['Padrão observado','Pessoas / base','Comportamento (medianas)','Risco / valor¹'],rows,[290,195,420,255],270,64)
wrap(58,590,'Mudança desde a V1: uso antes de dinheiro. Vídeo não comprova treino em casa; baixa atividade não comprova sleeping dog.',1150,20,27)
fechar('Fontes: exploracao/personas_comportamento.csv; resultados.json. ¹ Score médio 60d / contribuição mensal por pessoa.',
 'Distribuições, ausências, extremos e correlações são examinados antes do K-Means. A silhueta é baixa; os grupos são cortes exploratórios de um contínuo. Novatos tem 492 pessoas com ao menos 90 dias; o rótulo não define onboarding. Dados históricos e necessidades hipotéticas não são confundidos. Nomes e estratégia aguardam P03/P04.')

frame(3,'As duas apostas','Comparar alcance antes de escolher o caminho');aviso()
headline('Comparar alcance antes de escolher o caminho')
table(['Critério','A / Oferta ao cancelar no site','B / Prevenção por sinais de uso'],[
 ('Alcance observado','1.118 de 3.389 expirações ocorreram pelo site (junho a setembro). Efeito da oferta desconhecido.','Também pode alcançar clientes das lojas. O score prioriza risco, não resposta ao contato.'),
 ('Prazo proposto','Quatro semanas para instrumentar, sortear e começar o teste.','Seis semanas para validar dados e iniciar. Primeira leitura ao fim da semana 10.'),
 ('Risco e alternativa','67% das expirações foram nas lojas, fora da tela do site.','Contato pode causar dano; manter controle. Pouco uso não identifica sozinho os que não devem ser contatados.'),
 ('Investimento','Custo e retorno do caminho completo não estimados nesta base.','R$ 411,04 cobre apenas a coorte demonstrativa; não cobre o plano de tecnologia.')
 ],[210,462,492],225,95)
fechar('Fontes: enunciado local e proposta herdada da V1. Escopo e números do roteiro v2 dependem de P01/P02.',
 'A comparação não substitui o business case de R$ 600 mil solicitado no roteiro v2. Custos de engenharia, infraestrutura, impacto em 26 semanas e posicionamento frente ao Strava devem ser conciliados com a referência confirmada. Nenhum dos caminhos foi aprovado nesta revisão.')

frame(4,'Proposta condicional','Validar o público antes de aprovar o piloto');aviso()
headline('Validar o público antes de aprovar o piloto')
wrap(58,198,'Recorte herdado: persona Novatos e score ≥ 20,67%. São 736 elegíveis; 75 já têm pelo menos 90 dias de assinatura. O grupo precisa decidir se pretende onboarding ou outra intervenção.',1150,23,31)
table(['Etapa proposta','Critério de avanço'],[
 ('Antes de iniciar','Confirmar referência, público, custo dos erros e threshold. O percentil 80 é o critério técnico herdado, sem nova aprovação coletiva.'),
 ('Semanas 1 a 6','Atualizar ativos e consentimentos. Rever briefing; sortear 1:1 apenas após validar a coorte. 368/368 é simulação, sem envio.'),
 ('Semanas 7 a 10','Observar 30 dias completos por pessoa; relatar efeito e incerteza. Um teste pequeno pode não resolver a decisão de escala.')
 ],[280,880],345,75)
fechar('Fonte: resultados.json e analise.py. Teste histórico: precisão 31,2%; recall 66,1%; AUC 0,872. P04/P05 pendentes.',
 'Score prevê expiração em 60 dias; o experimento mede expiração em 30 dias. Não confundir os horizontes. O antes/depois do threshold nas aulas de 24 e 26/11 não foi localizado; não é reconstruído artificialmente. Manter os 736 preserva comparabilidade; filtrar os 75 exige refazer conta, exemplos e sorteio.')

frame(5,'Economia do piloto','O cenário central ainda tem saldo negativo');aviso()
headline('O cenário central ainda tem saldo negativo')
n=d['elegiveis']//2; margin=d['contrib'];cost=400+.03*n;a=d['campanha']['desafio']
wrap(58,198,f'{n} tratados × ganho absoluto de retenção × R$ {br(margin,2)}/mês × 3 meses adicionais. Custo de R$ {br(cost,2)}. Horizonte, custos e transporte do efeito são hipóteses pendentes.',1150,22,30)
rows=[]
for tag,rate in [('Inferior',a['lo']),('Central',a['efeito']),('Superior',a['hi'])]:
    benefit=n*rate*margin*3
    rows.append((tag,br(rate*100,2)+' p.p.',br(n*rate,2),'R$ '+br(benefit-cost,2),br(100*(benefit-cost)/cost,1)+'%'))
table(['Sensibilidade¹','Efeito','Retidos extras','Saldo','ROI'],rows,[260,202,236,276,185],310,58)
wrap(58,550,'Equilíbrio: 1,19 p.p. de ganho. O efeito geral de agosto não foi demonstrado nesta coorte. Uma decisão de aprendizado precisa ser aprovada como tal.',1145,23,31)
fechar('Fonte: ROI_Vitaliza.xlsx, abas Agosto, Premissas e Cenarios. ¹ Intervalo exploratório de agosto; não previsão da coorte.',
 'R$ 400 preparação/revisão + 368 × (R$ 0,01 e-mail + R$ 0,02 IA). Receita e contribuição são distintas. A planilha da V1 foi preservada byte a byte. Não inclui custos completos de tecnologia nem prova retorno dos R$ 600 mil. P02/P06 pendentes; não se tratam os limites do intervalo de agosto como certeza para a nova população.')

frame(6,'Riscos e confirmações','Fechar as evidências antes de ampliar',True);aviso(True)
text(58,156,'Fechar as evidências antes de ampliar',46,'h',white)
for y,title,body in [
 (225,'Professor','Confirmar a referência do case e o investimento esperado. Até lá, não escalar os 14.753 nem substituir números por conveniência.'),
 (325,'Grupo','Validar nomes, público, caminho, threshold e premissas. Completar registros reais de decisões e revisão humana dos anexos A/B.'),
 (425,'Efeito e dano','Comparar grupos sorteados, queixas e descadastros. Só ampliar com evidência de benefício acima do equilíbrio; inconclusivo exige nova decisão.'),
 (540,'Contingência','Se a prevenção causar dano ou os sinais chegarem tarde, suspender e deliberar sobre teste reativo com controle próprio.')]:
 text(58,y,title,25,'b',mint);wrap(340,y,body,870,22,29,'r',white)
fechar('V2 para revisão. Fontes e responsáveis por confirmar: PENDENCIAS_E_CONFIRMACOES.md. Nenhum envio realizado.',
 'Esta revisão é técnica, solicitada por John e preparada com Codex. Não atribui aprovação aos integrantes. Evidências automatizadas, revisão humana e decisão coletiva são registros diferentes. P01 a P10 permanecem visíveis, e cada confirmação deve ter data real e fonte. Manter A como contingência também é proposta, não fato aprovado.',True)
