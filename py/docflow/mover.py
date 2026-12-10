"""Programa MOVER, Relatório Anual: preenche o template oficial (.xlsx) a partir de uma planilha de coleta.

Fluxo: coleta (uma linha por empresa) -> conferência -> um arquivo oficial por CNPJ (MOVER_[CNPJ]_[ANO].xlsx).
O template oficial nunca é alterado na estrutura: só as células editáveis (amarelas) recebem valores.
"""
import io, re, zipfile, datetime
import openpyxl
from lxml import etree
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

TEMPLATE = "/pkg/model/mover_relatorio_template_v3.xlsx"
_CACHE = {}

# ------------------------------------------------------------------ campos (aba, célula) do template v3
# tipo: cnpj | text | ano | money | int | pct | iafie | dec10 | dec250 | tec | mtm | uf | free
def _f(key, grupo, rotulo, aba, cel, tipo): return dict(key=key, grupo=grupo, rotulo=rotulo, aba=aba, cel=cel, tipo=tipo)
DC, CR, PD, AF, DE = "DADOS CADASTRAIS", "CRÉDITOS MOVER", "P&D", "ATIVOS FIXOS", "DESEMPENHO"
CATS_AF = ["Máquinas e equipamento para produção", "Ferramentaria e moldes", "Obras civis e expansão de capacidade", "Digitalização e Indústria 4.0", "Infraestrutura de P&D", "Logística interna"]
FIELDS = [
    _f("cnpj", "Identificação", "CNPJ", DC, "B6", "cnpj"),
    _f("razao", "Identificação", "Razão social", DC, "B7", "text"),
    _f("ano", "Identificação", "Ano-base do relatório", DC, "B8", "ano"),
    _f("cred_pd", "Créditos Mover", "Crédito autorizado, P&D (R$)", CR, "B7", "money"),
    _f("cred_np", "Créditos Mover", "Crédito autorizado, Novo Produto (R$)", CR, "B8", "money"),
    _f("cred_rel", "Créditos Mover", "Crédito autorizado, Relocalização (R$)", CR, "B9", "money"),
    _f("cred_apur", "Créditos Mover", "Crédito apurado no período (R$)", CR, "B12", "money"),
    _f("cred_util", "Créditos Mover", "Crédito utilizado no período (R$)", CR, "B13", "money"),
]
for i, c in enumerate("B6 B7 B8 B9".split(), 1):
    FIELDS.append(_f("pd_t%d" % i, "P&D", "Dispêndio em P&D, %dº trimestre (R$)" % i, PD, c, "money"))
for key, nome, r in (("inpi", "Patentes depositadas no INPI", 15), ("int", "Patentes depositadas internacionalmente", 16), ("sw", "Registro de software", 17), ("di", "Registro de desenho industrial", 18)):
    FIELDS.append(_f("pi_" + key, "P&D", nome + " (quantidade)", PD, "B%d" % r, "int"))
    FIELDS.append(_f("pi_%s_area" % key, "P&D", nome + " (área tecnológica)", PD, "C%d" % r, "free"))
FIELDS += [
    _f("ict_aut_n", "P&D", "Projetos com ICTs autônomos (nº)", PD, "B23", "int"),
    _f("ict_aut_v", "P&D", "Montante repassado a ICTs autônomos (R$)", PD, "C23", "money"),
    _f("univ_n", "P&D", "Projetos com universidades, fundações e ICTs vinculados (nº)", PD, "B24", "int"),
    _f("univ_v", "P&D", "Montante repassado a universidades, fundações e ICTs vinculados (R$)", PD, "C24", "money"),
]
for i, nome in enumerate(CATS_AF):
    FIELDS.append(_f("af%d_v" % (i + 1), "Ativos fixos", nome + " (R$)", AF, "C%d" % (7 + i), "money"))
for i, nome in enumerate(CATS_AF):
    FIELDS.append(_f("af%d_uf" % (i + 1), "Ativos fixos", nome + " (UF)", AF, "D%d" % (7 + i), "uf"))
