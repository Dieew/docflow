"""Camada de dados do FI DocFlow: converte o resultado do extrator em TABELAS editáveis e exporta/importa
Excel (.xlsx), CSV (.zip com um CSV por aba) e JSON. O que for reenviado por qualquer um dos 3 formatos
volta ao mesmo modelo de dados que alimenta o gerador do Word.

Colunas  x = extraídas do Espelho (não editar)   c = preenchidas/editadas pelo consultor
"""
import io, re, csv, json, zipfile, datetime
from .espelho_mcti import fold, cat_code

SCHEMA = "fi-docflow/2"
SIM_NAO = ["Sim", "Não"]


def X(k, h, w=16, t="t"): return (k, h, "x", w, t)      # t: t=texto  m=moeda  n=número
def C(k, h, w=18, t="t"): return (k, h, "c", w, t)


_CONT = [C("incluir", "Incluir no Word (Sim/Não)", 12), C("valor_glosado", "Valor glosado (R$)", 15, "m"), C("valor_aprovado", "Valor aprovado (R$)", 15, "m"),
         C("valor_contestacao", "Valor da contestação (R$)", 15, "m"), C("justificativa", "Justificativa da contestação", 60)]

SHEETS = {
    "Resumo": [X("campo", "Campo", 38), X("valor", "Valor", 60)],
    "Projetos": [X("id", "ID", 8), X("numero", "Nº do projeto", 9), X("titulo", "Título do projeto", 40), X("valor_total", "Valor total (R$)", 16, "m"),
                 X("valor_rh", "RH (R$)", 15, "m"), X("valor_terceiros", "Terceiros (R$)", 15, "m"), X("categoria", "Categoria predominante (PB/PA/DE)", 22),
                 X("natureza", "Natureza do desenvolvimento", 22), X("area", "Área", 24), X("especificacao_area", "Especificação da área", 24),
                 X("palavras_chave", "Palavras-chave", 30), X("trl_inicial", "TRL/MRL inicial", 20), X("trl_final", "TRL/MRL final", 20),
                 X("continuo", "Projeto contínuo", 10), X("data_inicio", "Data de início", 12), X("data_termino", "Previsão de término", 12),
                 X("descricao", "Descrição do projeto", 50), X("elemento_novo", "Elemento tecnologicamente novo ou inovador", 50),
                 X("barreira", "Barreira ou desafio tecnológico", 50), X("metodologia", "Metodologia", 50),
                 X("atividades_ano_base", "Atividades no ano-base", 50), X("detalhamentos", "Detalhamentos adicionais", 40),
                 X("resultado_economico", "Resultado econômico", 40), X("resultado_inovacao", "Resultado de inovação", 40),
                 X("ods", "ODS", 28), X("ods_justificativa", "Justificativa ODS", 40), X("alinha_politicas", "Alinhado a políticas públicas", 12),
                 X("alinhamento_politicas", "Alinhamento com políticas", 40), X("justificativa_trl", "Justificativa dos níveis de maturidade", 40),
                 X("pagina", "Página no Espelho", 9, "n"),
                 C("incluir", "Incluir no Word (Sim/Não)", 12), C("motivo_parecer", "Motivo da não recomendação (parecer)", 36),
                 C("justificativa_parecer", "Justificativa do parecer", 44), C("encerramento_parecer", "Encerramento da justificativa (parecer)", 36),
                 C("justificativa", "Justificativa da contestação do projeto", 60)],
    "RH": [X("id", "ID", 9), X("projeto", "Nº do projeto", 9), X("item", "Item", 7), X("cpf", "CPF", 15), X("nome", "Nome completo", 28), X("sexo", "Sexo", 6),
           X("titulacao", "Titulação", 16), X("funcao", "Função no projeto", 20), X("horas", "Horas no ano", 10, "n"), X("dedicacao", "Dedicação", 11),
           X("valor_declarado", "Valor declarado (R$)", 16, "m"), X("atividade", "Atividades declaradas", 60), *_CONT],
    "Terceiros": [X("id", "ID", 9), X("projeto", "Nº do projeto", 9), X("numero", "Item", 7), X("origem", "Origem", 16), X("tipo", "Tipo (Espelho)", 26),
                  X("categoria_modelo", "Categoria no modelo", 20), X("cnpj", "CNPJ", 19), X("razao_social", "Razão social / fornecedor", 32), X("situacao", "Situação", 12),
                  X("embrapii", "Credenciada EMBRAPII", 10), X("tipo_servico", "Tipo de serviço", 22), X("centro_pesquisa", "Centro/departamento/grupo", 26),
                  X("valor_declarado", "Valor declarado (R$)", 16, "m"), X("descricao_servico", "Serviço realizado", 60), *_CONT],
    "Incentivos": [X("id", "ID", 8), X("rotulo", "Incentivo (texto do Espelho)", 70), X("valor_declarado", "Valor declarado (R$)", 16, "m"), *_CONT],
    "Programa": [X("id", "ID", 8), X("secao", "Seção do modelo", 44), C("item", "Nº do item", 10), C("identificacao", "Identificação / descrição do item", 40),
                 X("valor_declarado", "Valor declarado (R$)", 16, "m"), *_CONT],
    "Pesquisadores": [X("numero", "Nº", 6), X("cpf", "CPF", 16), X("nome", "Nome", 28), X("admissao_demissao", "Admissão / demissão", 22), X("titulacao", "Titulação", 14),
                      X("dedicacao", "Dedicação", 12), X("meses_trabalhados", "Meses trabalhados", 10)],
    "Relatório RH": [X("titulo", "Título", 24), X("parcial_n", "Parcial: nº pessoas", 12, "n"), X("parcial_valor", "Parcial: valor (R$)", 16, "m"), X("parcial_horas", "Parcial: horas", 11, "n"),
                     X("exclusiva_n", "Exclusiva: nº pessoas", 12, "n"), X("exclusiva_valor", "Exclusiva: valor (R$)", 16, "m"), X("exclusiva_horas", "Exclusiva: horas", 11, "n"),
                     X("total_valor", "Total (R$)", 16, "m"), X("total_horas", "Total horas", 11, "n")],
    "Relatório Dispêndios": [X("rotulo", "Dispêndio", 60), X("nivel", "Nível", 7, "n"), X("valor", "Valor ano-base (R$)", 18, "m")],
    "Validações": [X("verificacao", "Verificação", 48), X("relacionado", "Relacionado a", 16), X("esperado", "Esperado", 16, "m"), X("calculado", "Calculado", 16, "m"),
                   X("diferenca", "Diferença", 14, "m"), X("status", "Status", 34)],
    "Anexos": [C("nome", "Nome do documento", 44), C("descricao", "Breve indicação do conteúdo", 60)],
    "Outros campos": [X("secao", "Seção", 24), X("rotulo", "Rótulo do Espelho", 50), X("valor", "Valor", 60)],
}
ORDER = list(SHEETS)
RESUMO_EDIT = [  # campos que o consultor preenche para o documento Word
    ("empresa_word", "Razão social para o Word"), ("cnpj_word", "CNPJ para o Word"), ("sigla", "Sigla/nome curto (rodapé)"),
    ("logradouro", "Logradouro (Rua/Avenida/Estrada)"), ("numero_endereco", "Número"), ("cep", "CEP"), ("cidade", "Cidade"), ("uf", "Estado (UF)"),
    ("parecer_numero", "Parecer técnico nº (ex.: 1234/2025)"), ("lote", "Número do lote de liberação"), ("data_documento", "Data do documento (dd/mm/aaaa)"),
    ("responsavel", "Responsável (conforme cadastro no FormPD)"), ("obs_programa", "Observações gerais do programa (máx. 20.000)"),
    ("obs_finais", "Observações finais (máx. 4.000)"),
]

