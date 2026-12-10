"""Documentos de apoio da prestação de contas: lê PDFs (com o mesmo motor de texto da contestação) e planilhas,
identifica o tipo e devolve dados para preencher o formulário: despesas, pagamentos, atividades, rubricas e sugestões de campos.

Tudo roda no navegador. Os layouts de nota fiscal e extrato variam por emissor e banco: o que não for reconhecido volta vazio
para o usuário completar, nunca preenchido por suposição.
"""
import csv, io, re, datetime, unicodedata
import pdfplumber
from docflow import prestacao as pc

MON = r"(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}"
DAT = r"\d{2}/\d{2}/\d{4}"
CNPJ_RX = r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}"
CPF_RX = r"(?<![\d.])\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)"
CNPJ_FINANCIADORES = {"33749086000109", "33657248000189"}   # Finep e BNDES: não são a empresa

TIPOS = {
    "situacao": "Situação cadastral (CNPJ)", "nfe": "Nota fiscal eletrônica (NF-e)", "nfse": "Nota fiscal de serviço (NFS-e)", "extrato": "Extrato bancário",
    "comprovante": "Comprovante de pagamento", "contrato": "Contrato ou termo", "despesas": "Planilha de despesas", "orcamento": "Planilha de orçamento", "cronograma": "Cronograma técnico",
}


# ------------------------------------------------------------------ utilidades
def _fold(s): return pc._fold(s)
def _m(s): return float(s.replace(".", "").replace(",", "."))
def _iso(s): d, m, y = s.split("/"); return "%s-%s-%s" % (y, m, d)
def _vfmt(v): return ("%.2f" % v).replace(".", ",")
def _cn(v): return pc._cnpj_fmt(v)


def _apos(t, rot, rx, janela=320, flags=re.I):
    m = re.search(rot, t, flags)
    if not m: return None
    r = re.search(rx, t[m.end():m.end() + janela], flags)
    return r


def texto_pdf(path, max_pag=60):
    paginas = []
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages[:max_pag]:
            paginas.append(pg.extract_text(x_tolerance=2, y_tolerance=3) or "")
    if not any(len(p.strip()) > 20 for p in paginas):
        raise ValueError("O PDF não tem texto selecionável (parece digitalizado). Use o PDF original baixado do emissor ou do banco.")
    return paginas


# ------------------------------------------------------------------ classificação
def _linhas_extrato(t):
    return sum(1 for l in t.split("\n") if re.match(r"^\s*\d{2}/\d{2}(?:/\d{2,4})?\s+.*" + MON, l))


def classificar_pdf(paginas):
    t = "\n".join(paginas); alto = t[:1500].upper()
    if re.search(r"SITUA[ÇC][ÃA]O CADASTRAL", t, re.I) and re.search(r"COMPROVANTE DE INSCRI[ÇC][ÃA]O", t, re.I): return "situacao"
    if re.search(r"DANFE|DOCUMENTO AUXILIAR DA NOTA FISCAL ELETR", t, re.I) and _chave(t): return "nfe"
    if re.search(r"NFS-?E|NOTA FISCAL DE SERVI[ÇC]OS?|DANFSE|PRESTADOR DE SERVI[ÇC]OS?", t[:4000], re.I): return "nfse"
    if re.search(r"EXTRATO", alto) or _linhas_extrato(t) >= 5: return "extrato"
    if re.search(r"COMPROVANTE", alto) and re.search(r"PIX|TED|TRANSFER[ÊE]NCIA|PAGAMENTO|BOLETO|DOC\b", alto): return "comprovante"
    if re.search(r"CONTRATO|TERMO DE OUTORGA|TERMO DE CONCESS[ÃA]O|CONV[ÊE]NIO|PLANO DE TRABALHO", t[:1200], re.I): return "contrato"
    return None


