"""Atualiza o site inteiro com segurança. Uso: python3 atualizar.py [--forcar]

Trabalha numa cópia dos dados e só troca os arquivos do site se tudo passar nas conferências.
Saída 0: tudo certo. 2: atualizou, mas há avisos (avisos.txt). 1: não atualizou; o site fica como estava.
"""
import json, os, shutil, subprocess, sys, tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ANO = open('ano.txt').read().strip(); avisos = []

def passo(prog, pasta):
    try: r = subprocess.run([sys.executable, prog, ANO], env={**os.environ, 'PASTA_DADOS': pasta}, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired: return f'{prog} demorou demais'
    print(r.stdout.strip()); avisos.extend(l[7:] for l in r.stdout.splitlines() if l.startswith('AVISO: '))
    return None if r.returncode == 0 else f'{prog}: {(r.stderr.strip().splitlines() or ["erro"])[-1]}'

def site(pasta):
    s = open(f'{pasta}/dados.js').read(); return json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))

def problemas(a, n):
    """Compara o site de antes com o novo. Dado público some pouco; queda grande é sinal de falha na fonte."""
    if not n['itens'] or not n['vereadores']: return ['os dados novos vieram vazios']
    if a['ano'] != n['ano']: return []
    p = []; conta = lambda d, v: sum(v in x['a'] for x in d['itens'])
    if len(n['itens']) < len(a['itens']) * .98: p.append(f'propostas caíram de {len(a["itens"])} para {len(n["itens"])}')
    if len(n['vereadores']) < len(a['vereadores']) - 2: p.append(f'vereadores caíram de {len(a["vereadores"])} para {len(n["vereadores"])}')
    p += [f'propostas de {v["nome"]} caíram de {conta(a, v["id"])} para {conta(n, v["id"])}' for v in a['vereadores'] if conta(n, v['id']) < conta(a, v['id']) * .9 - 1 and any(v['id'] == w['id'] for w in n['vereadores'])]
    leis = lambda d: sum(x['s'] == 'Virou lei' for x in d['itens'])
    if leis(n) < leis(a) * .95: p.append(f'leis caíram de {leis(a)} para {leis(n)}')
    return p

def principal():
    with tempfile.TemporaryDirectory() as t:
        nova = f'{t}/dados'; shutil.copytree('dados', nova)
        for prog in ('coletar.py', 'sessoes.py', 'diarias.py', 'processar.py'):
            erro = passo(prog, nova)
            if erro and prog in ('coletar.py', 'processar.py'): return [erro]
            if erro: avisos.append(f'{erro}. Mantive os dados anteriores desta parte.')
            if prog == 'diarias.py' and not erro:
                soma = lambda p: json.load(open(f'{p}/diarias-{ANO}.json'))['total_camara']
                if soma(nova) < soma('dados') * .9: shutil.copy(f'dados/diarias-{ANO}.json', nova); avisos.append('O total de diárias caiu mais de 10%. Mantive os dados anteriores desta parte.')
        antes, novo = site('dados'), site(nova); p = [] if '--forcar' in sys.argv else problemas(antes, novo)
        if p: return p
        if len(antes['vereadores']) != len(novo['vereadores']): avisos.append('Mudou a quantidade de vereadores ativos. Confira nomes e fotos.')
        # dados.js por último: é ele que o site lê
        for a in sorted(os.listdir(nova), key=lambda a: a == 'dados.js'): shutil.copy(f'{nova}/{a}', f'dados/.{a}.novo'); os.replace(f'dados/.{a}.novo', f'dados/{a}')
        print(f'Site atualizado: {len(novo["itens"])} propostas ({len(novo["itens"]) - len(antes["itens"]):+d}).')

erros = principal()
if erros: avisos[:0] = ['O site NÃO foi atualizado; continua com os últimos dados bons.'] + erros
open('avisos.txt', 'w').write(''.join(f'- {a}\n' for a in avisos))
if avisos: print('\nAvisos:\n' + open('avisos.txt').read())
sys.exit(1 if erros else 2 if avisos else 0)