# seções do modelo Word que o consultor pode contestar no nível do programa
PROGRAMA_SECOES = ["Bens intangíveis", "Relação dos equipamentos nacionais adquiridos no ano base", "Relação dos equipamentos importados adquiridos no ano base",
                   "Aumento médio de pesquisadores em relação ao ano base anterior", "Gastos destinados ao registro e à manutenção de marcas, patentes e cultivares",
                   "Valor de até 20% com pesquisa e desenvolvimento de patente concedida ou cultivar", "Redução de IR na fonte incidente sobre as remessas",
                   "Art. 19-A da Lei nº 11.196/05"]


def money(v):
    if v is None or v == "": return None
    if isinstance(v, (int, float)): return float(v)
    s = str(v).replace("R$", "").strip()
    if not s: return None
    if "," in s: s = s.replace(".", "").replace(",", ".")
    try: return float(s)
    except ValueError: return None


# ---------------------------------------------------------------- extração -> tabelas
def to_tables(R, meta):
    T = {n: [] for n in ORDER}
    E = R["empresa"]
    resumo = [("Arquivo do Espelho", meta.get("arquivo", "")), ("Gerado em", meta.get("gerado_em", "")), ("Versão do esquema", SCHEMA),
              ("Razão social", E.get("razao_social", "")), ("CNPJ", E.get("cnpj", "")), ("Ano-base", E.get("ano_base", "")),
              ("Remetente", E.get("remetente_nome", "")), ("Expedição", E.get("expedicao", "")), ("Código de autenticidade", E.get("autenticidade", "")),
              ("Tipo de empresa", E.get("tipo_empresa", "")), ("Situação da empresa", E.get("situacao_empresa", "")), ("Origem do capital", E.get("origem_capital", "")),
              ("Relação com o grupo", E.get("relacao_grupo", "")), ("Receita operacional bruta (R$)", E.get("receita_bruta", "")),
              ("Receita líquida (R$)", E.get("receita_liquida", "")), ("Funcionários", E.get("n_funcionarios", "")), ("Prejuízo fiscal", E.get("prejuizo_fiscal", "")),
              ("Quantidade de projetos", len(R["projetos"])), ("Total do programa (R$)", R["total_programa"] if R["total_programa"] is not None else ""),
              ("Páginas do PDF", R["meta"]["n_paginas"])]
    for k, h in RESUMO_EDIT:
        default = {"empresa_word": E.get("razao_social", ""), "cnpj_word": E.get("cnpj", ""), "responsavel": E.get("remetente_nome", "")}.get(k, "")
        resumo.append((h, default))
    T["Resumo"] = [{"campo": a, "valor": b} for a, b in resumo]
    for p in R["projetos"]:
        c = p["campos"]; pid = "P%02d" % int(p["numero"])
        row = {k[0]: c.get(k[0], "") for k in SHEETS["Projetos"]}
        row.update({"id": pid, "numero": p["numero"], "valor_total": c.get("valor_total_lista", ""), "pagina": p["pagina"]})
        T["Projetos"].append(row)
        for r in p["rh"]:
            T["RH"].append({"id": "%s-RH%02d" % (pid, int(r["item"])), "projeto": p["numero"], "item": r["item"], "cpf": r["cpf"], "nome": r.get("nome", ""), "sexo": r.get("sexo", ""),
                            "titulacao": r.get("titulacao", ""), "funcao": r.get("funcao", ""), "horas": r.get("horas"), "dedicacao": r.get("dedicacao", ""),
                            "valor_declarado": r["valor"], "atividade": r.get("atividade", "")})
        for t in p["terceiros"]:
            tc = t["campos"]
            T["Terceiros"].append({"id": "%s-T%02d" % (pid, len([x for x in T["Terceiros"] if x["projeto"] == p["numero"]]) + 1),
                                   "projeto": p["numero"], "numero": t["numero"], "origem": t.get("origem", ""), "tipo": t["tipo"], "categoria_modelo": cat_code(t["tipo"]),
                                   "cnpj": tc.get("cnpj", ""), "razao_social": tc.get("razao_social", ""), "situacao": tc.get("situacao", ""), "embrapii": tc.get("embrapii", ""),
                                   "tipo_servico": tc.get("tipo_servico", ""), "centro_pesquisa": tc.get("centro_pesquisa", ""), "valor_declarado": tc.get("valor_total"),
                                   "descricao_servico": tc.get("descricao_servico", "")})
    for i, inc in enumerate(R["incentivos"], 1):
        T["Incentivos"].append({"id": "I%02d" % i, "rotulo": inc["rotulo"], "valor_declarado": inc["valor"]})
    d = R["dispendios_programa"]
    for i, s in enumerate(PROGRAMA_SECOES, 1):
        v = d.get("valor_total") if s.startswith("Gastos destinados") else None
        T["Programa"].append({"id": "G%02d" % i, "secao": s, "valor_declarado": v})
    T["Pesquisadores"] = [{k: e.get(k, "") for k in ("numero", "cpf", "nome", "admissao_demissao", "titulacao", "dedicacao", "meses_trabalhados")} for e in R["exclusivos"]]
    T["Relatório RH"] = list(R["relatorio_rh"])
    T["Relatório Dispêndios"] = list(R["relatorio_dispendios"])
    T["Validações"] = list(R["validacoes"])
    T["Anexos"] = []
    T["Outros campos"] = [{"secao": x["secao"], "rotulo": x["rotulo"], "valor": x["valor"]} for x in R["extras"]] + \
        [{"secao": "Sugestões", "rotulo": s["titulo"], "valor": s["texto"]} for s in R["sugestoes"]]
    return T


