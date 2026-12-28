"""Mostra cada falta nova com o texto da Câmara e pergunta se pode entrar no site. Uso: python3 conferir.py"""
import json, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); ANO = open('ano.txt').read().strip(); ARQ = f'dados/faltas-conferidas-{ANO}.json'
pend = json.load(open('dados/faltas-pendentes.json')) if os.path.exists('dados/faltas-pendentes.json') else []
conf = json.load(open(ARQ)) if os.path.exists(ARQ) else {}
if not pend: sys.exit('Nenhuma falta para conferir.')
for p in pend:
    a, m, d = p['chave'].split('|')[0].split('-'); print(f'\n{p["nome"]}, sessão de {d}/{m}/{a}')
    for n, i in p['materias']: print(f'  projeto nº {n}: https://sapl.castro.pr.leg.br/materia/{i}')
    for t in p['textos']: print(f'  “{t}”')
    r = ''
    while r not in ('s', 'n', 'p'): r = input('O texto diz mesmo que a pessoa faltou nesse dia? s = sim, n = não, p = pular: ').strip().lower()
    if r != 'p': conf[p['chave']] = 'ok' if r == 's' else 'nao'
json.dump(conf, open(ARQ, 'w'), indent=1); subprocess.run([sys.executable, 'processar.py', ANO], check=True)
