# FI Automations (GitHub Pages)

Hub de ferramentas da FI. Site 100% estático: o motor Python roda **dentro do navegador** (Pyodide). PDFs, planilhas e Word **não saem do computador** do consultor; não há servidor, banco de dados nem login.

| Página | O que é |
|---|---|
| `index.html` | Tela principal **FI Automations** (4 cards: Planilhamentos, Dossiês, Clientes, FI Doc Flow) |
| `docflow.html` | **FI Doc Flow**: Espelho (PDF) → dados (Excel / CSV / JSON) → planilha revisada → Word de contestação |
| `em-breve.html` | Página provisória das ferramentas ainda não construídas |

## FI Doc Flow – fluxo
1. **Enviar o Espelho** (recibo do FormP&D em PDF com texto). A leitura usa a estrutura do formulário (negrito = rótulo, texto normal = valor, títulos por tamanho), então serve para o espelho de qualquer empresa. Cada rótulo desconhecido vai para a aba *Outros campos*; nada é descartado.
2. **Baixar os dados**: `.xlsx`, `.zip` de CSVs (`;` e vírgula decimal, UTF-8) ou `.json`. Colunas em cinza vêm do Espelho; em âmbar são do consultor (incluir no Word, glosado, aprovado, contestação, justificativa) + campos do *Resumo* (endereço, parecer, lote, data, responsável).
3. **Reenviar** qualquer um dos 3 formatos revisados. O sistema valida (IDs, Sim/Não, limites de caracteres, vínculos).
4. **Gerar Word** a partir de `model/modelo_contestacao.docx` — **sem bookmarks**. O modelo marca o que preencher com texto destacado em amarelo; o gerador acha cada parágrafo pelo rótulo, troca só o trecho amarelo, clona blocos por projeto/item e remove seções sem itens contestados. Ao final informa quantos marcadores amarelos ficaram sem preenchimento.
   - Botão menor ao lado: **Baixar planilha RH preenchida**.
   - Modelo próprio: pode ser enviado na tela (mesma estrutura de rótulos).

### Conferências automáticas na extração
Soma do RH × total do RH do projeto; RH + terceiros × valor do projeto na lista; soma dos projetos × total; dedução de custeio dos incentivos × total; RH e terceiros × *Relatório de preenchimento*.

## Publicar no GitHub Pages
1. Crie um repositório e envie **o conteúdo desta pasta** na raiz (inclui `.nojekyll`).
2. *Settings › Pages › Deploy from a branch* › `main` › `/ (root)`.
3. Em ~1 min: `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.
> Contas gratuitas exigem repositório público. O repositório não contém dados de clientes (o `model/` é só o modelo Word em branco).

## Testar localmente
`python -m http.server 8000` na pasta e abra `http://localhost:8000` (o worker não roda em `file://`).

## Requisitos e limites
- Internet para carregar Pyodide (jsdelivr) e bibliotecas (PyPI). 1ª carga: 1–2 min; depois fica em cache. A leitura de um PDF de ~90 páginas leva algum tempo no navegador.
- PDF precisa ter texto selecionável (sem OCR).
- Versões fixadas: Pyodide 0.29.3, openpyxl 3.1.5, python-docx 1.2.0, pdfplumber 0.11.10, pdfminer.six 20260107.
- `legacy/` guarda o protótipo 01 (fluxo Espelho + Parecer); não é usado pelo site.
- Código: `py/docflow/espelho_mcti.py` (extração), `dados.py` (tabelas, Excel/CSV/JSON, importação), `word_mcti.py` (Word).