FIELDS += [
    _f("rol", "Desempenho", "Receita operacional líquida (R$)", DE, "B6", "money"),
    _f("exp_sul", "Desempenho", "Exportações, América do Sul e Central (R$)", DE, "B9", "money"),
    _f("exp_norte", "Desempenho", "Exportações, América do Norte (R$)", DE, "B10", "money"),
    _f("exp_eur", "Desempenho", "Exportações, Europa (R$)", DE, "B11", "money"),
    _f("exp_afr", "Desempenho", "Exportações, África (R$)", DE, "B12", "money"),
    _f("exp_asia", "Desempenho", "Exportações, Ásia e Oceania (R$)", DE, "B13", "money"),
    _f("mercados", "Desempenho", "Número de mercados qualificados atendidos", DE, "B16", "int"),
]
for i, c in enumerate("BCDE", 1):
    FIELDS.append(_f("idm%d" % i, "Desempenho", "IDM apurado, %dº trimestre (0 a 10)" % i, DE, c + "18", "dec10"))
FIELDS += [
    _f("massa", "Desempenho", "Massa salarial (R$)", DE, "B22", "money"),
    _f("emp_prod", "Desempenho", "Empregados em produção", DE, "B23", "int"),
    _f("emp_pd", "Desempenho", "Empregados em P&D", DE, "B24", "int"),
    _f("emp_adm", "Desempenho", "Empregados administrativos", DE, "B25", "int"),
    _f("taxa", "Desempenho", "Taxa de utilização da capacidade instalada (0 a 100)", DE, "B29", "pct"),
    _f("iafie", "Desempenho", "IAFIE1 ou IAFIE2 apurado", DE, "B30", "iafie"),
    _f("itpa", "Desempenho", "ITPA apurado (0 a 250)", DE, "B31", "dec250"),
    _f("tec", "Desempenho", "ITPA, tecnologia", DE, "B32", "tec"),
    _f("mtm", "Desempenho", "ITPA, maturidade tecnológica da manufatura", DE, "B33", "mtm"),
]
BY_KEY = {f["key"]: f for f in FIELDS}
BY_LABEL = {}

# as 19 verificações da aba VALIDAÇÃO (rótulo, campos, regra: todos preenchidos)
CHECKS = [
    ("CNPJ", ["cnpj"]), ("Razão social", ["razao"]), ("Ano-base", ["ano"]),
    ("Crédito financeiro autorizado", ["cred_pd", "cred_np", "cred_rel"]), ("Crédito apurado", ["cred_apur"]), ("Crédito utilizado", ["cred_util"]),
    ("Dispêndio em P&D", ["pd_t1", "pd_t2", "pd_t3", "pd_t4"]), ("Propriedade intelectual", ["pi_inpi", "pi_int", "pi_sw", "pi_di"]),
    ("Projetos com ICT", ["ict_aut_n", "univ_n"]), ("Investimentos em ativo fixo", ["af%d_v" % i for i in range(1, 7)]),
    ("Receita operacional líquida", ["rol"]), ("Exportações por macrorregião", ["exp_sul", "exp_norte", "exp_eur", "exp_afr", "exp_asia"]),
    ("Mercados qualificados", ["mercados"]), ("IDM por trimestre", ["idm1", "idm2", "idm3", "idm4"]), ("Massa salarial", ["massa"]),
    ("Número de empregados", ["emp_prod", "emp_pd", "emp_adm"]), ("Taxa de utilização da capacidade", ["taxa"]), ("IAFIE", ["iafie"]),
    ("ITPA, tecnologia e maturidade", ["itpa", "tec", "mtm"]),
]
UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
GRUPOS = ["Identificação", "Créditos Mover", "P&D", "Ativos fixos", "Desempenho"]


# ------------------------------------------------------------------ utilidades
def _norm(s): return re.sub(r"\s+", " ", str(s or "").strip().lower())
for _f_ in FIELDS: BY_LABEL[_norm(_f_["rotulo"])] = _f_

def _tpl_bytes():
    if "b" not in _CACHE: _CACHE["b"] = open(TEMPLATE, "rb").read()
    return _CACHE["b"]

