(() => {
const D = window.DADOS, tela = document.getElementById('conteudo'), dica = document.getElementById('dica'), PASSO = 20;
const sem = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), num = n => n.toLocaleString('pt-BR'), pl = (n, a, b) => `${num(n)} ${n === 1 ? a : b}`;
const dia = d => new Date(d + 'T12:00:00').toLocaleDateString('pt-BR', {day: 'numeric', month: 'long'});
const V = new Map(D.vereadores.map(v => [v.id, v])), nomeAutor = a => V.get(a)?.nome || a;
// três grupos fixos, com a mesma cor em todo o site
const GRUPOS = [['Projetos', 'c1', x => x.t.startsWith('Projeto')], ['Requerimentos', 'c2', x => x.t === 'Requerimento' || x.t === 'Moção'], ['Indicações', 'c3', x => x.t === 'Indicação']];
D.itens.forEach(x => { x.g = GRUPOS.findIndex(g => g[2](x)); x.b = sem([x.e, `${x.t} ${x.n}`, ...x.a.map(nomeAutor), ...x.l].join(' ')); });
const h = (tag, at = {}, ...f) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(at)) if (v != null && v !== false) k === 'class' ? e.className = v : k.startsWith('on') ? e[k] = v : e.setAttribute(k, v === true ? '' : v); e.append(...f.flat().filter(x => x != null && x !== false)); return e; };
const semFoto = e => { e.target.onerror = null; e.target.alt = ''; e.target.src = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 300"><rect width="240" height="300" fill="#dfe7f1"/><circle cx="120" cy="115" r="48" fill="#8fa3bd"/><path d="M30 300c0-62 40-104 90-104s90 42 90 104z" fill="#8fa3bd"/></svg>'); };
const rota = o => '#/busca?' + new URLSearchParams(Object.entries(o).filter(([, v]) => v)), conta = (l, f) => l.reduce((n, x) => n + !!f(x), 0);
const de = id => D.itens.filter(x => x.a.includes(id));

// ---------- dica dos gráficos ----------
const mostra = (e, t) => { const r = e.getBoundingClientRect(); dica.textContent = t; dica.hidden = false; const w = dica.offsetWidth; dica.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2)) + 'px'; dica.style.top = (r.top > 60 ? r.top - dica.offsetHeight - 10 : r.bottom + 10) + 'px'; };
const some = () => { dica.hidden = true; }; addEventListener('scroll', some, {passive: true});
const barras = (l, max = Math.max(...l.map(x => x.n), 1)) => h('div', {class: 'barras'}, l.map(x => h('a', {class: 'barra', href: x.href}, h('span', {class: 'nome'}, x.nome), h('span', {class: 'trilho'}, h('i', {style: `width:${x.n / max * 82}%`}), h('b', {}, num(x.n))))));
const legenda = () => h('div', {class: 'legenda'}, GRUPOS.map(([n, c]) => h('span', {}, h('i', {style: `background:var(--${c})`}), n)));

