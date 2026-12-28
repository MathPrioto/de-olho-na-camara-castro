"""Atualiza dados/diarias-ANO.json com o arquivo aberto do Tribunal de Contas do Paraná. Uso: python3 diarias.py 2026"""
import csv, datetime, html, io, json, os, re, sys, time, unicodedata, urllib.request, zipfile
ANO = sys.argv[1]; PASTA = os.environ.get('PASTA_DADOS', 'dados'); ARQ = f'{PASTA}/diarias-{ANO}.json'; ENTIDADE = '9754'  # Câmara Municipal de Castro
URL = f'https://pit.tce.pr.gov.br/arquivos/ie_exp/diarias/diarias_municipais_{ANO}_csv.zip'
PRECISO = {'id_liquidacao', 'id_entidade', 'municipio_destino', 'data_inicio', 'data_fim', 'valor_pago', 'credor', 'numero_empenho', 'cargo'}

def baixa(url, limite):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'dados-publicos/1.0'}), timeout=60) as r:
                b = r.read(limite + 1)
                if len(b) > limite: raise SystemExit(f'Arquivo maior que o esperado: {url}')
                return b
        except OSError as e:
            if k == 2: raise SystemExit(f'Falhou: {url}: {e}')
            time.sleep(5)

# o TCE e a Câmara escrevem alguns nomes diferente (Luiz Cesar / Luiz Cezar)
nome = lambda s: re.sub(r'[^a-z]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))).replace('z', 's')
valor = lambda s: round(float(s.replace('.', '').replace(',', '.')), 2)
data = lambda s: datetime.datetime.strptime(s[:10], '%d/%m/%Y').date().isoformat()
MINUSCULAS = {'de', 'da', 'do', 'das', 'dos', 'e'}
cidade = lambda s: ' '.join(p if p in MINUSCULAS else p.capitalize() for p in s.lower().split())

def detalhe(i):
    """Página do TCE com o motivo (cortado em 250 letras na fonte) e a data do último envio."""
    time.sleep(.4); s = baixa(f'https://pit.tce.pr.gov.br/Diarias/DiariaDetalhes/Detalhes?idLiquidacao={i}&idEntidade={ENTIDADE}', 2_000_000).decode('utf8', 'replace')
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', '', s, flags=re.S))))

def motivo(t):
    m = re.search(r'Valor Total Histórico (.*?) Nome da Pessoa', t)
    if not m: return 'Motivo não informado'
    x = re.split(r'A FIM DE\s+', m.group(1), maxsplit=1)[-1]; q = re.search(r'["“]([^"”]{8,})(["”]?)', x)
    if q: x, cortado = q.group(1), not q.group(2)
    else: x = re.split(r',?\s+(NO DIA|NOS DIAS|QUE SERÁ|A SER REALIZAD|CONFORME)\b', x)[0]; cortado = len(m.group(1)) > 235 and m.group(1).endswith(x)
    x = re.sub(r'^PARTICIPA(R|ÇÃO)\s+(EM|N[AO]|D[EAO])\s+(CURSO( DE CAPACITAÇÃO)?|EVENTO)\s*:?\s*', 'Curso: ', x, flags=re.I); x = re.sub(r',?\s+A SER$', '', x)
    x = x.strip(' ,.:'); return x[:1].upper() + x[1:].lower() + (' (texto cortado na fonte)' if cortado else '')

bruto = json.load(open(f'{PASTA}/bruto-{ANO}.json'))
leg = next(l for l in bruto['legislaturas'] if l['data_inicio'][:4] <= ANO <= l['data_fim'][:4])
mand = {m['parlamentar'] for m in bruto['mandatos'] if m['legislatura'] == leg['id']}
ids = {nome(p['nome_completo']): p['id'] for p in bruto['parlamentares'] if p['id'] in mand}
velho = json.load(open(ARQ)) if os.path.exists(ARQ) else {'diarias': []}; motivos = {x['emp']: x['motivo'] for x in velho['diarias']}

z = zipfile.ZipFile(io.BytesIO(baixa(URL, 200_000_000))); f = io.TextIOWrapper(z.open(z.namelist()[0]), encoding='utf-8-sig', newline='')
r = csv.DictReader(f); falta = PRECISO - set(r.fieldnames or [])
if falta: raise SystemExit(f'O arquivo do TCE mudou; faltam as colunas {sorted(falta)}')
linhas = [x for x in r if x['id_entidade'] == ENTIDADE and valor(x['valor_pago']) > 0]
if not linhas: raise SystemExit('Nenhuma diária da Câmara no arquivo do TCE')
saida, fora = [], 0
for x in linhas:
    v = ids.get(nome(x['credor']))  # pelo nome: o cargo às vezes vem “Não localizado”
    if v is None:
        if 'VEREADOR' in x['cargo'].upper(): fora += valor(x['valor_pago'])
        continue
    e = int(x['numero_empenho'].split('/')[0]); val = valor(x['valor_pago'])
    saida.append({'emp': e, 'v': v, 'de': data(x['data_inicio']), 'ate': data(x['data_fim']), 'valor': int(val) if val == int(val) else val, 'cidade': cidade(x['municipio_destino']), 'motivo': motivos.get(e) or motivo(detalhe(x['id_liquidacao']))})
saida.sort(key=lambda x: (x['de'], x['emp'])); env = re.search(r'último envio de informações desta entidade foi (\d\d/\d\d/\d{4})', detalhe(linhas[-1]['id_liquidacao'])); total = round(sum(valor(x['valor_pago']) for x in linhas), 2)
if fora: print('AVISO: há diária de vereador com nome que não está no cadastro da Câmara')
json.dump({'fonte': 'https://pit.tce.pr.gov.br/Diarias/DiariaConsulta/DiariaBI', 'arquivo': URL, 'consulta': datetime.date.today().isoformat(), 'envio': data(env.group(1)) if env else velho.get('envio'), 'total_camara': int(total) if total == int(total) else total, 'outros_vereadores': fora, 'registros_camara': len(linhas), 'diarias': saida}, open(ARQ, 'w'), ensure_ascii=False, indent=1)
print(f'diárias: {len(saida)} de vereadores, {len(linhas)} da Câmara, {len([x for x in saida if x["emp"] not in motivos])} novas')