def listas():
    """Listas suspensas lidas do próprio template (se o modelo mudar, a coleta acompanha)."""
    if "l" in _CACHE: return _CACHE["l"]
    wb = openpyxl.load_workbook(io.BytesIO(_tpl_bytes()))
    def dv_list(ws, cell):
        for dv in ws.data_validations.dataValidation:
            if dv.type == "list" and cell in str(dv.sqref).replace(":", " ").split() + [str(dv.sqref)] or (dv.type == "list" and str(dv.sqref).startswith(cell)):
                return dv.formula1
        return None
    anos = [int(x) for x in re.findall(r"\d{4}", dv_list(wb[DC], "B8") or "2024,2025,2026,2027,2028")]
    at = [x.strip() for x in (dv_list(wb[DC], "B13") or "").strip('"').split(",") if x.strip()]
    ia = [x.strip() for x in (dv_list(wb[DE], "B30") or '"Não se Aplica"').strip('"').split(",")]
    de = wb[DE]
    tec = [de.cell(r, 1).value for r in range(52, 78) if de.cell(r, 1).value]
    mtm = [de.cell(r, 2).value for r in range(52, 58) if de.cell(r, 2).value]
    _CACHE["l"] = dict(anos=anos, atividades=at, iafie=ia, tec=tec, mtm=mtm)
    return _CACHE["l"]

def parse_num(v):
    if v is None or (isinstance(v, str) and not v.strip()): return None
    if isinstance(v, bool): raise ValueError("valor inválido")
    if isinstance(v, (int, float)): return float(v)
    s = str(v).strip().replace("R$", "").replace(" ", "").replace(" ", "")
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s): s = s.replace(".", "").replace(",", ".")
    elif "," in s: s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s): s = s.replace(".", "")
    return float(s)

def cnpj_digits(v):
    return re.sub(r"\D", "", str(int(v)) if isinstance(v, float) and v == int(v) else str(v or ""))