def _rows_planilha(path, nome):
    if nome.lower().endswith((".csv", ".txt")):
        raw = open(path, "rb").read()
        for enc in ("utf-8-sig", "cp1252", "latin-1"):
            try: txt = raw.decode(enc); break
            except UnicodeDecodeError: continue
        amostra = txt[:4000]; delim = max(";\t,", key=lambda c: amostra.count(c))
        return [("csv", [list(r) for r in csv.reader(io.StringIO(txt), delimiter=delim)], None)]
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    return [(ws.title, [list(r) for r in ws.iter_rows(values_only=True)], ws) for ws in wb.worksheets]


def classificar_planilha(folhas):
    for nome, rows, ws in folhas:
        for r in rows[:40]:
            cel = [_fold(c) for c in r if c not in (None, "")]
            if any(c.startswith("atividade") for c in cel) and any(c.startswith("progresso") for c in cel): return "cronograma", nome
            m = pc.mapear_cabecalho(r)
            if len(m) >= 3 and "valor" in m and ("fornecedor" in m or "doc_num" in m or "data" in m): return "despesas", nome
            if "rubrica" in cel and len(cel) >= 2 and "fornecedor" not in cel: return "orcamento", nome
    return None, None


# ------------------------------------------------------------------ NF-e
def _chave(t):
    for m in re.finditer(r"(?<!\d)((?:\d{4}[ .]?){10}\d{4})(?!\d)", t):
        d = re.sub(r"\D", "", m.group(1))
        if len(d) == 44 and pc._cnpj_ok(d[6:20]): return d
    return None


def _nfe(paginas):
    grupos = []
    for p in paginas:
        if _chave(p): grupos.append(p)
        elif grupos: grupos[-1] += "\n" + p
    out, avisos = [], []
    for t in grupos:
        ch = _chave(t); emit = ch[6:20]; num = str(int(ch[25:34]))
        mf = re.search(r"V(?:ALOR|\.)\s+TOTAL\s+DA\s+NOTA", t, re.I); valor = None
        if mf:
            resto = t[mf.end():]; l0 = resto.split("\n", 1)[0]; mm = re.findall(MON, l0)
            if mm: valor = _m(mm[0])
            else:
                for l in resto.split("\n")[1:4]:
                    mm = re.findall(MON, l)
                    if mm: valor = _m(mm[-1]); break
        data = None
        r = _apos(t, r"DATA\s+(?:DA|DE)\s+EMISS[ÃA]O", DAT, 500) or re.search(DAT, t)
        if r: data = _iso(r.group(0))
        nome = ""
        r = re.search(r"IDENTIFICA[ÇC][ÃA]O DO EMITENTE\s*\n\s*([^\n]+)", t, re.I)
        if r: nome = re.split(r"\s+DANFE|\s+DOCUMENTO AUXILIAR", r.group(1), flags=re.I)[0].strip()
        desc = ""
        r = re.search(r"DESCRI[ÇC][ÃA]O\s+DO\s+PRODUTO\s*/?\s*SERVI[ÇC]O[^\n]*\n([^\n]+)", t, re.I)
        if r:
            toks = r.group(1).split()
            if toks and re.search(r"\d", toks[0]) and len(toks[0]) <= 14 and len(toks) > 2: toks = toks[1:]
            cut = next((i for i, k in enumerate(toks) if re.fullmatch(r"\d{8}", k)), len(toks))
            desc = " ".join(toks[:cut]).strip()
        if not desc:
            r = re.search(r"NATUREZA DA OPERA[ÇC][ÃA]O\s*\n\s*([^\n]+)", t, re.I)
            if r: desc = re.sub(r"\s*\d{10,}.*$", "", r.group(1)).strip()
        dest = next((re.sub(r"\D", "", c) for c in re.findall(CNPJ_RX, t) if re.sub(r"\D", "", c) != emit), "")
        x = dict(data=data or "", rubrica="", fonte="", fornecedor=nome, doc_cnpj=_cn(emit), doc_tipo="Nota fiscal (NF-e)", doc_num=num, descricao=desc, valor=_vfmt(valor) if valor is not None else "", pgto_data="")
        if not nome: avisos.append("NF-e %s: nome do emitente não identificado." % num)
        if valor is None: avisos.append("NF-e %s: valor total não identificado." % num)
        out.append(dict(d=x, dest=dest))
    return out, avisos


