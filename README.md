# FI Automations (GitHub Pages)

Hub de ferramentas da FI. Site 100% estático: o motor Python roda **dentro do navegador** (Pyodide); não há servidor, banco de dados nem login.

| Página | O que é |
|---|---|
| `index.html`, `hub.css` | **FI Automations**, tela inicial com os quatro cards (Planilhamentos, Dossiês, Clientes, FI Doc Flow) |
| `docflow.html` | **FI Doc Flow**: ferramentas em dois grupos (Incentivos: Contestação, Relatório anual MOVER; Financiamentos: Cronograma técnico e Prestação de contas, ambos Finep e BNDES) e **Biblioteca** de modelos em pastas, com busca (`lib.css`, `lib.js`, `modelos.js`) |
| `contestacao.html` | **Contestação**: Espelho (PDF) → dados (Excel / CSV) → planilha revisada → Word de contestação |
| `mover.html` | **Relatório anual MOVER**: formulário na plataforma → arquivo oficial `MOVER_[CNPJ]_[ANO].xlsx` |
| `cronograma.html` | **Cronograma técnico** (financiamento): formulário → planilha no layout do modelo |
| `prestacao.html` | **Prestação de contas**, uma só ferramenta para Finep e BNDES (subvenção/não reembolsável e reembolsável). Assistente de início de três perguntas; financiador, modalidade e tipo podem ser trocados na própria tela |
| `theme.css`, `fonts/` | Sistema visual (tokens, tipografia Inter e Inter Display hospedadas no próprio site, botões, formulários, tabelas, paleta de comandos). `style.css` mantém a estrutura das telas internas |
| `icons.js`, `ui.js`, `tip.js`, `cmdk.js` | Ícones, avisos e microinterações, dicas ao passar o mouse e a paleta de busca (Ctrl+K ou `/`) |
| `em-breve.html` | Página provisória das ferramentas ainda não construídas |

## Biblioteca de modelos (`modelos.js`)
Dez pastas (Ativo intangível, Ex-tarifário, FINAME, Financiamentos, Importação para inovação, Insumos para inovação, Lei de Informática (ZFM), Lei de TICs, Lei do Bem, MOVER) e doze tipos de documento. Cada modelo tem versão, status (vigente, em revisão, obsoleto), responsável, histórico e a lista do que o consultor preenche. O arquivo é gerado por `tools/gen_modelos.py`; só Contestação, Relatório anual MOVER, Cronograma técnico e Prestação de contas têm fluxo real, os demais itens são ilustrativos. Para um catálogo real, ajuste a lista em `tools/gen_modelos.py` e rode `python tools/gen_modelos.py`; coloque os .docx em `model/` (em repositório privado ou intranet).

## MOVER, relatório anual (`mover.html`)
O consultor preenche os campos **dentro da plataforma** (Identificação, Créditos Mover, P&D, Ativos fixos, Desempenho), com validação ao vivo, totais calculados e orientações oficiais de cada campo, que aparecem ao passar o mouse sobre o próprio campo ou sobre o ícone “i” (56 de 56 campos e as unidades operacionais; lidas do template). Na revisão aparecem as 19 verificações da aba VALIDAÇÃO e, ao final, o arquivo **MOVER_[CNPJ]_[ANO].xlsx** é gerado a partir do template oficial v3.1 (`model/mover_relatorio_template_v3.xlsx`): estrutura, proteções, validações e aba oculta CONSOLIDADO preservadas; só as células amarelas recebem valores. Vários relatórios ficam como rascunhos no navegador (localStorage) e podem ser gerados em lote (zip + `Conferencia.xlsx`). Também abre um arquivo MOVER já preenchido para edição.
- **Situação cadastral (PDF da Receita)** preenche CNPJ, razão social e a primeira unidade (`py/docflow/situacao.py`). Também alimenta endereço e CNPJ no Resumo da contestação.
- Se o MDIC publicar nova versão do template, troque o arquivo, ajuste `FIELDS` em `py/docflow/mover.py` e rode `python tools/gen_mover_schema.py` para regerar `mover-schema.js`.
- O openpyxl não preserva o painel de tarefas (webextension), configurações de impressora e customXml do arquivo original (não afetam dados).

## Cronograma técnico (`cronograma.html`)
Formulário com dados cadastrais, período de referência (parcial/final, datas, meses) e atividades (limites de 60 e 150 caracteres, datas, progresso, justificativas). Gera a planilha no layout do modelo (`py/docflow/cronograma.py`), com logo opcional. O layout foi reproduzido a partir de uma foto do modelo; se o arquivo oficial for enviado, o gerador pode passar a preenchê-lo diretamente.

