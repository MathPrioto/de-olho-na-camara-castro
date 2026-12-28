"""Transforma dados/bruto-ANO.json no arquivo que o site lê (dados/dados.js). Uso: python3 processar.py 2026"""
import collections, json, os, re, sys, unicodedata
ANO = sys.argv[1] if len(sys.argv) > 1 else '2026'
PASTA = os.environ.get('PASTA_DADOS', 'dados')
b = json.load(open(f'{PASTA}/bruto-{ANO}.json'))
# Nome usado pela própria Câmara em castro.pr.leg.br/institucional/vereadores (o SAPL só traz o nome civil)
CONHECIDO = {27: 'Dr. Aldori', 3: 'Gerson Sutil', 23: 'Jhonnathan Flugel', 28: 'Professor João Paulo', 35: 'Levi', 29: 'Professor Kleber', 10: 'Cezar do Povo',
             30: 'Fatima Castro', 5: 'Paulinho Farias', 31: 'Dr. Paulo “Nuno” Nocera Jr.', 32: 'Investigador Pedro', 33: 'Professor Pandorff', 34: 'Investigador Ricardo'}
limpo = lambda s: re.sub(r'\s+', ' ', s or '').strip()
sem = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
https = lambda u: (u or '').replace('http://', 'https://')

# Assuntos e lugares: achados por palavra na descrição oficial. Uma proposta pode ter mais de um, ou nenhum.
ASSUNTOS = {
    'Ruas e estradas': r'paviment|asfalt|cascalh|patrol|recape|buraco|calcament|calcada|estradas?\b|ponte\b|pontes\b|bueiro|galeria|drenagem|meio-fio|tapa',
    'Trânsito e transporte': r'transito|lombada|travessia|faixa elevada|semaforo|sinaliza|estacionament|onibus|transporte|ciclovia|ciclofaixa|velocidade|rotatoria',
    'Saúde': r'saude|\bubs|\bupa\b|hospital|medic|vacina|dengue|odontolog|ambulancia|exame|farmacia|psicolog|enferm',
    'Educação': r'educa|escola|cmei|creche|professor|alun|ensino|biblioteca|merenda',
    'Iluminação e energia': r'ilumina|energia eletrica|lampada|luminaria|postes?\b',
    'Limpeza e meio ambiente': r'limpeza|lixo|residuo|rocada|coleta|meio ambiente|ambienta|arvore|poda\b|esgoto|entulho|lixeira|reciclag',
    'Água': r'sanepar|abastecimento de agua|falta de agua|agua potavel|poco artesiano',
    'Segurança': r'totens|seguranca publica|guarda municipal|guarda rural|patrulha|policia|camera|monitoramento|bombeiro|defesa civil',
    'Esporte, cultura e lazer': r'esport|quadra|campo de futebol|parquinho|playground|academia ao ar|praca|cultur|lazer|turis|museu|parque lacustre|parque municipal',
    'Assistência e moradia': r'assistencia social|moradia|(?<!nucleo )habitac|idoso|deficien|autis|mulher|crianca|vulnerab|familia',
    'Animais': r'\banima(l|is)\b|castracao|\bcaes\b|\bgatos\b|veterinari',
    'Agricultura': r'agricult|produtor(es)? rura|agropecuar|\bleite',
    'Orçamento e impostos': r'orcament|credito adicional|credito especial|credito suplementar|tribut|iptu|\btaxa|prestacao de contas|suplementa',
    'Servidores públicos': r'servidor|cargo|concurso|vale-transporte|remunera|salari|funcionari',
    'Nomes de ruas e homenagens': r'^da o nome|denomina|cidadao (benemerito|honorario)|titulo de|votos? de (sentido |profundo )?pesar|votos? de (congratul|aplaus|louvor)|mocao de aplauso|utilidade publica',
}
LUGARES = {'Abapã': r'\babapa', 'Socavão': r'\bsocavao', 'Tronco': r'(bairro|distrito|localidade) do tronco', 'Vila Rio Branco': r'(vila|bairro) rio branco', 'Vila Santa Cruz': r'(vila|bairro) santa cruz',
    'Jardim das Araucárias': r'jardim (das )?araucarias?', 'Jardim Colonial': r'jardim colonial', 'Jardim Alvorada': r'jardim alvorada', 'Jardim Primavera': r'jardim (social )?primavera', 'Jardim Bailly': r'jardim bailly',
    'Jardim Bela Vista': r'jardim bela vista', 'Jardim dos Bancários': r'jardim (dos )?bancarios', 'Santa Leopoldina': r'(colonia|bairro) santa leopoldina', 'Nossa Senhora das Graças': r'(bairro|vila|jardim) (nossa senhora|n\. ?s\.) das gracas',
    'Cantagalo': r'\bcantagalo', 'Arapongas': r'jardim (social )?arapongas', 'Vila Rosário': r'(vila|bairro) (do )?rosario', 'Jardim Pandorf': r'jardim pandorf', 'Novo Horizonte': r'novo horizonte', 'Samambaia': r'(jardim|bairro|vila) samambaia',
    'São Miguel': r'(bairro|vila) sao miguel', 'Padre Piva': r'padre piva', 'Bom Sucesso': r'bairro bom sucesso', 'Santa Terezinha': r'(bairro|vila|jardim) santa ter[ei]z', 'Terra Nova': r'colonia (de )?terra nova', 'Castrolanda': r'castrolanda',
    'Passo dos Bois': r'passo dos bois', 'Jardim das Nações': r'jardim das nacoes', 'Santa Paula': r'(jardim|bairro) santa paula', 'Vila Operária': r'vila operaria', 'Parque Lacustre': r'(parque|bairro) lacustre|prefeito dr\.? ronie'}