# ------------------------------------------------------------------ NFS-e
def _nfse(t):
    r = _apos(t, r"N[úu]mero\s+da\s+(?:NFS-?e|nota)|N[úu]mero\s+da\s+NFS-?e|N[ºo°]\s*da\s+(?:NFS-?e|Nota)", r"(\d[\d./-]*)", 60) or re.search(r"NFS-?e\s*(?:n[ºo°.]*\s*)?(\d{1,15})", t, re.I) or re.search(r"Nota\s+Fiscal[^\n]{0,30}?N[ºo°.]*\s*(\d{1,15})", t, re.I)
    num = re.sub(r"\D", "", r.group(1)) if r else ""
    num = str(int(num)) if num else ""
    r = _apos(t, r"Data\s+(?:e\s+Hora\s+)?(?:da\s+|de\s+)?emiss[ãa]o", DAT, 120) or re.search(DAT, t)
    data = _iso(r.group(0)) if r else ""
    valor = None
    for rot in (r"VALOR\s+TOTAL\s+DA\s+NOTA", r"VALOR\s+TOTAL\s+DOS?\s+SERVI[ÇC]OS?", r"Valor\s+d[oe]s?\s+Servi[çc]os?", r"VALOR\s+L[ÍI]QUIDO"):
        r = _apos(t, rot, MON, 140)
        if r: valor = _m(r.group(0)); break
    prest = re.search(r"PRESTADOR[^\n]*", t, re.I); tomad = re.search(r"TOMADOR[^\n]*", t, re.I)
    ip = prest.end() if prest else 0
    seg_p = t[ip: (tomad.start() if tomad and tomad.start() > ip else ip + 900)]
    docs = re.findall(CNPJ_RX + "|" + CPF_RX, seg_p); emit = docs[0] if docs else ""
    nome = ""
    r = re.search(r"(?:Raz[ãa]o\s+Social|Nome(?:\s*/\s*Nome\s+Empresarial)?|Nome\s+Empresarial)\s*:?\s*\n?\s*([^\n]{3,120})", seg_p, re.I)
    if r: nome = re.sub(r"\s*(?:CNPJ|CPF|Inscri).*$", "", r.group(1), flags=re.I).strip()
    desc = ""
    r = re.search(r"(?:Discrimina[çc][ãa]o\s+do\s+Servi[çc]o|Descri[çc][ãa]o\s+do\s+Servi[çc]o)\s*:?\s*\n?\s*([^\n]{3,200})", t, re.I)
    if r: desc = r.group(1).strip()
    seg_t = t[tomad.end(): tomad.end() + 900] if tomad else ""
    dd = re.findall(CNPJ_RX, seg_t); dest = re.sub(r"\D", "", dd[0]) if dd else ""
    avisos = []
    if not num: avisos.append("NFS-e: número não identificado.")
    if valor is None: avisos.append("NFS-e: valor não identificado.")
    if not nome: avisos.append("NFS-e: nome do prestador não identificado.")
    x = dict(data=data, rubrica="", fonte="", fornecedor=nome, doc_cnpj=emit, doc_tipo="Nota fiscal de serviço (NFS-e)", doc_num=num, descricao=desc, valor=_vfmt(valor) if valor is not None else "", pgto_data="")
    return [dict(d=x, dest=dest)], avisos