// ---------- lista ----------
function realce(txt, termos) {
  if (!termos.length) return [txt]; const alvo = sem(txt); if (alvo.length !== txt.length) return [txt];
  const cortes = []; for (const t of termos) for (let i = alvo.indexOf(t); i >= 0; i = alvo.indexOf(t, i + t.length)) cortes.push([i, i + t.length]);
  cortes.sort((a, b) => a[0] - b[0]); const r = []; let p = 0; for (const [a, b] of cortes) { if (a < p) continue; r.push(txt.slice(p, a), h('mark', {}, txt.slice(a, b))); p = b; } r.push(txt.slice(p)); return r;
}
function item(x, termos) {
  const autores = x.a.length > 3 ? [`${x.a.length} autores: ${x.a.map(nomeAutor).join(', ')}`] : x.a.flatMap((a, i) => [i ? ', ' : '', V.has(a) ? h('a', {href: `#/v/${a}`}, nomeAutor(a)) : a]);
  return h('li', {}, h('p', {class: 'meta'}, h('b', {}, `${x.t} nº ${x.n}`), h('span', {}, dia(x.d)), h('span', {}, autores.length ? autores : 'Sem autor informado')), h('h3', {}, realce(x.e, termos)),
    x.s && h('p', {class: 'sit'}, x.s + (x.f ? `: ${x.f.replace(/\.$/, '').toLowerCase()}` : '')),
    x.r && h('details', {}, h('summary', {}, 'Ver resultado da votação'), h('blockquote', {}, x.r)),
    h('p', {class: 'links'}, x.k && h('a', {href: x.k[1]}, `Ler a ${x.t.startsWith('Projeto de Lei') ? 'lei' : 'norma'} nº ${x.k[0]}`), x.p && h('a', {href: x.p}, 'Documento original'), h('a', {href: `https://sapl.castro.pr.leg.br/materia/${x.i}`}, 'Ver na Câmara')));
}
function lista(itens, termos = []) {
  let n = 0; const ul = h('ul', {class: 'lista'}), b = h('button', {type: 'button', onclick: () => { const p = ul.children.length; mais(); const a = ul.children[p]; if (a) { a.tabIndex = -1; a.focus({preventScroll: true}); } }}, 'Mostrar mais');
  const mais = () => { ul.append(...itens.slice(n, n += PASSO).map(x => item(x, termos))); b.hidden = n >= itens.length; }; mais(); return [ul, h('p', {}, b)];
}
// palavra do dia a dia → como a Câmara escreve
const POPULAR = {creche: ['cmei', 'educacao infantil'], 'quebra-mola': ['lombada', 'redutor'], lombada: ['redutor de velocidade', 'redutores de velocidade'], postinho: ['ubs', 'unidade basica'], remedio: ['medicament'], luz: ['iluminacao', 'luminaria']};
function filtrar(p) {
  const termos = sem(p.q || '').split(/\s+/).filter(t => t.length > 1);
  const acha = (x, t) => [t, ...(POPULAR[t.replace(/s$/, '')] || [])].some(k => x.b.includes(k));
  return [D.itens.filter(x => termos.every(t => acha(x, t)) && (!p.tipo || x.g === +p.tipo - 1) && (!p.lugar || x.l.includes(p.lugar)) && (!p.assunto || x.o.includes(p.assunto)) && (!p.autor || x.a.some(a => String(a) === p.autor)) && (!p.sit || x.s === p.sit)), termos.flatMap(t => [t, ...(POPULAR[t.replace(/s$/, '')] || [])])];
}

// ---------- gastos e presença ----------
const reais = n => 'R$\u00a0' + num(n), M = new Map(D.itens.map(x => [x.i, x])), G = D.diarias;
const SALARIO = {vereador: 8850, presidente: 9500, falta: 550, lei: 'https://sapl.castro.pr.leg.br/media/sapl/public/normajuridica/2024/4060/lei_no_4092-2024_-_estabelece_os_subsidios_dos_vereadores_para_a_legislatura_de_2025_a_2028.pdf', quemPreside: 3};
const diariasDe = id => G.diarias.filter(x => x.v === id), soma = l => l.reduce((n, x) => n + x.valor, 0);
const materia = i => h('a', {href: `https://sapl.castro.pr.leg.br/materia/${i}`}, `nº ${M.get(i)?.n ?? i}`);
const envio = G.envio ? new Date(G.envio + 'T12:00:00').toLocaleDateString('pt-BR') : 'o último envio';
const periodo = x => x.de === x.ate ? dia(x.de) : x.de.slice(5, 7) === x.ate.slice(5, 7) ? `${+x.de.slice(8)} a ${dia(x.ate)}` : `${dia(x.de)} a ${dia(x.ate)}`;
const faltasDe = id => D.presenca.flatMap(s => { const f = s.faltas.find(f => f.v === id); if (!f) return [];
  const outras = new Set([...s.todos, ...s.faltas.flatMap(o => o.m)].filter(m => !f.m.includes(m))); return [{...s, m: f.m, outras: outras.size, viagem: diariasDe(id).find(x => x.de <= s.d && s.d <= x.ate)}]; });
