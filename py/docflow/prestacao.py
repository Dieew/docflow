"""Prestação de contas (Finep e BNDES, subvenção e reembolsável): conferência, planilha e relatório técnico.

Rubricas, limites e anexos vêm do rascunho (pré-configurados na tela e editáveis). Nada aqui é o layout oficial do financiador:
a planilha e o Word são um dossiê de conferência para transpor ao modelo exigido no contrato.
"""
import io, re, datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

AZ, CZ, VD = "1B1F6B", "F2F3F8", "E5F5EE"
MAXL = 20000   # linhas consideradas nas fórmulas da aba Despesas

GRUPOS = {"custeio": "Custeio", "capital": "Capital", "opadm": "Operacional e administrativa"}
COLS_D = ["data", "rubrica", "fonte", "fornecedor", "doc_cnpj", "doc_tipo", "doc_num", "descricao", "valor", "pgto_data", "pgto_ref"]


# ------------------------------------------------------------------ utilidades
def _num(v):
    """Aceita 1234.56, '1.234,56', 'R$ 1.234,56'. Devolve float ou None."""
    if v is None or v == "": return None
    if isinstance(v, (int, float)): return float(v)
    s = str(v).strip().replace("R$", "").replace(" ", "")
    if not s: return None
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s): s = s.replace(".", "").replace(",", ".")
    elif "," in s: s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s): s = s.replace(".", "")
    try: return float(s)
    except ValueError: return None


def _data(v):
    if not v: return None
    if isinstance(v, datetime.datetime): return v.date()
    if isinstance(v, datetime.date): return v
    s = str(v).strip()
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y"):
        try: return datetime.datetime.strptime(s, f).date()
        except ValueError: pass
    return None


def _dig(v): return re.sub(r"\D", "", str(v or ""))


def _cnpj_ok(d):
    if len(d) != 14 or len(set(d)) == 1: return False
    def dv(b):
        w = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] if len(b) == 12 else [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        r = sum(int(c) * k for c, k in zip(b, w)) % 11
        return "0" if r < 2 else str(11 - r)
    return d[12] == dv(d[:12]) and d[13] == dv(d[:13])


def _cpf_ok(d):
    if len(d) != 11 or len(set(d)) == 1: return False
    def dv(b):
        r = sum(int(c) * k for c, k in zip(b, range(len(b) + 1, 1, -1))) * 10 % 11
        return "0" if r == 10 else str(r)
    return d[9] == dv(d[:9]) and d[10] == dv(d[:10])


def _doc_ok(d):
    return _cnpj_ok(d) if len(d) == 14 else _cpf_ok(d) if len(d) == 11 else False


def brl(v, casas=2):
    s = "{:,.{c}f}".format(float(v or 0), c=casas)
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v): return ("{:.1f}".format(v * 100)).replace(".", ",") + "%"


def _cnpj_fmt(v):
    d = _dig(v)
    return "%s.%s.%s/%s-%s" % (d[:2], d[2:5], d[5:8], d[8:12], d[12:]) if len(d) == 14 else str(v or "")


def _dfmt(d): return d.strftime("%d/%m/%Y") if d else ""


def _lim(v):
    n = _num(v)
    return n if n is not None and n > 0 else None


def _fontes(d):
    return [(d.get("meta") or {}).get("financiador") or "Financiador", "Contrapartida"]


def _linhas(ls, n=8):
    ls = [str(x) for x in ls]
    return ", ".join(ls[:n]) + (" e mais %d" % (len(ls) - n) if len(ls) > n else "")