# ------------------------------------------------------------------ extrato e comprovante
_DEB = re.compile(r"PAG|PIX\s*(?:ENV|TRANSF|SAIDA|SA[ÍI]DA)|TED|DOC\b|TRANSF|COMPRA|BOLETO|TARIFA|D[ÉE]B|SAQUE|IMPOSTO|FGTS|GPS|DARF|CONV[ÊE]NIO|FOLHA", re.I)
_CRE = re.compile(r"RECEB|CR[ÉE]D|REND|DEP[ÓO]SITO|ESTORNO|LIBERA|RESGATE|PIX\s*REC", re.I)


def _extrato(paginas, ctx):
    t = "\n".join(paginas); ini, fim = pc._data(ctx.get("inicio")), pc._data(ctx.get("fim"))
    r = re.search(r"(%s)\s*(?:a|at[ée]|-)\s*(%s)" % (DAT, DAT), t)
    ano = int(r.group(1)[-4:]) if r else (fim or ini or datetime.date.today()).year
    pag, rend, saldo = [], 0.0, None
    for l in t.split("\n"):
        m = re.match(r"^\s*(\d{2}/\d{2})(?:/(\d{2,4}))?\s+(.*)$", l)
        if not m: continue
        rest = m.group(3); toks = list(re.finditer(r"(-?)(%s)(\s?[CD]\b|-)?" % MON, rest))
        if not toks: continue
        desc = rest[:toks[0].start()].strip(" -")
        if re.search(r"SALDO", desc, re.I):
            if re.search(r"FINAL|DO DIA|ATUAL|EM\s+\d", desc, re.I) or True: saldo = _m(toks[-1].group(2))
            continue
        tk = toks[0]; suf = (tk.group(3) or "").strip(); neg = tk.group(1) == "-" or suf in ("-", "D"); cred = suf == "C"
        if not neg and not cred:
            if _CRE.search(desc) and not _DEB.search(desc): cred = True
            elif _DEB.search(desc): neg = True
            else: continue
        y = m.group(2); y = int(y) + (2000 if y and len(y) == 2 else 0) if y else ano
        try: dt = datetime.date(y, int(m.group(1)[3:5]), int(m.group(1)[:2]))
        except ValueError: continue
        v = _m(tk.group(2))
        if cred:
            if re.search(r"REND|RENTAB", desc, re.I): rend += v
            continue
        pag.append(dict(data=dt.isoformat(), valor=round(v, 2), desc=desc[:80], doc_cnpj="", ref=desc[:60], origem="extrato"))
    sug = []
    if rend > 0: sug.append(dict(campo="saldo.rend", rotulo="Rendimentos de aplicação", valor=_vfmt(rend), nota="Soma dos créditos de rendimento no extrato. Informe o acumulado do projeto, se for o caso."))
    if saldo is not None: sug.append(dict(campo="saldo.saldo_conta", rotulo="Saldo em conta", valor=_vfmt(saldo), nota="Último saldo informado no extrato."))
    return pag, sug


def _comprovante(t):
    r = _apos(t, r"Valor(?:\s+(?:pago|da\s+transfer[êe]ncia|do\s+pagamento|total|debitado))?\s*:?", r"R?\$?\s*(%s)" % MON, 80)
    valor = _m(r.group(1)) if r else None
    r = _apos(t, r"Data(?:\s+(?:do\s+pagamento|da\s+transfer[êe]ncia|de\s+pagamento|e\s+hora|da\s+transa[çc][ãa]o|de\s+efetiva[çc][ãa]o))?", DAT, 80) or re.search(DAT, t)
    data = _iso(r.group(0)) if r else ""
    nome, doc = "", ""
    r = re.search(r"(?:Favorecido|Benefici[áa]rio|Recebedor|Destinat[áa]rio|Para)\s*:?\s*\n?\s*([A-ZÀ-Ú][^\n]{2,80})", t)
    if r:
        nome = re.sub(r"\s*(?:CNPJ|CPF).*$", "", r.group(1), flags=re.I).strip()
        seg = t[r.end() - len(r.group(1)): r.end() + 300]; d = re.search(CNPJ_RX + "|" + CPF_RX, seg)
        doc = d.group(0) if d else ""
    r = re.search(r"(?:Autentica[çc][ãa]o|ID\s+da\s+transa[çc][ãa]o|C[óo]digo\s+de\s+autentica[çc][ãa]o|Protocolo|N[ºo°]?\s+do\s+documento)\s*:?\s*([A-Za-z0-9.\-]{6,})", t, re.I)
    ref = r.group(1) if r else ""
    if valor is None or not data: return [], ["Comprovante: não encontrei valor e data com segurança."]
    return [dict(data=data, valor=round(valor, 2), desc=("Comprovante: " + nome) if nome else "Comprovante de pagamento", doc_cnpj=doc, ref=ref or nome[:60], origem="comprovante")], []