function falta(f, quem) {
  return h('li', {}, h('p', {class: 'meta'}, h('b', {}, dia(f.d)), h('span', {}, f.extra ? 'Sessão extraordinária' : 'Sessão ordinária')), quem && h('p', {}, h('a', {href: `#/v/${quem.id}`}, quem.nome)),
    h('p', {}, `Ausente na votação ${f.m.length === 1 ? 'do projeto ' : 'dos projetos '}`, f.m.flatMap((m, i) => [i ? (i === f.m.length - 1 ? ' e ' : ', ') : '', materia(m)]), '.'),
    f.viagem && h('p', {class: 'nota'}, `Tinha diária para a data: ${f.viagem.motivo}, em ${f.viagem.cidade}.`),
    f.outras > 0 && h('p', {class: 'nota'}, `Os registros divergem: ${pl(f.outras, 'outro projeto votado', 'outros projetos votados')} no mesmo dia não ${f.outras === 1 ? 'cita' : 'citam'} essa ausência.`));
}
const cobertura = () => `A Câmara anotou a presença em ${D.presenca.length} das ${D.sessoes} sessões que localizamos em ${D.ano}. Nas outras, não dá para saber quem faltou.${D.pendentes ? ` Há ${pl(D.pendentes, 'anotação nova', 'anotações novas')} em conferência.` : ''}`;
const gastos = () => {
  const L = D.vereadores.map(v => ({v, n: soma(diariasDe(v.id)), q: diariasDe(v.id).length})), max = Math.max(...L.map(x => x.n)), tv = soma(G.diarias);
  const F = D.presenca.flatMap(s => s.faltas.map(f => [s.d, V.get(f.v)])).reverse();
  return ['Gastos e presença', h('section', {class: 'abre'}, h('h1', {}, 'Gastos e presença'), h('p', {}, `Quanto a lei prevê de salário, quanto cada vereador recebeu para viajar e as faltas anotadas pela Câmara em ${D.ano}.`)),
    h('section', {class: 'bloco'}, h('h2', {}, 'Salário previsto em lei'), h('dl', {class: 'valores'}, [[reais(SALARIO.vereador), 'por mês, para cada vereador'], [reais(SALARIO.presidente), 'por mês, para quem preside a Câmara'], [reais(SALARIO.falta), 'de desconto por falta em sessão ordinária']].map(([a, b]) => h('div', {}, h('dt', {}, b), h('dd', {}, a)))),
      h('p', {class: 'leve'}, 'São valores brutos da ', h('a', {href: SALARIO.lei}, 'Lei nº 4.092/2024'), ', que vale de 2025 a 2028. Não são os valores pagos mês a mês. A lei permite reajuste anual, mas não encontramos reajuste para vereadores publicado em 2025 ou 2026.')),
    h('section', {class: 'bloco'}, h('h2', {}, `Diárias de viagem: ${reais(tv)}`), h('p', {}, `É dinheiro para hospedagem e alimentação em viagens a trabalho. Os vereadores receberam ${reais(tv)} em ${G.diarias.length} viagens de ${D.ano}, pelo que a Câmara informou ao Tribunal de Contas até ${envio}. Servidores da Câmara receberam mais ${reais(G.total_camara - tv - (G.outros_vereadores || 0))}.`),
      h('div', {class: 'barras'}, L.map(({v, n, q}) => h('a', {class: 'barra', href: `#/v/${v.id}`}, h('span', {class: 'nome'}, v.nome), h('span', {class: 'trilho'}, n > 0 && h('i', {style: `width:${n / max * 62}%`}), n ? h('b', {}, reais(n), h('span', {class: 'leve'}, ` em ${pl(q, 'viagem', 'viagens')}`)) : h('span', {class: 'leve'}, 'Nenhuma registrada'))))),
      h('p', {class: 'leve'}, 'As diárias são previstas em lei, e não receber não quer dizer que não viajou. Abra o nome para ver cada viagem e o motivo. Fonte: ', h('a', {href: G.fonte}, 'Tribunal de Contas do Paraná'), ', com dados enviados pela Câmara.')),
    h('section', {class: 'bloco'}, h('h2', {}, 'Faltas anotadas'), h('p', {}, cobertura()), h('p', {}, 'A anotação vale para o momento da votação e não traz o motivo. Quando a data coincide com uma viagem paga pela Câmara, avisamos.'), h('ul', {class: 'lista'}, F.map(([d, v]) => falta(faltasDe(v.id).find(f => f.d === d), v)))),
    h('section', {class: 'bloco'}, h('h2', {}, 'Outros gastos'), h('p', {}, 'A Câmara declara que não teve, de janeiro a novembro de 2026, ', h('a', {href: 'https://www.castro.pr.leg.br/cotas-para-exercicio-da-atividade-parlamentar/'}, 'cota parlamentar'), ', ', h('a', {href: 'https://www.castro.pr.leg.br/despesas-com-reembolso-2/'}, 'reembolso'), ', ', h('a', {href: 'https://www.castro.pr.leg.br/verbas-de-representacao-e-de-gabinete-1/'}, 'verba de gabinete'), ' nem ', h('a', {href: 'https://www.castro.pr.leg.br/gastos-com-cartao-corporativo-2/'}, 'cartão corporativo'), '. O pagamento de cada mês e o salário dos assessores estão no ', h('a', {href: 'https://camaracastro.atende.net/transparencia/'}, 'portal da transparência'), ' e ainda não aparecem aqui.'))];
};
const gastosDe = v => {
  const l = diariasDe(v.id), f = faltasDe(v.id).reverse();
  return h('div', {class: 'dois'}, h('section', {class: 'bloco'}, h('h2', {}, l.length ? `${reais(soma(l))} em diárias` : 'Diárias de viagem'), h('p', {class: 'leve'}, l.length ? `${pl(l.length, 'viagem', 'viagens')} em ${D.ano}, informadas até ${envio}.` : `Nenhuma em ${D.ano}, pelo que foi informado até ${envio}.`),
      l.length > 0 && h('details', {}, h('summary', {}, 'Ver cada viagem'), h('ul', {class: 'lista'}, l.slice().reverse().map(x => h('li', {}, h('p', {class: 'meta'}, h('b', {}, reais(x.valor)), h('span', {}, periodo(x)), h('span', {}, x.cidade)), h('p', {}, x.motivo))))),
      h('p', {}, `Salário previsto em lei: ${reais(v.id === SALARIO.quemPreside ? SALARIO.presidente : SALARIO.vereador)} por mês${v.id === SALARIO.quemPreside ? ', como presidente da Câmara' : ''}.`)),
    h('section', {class: 'bloco'}, h('h2', {}, f.length ? `Ausência anotada em ${pl(f.length, 'sessão', 'sessões')}` : 'Nenhuma falta anotada'), h('p', {class: 'leve'}, cobertura()), f.length > 0 && h('ul', {class: 'lista'}, f.map(x => falta(x))), h('p', {}, h('a', {href: '#/gastos'}, 'Entenda os gastos e a presença'))));
};