def cnpj_ok(d):
    if len(d) != 14 or len(set(d)) == 1: return False
    def dv(base):
        w = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] if len(base) == 12 else [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        r = sum(int(a) * b for a, b in zip(base, w)) % 11
        return "0" if r < 2 else str(11 - r)
    return d[12] == dv(d[:12]) and d[13] == dv(d[:12] + d[12])

def cnpj_fmt(d): return "%s.%s.%s/%s-%s" % (d[:2], d[2:5], d[5:8], d[8:12], d[12:])

def _tipo_msg(t):
    return {"money": "valor em reais", "int": "número inteiro", "dec10": "número de 0 a 10", "dec250": "número de 0 a 250", "pct": "número de 0 a 100"}.get(t, "valor")


# ------------------------------------------------------------------ planilha de coleta
def _estilos():
    navy = "15139D"; amar = "FFE699"
    return dict(
        grp=(Font(bold=True, color="FFFFFF", name="Calibri", size=10), PatternFill("solid", fgColor="15139D")),
        hdr=(Font(bold=True, color="14213D", name="Calibri", size=10), PatternFill("solid", fgColor="DDE6FA")),
        cel=PatternFill("solid", fgColor=amar), thin=Side(style="thin", color="C9D2E6"))

def _fmt_for(t):
    return {"money": '"R$" #,##0.00', "int": "#,##0", "dec10": "0.00", "dec250": "0.00", "pct": "0.0"}.get(t, "General")

def montar_coleta(linhas=None, unidades=None, aviso_exemplo=False):
    """Gera a planilha de coleta (xlsx, bytes). linhas: lista de dicts {key: valor}."""
    L = listas(); E = _estilos(); linhas = linhas or []; unidades = unidades or []
    wb = openpyxl.Workbook()
    wi = wb.active; wi.title = "Como preencher"
    txt = ["MOVER, Relatório Anual: planilha de coleta", "",
           "1. Uma linha por empresa na aba Empresas (um relatório por CNPJ).",
           "2. Preencha as células. Quando não houver valor, informe 0: campo vazio conta como pendente.",
           "3. Valores monetários em reais. Taxa de utilização: número de 0 a 100 (ex.: 85 para 85%).",
           "4. Unidades operacionais: aba Unidades, uma linha por unidade (CNPJ, município/UF e atividade).",
           "5. Use as listas suspensas onde existirem. Não altere os títulos das colunas.",
           "6. Envie esta planilha ao FI Doc Flow para conferir e gerar os arquivos oficiais MOVER_[CNPJ]_[ANO].xlsx."]
    if aviso_exemplo: txt.insert(1, "EXEMPLO COM DADOS FICTÍCIOS: as empresas desta planilha não existem.")
    for i, t in enumerate(txt, 1):
        wi.cell(i, 1, t).font = Font(bold=(i == 1), size=13 if i == 1 else 11, name="Calibri")
    wi.column_dimensions["A"].width = 110
    we = wb.create_sheet("Empresas")
    col = 1; gcols = {}
    for f in FIELDS:
        f["_col"] = col; gcols.setdefault(f["grupo"], []).append(col); col += 1
    ncol = col - 1
    for g, cs in gcols.items():
        c = we.cell(1, cs[0], g); c.font, c.fill = E["grp"]; c.alignment = Alignment(horizontal="left", vertical="center")
        for x in cs: we.cell(1, x).fill = E["grp"][1]
        if len(cs) > 1: we.merge_cells(start_row=1, start_column=cs[0], end_row=1, end_column=cs[-1])
    for f in FIELDS:
        c = we.cell(2, f["_col"], f["rotulo"]); c.font, c.fill = E["hdr"]
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        we.column_dimensions[get_column_letter(f["_col"])].width = 40 if f["key"] == "razao" else (18 if f["tipo"] in ("cnpj",) else 17)
    we.row_dimensions[2].height = 64
    nrows = max(len(linhas), 1) + 60
    for r in range(3, 3 + nrows):
        for f in FIELDS:
            c = we.cell(r, f["_col"]); c.fill = E["cel"]; c.number_format = _fmt_for(f["tipo"])
            c.border = Border(left=E["thin"], right=E["thin"], top=E["thin"], bottom=E["thin"])
    for i, row in enumerate(linhas):
        for f in FIELDS:
            v = row.get(f["key"])
            if v is not None and v != "": we.cell(3 + i, f["_col"], v)
    we.freeze_panes = we.cell(3, 3)
    def addlist(items, key, errmsg):
        f = BY_KEY[key]; rng = "%s3:%s%d" % (get_column_letter(f["_col"]), get_column_letter(f["_col"]), 2 + nrows)
        dv = DataValidation(type="list", formula1="Listas!$%s$2:$%s$%d" % (LC[key], LC[key], 1 + len(items)), allow_blank=True, showErrorMessage=True, errorTitle="Valor inválido", error=errmsg)
        we.add_data_validation(dv); dv.add(rng)
    wl = wb.create_sheet("Listas"); LC = {}
    for j, (key, items, titulo) in enumerate((("ano", L["anos"], "Ano-base"), ("iafie", L["iafie"], "IAFIE"), ("tec", L["tec"], "Tecnologia ITPA"), ("mtm", L["mtm"], "Maturidade"), ("atv", L["atividades"], "Atividade principal")), 1):
        LC[key] = get_column_letter(j); wl.cell(1, j, titulo).font = Font(bold=True)
        for i, it in enumerate(items, 2): wl.cell(i, j, it)
        wl.column_dimensions[get_column_letter(j)].width = 60
    addlist(L["anos"], "ano", "Escolha um ano da lista."); addlist(L["iafie"], "iafie", "Escolha um valor da lista."); addlist(L["tec"], "tec", "Escolha uma tecnologia da lista."); addlist(L["mtm"], "mtm", "Escolha um valor da lista.")
    wu = wb.create_sheet("Unidades", 2)
    for j, h in enumerate(("CNPJ", "Município/UF", "Atividade principal"), 1):
        c = wu.cell(1, j, h); c.font, c.fill = E["hdr"]
    for j, w in enumerate((22, 36, 60), 1): wu.column_dimensions[get_column_letter(j)].width = w
    for i, (cn, loc, atv) in enumerate(unidades, 2):
        wu.cell(i, 1, cn); wu.cell(i, 2, loc); wu.cell(i, 3, atv)
    dvu = DataValidation(type="list", formula1="Listas!$%s$2:$%s$%d" % (LC["atv"], LC["atv"], 1 + len(L["atividades"])), allow_blank=True, showErrorMessage=True, errorTitle="Valor inválido", error="Escolha uma atividade da lista.")
    wu.add_data_validation(dvu); dvu.add("C2:C400"); wu.freeze_panes = "A2"
    wl.sheet_state = "visible"
    bio = io.BytesIO(); wb.save(bio); return bio.getvalue()


def _cnpj_exemplo(base8, filial="0001"):
    b = base8 + filial
    def dv(x):
        w = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] if len(x) == 12 else [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        r = sum(int(a) * c for a, c in zip(x, w)) % 11
        return "0" if r < 2 else str(11 - r)
    b += dv(b); b += dv(b); return b

def exemplo():
    L = listas()
    def emp(i, razao, base, rol, k, completo=True):
        d = {"cnpj": cnpj_fmt(_cnpj_exemplo(base)), "razao": razao, "ano": 2025,
             "cred_pd": 1200000 * k, "cred_np": 800000 * k, "cred_rel": 0, "cred_apur": 1650000 * k, "cred_util": 1400000 * k,
             "pd_t1": 410000 * k, "pd_t2": 520000 * k, "pd_t3": 480000 * k, "pd_t4": 590000 * k,
             "pi_inpi": 3, "pi_inpi_area": "Powertrain, eletrificação", "pi_int": 1, "pi_sw": 2, "pi_di": 0,
             "ict_aut_n": 2, "ict_aut_v": 350000 * k, "univ_n": 1, "univ_v": 180000 * k,
             "rol": rol, "exp_sul": rol * 0.08, "exp_norte": rol * 0.05, "exp_eur": rol * 0.03, "exp_afr": 0, "exp_asia": rol * 0.01, "mercados": 7,
             "idm1": 6.2, "idm2": 6.5, "idm3": 6.8, "idm4": 7.1, "massa": rol * 0.14, "emp_prod": 420 * k // 2, "emp_pd": 38 * k // 2, "emp_adm": 65 * k // 2,
             "taxa": 78.5, "iafie": L["iafie"][2 if len(L["iafie"]) > 2 else 0], "itpa": 112.4, "tec": L["tec"][1], "mtm": L["mtm"][2]}
        for j, c in enumerate(CATS_AF): d["af%d_v" % (j + 1)] = (2400000 - j * 310000) * k; d["af%d_uf" % (j + 1)] = ["SP", "MG", "SP", "SP,PR", "SP", "MG"][j]
        if not completo:
            for kx in ("idm3", "idm4", "taxa", "mtm", "exp_afr"): d.pop(kx, None)
        return d
    linhas = [emp(1, "Empresa Exemplo A Indústria Ltda", "11222333", 185000000, 2), emp(2, "Empresa Exemplo B Autopeças S.A.", "44555666", 92000000, 1), emp(3, "Empresa Exemplo C Componentes Ltda", "77888999", 41000000, 1, completo=False)]
    un = []
    for r in linhas: 
        un += [(r["cnpj"], "Campinas/SP", L["atividades"][1] if len(L["atividades"]) > 1 else ""), (r["cnpj"], "Betim/MG", L["atividades"][0] if L["atividades"] else "")]
    return montar_coleta(linhas, un, aviso_exemplo=True)


# ------------------------------------------------------------------ leitura e conferência
def ler_coleta(path_or_bytes):
    wb = openpyxl.load_workbook(io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, (bytes, bytearray)) else path_or_bytes, data_only=True)
    if "Empresas" not in wb.sheetnames: raise ValueError("A planilha precisa ter a aba Empresas (use a planilha de coleta do FI Doc Flow).")
    ws = wb["Empresas"]; cols = {}; extras = []
    for c in ws[2]:
        if c.value is None: continue
        f = BY_LABEL.get(_norm(c.value))
        if f: cols[c.column] = f
        else: extras.append(str(c.value))
    rows = []
    for r in range(3, ws.max_row + 1):
        d = {}; vazio = True
        for ci, f in cols.items():
            v = ws.cell(r, ci).value
            if v is not None and not (isinstance(v, str) and not v.strip()): d[f["key"]] = v; vazio = False
        if not vazio: d["_linha"] = r; rows.append(d)
    un = []
    if "Unidades" in wb.sheetnames:
        for r in wb["Unidades"].iter_rows(min_row=2, values_only=True):
            if r and any(x not in (None, "") for x in r[:3]): un.append(tuple(r[:3]))
    return rows, un, extras