# ------------------------------------------------------------------ contrato
def _contrato(t):
    sug = []
    r = re.search(r"(?:Contrato|Conv[êe]nio|Termo\s+de\s+(?:Outorga|Concess[ãa]o)|Ajuste)[^\n]{0,40}?n[ºo°.]*\s*([A-Za-z0-9./-]*\d[A-Za-z0-9./-]*)", t, re.I)
    if r: sug.append(dict(campo="ident.contrato", rotulo="Contrato", valor=r.group(1).strip(".-")))
    r = re.search(r"(?:T[íi]tulo\s+do\s+Projeto|Projeto|Objeto)\s*:\s*([^\n]{6,200})", t, re.I)
    if r: sug.append(dict(campo="ident.titulo", rotulo="Título do projeto", valor=r.group(1).strip()))
    emp = [c for c in dict.fromkeys(re.findall(CNPJ_RX, t)) if re.sub(r"\D", "", c) not in CNPJ_FINANCIADORES]
    if len(emp) == 1: sug.append(dict(campo="ident.cnpj", rotulo="CNPJ da empresa", valor=emp[0]))
    r = re.search(r"(?:valor\s+(?:total\s+)?(?:da\s+subven[çc][ãa]o|do\s+financiamento|financiado|do\s+apoio|do\s+cr[ée]dito|do\s+recurso)|montante\s+(?:financiado|apoiado))[^\n]{0,60}?R\$\s*(%s)" % MON, t, re.I)
    if r: sug.append(dict(campo="ident.valor_fin", rotulo="Valor do financiador", valor=r.group(1)))
    r = re.search(r"contrapartida[^\n]{0,80}?R\$\s*(%s)" % MON, t, re.I)
    if r: sug.append(dict(campo="ident.valor_cp", rotulo="Contrapartida", valor=r.group(1)))
    r = re.search(r"valor\s+total\s+do\s+projeto[^\n]{0,60}?R\$\s*(%s)" % MON, t, re.I)
    if r: sug.append(dict(campo="ident.valor_total", rotulo="Valor total do projeto", valor=r.group(1)))
    return sug


# ------------------------------------------------------------------ planilhas
def _despesas_rows(rows):
    hi = next((i for i, r in enumerate(rows[:40]) if len(pc.mapear_cabecalho(r)) >= 3), None)
    if hi is None: raise ValueError("Não encontrei o cabeçalho das despesas. Use colunas como Data, Rubrica, Fonte, Fornecedor e Valor.")
    m = pc.mapear_cabecalho(rows[hi]); out = []
    for r in rows[hi + 1:]:
        if not any(c not in (None, "") for c in r): continue
        x = {}
        for k, j in m.items():
            v = r[j] if j < len(r) else None
            if k in ("data", "pgto_data"):
                dv = pc._data(v); x[k] = dv.isoformat() if dv else (str(v).strip() if v else "")
            elif k == "valor": n = pc._num(v); x[k] = _vfmt(n) if n is not None else ""
            else: x[k] = "" if v is None else str(v).strip()
        if any(x.values()): out.append(x)
    return out


