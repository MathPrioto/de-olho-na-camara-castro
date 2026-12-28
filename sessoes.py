"""Acrescenta as datas de sessões ordinárias publicadas no site da Câmara. Uso: python3 sessoes.py 2026"""
import datetime, html, json, os, re, sys, urllib.request
ANO = sys.argv[1]; ARQ = f"{os.environ.get('PASTA_DADOS', 'dados')}/sessoes-{ANO}.json"; d = json.load(open(ARQ))
with urllib.request.urlopen(urllib.request.Request(d['fonte'], headers={'User-Agent': 'Mozilla/5.0 (dados-publicos)'}), timeout=40) as r: s = r.read().decode('utf8', 'replace')
t = html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', s))); achadas = set()
for a, m in re.findall(r'Sessão Ordinária de (\d{1,2})[ºo°]?-(\d\d)-' + ANO, t):
    try: achadas.add(datetime.date(int(ANO), int(m), int(a)).isoformat())
    except ValueError: pass
if len(achadas) < 0.8 * len(d['ordinarias']): raise SystemExit(f'A página de sessões mudou: achei {len(achadas)} datas e já havia {len(d["ordinarias"])}')
hoje = datetime.date.today().isoformat(); novas = {x for x in achadas if x <= hoje} - set(d['ordinarias'])
d['ordinarias'] = sorted(set(d['ordinarias']) | novas); json.dump(d, open(ARQ, 'w'), indent=1); print(f'sessões: {len(d["ordinarias"])} ordinárias, {len(novas)} novas')