def conferir(rows, unidades):
    """Retorna lista de empresas com erros (bloqueiam), avisos e pendências (as 19 verificações)."""
    L = listas(); out = []; vistos = {}
    un_por = {}
    for cn, loc, atv in unidades: un_por.setdefault(cnpj_digits(cn), []).append((loc, atv))
    for row in rows:
        e = dict(linha=row["_linha"], erros=[], avisos=[], valores={}, pendencias=[])
        V = e["valores"]
        for f in FIELDS:
            raw = row.get(f["key"]); t = f["tipo"]
            if raw is None: continue
            try:
                if t == "cnpj":
                    d = cnpj_digits(raw)
                    if len(d) != 14: raise ValueError("o CNPJ precisa ter 14 dígitos")
                    V["cnpj"] = d
                    if not cnpj_ok(d): e["avisos"].append("Os dígitos verificadores do CNPJ não conferem. Confira o número.")
                elif t == "text":
                    s = str(raw).strip()
                    if len(s) < 3 or len(s) > 250: raise ValueError("de 3 a 250 caracteres")
                    V[f["key"]] = s
                elif t == "ano":
                    a = int(parse_num(raw))
                    if a not in L["anos"]: raise ValueError("o modelo aceita os anos %s" % ", ".join(map(str, L["anos"])))
                    V["ano"] = a
                elif t in ("money", "int", "dec10", "dec250", "pct"):
                    n = parse_num(raw)
                    if n < 0: raise ValueError("não pode ser negativo")
                    if t == "int":
                        if n != int(n): raise ValueError("use número inteiro")
                        n = int(n)
                    if t == "dec10" and n > 10: raise ValueError("de 0 a 10")
                    if t == "dec250" and n > 250: raise ValueError("de 0 a 250")
                    if t == "pct":
                        if n > 100: raise ValueError("de 0 a 100")
                        if 0 < n <= 1: e["avisos"].append("Taxa de utilização %s parece estar em fração. Informe de 0 a 100 (ex.: 85)." % raw)
                    V[f["key"]] = n
                elif t == "iafie":
                    s = str(int(raw)) if isinstance(raw, (int, float)) and float(raw) == int(raw) else str(raw).strip()
                    if s not in L["iafie"]: raise ValueError("escolha: " + ", ".join(L["iafie"]))
                    V["iafie"] = int(s) if s.isdigit() else s
                elif t in ("tec", "mtm"):
                    s = str(raw).strip(); lista = L[t]
                    m = [x for x in lista if _norm(x) == _norm(s)]
                    if not m: raise ValueError("valor fora da lista do modelo")
                    V[f["key"]] = m[0]
                elif t == "uf":
                    toks = [x for x in re.split(r"[,;\s/]+", str(raw).upper()) if x]
                    ruim = [x for x in toks if x not in UFS]
                    if ruim: e["avisos"].append("%s: UF não reconhecida (%s)." % (f["rotulo"], ", ".join(ruim)))
                    V[f["key"]] = ", ".join(toks)
                else:
                    V[f["key"]] = str(raw).strip()
            except (ValueError, TypeError) as ex:
                e["erros"].append("%s: %s" % (f["rotulo"], ex if str(ex) and "could not convert" not in str(ex) else _tipo_msg(t)))
        e["nome"] = V.get("razao") or V.get("cnpj") or "Linha %d" % row["_linha"]
        if "cnpj" not in V: e["erros"].append("CNPJ: preencha o CNPJ (14 dígitos).")
        if "ano" not in V: e["erros"].append("Ano-base: informe o ano do relatório.")
        if not e["erros"] or ("cnpj" in V and "ano" in V):
            k = (V.get("cnpj"), V.get("ano"))
            if None not in k:
                if k in vistos: e["erros"].append("CNPJ e ano repetidos (linha %d). Cada CNPJ gera um arquivo por ano." % vistos[k])
                else: vistos[k] = row["_linha"]
        for rotulo, keys in CHECKS:
            if any(k not in V for k in keys): e["pendencias"].append(rotulo)
        e["preenchidas"] = len(CHECKS) - len(e["pendencias"])
        exps = sum(V.get(k, 0) for k in ("exp_sul", "exp_norte", "exp_eur", "exp_afr", "exp_asia"))
        if V.get("rol") is not None and exps > V["rol"] + 0.005: e["avisos"].append("As exportações somam mais que a receita operacional líquida.")
        if V.get("cred_util") is not None and V.get("cred_apur") is not None and V["cred_util"] > V["cred_apur"] + 0.005:
            e["avisos"].append("O crédito utilizado é maior que o crédito apurado.")
        e["unidades"] = un_por.get(V.get("cnpj", ""), [])
        if len(e["unidades"]) > 16: e["erros"].append("Unidades operacionais: o modelo comporta até 16 (há %d)." % len(e["unidades"]))
        for loc, atv in e["unidades"]:
            if atv and atv not in L["atividades"]: e["avisos"].append("Atividade principal fora da lista do modelo: %s." % atv)
        e["arquivo"] = "MOVER_%s_%s.xlsx" % (V.get("cnpj", "SEM_CNPJ"), V.get("ano", "ANO"))
        out.append(e)
    return out