def _grupo_rubrica(nome, g=""):
    f = _fold(g) + " " + _fold(nome)
    if "capital" in _fold(g): return "capital"
    if "custeio" in _fold(g): return "custeio"
    if re.search(r"operacional|administrativ", f): return "opadm"
    if re.search(r"equipament|permanente|obra|instalac|maquina|software|licenc", f): return "capital"
    return "custeio"


def _orcamento_rows(rows):
    hi = next((i for i, r in enumerate(rows[:40]) if "rubrica" in [_fold(c) for c in r]), None)
    if hi is None: raise ValueError("Não encontrei a coluna Rubrica no orçamento.")
    cab = [_fold(c) for c in rows[hi]]; ix = lambda al: next((j for j, c in enumerate(cab) if c in al), None)
    jr = cab.index("rubrica")
    jc = ix(("contrapartida", "valorcontrapartida", "aprovadocontrapartida", "recursosproprios", "contrapartidaaprovada"))
    jf = ix(("finep", "bndes", "financiador", "valorfinep", "valorbndes", "aprovadofinep", "aprovadobndes", "recursosfinep", "recursosbndes", "subvencao", "valoraprovado", "aprovado", "valor", "orcamento", "valorfinanciado"))
    jg = ix(("grupo", "natureza", "classificacao", "categoria", "tipo"))
    if jf is None: raise ValueError("Não encontrei a coluna com o valor aprovado (por exemplo Finep, BNDES ou Valor aprovado).")
    out = []
    for r in rows[hi + 1:]:
        nome = str(r[jr] or "").strip() if jr < len(r) else ""
        if not nome or _fold(nome).startswith("total"): continue
        f = pc._num(r[jf]) if jf < len(r) else None; c = pc._num(r[jc]) if jc is not None and jc < len(r) else None
        out.append(dict(nome=nome, grupo=_grupo_rubrica(nome, str(r[jg] or "") if jg is not None and jg < len(r) else ""), fin=_vfmt(f or 0), cp=_vfmt(c or 0)))
    return out


def _cronograma(folhas, nome_folha):
    ws = next(w for n, rows, w in folhas if n == nome_folha); rows = [list(r) for r in ws.iter_rows()]
    hi = next(i for i, r in enumerate(rows) if any(_fold(c.value).startswith("atividade") for c in r if c.value) and any(_fold(c.value).startswith("progresso") for c in r if c.value))
    col = {}
    for j, c in enumerate(rows[hi]):
        f = _fold(c.value)
        if not f: continue
        if f.startswith("atividade"): col.setdefault("atividade", j)
        elif f.startswith("detalh"): col.setdefault("detalhe", j)
        elif f.startswith("indicador"): col.setdefault("indicador", j)
        elif f == "inicio": col.setdefault("inicio", j)
        elif f == "fim": col.setdefault("fim", j)
        elif f.startswith("progresso"): col.setdefault("progresso", j)
        elif "efetiva" in f: col.setdefault("efetiva", j)
        elif "desenvolvimento" in f or f.startswith("descreva"): col.setdefault("desenvolvimento", j)
        elif "resultado" in f or f.startswith("comente"): col.setdefault("resultado", j)
        elif f.startswith("justifi"): col.setdefault("justificativa", j)
    ats = []
    for r in rows[hi + 1:]:
        a = {}
        for k, j in col.items():
            c = r[j] if j < len(r) else None; v = c.value if c is not None else None
            if k in ("inicio", "fim", "efetiva"): dv = pc._data(v); a[k] = dv.isoformat() if dv else ""
            elif k == "progresso":
                n = pc._num(v)
                if n is not None and n <= 1 and "%" in (c.number_format or ""): n *= 100
                a[k] = ("%g" % round(n, 2)).replace(".", ",") if n is not None else ""
            else: a[k] = "" if v is None else str(v).strip()
        if a.get("atividade"): ats.append(a)
    sug = []
    for r in rows[:hi]:
        for j, c in enumerate(r):
            f = _fold(c.value)
            nxt = next((x.value for x in r[j + 1:] if x.value not in (None, "")), None)
            if f == "nomedaempresa" and nxt: sug.append(dict(campo="ident.empresa", rotulo="Empresa", valor=str(nxt).strip()))
            elif f == "cnpj" and nxt: sug.append(dict(campo="ident.cnpj", rotulo="CNPJ", valor=pc._cnpj_fmt(nxt)))
            elif f == "datadeinicio" and nxt and pc._data(nxt): sug.append(dict(campo="ident.inicio", rotulo="Início do período", valor=pc._data(nxt).isoformat()))
            elif f == "datafim" and nxt and pc._data(nxt): sug.append(dict(campo="ident.fim", rotulo="Fim do período", valor=pc._data(nxt).isoformat()))
            elif isinstance(c.value, str) and re.match(r"\(X\)\s*(Parcial|Final)", c.value.strip(), re.I): sug.append(dict(campo="ident.tipo", rotulo="Tipo de prestação", valor=re.sub(r"\(X\)\s*", "", c.value.strip()).capitalize()))
    return ats, sug