# ------------------------------------------------------------------ cálculo
def calcular(d):
    fin, cp = _fontes(d)
    rubs = [r for r in d.get("rubricas", []) if str(r.get("nome", "")).strip()]
    nomes = [r["nome"].strip() for r in rubs]
    exe = {n: {fin: 0.0, cp: 0.0} for n in nomes}
    for x in d.get("despesas", []):
        v, r, f = _num(x.get("valor")), str(x.get("rubrica", "")).strip(), str(x.get("fonte", "")).strip()
        if v is None or r not in exe or f not in exe[r]: continue
        exe[r][f] += v
    linhas = []
    for r in rubs:
        n = r["nome"].strip(); a_f, a_c = _num(r.get("fin")) or 0.0, _num(r.get("cp")) or 0.0
        linhas.append(dict(nome=n, grupo=r.get("grupo") or "custeio", aprov_fin=a_f, aprov_cp=a_c, exec_fin=exe[n][fin], exec_cp=exe[n][cp],
                           saldo_fin=a_f - exe[n][fin], saldo_cp=a_c - exe[n][cp], pct=(exe[n][fin] / a_f) if a_f else None))
    S = lambda k, g=None: sum(l[k] for l in linhas if g is None or l["grupo"] == g)
    I = d.get("ident", {}); sd = d.get("saldo", {})
    valor_fin = _num(I.get("valor_fin")) or S("aprov_fin"); valor_cp = _num(I.get("valor_cp")) or S("aprov_cp")
    liberado, ant = _num(I.get("liberado")) or 0.0, _num(I.get("comprovado_ant")) or 0.0
    comp_per = S("exec_fin"); comp_ac = ant + comp_per
    rend, rend_u, devol = _num(sd.get("rend")) or 0.0, _num(sd.get("rend_usado")) or 0.0, _num(sd.get("devolvido")) or 0.0
    return dict(fin=fin, cp=cp, linhas=linhas, valor_fin=valor_fin, valor_cp=valor_cp, liberado=liberado, comprovado_ant=ant, comprovado_per=comp_per,
                comprovado_ac=comp_ac, saldo_comprovar=liberado - comp_ac, pct_comprov=(comp_ac / liberado) if liberado else None,
                tot=dict(aprov_fin=S("aprov_fin"), aprov_cp=S("aprov_cp"), exec_fin=S("exec_fin"), exec_cp=S("exec_cp"), saldo_fin=S("saldo_fin"), saldo_cp=S("saldo_cp")),
                capital_orc=S("aprov_fin", "capital"), capital_exec=S("exec_fin", "capital"), opadm_orc=S("aprov_fin", "opadm"), opadm_exec=S("exec_fin", "opadm"),
                rend=rend, rend_usado=rend_u, devolvido=devol, saldo_conta=_num(sd.get("saldo_conta")),
                a_devolver=max(0.0, liberado - comp_ac + rend - rend_u - devol))