# ------------------------------------------------------------------ preenchimento do template oficial
def _val_celula(f, v):
    t = f["tipo"]
    if t == "cnpj": return cnpj_fmt(v)
    if t == "pct": return round(v / 100.0, 6)
    return v

def _avaliar(wb):
    """Valores em cache das fórmulas simples do template, para o arquivo abrir correto mesmo em Exibição Protegida."""
    def get(sheet, ref):
        v = wb[sheet][ref].value
        return None if (isinstance(v, str) and v.startswith("=")) else v
    def rng(sheet, a):
        cells = wb[sheet][a]
        if not isinstance(cells, tuple): return [cells.value]
        return [c.value for row in cells for c in (row if isinstance(row, tuple) else (row,))]
    res = {}
    def ev(sheet, ref, formula):
        f = formula[1:]
        m = re.fullmatch(r"SUM\(([A-Z]+\d+:[A-Z]+\d+)\)", f)
        if m: return sum(x for x in rng(sheet, m.group(1)) if isinstance(x, (int, float)))
        m = re.fullmatch(r"IFERROR\(([A-Z]+\d+)/([A-Z]+\d+),\"0%\"\)", f)
        if m:
            a, b = ev_ref(sheet, m.group(1)), ev_ref(sheet, m.group(2))
            try: return a / b
            except Exception: return "0%"
        m = re.fullmatch(r"IF\('?([^'!]+)'?!([A-Z]+\d+)<>\"\",\"Preenchido\",\"Pendente\"\)", f)
        if m: return "Preenchido" if get(m.group(1), m.group(2)) not in (None, "") else "Pendente"
        m = re.fullmatch(r"IF\(COUNTA\('?([^'!]+)'?!([A-Z]+\d+:[A-Z]+\d+)\)=(\d+),\"Preenchido\",\"Pendente\"\)", f)
        if m:
            n = sum(1 for x in rng(m.group(1), m.group(2)) if x not in (None, ""))
            return "Preenchido" if n == int(m.group(3)) else "Pendente"
        m = re.fullmatch(r"'?([^'!]+)'?!([A-Z]+\d+)", f)
        if m:
            v = ev_ref(m.group(1), m.group(2)); return 0 if v is None else v
        return None
    def ev_ref(sheet, ref):
        v = wb[sheet][ref].value
        if isinstance(v, str) and v.startswith("="): return ev(sheet, ref, v)
        return v
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    r = ev(ws.title, c.coordinate, c.value)
                    if r is not None: res[(ws.title, c.coordinate)] = r
    return res