## Prestação de contas, Finep e BNDES (`prestacao.html`)
Uma ferramenta só. Ao criar uma prestação, um assistente pergunta financiador, modalidade e tipo; depois os três podem ser trocados na faixa acima do formulário (rubricas, limites e checklist são trocados junto, a menos que já tenham sido editados). Links diretos: `?novo=1` (abre o assistente) e `?m=finep-sub|finep-reemb|bndes-nr|bndes-reemb`. Mesmo fluxo de telas do MOVER: **Documentos de apoio, Identificação, Execução técnica, Orçamento, Despesas, Saldo e rendimentos, Checklist de entrega, Revisão e geração**. Rascunhos ficam no navegador.
- **Documentos de apoio** (`py/docflow/documentos.py`, mesmo motor de PDF da contestação): situação cadastral, NF-e (chave de acesso), NFS-e, extrato bancário, comprovante de pagamento, contrato ou termo, planilha de despesas (xlsx ou csv), planilha de orçamento e Cronograma técnico. Cada arquivo é identificado, vira despesas, pagamentos, atividades, rubricas ou sugestões de campos, e a **conciliação** preenche a data de pagamento das despesas a partir do extrato e dos comprovantes.
- **Conferência** (`py/docflow/prestacao.py`): período, CNPJ e CPF de fornecedores, despesas fora do período, duplicidades, documento e pagamento ausentes, rubrica acima do aprovado, limite de capital e de despesas operacionais, comprovação mínima do liberado, contrapartida, atividades da prestação final e saldo a devolver.
- **Saídas**: planilha (`Resumo` com SUMIFS por rubrica e valores em cache, `Despesas`, `Execução técnica`, `Anexos`, `Conferência`) e relatório técnico em Word. O layout é próprio, para conferência; para envio, transpor ao modelo oficial do financiador.
- **Rubricas, limites e checklists iniciais são pontos de partida** (`prestacao-schema.js`), editáveis na tela. Finep subvenção segue as rubricas e limites do manual público do Centelha (capital até 20%, 80% comprovado para a parcela seguinte); BNDES não reembolsável usa o teto de 5% de despesas operacionais e administrativas; os dois reembolsáveis não têm estrutura pública e devem ser ajustados ao contrato.
- Os leitores de nota, extrato e comprovante foram testados com PDFs sintéticos. Layouts reais variam por emissor e banco; o que não for reconhecido volta em branco para preenchimento manual.

## Contestação – fluxo
1. **Enviar o Espelho** (recibo do FormP&D em PDF com texto). A leitura usa a estrutura do formulário (negrito = rótulo, texto normal = valor, títulos por tamanho), então serve para o espelho de qualquer empresa. Cada rótulo desconhecido vai para a aba *Outros campos*; nada é descartado.
2. **Baixar os dados**: `.xlsx` ou `.zip` de CSVs (`;` e vírgula decimal, UTF-8). Colunas em cinza vêm do Espelho; em âmbar são do consultor (incluir no Word, glosado, aprovado, contestação, justificativa) + campos do *Resumo* (endereço, parecer, lote, data, responsável).
3. **Reenviar** qualquer um dos 2 formatos revisados. O sistema valida (IDs, Sim/Não, limites de caracteres, vínculos).
4. **Gerar Word** a partir de `model/modelo_contestacao.docx` — **sem bookmarks**. O modelo marca o que preencher com texto destacado em amarelo; o gerador acha cada parágrafo pelo rótulo, troca só o trecho amarelo, clona blocos por projeto/item e remove seções sem itens contestados. Ao final informa quantos marcadores amarelos ficaram sem preenchimento.
   - Botão menor ao lado: **Baixar planilha RH preenchida**.
   - Logo opcional (PNG/JPG) entra na capa, no lugar de “Logo da Empresa”.
   - Modelo próprio: pode ser enviado na tela (mesma estrutura de rótulos).

### Conferências automáticas na extração
Soma do RH × total do RH do projeto; RH + terceiros × valor do projeto na lista; soma dos projetos × total; dedução de custeio dos incentivos × total; RH e terceiros × *Relatório de preenchimento*.

## Publicar no GitHub Pages
1. Crie um repositório e envie **o conteúdo desta pasta** na raiz (inclui `.nojekyll`).
2. *Settings › Pages › Deploy from a branch* › `main` › `/ (root)`.
3. Em ~1 min: `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.
> Contas gratuitas exigem repositório público. O repositório não contém dados de clientes (o `model/` é só o modelo Word em branco).

## Abrir o site
Use sempre o endereço publicado no GitHub Pages. Abrindo os HTML direto do computador (`file://`), o navegador bloqueia o motor: as telas carregam, mas o chip do topo mostra “Motor indisponível” e nada é gerado.

## Requisitos e limites
- Internet para carregar Pyodide (jsdelivr) e bibliotecas (PyPI). 1ª carga: 1–2 min; depois fica em cache. A leitura de um PDF de ~90 páginas leva algum tempo no navegador.
- PDF precisa ter texto selecionável (sem OCR).
- Versões fixadas: Pyodide 0.29.3, openpyxl 3.1.5, python-docx 1.2.0, pdfplumber 0.11.10, pdfminer.six 20260107.
- `legacy/` guarda o protótipo 01 (fluxo Espelho + Parecer); não é usado pelo site.
- Código: `py/docflow/espelho_mcti.py` (extração), `dados.py` (tabelas, Excel/CSV, importação), `mover.py` (MOVER), `word_mcti.py` (Word), `prestacao.py` e `documentos.py` (prestação de contas), `situacao.py`, `cronograma.py`.