# ------------------------------------------------------------------ conferência
def conferir(d):
    erros, avisos = [], []
    I = d.get("ident", {}); L = d.get("limites", {}); fin, cp = _fontes(d)
    final = I.get("tipo") == "Final"
    for k, t in (("contrato", "Número do contrato"), ("titulo", "Título do projeto"), ("empresa", "Empresa")):
        if not str(I.get(k, "")).strip(): erros.append("%s: preencha." % t)
    c = _dig(I.get("cnpj"))
    if len(c) != 14: erros.append("CNPJ: informe os 14 dígitos.")
    elif not _cnpj_ok(c): erros.append("CNPJ: os dígitos verificadores não conferem.")
    if I.get("tipo") not in ("Parcial", "Final"): erros.append("Tipo de prestação: escolha Parcial ou Final.")
    ini, fim = _data(I.get("inicio")), _data(I.get("fim"))
    if not ini or not fim: erros.append("Período: informe as datas de início e fim.")
    elif fim < ini: erros.append("Período: a data fim é anterior ao início.")
    rubs = [r for r in d.get("rubricas", []) if str(r.get("nome", "")).strip()]
    if not rubs: erros.append("Orçamento: inclua ao menos uma rubrica.")
    nomes = [r["nome"].strip() for r in rubs]
    if len(set(nomes)) != len(nomes): erros.append("Orçamento: há rubricas com o mesmo nome.")
    desp = d.get("despesas", [])
    if not desp: erros.append("Despesas: lance ao menos uma despesa.")
    bad = {k: [] for k in ("valor", "data", "rubrica", "fonte")}
    av = {k: [] for k in ("periodo", "forn", "doc", "docinv", "pgto", "dup", "docdup")}
    vistos = {}
    for i, x in enumerate(desp, 1):
        v = _num(x.get("valor")); dt = _data(x.get("data"))
        if not any(str(x.get(k, "")).strip() for k in COLS_D): continue
        if v is None or v <= 0: bad["valor"].append(i)
        if not dt: bad["data"].append(i)
        if str(x.get("rubrica", "")).strip() not in nomes: bad["rubrica"].append(i)
        if str(x.get("fonte", "")).strip() not in (fin, cp): bad["fonte"].append(i)
        if dt and ini and fim and not (ini <= dt <= fim): av["periodo"].append(i)
        if not str(x.get("fornecedor", "")).strip(): av["forn"].append(i)
        if not str(x.get("doc_tipo", "")).strip() or not str(x.get("doc_num", "")).strip(): av["doc"].append(i)
        dd = _dig(x.get("doc_cnpj"))
        if dd and not _doc_ok(dd): av["docinv"].append(i)
        if not _data(x.get("pgto_data")): av["pgto"].append(i)
        ch = (dd or str(x.get("fornecedor", "")).strip().lower(), str(x.get("doc_num", "")).strip().lower(), round(v or 0, 2))
        if ch[1] and ch in vistos: av["dup"].append("%d e %d" % (vistos[ch], i))
        else: vistos.setdefault(ch, i)
    M = {"valor": "Despesas sem valor positivo (linhas %s).", "data": "Despesas sem data válida (linhas %s).", "rubrica": "Despesas com rubrica que não existe no orçamento (linhas %s).",
         "fonte": "Despesas com fonte inválida; use %s ou %s (linhas %%s)." % (fin, cp)}
    for k, ls in bad.items():
        if ls: erros.append(M[k] % _linhas(ls))
    A = {"periodo": "Despesas com data fora do período (linhas %s).", "forn": "Despesas sem fornecedor (linhas %s).", "doc": "Despesas sem tipo ou número de documento (linhas %s).",
         "docinv": "CNPJ ou CPF do fornecedor inválido (linhas %s).", "pgto": "Despesas sem data de pagamento (linhas %s).", "dup": "Possível lançamento em duplicidade, mesmo fornecedor, documento e valor (linhas %s)."}
    for k, ls in av.items():
        if ls and k in A: avisos.append(A[k] % _linhas(ls))
    R = calcular(d)
    for l in R["linhas"]:
        if l["exec_fin"] - l["aprov_fin"] > 0.005: avisos.append("Rubrica \"%s\": %s executado supera o aprovado em %s. Pode exigir remanejamento." % (l["nome"], fin, brl(l["exec_fin"] - l["aprov_fin"])))
        if l["exec_cp"] - l["aprov_cp"] > 0.005 and l["aprov_cp"]: avisos.append("Rubrica \"%s\": contrapartida executada supera a aprovada em %s." % (l["nome"], brl(l["exec_cp"] - l["aprov_cp"])))
        if (l["aprov_fin"] or 0) == 0 and (l["exec_fin"] or 0) > 0: avisos.append("Rubrica \"%s\": %s executado sem valor aprovado no orçamento." % (l["nome"], fin))
    base = R["valor_fin"]
    if _num(I.get("valor_fin")) and abs(R["tot"]["aprov_fin"] - base) > 0.01 and R["tot"]["aprov_fin"]:
        avisos.append("Orçamento por rubrica (%s) difere do valor %s informado (%s)." % (brl(R["tot"]["aprov_fin"]), fin, brl(base)))
    cap, op = _lim(L.get("capital_pct")), _lim(L.get("opadm_pct"))
    if cap and base:
        if R["capital_orc"] > base * cap / 100 + 0.005: avisos.append("Despesas de capital no orçamento somam %s do valor %s, acima do limite de %s." % (pct(R["capital_orc"] / base), fin, ("%g%%" % cap).replace(".", ",")))
        if R["capital_exec"] > base * cap / 100 + 0.005: avisos.append("Despesas de capital executadas somam %s do valor %s, acima do limite de %s." % (pct(R["capital_exec"] / base), fin, ("%g%%" % cap).replace(".", ",")))
    if op and base and R["opadm_exec"] > base * op / 100 + 0.005:
        avisos.append("Despesas operacionais e administrativas somam %s do valor %s, acima do limite de %s." % (pct(R["opadm_exec"] / base), fin, ("%g%%" % op).replace(".", ",")))
    mn = _lim(L.get("comprov_min_pct"))
    if mn and R["liberado"]:
        if R["pct_comprov"] * 100 < mn - 1e-9: avisos.append("Comprovação acumulada de %s do valor liberado, abaixo dos %s previstos para liberar a próxima parcela." % (pct(R["pct_comprov"]), ("%g%%" % mn).replace(".", ",")))
    elif not R["liberado"]: avisos.append("Valor liberado até o período não informado; o percentual comprovado não é calculado.")
    if R["comprovado_ac"] - R["liberado"] > 0.005 and R["liberado"]: avisos.append("O valor comprovado (%s) supera o liberado (%s)." % (brl(R["comprovado_ac"]), brl(R["liberado"])))
    cm = _lim(L.get("contra_min_pct"))
    if cm and R["valor_fin"] + R["valor_cp"] > 0:
        tp = _num(I.get("valor_total")) or (R["valor_fin"] + R["valor_cp"])
        if R["tot"]["exec_cp"] < tp * cm / 100 - 0.005 and final: avisos.append("Contrapartida executada (%s) abaixo do mínimo de %s do valor do projeto." % (brl(R["tot"]["exec_cp"]), ("%g%%" % cm).replace(".", ",")))
    if final and R["valor_cp"] and R["tot"]["exec_cp"] < R["valor_cp"] - 0.005: avisos.append("Prestação final com contrapartida executada (%s) abaixo da aprovada (%s)." % (brl(R["tot"]["exec_cp"]), brl(R["valor_cp"])))
    if R["rend"] - R["rend_usado"] > 0.005 and R["rend"] > 0 and R["devolvido"] < R["rend"] - R["rend_usado"] - 0.005 and not final:
        avisos.append("Há rendimentos de aplicação (%s) sem destinação. Use em despesas por inclusão de itens ou devolva." % brl(R["rend"] - R["rend_usado"]))
    if final:
        if R["a_devolver"] > 0.005: avisos.append("Saldo a devolver ao financiador: %s." % brl(R["a_devolver"]))
        for i, a in enumerate(d.get("atividades", []), 1):
            p = _num(a.get("progresso"))
            if str(a.get("atividade", "")).strip() and (p is None or p < 100) and not str(a.get("justificativa", "")).strip(): avisos.append("Atividade %d: prestação final com atividade não concluída e sem justificativa." % i)
    for i, a in enumerate(d.get("atividades", []), 1):
        if not str(a.get("atividade", "")).strip(): continue
        p = _num(a.get("progresso"))
        if p is not None and (p < 0 or p > 100): erros.append("Atividade %d: progresso deve ficar entre 0 e 100." % i)
        i1, f1 = _data(a.get("inicio")), _data(a.get("fim"))
        if i1 and f1 and f1 < i1: erros.append("Atividade %d: o fim é anterior ao início." % i)
    if not [a for a in d.get("atividades", []) if str(a.get("atividade", "")).strip()]: avisos.append("Execução técnica sem atividades.")
    if not str((d.get("exec") or {}).get("resumo", "")).strip(): avisos.append("Resumo da execução técnica não preenchido.")
    pend = [a.get("nome") for a in d.get("anexos", []) if not a.get("ok")]
    if pend: avisos.append("Anexos ainda não marcados: %d de %d." % (len(pend), len(d.get("anexos", []))))
    return dict(erros=erros, avisos=avisos, res=R)