def _injetar_cache(xlsx_bytes, valores, wb_sheetnames):
    NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    zin = zipfile.ZipFile(io.BytesIO(xlsx_bytes)); out = io.BytesIO(); zout = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)
    wbx = etree.fromstring(zin.read("xl/workbook.xml")); rels = etree.fromstring(zin.read("xl/_rels/workbook.xml.rels"))
    rid2t = {r.get("Id"): r.get("Target") for r in rels}; sheetfile = {}
    for s in wbx.find("{%s}sheets" % NS):
        t = rid2t[s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")]
        sheetfile["xl/" + t.lstrip("/").replace("xl/", "")] = s.get("name")
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in sheetfile:
            name = sheetfile[item.filename]; root = etree.fromstring(data)
            for c in root.iter("{%s}c" % NS):
                if c.find("{%s}f" % NS) is None: continue
                val = valores.get((name, c.get("r")))
                if val is None: continue
                v = c.find("{%s}v" % NS)
                if v is None: v = etree.SubElement(c, "{%s}v" % NS)
                if isinstance(val, str): c.set("t", "str"); v.text = val
                else:
                    if "t" in c.attrib: del c.attrib["t"]
                    v.text = repr(float(val)) if isinstance(val, float) else str(val)
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        zout.writestr(item, data)
    zout.close(); return out.getvalue()

def gerar_arquivo(e):
    """Preenche o template oficial para uma empresa conferida e devolve o .xlsx (bytes)."""
    wb = openpyxl.load_workbook(io.BytesIO(_tpl_bytes()))
    for f in FIELDS:
        if f["key"] in e["valores"]: wb[f["aba"]][f["cel"]] = _val_celula(f, e["valores"][f["key"]])
    for i, (loc, atv) in enumerate(e["unidades"][:16]):
        ws = wb[DC]; ws["A%d" % (13 + i)] = loc; ws["B%d" % (13 + i)] = atv or None
    wb.calculation.fullCalcOnLoad = True
    bio = io.BytesIO(); wb.save(bio)
    return _injetar_cache(bio.getvalue(), _avaliar(wb), wb.sheetnames)

def gerar_zip(empresas, extra_relatorio=True):
    """empresas: saída de conferir(). Gera só as sem erros bloqueantes."""
    bio = io.BytesIO(); z = zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED); feitos = []
    for e in empresas:
        if e["erros"]: continue
        z.writestr(e["arquivo"], gerar_arquivo(e)); feitos.append(e["arquivo"])
    if extra_relatorio:
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Conferência"
        ws.append(["Empresa", "CNPJ", "Ano-base", "Arquivo", "Verificações preenchidas (de 19)", "Pendências", "Avisos", "Erros"])
        for c in ws[1]: c.font = Font(bold=True)
        for e in empresas:
            ws.append([e["nome"], cnpj_fmt(e["valores"]["cnpj"]) if "cnpj" in e["valores"] else "", e["valores"].get("ano", ""), e["arquivo"] if not e["erros"] else "(não gerado)",
                       e["preenchidas"], "; ".join(e["pendencias"]), "; ".join(e["avisos"]), "; ".join(e["erros"])])
        for col, w in zip("ABCDEFGH", (40, 22, 10, 36, 16, 60, 60, 60)): ws.column_dimensions[col].width = w
        b2 = io.BytesIO(); wb.save(b2); z.writestr("Conferencia.xlsx", b2.getvalue())
    z.close(); return bio.getvalue(), feitos