// ---------- telas ----------
const busca = () => h('form', {class: 'busca', role: 'search', onsubmit: e => { e.preventDefault(); location.hash = rota({q: e.target.q.value.trim()}); }}, h('label', {for: 'q'}, 'Procure sua rua, bairro ou assunto'), h('div', {}, h('input', {id: 'q', name: 'q', type: 'search', placeholder: 'Ex.: creche, lombada, Socavão', autocomplete: 'off'}), h('button', {}, 'Procurar')));
const gente = () => h('div', {class: 'gente'}, D.vereadores.map(v => h('a', {href: `#/v/${v.id}`}, h('img', {onerror: semFoto, src: `fotos/${v.id}.jpg`, alt: '', loading: 'lazy', width: 240, height: 300}), h('span', {}, h('strong', {}, v.nome), h('span', {class: 'leve'}, v.partido)))));
const SITUACOES = ['Virou lei', 'Aprovado e em vigor', 'Em andamento', 'Sem andamento informado', 'Retirado pelo autor', 'Arquivado', 'Vetado'];
const porSit = (l, extra = {}) => SITUACOES.map(s => ({nome: s, n: conta(l, x => x.s === s), href: rota({...extra, sit: s})})).filter(x => x.n);
const porAssunto = (l, extra = {}) => D.assuntos.map(a => ({nome: a, n: conta(l, x => x.o.includes(a)), href: rota({...extra, assunto: a})})).filter(x => x.n).sort((a, b) => b.n - a.n);