# ------------------------------------------------------------------ cabeçalhos reconhecidos na importação de despesas (usados em documentos.py)
_ALIAS = {
    "data": ("data", "dataemissao", "emissao", "datadadespesa", "datadocumento"),
    "rubrica": ("rubrica", "item", "categoria", "naturezadadespesa", "natureza"),
    "fonte": ("fonte", "origem", "fontederecurso", "recurso"),
    "fornecedor": ("fornecedor", "favorecido", "credor", "razaosocial", "beneficiario"),
    "doc_cnpj": ("cnpjcpf", "cnpj", "cpf", "cnpjdofornecedor", "documentofornecedor"),
    "doc_tipo": ("tipodocumento", "tipodoc", "tipo", "documento"),
    "doc_num": ("numerodocumento", "ndocumento", "numdoc", "numero", "nf", "notafiscal", "ndoc"),
    "descricao": ("descricao", "historico", "objeto", "descricaodadespesa"),
    "valor": ("valor", "valorrs", "valortotal", "valorpago"),
    "pgto_data": ("datapagamento", "pagamento", "datadopagamento", "pgto", "datapgto"),
}


def _fold(s):
    import unicodedata
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", str(s or "").lower()).encode("ascii", "ignore").decode())


def mapear_cabecalho(cab):
    m = {}
    for j, h in enumerate(cab):
        f = _fold(h)
        for k, al in _ALIAS.items():
            if k not in m and f in al: m[k] = j; break
    return m


# ------------------------------------------------------------------ planilha (.xlsx)
def _estilos():
    fina = Side(style="thin", color="C9CCDD"); b = Border(left=fina, right=fina, top=fina, bottom=fina)
    return dict(
        h=Font(name="Calibri", size=11, bold=True, color="FFFFFF"), hf=PatternFill("solid", fgColor=AZ), n=Font(name="Calibri", size=11), nb=Font(name="Calibri", size=11, bold=True),
        t=Font(name="Calibri", size=15, bold=True, color=AZ), s=Font(name="Calibri", size=11, color="555B77"), b=b, cf=PatternFill("solid", fgColor=CZ), vf=PatternFill("solid", fgColor=VD))


