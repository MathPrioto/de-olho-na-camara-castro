"""Baixa os dados públicos do SAPL da Câmara de Castro e grava em dados/bruto-ANO.json.

Uso: python3 coletar.py 2026
Faz poucas consultas por vez, com pausa, e só lê dados abertos.
"""
import concurrent.futures as cf, datetime, json, os, sys, time, urllib.request
BASE = 'https://sapl.castro.pr.leg.br/api/'
ANO = int(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today().year

def pagina(rota, n=1):
    url = f'{BASE}{rota}{"&" if "?" in rota else "?"}page_size=100&o=-id&page={n}'
    for tentativa in range(3):
        try:
            time.sleep(.3)
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'dados-publicos/1.0'}), timeout=30) as r: return json.load(r)
        except Exception as e:
            if tentativa == 2: raise SystemExit(f'Falhou: {url}: {e}')
            time.sleep(3)

def tudo(rota, para=None):
    """Lê todas as páginas, ou até para(resultados) ser verdadeiro."""
    d = pagina(rota); r, total, n = d['results'], d['pagination']['total_pages'], 2
    with cf.ThreadPoolExecutor(3) as ex:
        while n <= total and not (para and para(r)):
            for x in ex.map(lambda k: pagina(rota, k), range(n, min(n + 6, total + 1))): r += x['results']
            n += 6
    return r

mats = tudo(f'materia/materialegislativa/?ano={ANO}'); ids = {m['id'] for m in mats}
antes = lambda r: r[-1]['data_tramitacao'] < f'{ANO - 1}-12-01'  # as mais novas vêm primeiro
bruto = {
    'ano': ANO, 'coletado': datetime.datetime.now().isoformat(timespec='minutes'), 'materias': mats,
    'tipos': tudo('materia/tipomaterialegislativa/'), 'autores': tudo('base/autor/'),
    'tramitacoes': [t for t in tudo('materia/tramitacao/', antes) if t['materia'] in ids], 'status': tudo('materia/statustramitacao/'),
    'normas': tudo('norma/normajuridica/?ano=%d' % ANO), 'tipos_norma': tudo('norma/tiponormajuridica/'),
    'parlamentares': tudo('parlamentares/parlamentar/'), 'mandatos': tudo('parlamentares/mandato/'), 'legislaturas': tudo('parlamentares/legislatura/'),
    'filiacoes': tudo('parlamentares/filiacao/'), 'partidos': tudo('parlamentares/partido/'),
}
json.dump(bruto, open(f"{os.environ.get('PASTA_DADOS', 'dados')}/bruto-{ANO}.json", 'w'), ensure_ascii=False)
print({k: len(v) for k, v in bruto.items() if isinstance(v, list)})