def miolo(em):
    """Descrição sem o destinatário (“Requer ao Secretário de Saúde...”) nem nome de rua, para não confundir com o assunto."""
    x = re.sub(r'\b(Rua|Avenida|Av\.|Travessa|Rodovia)((\s+(d[aeo]s?|e))*\s+[A-ZÀ-Ü][\wà-ü.]*)+', r'\1', em)
    x = re.sub(r'^\s*(requer(em)?|indicam?)\b.{0,420}?\b(informac\w+|esclarecimento\w*|necessidade|providencias?|possibilidade|viabilidade|envio|realizacao|implantacao|instalacao)\b', '', sem(x))
    return re.sub(r'secretari[oa]s?( municipa(l|is))? (de|da) [a-z]+( publica)?', '', x)

leg = next(l for l in b['legislaturas'] if l['data_inicio'][:4] <= ANO <= l['data_fim'][:4])
par = {p['id']: p for p in b['parlamentares']}; sig = {p['id']: p['sigla'] for p in b['partidos']}
partido = {}
for f in sorted(b['filiacoes'], key=lambda f: f['data']):
    if not f.get('data_desfiliacao'): partido[f['parlamentar']] = sig[f['partido']]
# só mandatos ativos; o cadastro também tem um registro de teste e um vereador inativo
ver = [m['parlamentar'] for m in b['mandatos'] if m['legislatura'] == leg['id'] and par[m['parlamentar']]['ativo']]
faltam = [par[v]['nome_parlamentar'] for v in ver if v not in CONHECIDO]
if faltam: print('AVISO: vereador novo sem nome popular cadastrado em processar.py:', faltam)
semfoto = [v for v in ver if not os.path.exists(f'fotos/{v}.jpg')]
if semfoto: print('AVISO: falta a foto em fotos/ para os números', semfoto)
vereadores = sorted(({'id': v, 'nome': CONHECIDO.get(v, par[v]['nome_parlamentar']), 'civil': par[v]['nome_completo'], 'partido': partido.get(v, '')} for v in ver), key=lambda v: sem(re.sub(r'^(Dr\.|Professor|Investigador) ', '', v['nome'])))