def resumo_dict(T):
    return {r["campo"]: r["valor"] for r in T.get("Resumo", [])}


def resumo_get(T, header):
    return str(resumo_dict(T).get(header, "") or "")


# ---------------------------------------------------------------- exportação
def _fmt(v, t, csv_mode=False):
    if v is None: return ""
    if t == "m" and isinstance(v, (int, float)):
        return ("%.2f" % v).replace(".", ",") if csv_mode else v
    if isinstance(v, float) and csv_mode: return ("%g" % v).replace(".", ",")
    return v


def write_xlsx(T, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter
    wb = Workbook(); wb.remove(wb.active)
    ws = wb.create_sheet("Leia-me")
    for i, line in enumerate([
        "FI DocFlow – planilha de dados do Espelho (esquema %s)" % SCHEMA,
        "",
        "Cabeçalho CINZA = dados extraídos do Espelho (não alterar). Cabeçalho ÂMBAR = campos que o consultor preenche.",
        "Marque 'Incluir no Word' = Sim nos projetos, itens e incentivos que entram na contestação. Informe glosado/aprovado/contestação e a justificativa.",
        "Na aba Resumo, preencha os campos em âmbar (endereço, parecer, lote, data, responsável).",
        "Depois de revisar, salve como .xlsx e reenvie ao FI DocFlow (aceita também o CSV .zip e o JSON baixados junto).",
        "Não renomeie abas nem cabeçalhos e não apague a coluna ID: ela liga os itens aos projetos.",
    ], 1):
        ws.cell(i, 1, line).font = Font(bold=(i == 1), size=13 if i == 1 else 11)
    ws.column_dimensions["A"].width = 140
    grey = PatternFill("solid", fgColor="D9DEE8"); amber = PatternFill("solid", fgColor="FFD966")
    thin = Side(style="thin", color="C9CED8")
    for name in ORDER:
        spec = SHEETS[name]; ws = wb.create_sheet(name[:31])
        for j, (k, h, kind, w, t) in enumerate(spec, 1):
            c = ws.cell(1, j, h); c.font = Font(bold=True); c.fill = amber if kind == "c" else grey
            c.alignment = Alignment(wrap_text=True, vertical="center"); ws.column_dimensions[get_column_letter(j)].width = w
        ws.row_dimensions[1].height = 34
        rows = T.get(name, [])
        if name == "Resumo":
            edit_headers = {h for _, h in RESUMO_EDIT}
        for i, r in enumerate(rows, 2):
            for j, (k, h, kind, w, t) in enumerate(spec, 1):
                v = r.get(k)
                c = ws.cell(i, j, _fmt(v, t))
                if t == "m": c.number_format = "#,##0.00"
                if w >= 30 or t == "t": c.alignment = Alignment(wrap_text=(w >= 30), vertical="top")
                if name == "Resumo" and k == "valor" and r.get("campo") in edit_headers: c.fill = PatternFill("solid", fgColor="FFF2CC")
        ws.freeze_panes = "B2" if name != "Resumo" else "A2"
        if rows: ws.auto_filter.ref = "A1:%s%d" % (get_column_letter(len(spec)), len(rows) + 1)
        for j, (k, *_r) in enumerate(spec, 1):
            if k == "incluir" and rows:
                dv = DataValidation(type="list", formula1='"Sim,Não"', allow_blank=True); ws.add_data_validation(dv)
                dv.add("%s2:%s%d" % (get_column_letter(j), get_column_letter(j), len(rows) + 1))
    meta = wb.create_sheet("_meta"); meta.sheet_state = "hidden"
    meta.append(["schema", SCHEMA]); meta.append(["gerado_em", datetime.datetime.now().isoformat(timespec="seconds")])
    wb.save(path)


def write_csv_zip(T, path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, name in enumerate(ORDER, 1):
            spec = SHEETS[name]; b = io.StringIO()
            w = csv.writer(b, delimiter=";", lineterminator="\r\n")
            w.writerow([h for _, h, *_ in spec])
            for r in T.get(name, []):
                w.writerow([_fmt(r.get(k), t, True) for k, _, _, _, t in spec])
            z.writestr("%02d_%s.csv" % (n, re.sub(r"\W+", "_", fold(name))), "﻿" + b.getvalue())
        z.writestr("_schema.txt", SCHEMA + "\r\nUTF-8 com BOM, separador ';', decimal ','.\r\n")


def write_json(T, path):
    with open(path, "w", encoding="utf8") as f:
        json.dump({"schema": SCHEMA, "tables": T}, f, ensure_ascii=False, indent=1, default=str)


# ---------------------------------------------------------------- importação
def _typed(spec, raw):
    out = {}
    for (k, h, kind, w, t), v in zip(spec, raw):
        if t == "m": out[k] = money(v)
        elif t == "n":
            m = money(v); out[k] = m if m is not None else (v if v not in ("", None) else None)
        else: out[k] = "" if v is None else (str(v).strip() if not isinstance(v, str) else v.strip())
    return out


def _by_header(spec, headers):
    idx = {}
    want = {fold(h): i for i, (k, h, *_r) in enumerate(spec)}
    for j, h in enumerate(headers):
        f = fold(h)
        if f in want: idx[want[f]] = j
    return idx


def _rows_to_table(name, header, rows, issues):
    spec = SHEETS[name]
    idx = _by_header(spec, header)
    missing = [spec[i][1] for i in range(len(spec)) if i not in idx]
    if missing: issues.append(("bloqueio" if name in ("Projetos", "RH", "Terceiros") and any(spec[i][0] in ("id", "projeto", "numero") for i in range(len(spec)) if i not in idx) else "aviso",
                                name, "Cabeçalho(s) não encontrado(s): " + "; ".join(missing)))
    out = []
    for r in rows:
        if not any(v not in (None, "") for v in r): continue
        raw = [(r[idx[i]] if i in idx and idx[i] < len(r) else None) for i in range(len(spec))]
        out.append(_typed(spec, raw))
    return out


def read_any(path, filename=""):
    """Lê .xlsx, .zip (CSV) ou .json -> (tabelas, problemas[(nivel, local, msg)])."""
    issues = []; T = {}
    low = (filename or path).lower()
    if low.endswith(".json"):
        j = json.load(open(path, encoding="utf8")); T = j.get("tables", {})
        for n in ORDER: T.setdefault(n, [])
    elif low.endswith(".zip"):
        z = zipfile.ZipFile(path)
        names = {fold(re.sub(r"^\d+_", "", n.rsplit("/", 1)[-1]).rsplit(".", 1)[0].replace("_", " ")): n for n in z.namelist() if n.lower().endswith(".csv")}
        for name in ORDER:
            n = names.get(fold(name))
            if not n: issues.append(("aviso" if name not in ("Projetos", "Resumo") else "bloqueio", name, "CSV da aba não encontrado no .zip")); T[name] = []; continue
            txt = z.read(n).decode("utf-8-sig")
            rd = list(csv.reader(io.StringIO(txt), delimiter=";"))
            if not rd: T[name] = []; continue
            T[name] = _rows_to_table(name, rd[0], rd[1:], issues)
    else:
        from openpyxl import load_workbook
        wb = load_workbook(path, data_only=True, read_only=True)
        sheets = {fold(s): s for s in wb.sheetnames}
        for name in ORDER:
            s = sheets.get(fold(name[:31]))
            if not s: issues.append(("bloqueio" if name in ("Projetos", "Resumo") else "aviso", name, "Aba não encontrada na planilha")); T[name] = []; continue
            it = wb[s].iter_rows(values_only=True)
            header = next(it, None)
            T[name] = _rows_to_table(name, [str(h or "") for h in header], list(it), issues) if header else []
    return T, issues


def validate_tables(T, issues=None):
    """Problemas que impedem ou alertam a geração do Word."""
    I = list(issues or [])
    pn = {str(p["numero"]) for p in T.get("Projetos", [])}
    ids = [p["id"] for p in T.get("Projetos", [])]
    if len(ids) != len(set(ids)): I.append(("bloqueio", "Projetos", "IDs de projeto repetidos."))
    if not T.get("Projetos"): I.append(("bloqueio", "Projetos", "Nenhum projeto na planilha."))
    for sh in ("RH", "Terceiros"):
        for r in T.get(sh, []):
            if str(r.get("projeto")) not in pn: I.append(("bloqueio", sh, "Item %s referencia o projeto %s, que não existe na aba Projetos." % (r.get("id"), r.get("projeto"))))
    for sh in ("Projetos", "RH", "Terceiros", "Incentivos", "Programa"):
        for r in T.get(sh, []):
            inc = (r.get("incluir") or "").strip()
            if inc and fold(inc) not in ("sim", "nao"): I.append(("bloqueio", sh, "%s: 'Incluir no Word' deve ser Sim ou Não (veio '%s')." % (r.get("id") or r.get("secao"), inc)))
            if fold(inc) == "sim" and sh in ("RH", "Terceiros", "Incentivos", "Programa") and not (r.get("justificativa") or "").strip():
                I.append(("aviso", sh, "%s está marcado para o Word sem justificativa." % (r.get("id") or r.get("secao"))))
            if sh in ("RH",) and len(r.get("justificativa") or "") > 1500:
                I.append(("bloqueio", sh, "%s: justificativa excede 1.500 caracteres (%d)." % (r["id"], len(r["justificativa"]))))
            if len(r.get("justificativa") or "") > 20000:
                I.append(("bloqueio", sh, "%s: justificativa excede 20.000 caracteres." % (r.get("id") or r.get("secao"))))
    res = resumo_dict(T)
    for k, h in RESUMO_EDIT[:2] + RESUMO_EDIT[8:9]:
        if not str(res.get(h, "") or "").strip(): I.append(("aviso", "Resumo", "Campo '%s' vazio: o marcador do Word ficará sem preenchimento." % h))
    return I


def write_rh_xlsx(T, path):
    """Planilha só de RH (uma linha por profissional, com o título do projeto), pronta para revisão/preenchimento."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    tit = {str(p["numero"]): p.get("titulo", "") for p in T.get("Projetos", [])}
    spec = SHEETS["RH"]
    wb = Workbook(); ws = wb.active; ws.title = "RH"
    cols = [("Título do projeto", 40)] + [(h, w) for _, h, kind, w, t in spec]
    grey = PatternFill("solid", fgColor="D9DEE8"); amber = PatternFill("solid", fgColor="FFD966")
    for j, (h, w) in enumerate(cols, 1):
        c = ws.cell(1, j, h); c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True, vertical="center")
        c.fill = amber if j > 1 and spec[j - 2][2] == "c" else grey; ws.column_dimensions[get_column_letter(j)].width = w
    for i, r in enumerate(T.get("RH", []), 2):
        ws.cell(i, 1, tit.get(str(r.get("projeto")), ""))
        for j, (k, h, kind, w, t) in enumerate(spec, 2):
            c = ws.cell(i, j, _fmt(r.get(k), t))
            if t == "m": c.number_format = "#,##0.00"
            if w >= 30: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"; ws.auto_filter.ref = "A1:%s%d" % (get_column_letter(len(cols)), max(2, len(T.get("RH", [])) + 1))
    wb.save(path)