# ------------------------------------------------------------------ entrada
def processar(path, nome, tipo=None, ctx=None):
    ctx = ctx or {}; baixo = nome.lower()
    res = dict(ok=True, tipo=None, rotulo="", resumo=[], sugestoes=[], despesas=[], pagamentos=[], atividades=[], rubricas=[], avisos=[], dest=[])
    if baixo.endswith((".xlsx", ".xlsm", ".csv", ".txt")):
        folhas = _rows_planilha(path, nome)
        auto, fo_auto = classificar_planilha(folhas)
        t = tipo if tipo in ("despesas", "orcamento", "cronograma") else auto
        fo = fo_auto if (fo_auto and t == auto) else folhas[0][0]
        if not t: raise ValueError("Não reconheci a planilha. Para despesas use colunas Data, Rubrica, Fonte, Fornecedor e Valor; para orçamento, Rubrica e o valor aprovado.")
        res["tipo"] = t; rows = next(r for n, r, w in folhas if n == fo)
        if t == "despesas":
            res["despesas"] = _despesas_rows(rows); res["resumo"] = [["Linhas", str(len(res["despesas"]))], ["Total", pc.brl(sum(pc._num(x["valor"]) or 0 for x in res["despesas"]))]]
        elif t == "orcamento":
            res["rubricas"] = _orcamento_rows(rows); res["resumo"] = [["Rubricas", str(len(res["rubricas"]))], ["Total aprovado", pc.brl(sum(pc._num(r["fin"]) or 0 for r in res["rubricas"]))]]
        else:
            if folhas[0][2] is None: raise ValueError("Para ler o cronograma use o arquivo .xlsx.")
            res["atividades"], res["sugestoes"] = _cronograma(folhas, fo); res["resumo"] = [["Atividades", str(len(res["atividades"]))]]
    elif baixo.endswith(".pdf"):
        paginas = texto_pdf(path); t = tipo or classificar_pdf(paginas)
        if not t: raise ValueError("Não identifiquei o tipo do PDF. Escolha o tipo na lista e leia de novo.")
        res["tipo"] = t; txt = "\n".join(paginas)
        if t == "situacao":
            from docflow import situacao
            s = situacao.ler(path); res["situacao"] = s
            if s.get("razao"): res["sugestoes"].append(dict(campo="ident.empresa", rotulo="Empresa", valor=s["razao"]))
            if s.get("cnpj"): res["sugestoes"].append(dict(campo="ident.cnpj", rotulo="CNPJ", valor=s["cnpj"]))
            res["resumo"] = [["Razão social", s.get("razao", "")], ["CNPJ", s.get("cnpj", "")], ["Situação", (s.get("situacao", "") + (" desde " + s["data_situacao"] if s.get("data_situacao") else "")).strip()]]
            if s.get("situacao") and not s.get("ativa"): res["avisos"].append("Situação cadastral %s." % s["situacao"])
        elif t in ("nfe", "nfse"):
            itens, av = _nfe(paginas) if t == "nfe" else _nfse(txt)
            if not itens: raise ValueError("Não encontrei a chave de acesso da NF-e neste PDF." if t == "nfe" else "Não encontrei os dados da nota.")
            res["despesas"] = [i["d"] for i in itens]; res["dest"] = [i["dest"] for i in itens]; res["avisos"] += av
            tot = sum(pc._num(i["d"]["valor"]) or 0 for i in itens)
            res["resumo"] = [["Notas", str(len(itens))], ["Fornecedor", itens[0]["d"]["fornecedor"]], ["Documento", itens[0]["d"]["doc_num"]], ["Data", pc._dfmt(pc._data(itens[0]["d"]["data"]))], ["Valor", pc.brl(tot)]] if len(itens) == 1 else [["Notas", str(len(itens))], ["Total", pc.brl(tot)]]
        elif t == "extrato":
            pag, sug = _extrato(paginas, ctx); res["pagamentos"] = pag; res["sugestoes"] = sug
            if not pag: raise ValueError("Não encontrei lançamentos de débito neste extrato. Se o layout do banco for diferente, envie um exemplo para ajustar a leitura.")
            res["resumo"] = [["Débitos encontrados", str(len(pag))], ["Total debitado", pc.brl(sum(p["valor"] for p in pag))]]
        elif t == "comprovante":
            pag, av = _comprovante(txt); res["pagamentos"] = pag; res["avisos"] += av
            if pag: res["resumo"] = [["Favorecido", pag[0]["desc"].replace("Comprovante: ", "")], ["Data", pc._dfmt(pc._data(pag[0]["data"]))], ["Valor", pc.brl(pag[0]["valor"])]]
        elif t == "contrato":
            res["sugestoes"] = _contrato(txt)
            if not res["sugestoes"]: raise ValueError("Não encontrei número, valores ou vigência neste documento.")
            res["resumo"] = [["Campos encontrados", str(len(res["sugestoes"]))]]
        else: raise ValueError("Tipo de documento não suportado em PDF.")
    else:
        raise ValueError("Formato não suportado. Envie PDF, XLSX ou CSV.")
    res["rotulo"] = TIPOS.get(res["tipo"], "")
    return res