teste = lambda s: re.fullmatch(r'teste.*', sem(s)) is not None
autor = {}
for a in b['autores']:
    if a['object_id'] in ver and par[a['object_id']]['nome_parlamentar'] == a['nome']: autor[a['id']] = a['object_id']
    elif not teste(a['nome']): autor[a['id']] = 'Prefeitura' if a['nome'].startswith('Executivo') else 'Mesa da Câmara' if a['nome'].startswith('Mesa') else limpo(a['nome'])
tipo = {t['id']: t['descricao'] for t in b['tipos']}; st = {s['id']: s['descricao'] for s in b['status']}
tram = collections.defaultdict(list)
for t in b['tramitacoes']: tram[t['materia']].append(t)
norma = {n['materia']: n for n in b['normas'] if n['materia']}

itens, fora = [], []
for m in b['materias']:
    em = limpo(m['ementa']); nomes = [a['nome'] for a in b['autores'] if a['id'] in m['autores']]
    if teste(em) or (nomes and all(teste(n) for n in nomes)): fora.append(m['__str__']); continue
    t = tipo[m['tipo']]; proj = t.startswith('Projeto'); ts = sorted(tram[m['id']], key=lambda t: (t['data_tramitacao'], t['id'])); ult = ts[-1] if ts else None; s = st.get(ult['status'], '') if ult else ''
    n = norma.get(m['id'])
    if re.match(r'retirad', sem(em)) or 'retirada pelo autor' in s: sit = 'Retirado pelo autor'
    elif n or s == 'Proposição transformada em lei': sit = 'Virou lei' if t.startswith('Projeto de Lei') else 'Aprovado e em vigor'
    elif 'Veto' in s and 'mantido' in s: sit = 'Vetado'
    elif 'arquivada' in s: sit = 'Arquivado'
    elif proj: sit = 'Em andamento' if s else 'Sem andamento informado'
    else: sit = ''
    x, y = sem(em), miolo(em)
    # o texto mais recente que cita votação costuma acumular os anteriores
    res = next((limpo(k['texto']) for k in reversed(ts) if re.search(r'aprovad|rejeitad|mantido', k['texto'] or '', re.I)), '')
    itens.append({'i': m['id'], 't': t, 'n': m['numero'], 'd': m['data_apresentacao'], 'e': em, 'a': [autor[a] for a in m['autores'] if a in autor], 's': sit, 'f': s if sit == 'Em andamento' else '', 'r': res,
        'o': [k for k, r in ASSUNTOS.items() if re.search(r, y)], 'l': [k for k, r in LUGARES.items() if re.search(r, x)], 'p': https(m['texto_original']), 'k': [n['numero'], https(n['texto_integral'])] if n else None})
itens.sort(key=lambda x: (x['d'], x['i']), reverse=True)
# ---------- presença: só o que os resumos de votação registram ----------
QUEM = {27: r'aldori', 35: r'\blevi\b', 30: r'fatima', 10: r'cezar|cesar canha', 5: r'paulo cesar|paulinho', 33: r'pandorff', 28: r'joao paulo', 29: r'kleber', 23: r'jhonnathan|flugel', 31: r'nocera', 32: r'\bpedro\b', 34: r'ricardo', 3: r'gerson'}
SESSOES = json.load(open(f'{PASTA}/sessoes-{ANO}.json')) if os.path.exists(f'{PASTA}/sessoes-{ANO}.json') else {'ordinarias': [], 'extraordinarias': []}
datas = set(SESSOES['ordinarias'] + SESSOES['extraordinarias']); pres = collections.defaultdict(lambda: {'todos': set(), 'faltas': collections.defaultdict(set)}); semdata = set(); nomat = {m['id']: m for m in b['materias']}
sem_data_vista, vista_em = set(), {}
for t in sorted(b['tramitacoes'], key=lambda t: (t['data_tramitacao'], t['id'])):
    x = limpo(t['texto'])
    for m in re.finditer(r'todos?\s+(os\s+)?vereadores\s+presentes|(ausentes?|ausência)\b[^)]{0,170}', x, re.I):
        if not re.search(r'aprovad|votaç', x[:m.start()], re.I) or re.match(r'demais', x[max(0, m.start() - 7):m.start()].strip(), re.I): continue
        antes = x[:m.start()].replace('28/29/', '28/09/'); dt = re.findall(r'(\d\d)/(\d\d)/' + ANO, antes)
        d = f'{ANO}-{dt[-1][1]}-{dt[-1][0]}' if dt else f'{ANO}-01-28' if '28 de janeiro' in antes else t['data_tramitacao']
        # texto sem data é repetido nas etapas seguintes: só a primeira etapa vale como dia da votação
        if not dt and '28 de janeiro' not in antes:
            chave = (t['materia'], sem(m.group(0))[:14])
            if chave in sem_data_vista and d not in vista_em.get(chave, ()): continue
            sem_data_vista.add(chave); vista_em.setdefault(chave, set()).add(d)
        if d not in datas: semdata.add((nomat[t['materia']]['numero'], d)); continue
        if m.group(2):
            for v, r in QUEM.items():
                if re.search(r, sem(m.group(0))): pres[d]['faltas'][v].add(t['materia'])
        else: pres[d]['todos'].add(t['materia'])
