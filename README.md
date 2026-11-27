# FI DocFlow – versão 100% no navegador (GitHub Pages)

Site estático: o motor Python roda **dentro do navegador** (Pyodide). Os PDFs e planilhas **não saem do computador** do consultor
e não há servidor, banco de dados nem login.

## Publicar no GitHub Pages
1. Crie um repositório no GitHub e envie **o conteúdo desta pasta** (index.html, app.js, worker.js, style.css, `py/`, `.nojekyll`) na raiz.
2. *Settings › Pages › Build and deployment*: Source **Deploy from a branch**, branch `main`, pasta `/ (root)` › Save.
3. Em ~1 minuto o site fica em `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.
> Em contas gratuitas, o Pages exige repositório **público**. O código não contém dados de clientes, então isso é aceitável; os dados só existem na máquina de quem usa.

## Testar localmente antes de publicar
Navegadores bloqueiam o worker em `file://`. Na pasta, rode `python -m http.server 8000` e abra `http://localhost:8000`.

## Requisitos e limites
- Precisa de **internet** para carregar o Pyodide (cdn.jsdelivr.net) e as bibliotecas (PyPI) a cada abertura; o navegador guarda cache. A 1ª carga leva 1–2 min.
- Use navegador atual (Chrome, Edge, Firefox). PDFs muito grandes consomem a memória da aba.
- Sem OCR. A extração é heurística: ajuste `py/docflow/catalog.py` com os rótulos reais dos seus formulários.
- Modelo Word próprio: pode ser enviado direto na tela (campo opcional) — mesmos bookmarks/marcadores descritos em `py/docflow/mapping.py`.
- Versões fixadas: Pyodide 0.29.3, openpyxl 3.1.5, python-docx 1.2.0, pdfplumber 0.11.10, pdfminer.six 20260107. Se alguma deixar de existir, atualize em `worker.js`.