# ------------------------------------------------------------------ conciliação despesa x pagamento
def conciliar(despesas, pagamentos, sobrescrever=False):
    """Associa cada despesa a um débito do extrato ou comprovante: mesmo valor, preferindo mesmo CNPJ e data de pagamento próxima da emissão."""
    usados, out = set(), []
    for i, x in enumerate(despesas):
        v = pc._num(x.get("valor")); dt = pc._data(x.get("data"))
        if v is None or (not sobrescrever and pc._data(x.get("pgto_data"))): continue
        dx = pc._dig(x.get("doc_cnpj")); melhor = None
        for j, p in enumerate(pagamentos):
            if j in usados or abs(p["valor"] - v) > 0.005: continue
            pd = pc._data(p["data"]); dp = pc._dig(p.get("doc_cnpj"))
            if dt and pd and not (-10 <= (pd - dt).days <= 180): continue
            score = (0 if (dx and dp and dx == dp) else 1, abs((pd - dt).days) if (dt and pd) else 999)
            if melhor is None or score < melhor[0]: melhor = (score, j, p)
        if melhor:
            usados.add(melhor[1]); p = melhor[2]
            out.append(dict(i=i, pgto_data=p["data"], pgto_ref=p.get("ref", ""), por="valor e CNPJ" if melhor[0][0] == 0 else "valor"))
    return out
