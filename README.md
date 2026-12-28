# De olho na Câmara de Castro

Site independente com as propostas dos vereadores de Castro (PR), a partir dos dados abertos do SAPL.

Abrir: dê dois cliques em `index.html`, ou rode
`python3 -m http.server 8781 --bind 127.0.0.1`, nesta pasta, e abra http://localhost:8781

## Atualizar
`python3 atualizar.py` busca tudo, confere e só então troca os dados do site. Se a fonte falhar ou vier com queda grande, o site fica como estava. Os avisos vão para `avisos.txt`. Use `--forcar` só se a queda for verdadeira.

`python3 conferir.py` mostra cada falta nova com o texto da Câmara e pergunta se pode entrar. Falta sem conferência não aparece no site.

`.github/workflows/atualizar.yml` roda isso todo dia às 5h17 e publica. Precisa de Settings > Pages > Source em "GitHub Actions". Avisos viram uma "issue", sem nomes. Depois de conferir faltas, envie ao GitHub o arquivo `dados/faltas-conferidas-ANO.json`.

`ano.txt` diz qual ano o site mostra. Para virar o ano: crie `dados/sessoes-ANO.json` com o endereço da nova página de sessões, confira a lei do salário em `site.js` e troque o número.

- `processar.py` guarda o nome popular de cada vereador (tirado do site da Câmara), as palavras de cada assunto e os lugares. Revise quando mudar a legislatura ou entrar suplente.
- Fotos: Câmara Municipal de Castro. Se a Câmara pedir, apague o arquivo em `fotos/`; o site mostra uma silhueta no lugar.
- Fonte: Overpass (OFL).
- Diárias: `diarias.py` lê o arquivo aberto do TCE-PR e reconhece vereador pelo nome, porque o cargo às vezes vem "Não localizado". Motivos já escritos em `diarias-ANO.json` são mantidos.
- Presença: `processar.py` lê “ausente” e “todos presentes” nos resumos de votação. `dados/sessoes-2026.json` tem as datas das sessões; `sessoes.py` acrescenta as ordinárias, e as extraordinárias são à mão.
- Salário: valores da Lei 4.092/2024, em `SALARIO` no `site.js`. O portal da transparência tem verificação antirrobô; o pago por mês precisa ser baixado por uma pessoa.
- Limites: não há voto nominal, lista oficial de presença nem atendimento de pedidos nos dados abertos.