# ------------------------------------------------------------------ reaproveitar arquivos oficiais existentes
def ler_oficial(path_or_bytes):
    """Lê um MOVER oficial preenchido e devolve ({chave: valor}, [(município, atividade)])."""
    wb = openpyxl.load_workbook(io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, (bytes, bytearray)) else path_or_bytes)
    if DC not in wb.sheetnames or DE not in wb.sheetnames: raise ValueError("Arquivo não parece o template MOVER.")
    d = {}
    for f in FIELDS:
        v = wb[f["aba"]][f["cel"]].value
        if v is None or (isinstance(v, str) and (not v.strip() or v.startswith("="))): continue
        if f["tipo"] == "pct" and isinstance(v, (int, float)) and v <= 1: v = round(v * 100, 4)
        d[f["key"]] = v
    un = []
    for r in range(13, 29):
        a, b = wb[DC]["A%d" % r].value, wb[DC]["B%d" % r].value
        if a or b: un.append((a or "", b or ""))
    return d, un

def coleta_de_oficiais(arquivos):
    """arquivos: lista de (nome, bytes). Devolve (coleta_bytes, avisos)."""
    linhas, un, avisos = [], [], []
    for nome, b in arquivos:
        try:
            d, u = ler_oficial(b); linhas.append(d)
            cn = d.get("cnpj", "")
            for loc, atv in u: un.append((cn, loc, atv))
        except Exception as ex:
            avisos.append("%s: %s" % (nome, ex))
    return montar_coleta(linhas, un), avisos