const inicio = () => {
  const P = D.itens.filter(x => x.g === 0), pref = conta(P, x => x.a.includes('Prefeitura'));
  return ['De olho na Câmara de Castro',
    h('section', {class: 'abre'}, h('h1', {}, `O que foi proposto na Câmara de Castro em ${D.ano}`), h('p', {}, `São ${num(D.itens.length)} propostas de vereadores e da Prefeitura. Veja quem pediu o quê, e o que virou lei.`), busca(), h('div', {class: 'placas'}, D.lugares.slice(0, 10).map(l => h('a', {class: 'placa', href: rota({lugar: l})}, l)))),
    h('div', {class: 'dois'}, h('section', {class: 'bloco'}, h('h2', {}, 'Assuntos mais citados'), h('p', {class: 'leve'}, 'Uma proposta pode tratar de mais de um assunto.'), barras(porAssunto(D.itens).slice(0, 10))),
      h('section', {class: 'bloco'}, h('h2', {}, `O que aconteceu com os ${num(P.length)} projetos`), h('p', {class: 'leve'}, `${num(pref)} deles vieram da Prefeitura. Requerimentos e indicações ficam fora desta conta.`), barras(porSit(P, {tipo: 1})))),
    h('section', {class: 'bloco'}, h('h2', {}, 'Escolha um vereador'), gente())];
};
const vereadores = () => {
  const L = D.vereadores.map(v => { const l = de(v.id); return {v, n: GRUPOS.map((_, g) => conta(l, x => x.g === g)), t: l.length}; }), max = Math.max(...L.map(x => x.t));
  return ['Vereadores', h('section', {class: 'abre'}, h('h1', {}, 'Os 13 vereadores, em ordem alfabética'.replace('13', D.vereadores.length)), h('p', {}, 'Quantidade não mede qualidade. Uma indicação é uma sugestão à Prefeitura, e um projeto pode virar lei. Abra cada nome para ver o que foi proposto.')),
    h('section', {class: 'bloco'}, h('h2', {}, `Propostas apresentadas em ${D.ano}`), legenda(),
      h('div', {class: 'barras'}, L.map(({v, n, t}) => h('div', {class: 'barra'}, h('span', {class: 'nome'}, h('a', {href: `#/v/${v.id}`}, v.nome)), h('span', {class: 'trilho'}, n.map((k, g) => { if (!k) return null; const txt = `${v.nome}: ${pl(k, GRUPOS[g][0].toLowerCase().replace('ões', 'ão').replace(/s$/, ''), GRUPOS[g][0].toLowerCase())}`; const e = h('i', {tabindex: 0, role: 'img', 'aria-label': txt, style: `width:${k / max * 82}%;background:var(--${GRUPOS[g][1]})`}); e.onmouseenter = e.onfocus = () => mostra(e, txt); e.onmouseleave = e.onblur = some; return e; }), h('b', {}, num(t)))))),
      h('details', {}, h('summary', {}, 'Ver em tabela'), h('div', {class: 'rolar'}, h('table', {}, h('thead', {}, h('tr', {}, ['Vereador', ...GRUPOS.map(g => g[0]), 'Total'].map(t => h('th', {scope: 'col'}, t)))), h('tbody', {}, L.map(({v, n, t}) => h('tr', {}, h('td', {}, v.nome), [...n, t].map(k => h('td', {}, num(k))))))))),
      h('p', {class: 'leve'}, 'Propostas assinadas por vários vereadores contam para cada um. Moções entram com os requerimentos.')), h('section', {class: 'bloco'}, h('h2', {}, 'Ver um por um'), gente())];
};
const vereador = id => {
  const v = V.get(+id); if (!v) return nada(); const l = de(v.id), n = GRUPOS.map((_, g) => conta(l, x => x.g === g)), P = l.filter(x => x.g === 0), junto = conta(l, x => x.a.length > 1), autor = {autor: v.id};
  return [v.nome, h('section', {class: 'perfil'}, h('img', {onerror: semFoto, src: `fotos/${v.id}.jpg`, alt: `Foto oficial de ${v.nome}`, width: 240, height: 300}), h('div', {}, h('h1', {class: 'placa'}, v.nome), h('p', {}, sem(v.civil) === sem(v.nome) ? v.partido : `${v.civil}, ${v.partido}`))),
    h('section', {class: 'bloco'}, h('h2', {}, `${pl(l.length, 'proposta', 'propostas')} em ${D.ano}`), barras(GRUPOS.map(([nome], g) => ({nome, n: n[g], href: rota({...autor, tipo: g + 1})}))), junto > 0 && h('p', {class: 'leve'}, `${pl(junto, 'foi assinada', 'foram assinadas')} em conjunto com outros vereadores.`)),
    h('div', {class: 'dois'}, h('section', {class: 'bloco'}, h('h2', {}, 'Assuntos'), barras(porAssunto(l, autor).slice(0, 8))), P.length > 0 && h('section', {class: 'bloco'}, h('h2', {}, 'O que aconteceu com os projetos'), barras(porSit(P, autor)))),
    gastosDe(v),
    h('section', {class: 'bloco'}, h('h2', {}, 'Tudo o que apresentou'), h('p', {}, h('a', {href: rota(autor)}, 'Filtrar por bairro ou assunto')), lista(l))];
};
const buscar = p => {
  const res = h('section', {class: 'bloco', 'aria-label': 'Resultados'}), f = h('form', {class: 'filtros', role: 'search', onsubmit: e => e.preventDefault()});
  const sel = (nome, rot, ops) => { const s = h('select', {id: `f-${nome}`, name: nome}, h('option', {value: ''}, 'Todos'), ops.map(([v, t]) => h('option', {value: v}, t))); s.value = p[nome] || ''; return h('div', {}, h('label', {for: s.id}, rot), s); };
  const q = h('input', {id: 'f-q', name: 'q', type: 'search', value: p.q || '', autocomplete: 'off'});
  f.append(h('div', {class: 'q'}, h('label', {for: 'f-q'}, 'Rua, bairro, assunto ou número'), q), sel('autor', 'Quem propôs', [...D.vereadores.map(v => [v.id, v.nome]), ['Prefeitura', 'Prefeitura'], ['Mesa da Câmara', 'Mesa da Câmara']]), sel('lugar', 'Lugar', D.lugares.slice().sort((a, b) => a.localeCompare(b, 'pt')).map(x => [x, x])), sel('assunto', 'Assunto', D.assuntos.map(x => [x, x])), sel('tipo', 'Tipo', GRUPOS.map((g, i) => [i + 1, g[0]])));
  const sit = h('div', {}); f.append(sit); sit.replaceWith(sel('sit', 'Situação', SITUACOES.map(x => [x, x])));
  const roda = () => { const o = Object.fromEntries(new FormData(f)), [l, termos] = filtrar(o); history.replaceState(null, '', rota(o)); res.replaceChildren(h('h2', {role: 'status'}, l.length ? pl(l.length, 'proposta encontrada', 'propostas encontradas') : 'Nada encontrado'), ...(l.length ? lista(l, termos) : [h('p', {}, 'Tente uma palavra só, como o nome da rua sem o número, ou tire um dos filtros.')])); };
  let e; f.oninput = () => { clearTimeout(e); e = setTimeout(() => f.isConnected && roda(), 160); }; roda();
  return ['Buscar propostas', h('section', {class: 'bloco'}, h('h1', {}, 'Buscar propostas'), f), res];
};
const como = () => {
  const P = D.itens.filter(x => x.g === 0), un = conta(P, x => /unanim/i.test(x.r)), li = (...x) => h('li', {}, ...x), p = (...x) => h('p', {}, ...x), h2 = t => h('h2', {}, t);
  return ['Como funciona', h('article', {class: 'texto'}, h('h1', {}, 'Como funciona'),
    p('Este site organiza dados que a Câmara de Castro já publica. Nenhum vereador recebe nota, e a ordem é sempre alfabética.'),
    h2('O que é cada proposta'), h('ul', {}, li('Projeto: texto que pode virar lei ou outra norma, se for aprovado.'), li('Requerimento: pedido formal, em geral de informações à Prefeitura. Também inclui votos de pesar.'), li('Indicação: sugestão para a Prefeitura fazer algo, como tapar um buraco. A Prefeitura não é obrigada a atender.')),
    h2('E como cada um votou?'), p(`A Câmara não publica o voto de cada vereador nos dados abertos. O que existe é um resumo escrito em parte dos projetos: em ${un} deles consta alguma aprovação “por unanimidade”. Não encontramos voto contrário registrado nesses resumos, mas isso não prova que não houve.`), p('Você pode pedir os votos nominais à Câmara pela Lei de Acesso à Informação, no ', h('a', {href: 'https://falabr.cgu.gov.br/web/PR/Castro'}, 'Fala.BR'), '.'),
    h2('E a presença?'), p(`Também não há lista de presença nos dados abertos. Usamos o que está escrito nos resumos de votação, como “ausente o vereador tal”. ${cobertura()} Quando dois registros do mesmo dia se contradizem, mostramos a divergência.`),
    h2('Cuidados ao ler os números'), h('ul', {}, li('Mais propostas não significa trabalho melhor. Vereador também fiscaliza, participa de comissões e atende a população.'), li('Os dados não dizem se um pedido foi atendido pela Prefeitura.'), li('“Sem andamento informado” quer dizer que a Câmara não registrou as etapas no sistema. O projeto pode ter andado.'), li('Propostas retiradas pelo autor continuam na conta de quem apresentou.'), li('Assuntos e lugares são achados por palavras no texto e podem falhar. A busca olha a descrição toda.')),
    h2('De onde vem'), p('Propostas e votações saem do ', h('a', {href: 'https://sapl.castro.pr.leg.br/'}, 'sistema oficial da Câmara'), ', e as diárias, do ', h('a', {href: G.fonte}, 'Tribunal de Contas do Paraná'), `, com cópia feita em ${new Date(D.coletado).toLocaleDateString('pt-BR')}. Cada proposta tem link para o documento original. Se algo estiver diferente, vale o que está na fonte oficial. Um registro de teste do sistema foi descartado.`))];
};
const nada = () => ['Página não encontrada', h('section', {class: 'abre'}, h('h1', {}, 'Esta página não existe'), h('p', {}, h('a', {href: '#/'}, 'Voltar ao início')))];
let primeira = true;
function ir() {
  some(); const [c, qs] = location.hash.replace(/^#\/?/, '').split('?'), [r, id] = c.split('/');
  if (location.hash === '#conteudo') return tela.focus();
  const [t, ...x] = r === '' ? inicio() : r === 'busca' ? buscar(Object.fromEntries(new URLSearchParams(qs))) : r === 'vereadores' ? vereadores() : r === 'v' ? vereador(id) : r === 'gastos' ? gastos() : r === 'como' ? como() : nada();
  document.title = r ? `${t} | De olho na Câmara de Castro` : t; tela.replaceChildren(...x.flat().filter(Boolean));
  document.querySelectorAll('nav a').forEach(a => a.getAttribute('href') === `#/${r}` || (r === 'v' && a.hash === '#/vereadores') ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  if (!primeira) { scrollTo(0, 0); tela.focus({preventScroll: true}); } primeira = false;
}
document.getElementById('quando').textContent = `Atualizado em ${new Date(D.coletado).toLocaleDateString('pt-BR')}.`;
addEventListener('hashchange', ir); ir();
})();