presenca = [{'d': d, 'extra': d in SESSOES['extraordinarias'], 'todos': sorted(p['todos']), 'faltas': [{'v': v, 'm': sorted(ms)} for v, ms in sorted(p['faltas'].items())]} for d, p in sorted(pres.items())]
if any('xtraordin' in limpo(t['texto']) and (nomat[t['materia']]['numero'], t['data_tramitacao']) in semdata for t in b['tramitacoes']): print(f'AVISO: há votação em sessão extraordinária sem data em sessoes-{ANO}.json')
# Falta nova só entra no site depois de conferida por uma pessoa (python3 conferir.py)
arqf = f'{PASTA}/faltas-conferidas-{ANO}.json'; conf = json.load(open(arqf)) if os.path.exists(arqf) else {}
pend = []
for p in list(presenca):
    novas = [f for f in p['faltas'] if f"{p['d']}|{f['v']}" not in conf]
    for f in novas: pend.append({'chave': f"{p['d']}|{f['v']}", 'nome': CONHECIDO.get(f['v'], str(f['v'])), 'materias': [[nomat[i]['numero'], i] for i in f['m']], 'textos': sorted({limpo(t['texto']) for t in b['tramitacoes'] if t['materia'] in f['m'] and re.search('aus[eê]n', t['texto'] or '', re.I)}, key=len)[:2]})
    p['faltas'] = [f for f in p['faltas'] if conf.get(f"{p['d']}|{f['v']}") == 'ok' and f['v'] in ver]
    if novas and not p['faltas']: presenca.remove(p)  # não dá a sessão como completa enquanto houver dúvida
json.dump(pend, open(f'{PASTA}/faltas-pendentes.json', 'w'), ensure_ascii=False, indent=1)
print('presença:', len(presenca), 'de', len(datas), 'sessões')
if pend: print(f'AVISO: {len(pend)} falta(s) para conferir; rode python3 conferir.py')  # sem nomes: este texto pode ir para um registro público
arq = f'{PASTA}/diarias-{ANO}.json'; diarias = json.load(open(arq))
diarias['outros_vereadores'] = diarias.get('outros_vereadores', 0) + sum(x['valor'] for x in diarias['diarias'] if x['v'] not in ver); diarias['diarias'] = [x for x in diarias['diarias'] if x['v'] in ver]
out = {'ano': int(ANO), 'coletado': b['coletado'], 'vereadores': vereadores, 'assuntos': list(ASSUNTOS), 'lugares': [k for k, _ in collections.Counter(l for x in itens for l in x['l']).most_common()], 'presenca': presenca, 'pendentes': len(pend), 'sessoes': len(datas), 'diarias': diarias, 'itens': itens}
open(f'{PASTA}/dados.js', 'w').write('window.DADOS=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(itens), 'propostas;', len(fora), 'de teste fora;', len(vereadores), 'vereadores')