def gerar_xlsx(d):
    from docflow.mover import _injetar_cache
    C = conferir(d); R = C["res"]; fin, cp = R["fin"], R["cp"]; I = d.get("ident", {}); meta = d.get("meta") or {}
    E = _estilos(); cache = {}
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Resumo"; ws.sheet_view.showGridLines = False
    MONEY = '"R$" #,##0.00'

    def cab(w, row, titulos, larguras=None):
        for j, t in enumerate(titulos, 1):
            c = w.cell(row, j, t); c.font = E["h"]; c.fill = E["hf"]; c.border = E["b"]; c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
            if larguras: w.column_dimensions[get_column_letter(j)].width = larguras[j - 1]
        w.row_dimensions[row].height = 34

    def F(w, ref, formula, valor, fmt=None, bold=False):
        c = w[ref]; c.value = formula; cache[(w.title, ref)] = valor
        if fmt: c.number_format = fmt
        c.border = E["b"]; c.font = E["nb"] if bold else E["n"]

    # --- Resumo
    ws["A1"] = "Prestação de contas, " + (meta.get("nome") or "financiamento"); ws["A1"].font = E["t"]
    per = "%s a %s" % (_dfmt(_data(I.get("inicio"))), _dfmt(_data(I.get("fim"))))
    kv = [("Contrato", I.get("contrato", "")), ("Projeto", I.get("titulo", "")), ("Empresa", I.get("empresa", "")), ("CNPJ", _cnpj_fmt(I.get("cnpj"))),
          ("Prestação", "%s%s" % (I.get("tipo", ""), (" nº " + str(I.get("numero"))) if str(I.get("numero", "")).strip() else "")), ("Período", per)]
    for i, (k, v) in enumerate(kv, 3):
        ws.cell(i, 1, k).font = E["nb"]; ws.cell(i, 2, v).font = E["n"]
        ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=5)
    hdr = ["Rubrica", "Grupo", "Aprovado, " + fin, "Aprovado, contrapartida", "Executado, " + fin, "Executado, contrapartida", "Saldo, " + fin, "Execução, " + fin, "Saldo, contrapartida"]
    r0 = 10; cab(ws, r0, hdr, [52, 20, 18, 18, 18, 18, 18, 14, 18])
    n = len(R["linhas"]); rng_v = "Despesas!$J$5:$J$%d" % MAXL; rng_r = "Despesas!$C$5:$C$%d" % MAXL; rng_f = "Despesas!$D$5:$D$%d" % MAXL
    for i, l in enumerate(R["linhas"]):
        r = r0 + 1 + i
        for j, v in ((1, l["nome"]), (2, GRUPOS.get(l["grupo"], l["grupo"]))):
            c = ws.cell(r, j, v); c.font = E["n"]; c.border = E["b"]
        for j, v in ((3, l["aprov_fin"]), (4, l["aprov_cp"])):
            c = ws.cell(r, j, v); c.number_format = MONEY; c.border = E["b"]; c.font = E["n"]; c.fill = E["cf"]
        F(ws, "E%d" % r, '=SUMIFS(%s,%s,$A%d,%s,"%s")' % (rng_v, rng_r, r, rng_f, fin), l["exec_fin"], MONEY)
        F(ws, "F%d" % r, '=SUMIFS(%s,%s,$A%d,%s,"%s")' % (rng_v, rng_r, r, rng_f, cp), l["exec_cp"], MONEY)
        F(ws, "G%d" % r, "=C%d-E%d" % (r, r), l["saldo_fin"], MONEY)
        F(ws, "H%d" % r, '=IF(C%d=0,"",E%d/C%d)' % (r, r, r), "" if l["pct"] is None else l["pct"], "0.0%")
        F(ws, "I%d" % r, "=D%d-F%d" % (r, r), l["saldo_cp"], MONEY)
    rt = r0 + 1 + n; a, z = r0 + 1, r0 + n
    ws.cell(rt, 1, "Total").font = E["nb"]; ws.cell(rt, 1).border = E["b"]; ws.cell(rt, 2).border = E["b"]
    T = R["tot"]
    for col, k in (("C", "aprov_fin"), ("D", "aprov_cp"), ("E", "exec_fin"), ("F", "exec_cp"), ("G", "saldo_fin"), ("I", "saldo_cp")):
        F(ws, "%s%d" % (col, rt), "=SUM(%s%d:%s%d)" % (col, a, col, z), T[k], MONEY, True)
    F(ws, "H%d" % rt, '=IF(C%d=0,"",E%d/C%d)' % (rt, rt, rt), (T["exec_fin"] / T["aprov_fin"]) if T["aprov_fin"] else "", "0.0%", True)
    for c in range(1, 10): ws.cell(rt, c).fill = E["cf"]
    # recursos
    rb = rt + 3
    ws.cell(rb - 1, 1, "Recursos e saldo").font = E["nb"]
    rows = [("Liberado até o fim do período", R["liberado"], None, MONEY), ("Comprovado em prestações anteriores", R["comprovado_ant"], None, MONEY),
            ("Comprovado neste período", None, "=E%d" % rt, MONEY), ("Comprovado acumulado", None, "=B{r1}+B{r2}", MONEY), ("Saldo a comprovar", None, "=B{r0}-B{r3}", MONEY),
            ("Percentual comprovado do liberado", None, '=IF(B{r0}=0,"",B{r3}/B{r0})', "0.0%"), ("Rendimentos de aplicação", R["rend"], None, MONEY), ("Rendimentos utilizados", R["rend_usado"], None, MONEY),
            ("Valor devolvido", R["devolvido"], None, MONEY), ("Saldo a devolver", None, "=MAX(0,B{r0}-B{r3}+B{r6}-B{r7}-B{r8})", MONEY), ("Saldo em conta na data fim", R["saldo_conta"], None, MONEY)]
    ref = {"r%d" % i: rb + i for i in range(len(rows))}
    calc = {2: R["comprovado_per"], 3: R["comprovado_ac"], 4: R["saldo_comprovar"], 5: "" if R["pct_comprov"] is None else R["pct_comprov"], 9: R["a_devolver"]}
    for i, (nome, val, f, fmt) in enumerate(rows):
        r = rb + i; ws.cell(r, 1, nome).font = E["n"]; ws.cell(r, 1).border = E["b"]
        if f is None:
            c = ws.cell(r, 2, val); c.number_format = fmt; c.border = E["b"]; c.font = E["n"]; c.fill = E["cf"]
        else: F(ws, "B%d" % r, f.format(**ref), calc[i], fmt, i in (4, 9))
    ws.freeze_panes = "A11"
    # --- Despesas
    wd = wb.create_sheet("Despesas"); wd.sheet_view.showGridLines = False
    wd["A1"] = "Demonstrativo de despesas"; wd["A1"].font = E["t"]
    wd["I2"] = "Total"; wd["I2"].font = E["nb"]; wd["I2"].alignment = Alignment(horizontal="right")
    tot_d = sum((_num(x.get("valor")) or 0) for x in d.get("despesas", []))
    F(wd, "J2", "=SUM(J5:J%d)" % MAXL, tot_d, MONEY, True)
    cab(wd, 4, ["Nº", "Data", "Rubrica", "Fonte", "Fornecedor", "CNPJ ou CPF", "Tipo de documento", "Nº do documento", "Descrição", "Valor", "Data de pagamento", "Comprovante de pagamento", "Conferência"],
        [6, 12, 44, 16, 34, 20, 24, 16, 46, 16, 16, 30, 40])
    ini, fim = _data(I.get("inicio")), _data(I.get("fim")); nomes = [l["nome"] for l in R["linhas"]]; vistos = {}
    k = 0
    for x in d.get("despesas", []):
        if not any(str(x.get(c, "")).strip() for c in COLS_D): continue
        k += 1; r = 4 + k; v = _num(x.get("valor")); dt = _data(x.get("data")); pg = _data(x.get("pgto_data")); dd = _dig(x.get("doc_cnpj"))
        pend = []
        if v is None or v <= 0: pend.append("valor")
        if not dt: pend.append("data")
        elif ini and fim and not (ini <= dt <= fim): pend.append("fora do período")
        if str(x.get("rubrica", "")).strip() not in nomes: pend.append("rubrica")
        if not str(x.get("fornecedor", "")).strip(): pend.append("fornecedor")
        if not str(x.get("doc_num", "")).strip(): pend.append("documento")
        if dd and not _doc_ok(dd): pend.append("CNPJ/CPF")
        if not pg: pend.append("pagamento")
        ch = (dd or str(x.get("fornecedor", "")).strip().lower(), str(x.get("doc_num", "")).strip().lower(), round(v or 0, 2))
        if ch[1] and ch in vistos: pend.append("duplicidade")
        else: vistos.setdefault(ch, k)
        vals = [k, dt, x.get("rubrica", ""), x.get("fonte", ""), x.get("fornecedor", ""), _cnpj_fmt(x.get("doc_cnpj")) if len(dd) == 14 else x.get("doc_cnpj", ""), x.get("doc_tipo", ""), x.get("doc_num", ""),
                x.get("descricao", ""), v, pg, x.get("pgto_ref", ""), ("Verificar: " + ", ".join(pend)) if pend else "Conforme"]
        for j, val in enumerate(vals, 1):
            c = wd.cell(r, j, val); c.font = E["n"]; c.border = E["b"]; c.alignment = Alignment(vertical="top", wrap_text=j in (3, 5, 9, 12, 13))
            if j in (2, 11): c.number_format = "dd/mm/yyyy"
            if j == 10: c.number_format = MONEY
            if j == 13 and pend: c.font = Font(name="Calibri", size=11, color="9A5A0A", bold=True)
    wd.freeze_panes = "A5"; wd.auto_filter.ref = "A4:M%d" % max(5, 4 + k)
    # --- Execução técnica
    we = wb.create_sheet("Execução técnica"); we.sheet_view.showGridLines = False
    we["A1"] = "Execução técnica"; we["A1"].font = E["t"]
    cab(we, 3, ["Atividade", "Início", "Fim", "Progresso", "Resultado", "Justificativa de atraso ou adiantamento"], [46, 12, 12, 12, 56, 56])
    r = 3
    for a in d.get("atividades", []):
        if not str(a.get("atividade", "")).strip(): continue
        r += 1; p = _num(a.get("progresso"))
        for j, val in enumerate([a.get("atividade", ""), _data(a.get("inicio")), _data(a.get("fim")), (p / 100.0) if p is not None else None, a.get("resultado", ""), a.get("justificativa", "")], 1):
            c = we.cell(r, j, val); c.font = E["n"]; c.border = E["b"]; c.alignment = Alignment(vertical="top", wrap_text=True)
            if j in (2, 3): c.number_format = "dd/mm/yyyy"
            if j == 4: c.number_format = "0%"
    r += 2
    for t, k2 in (("Resumo da execução no período", "resumo"), ("Resultados alcançados", "resultados"), ("Dificuldades e ajustes", "dificuldades"), ("Próximos passos", "proximos")):
        txt = str((d.get("exec") or {}).get(k2, "")).strip()
        if not txt: continue
        we.cell(r, 1, t).font = E["nb"]; r += 1
        c = we.cell(r, 1, txt); c.alignment = Alignment(wrap_text=True, vertical="top"); we.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6); we.row_dimensions[r].height = max(30, 15 * (len(txt) // 150 + 1 + txt.count("\n"))); r += 2
    # --- Anexos
    wa = wb.create_sheet("Anexos"); wa.sheet_view.showGridLines = False
    wa["A1"] = "Documentos da prestação de contas"; wa["A1"].font = E["t"]
    cab(wa, 3, ["Documento", "Incluído"], [86, 14])
    for i, a in enumerate(d.get("anexos", []), 4):
        wa.cell(i, 1, a.get("nome", "")).border = E["b"]; c = wa.cell(i, 2, "Sim" if a.get("ok") else "Não"); c.border = E["b"]; c.alignment = Alignment(horizontal="center")
        if a.get("ok"): c.fill = E["vf"]
    # --- Conferência
    wc = wb.create_sheet("Conferência"); wc.sheet_view.showGridLines = False
    wc["A1"] = "Conferência"; wc["A1"].font = E["t"]; cab(wc, 3, ["Tipo", "Mensagem"], [14, 140])
    r = 3
    for t, ls in (("Erro", C["erros"]), ("Aviso", C["avisos"])):
        for m in ls:
            r += 1; wc.cell(r, 1, t).border = E["b"]; c = wc.cell(r, 2, m); c.border = E["b"]; c.alignment = Alignment(wrap_text=True, vertical="top")
    if r == 3: wc.cell(4, 1, "Sem pendências").font = E["nb"]
    for w in wb.worksheets:
        w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0
        w.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    wb.calculation.fullCalcOnLoad = True
    bio = io.BytesIO(); wb.save(bio)
    return _injetar_cache(bio.getvalue(), cache, wb.sheetnames), C


# ------------------------------------------------------------------ relatório técnico (.docx)
def gerar_docx(d):
    import docx
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    C = conferir(d); R = C["res"]; I = d.get("ident", {}); meta = d.get("meta") or {}; fin = R["fin"]
    doc = docx.Document(); sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2)
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    for nm, sz in (("Heading 1", 14), ("Heading 2", 12)):
        h = doc.styles[nm]; h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0x1B, 0x1F, 0x6B); h.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

    def sombra(cell, cor):
        tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), cor); tcPr.append(s)

    def tabela(cab, linhas, larg=None, dir_=()):
        t = doc.add_table(rows=1, cols=len(cab)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, h in enumerate(cab):
            c = t.rows[0].cells[j]; c.text = ""; p = c.paragraphs[0]; r = p.add_run(h); r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(255, 255, 255); sombra(c, AZ)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in dir_ else WD_ALIGN_PARAGRAPH.LEFT
        for ln in linhas:
            cs = t.add_row().cells
            for j, v in enumerate(ln):
                cs[j].text = ""; p = cs[j].paragraphs[0]; r = p.add_run(str(v)); r.font.size = Pt(9.5)
                if j in dir_: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if larg:
            t.autofit = False
            for j, w in enumerate(larg): t.columns[j].width = Cm(w)
            for row in t.rows:
                for j, w in enumerate(larg): row.cells[j].width = Cm(w)
        doc.add_paragraph()
        return t

    t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("RELATÓRIO TÉCNICO DE PRESTAÇÃO DE CONTAS"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = RGBColor(0x1B, 0x1F, 0x6B)
    t2 = doc.add_paragraph(); t2.alignment = WD_ALIGN_PARAGRAPH.CENTER; t2.add_run((meta.get("nome") or "") + (", prestação " + I.get("tipo", "").lower() if I.get("tipo") else "")).font.size = Pt(12)
    doc.add_heading("1. Identificação", 1)
    per = "%s a %s" % (_dfmt(_data(I.get("inicio"))), _dfmt(_data(I.get("fim"))))
    tabela(["Campo", "Informação"], [["Contrato", I.get("contrato", "")], ["Projeto", I.get("titulo", "")], ["Empresa", I.get("empresa", "")], ["CNPJ", _cnpj_fmt(I.get("cnpj"))],
                                      ["Financiador", fin], ["Prestação", "%s%s" % (I.get("tipo", ""), (", nº " + str(I.get("numero"))) if str(I.get("numero", "")).strip() else "")], ["Período de referência", per]], [4.5, 12])
    ex = d.get("exec") or {}
    n = 2
    for titulo, k in (("Resumo da execução no período", "resumo"),):
        doc.add_heading("%d. %s" % (n, titulo), 1); n += 1
        for par in (str(ex.get(k, "")).strip() or "Não informado.").split("\n"): doc.add_paragraph(par)
    ats = [a for a in d.get("atividades", []) if str(a.get("atividade", "")).strip()]
    doc.add_heading("%d. Atividades" % n, 1); n += 1
    if ats:
        tabela(["Atividade", "Início", "Fim", "Progresso", "Resultado"], [[a.get("atividade", ""), _dfmt(_data(a.get("inicio"))), _dfmt(_data(a.get("fim"))), ("%g%%" % _num(a.get("progresso"))).replace(".", ",") if _num(a.get("progresso")) is not None else "", a.get("resultado", "")] for a in ats], [5.2, 2.2, 2.2, 2, 5.2])
    else: doc.add_paragraph("Nenhuma atividade informada.")
    for titulo, k in (("Resultados alcançados", "resultados"), ("Dificuldades e ajustes", "dificuldades")) + ((("Próximos passos", "proximos"),) if I.get("tipo") != "Final" else ()):
        txt = str(ex.get(k, "")).strip()
        if not txt: continue
        doc.add_heading("%d. %s" % (n, titulo), 1); n += 1
        for par in txt.split("\n"): doc.add_paragraph(par)
    doc.add_heading("%d. Execução financeira" % n, 1); n += 1
    linhas = [[l["nome"], brl(l["aprov_fin"]), brl(l["exec_fin"]), brl(l["saldo_fin"]), pct(l["pct"]) if l["pct"] is not None else ""] for l in R["linhas"]]
    T = R["tot"]; linhas.append(["Total", brl(T["aprov_fin"]), brl(T["exec_fin"]), brl(T["saldo_fin"]), pct(T["exec_fin"] / T["aprov_fin"]) if T["aprov_fin"] else ""])
    tabela(["Rubrica", "Aprovado, " + fin, "Executado", "Saldo", "Execução"], linhas, [6.4, 2.9, 2.9, 2.9, 1.8], (1, 2, 3, 4))
    doc.add_heading("Contrapartida", 2)
    tabela(["Aprovada", "Executada", "Saldo"], [[brl(T["aprov_cp"]), brl(T["exec_cp"]), brl(T["saldo_cp"])]], None, (0, 1, 2))
    doc.add_heading("Recursos liberados e saldo", 2)
    rec = [["Liberado até o fim do período", brl(R["liberado"])], ["Comprovado em prestações anteriores", brl(R["comprovado_ant"])], ["Comprovado neste período", brl(R["comprovado_per"])],
           ["Comprovado acumulado", brl(R["comprovado_ac"])], ["Saldo a comprovar", brl(R["saldo_comprovar"])], ["Percentual comprovado do liberado", pct(R["pct_comprov"]) if R["pct_comprov"] is not None else ""],
           ["Rendimentos de aplicação", brl(R["rend"])], ["Valor devolvido", brl(R["devolvido"])]]
    tabela(["Item", "Valor"], rec, [9, 4], (1,))
    if d.get("anexos"):
        doc.add_heading("%d. Documentos anexos" % n, 1); n += 1
        tabela(["Documento", "Incluído"], [[a.get("nome", ""), "Sim" if a.get("ok") else "Não"] for a in d["anexos"]], [13, 3])
    doc.add_paragraph("\n\n______________________________________\nRepresentante legal\n" + str(I.get("empresa", "")))
    bio = io.BytesIO(); doc.save(bio)
    return bio.getvalue(), C
