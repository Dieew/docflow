"""Extrator genérico do Espelho FormP&D. Orientado por estrutura (títulos, rótulos, tabelas, proximidade)."""
import re
from .util import *
from .catalog import *
from .pdf_reader import all_lines

PROJ_HEAD = re.compile(r"^(?:projeto|atividade de pd&i|atividade|programa)\s*(?:n[o°.]*\s*|numero\s*)?0*(\d{1,3})\b\s*[-–—:.]*\s*(.*)$")
# índice de rótulos (mais longos primeiro)
_LABELS = sorted([(l, k) for k, v in PROJECT_LABELS.items() for l in v], key=lambda x: -len(x[0]))
_HEADER_IDX = sorted([(h, k) for k, v in COLUMN_HEADERS.items() for h in v], key=lambda x: -len(x[0]))
INCENTIVE_RE = re.compile(r"base de calculo|deducao adicional|reducao (?:de|do) ipi|depreciacao acelerada|amortizacao acelerada|percentual|custeio|incentivo|beneficio")

def match_label(text, labels=_LABELS):
    """Se a linha for um rótulo conhecido devolve (chave, valor_na_mesma_linha)."""
    f = fold(text).strip()
    for lab, key in labels:
        if f == lab or f == lab + ":":
            return key, ""
        if f.startswith(lab):
            rest = f[len(lab):]
            if rest.startswith(":"):
                return key, text.strip()[len(lab):].lstrip(": ").strip()
            if " " in lab and rest.startswith(" ") and len(lab.split()) >= 3:
                return key, text.strip()[len(lab):].lstrip(": ").strip()
    return None

def header_key(cell):
    n = norm(cell)
    if not n: return None
    for h, k in _HEADER_IDX:
        if n == h: return k
    for h, k in _HEADER_IDX:
        if len(h) >= 6 and (n.startswith(h) or re.search(r"\b" + re.escape(h) + r"\b", n)): return k
    return None

def map_header(row):
    m, seen = {}, set()
    for i, c in enumerate(row):
        k = header_key(c)
        if k and k not in seen: m[i] = k; seen.add(k)
    return m

def _is_cat_heading(text):
    f = fold(text).strip()
    if len(f) > 95 or len(f.split()) > 12 or f.endswith(".") or MONEY_RE.search(f) or f.startswith("total") or f.startswith("subtotal"): return None
    if match_label(text) : return None
    return detect_category(f)

def _proj_num(s):
    m = re.search(r"\d+", str(s or ""))
    return str(int(m.group())) if m else ""

# ---------------- dados gerais ----------------
def extract_geral(doc):
    lines = all_lines(doc)
    txt = "\n".join(t for t, _, _ in lines)
    head = "\n".join(t for t, p, _ in lines if p <= 2) or txt
    g = {}
    def lab(keys, text=head):
        for ln in text.splitlines():
            m = match_label(ln, sorted([(l, "x") for l in keys], key=lambda x: -len(x[0])))
            if m and m[1]: return m[1]
        # valor na linha seguinte
        L = text.splitlines()
        for i, ln in enumerate(L[:-1]):
            m = match_label(ln, sorted([(l, "x") for l in keys], key=lambda x: -len(x[0])))
            if m and not m[1]: return L[i + 1].strip()
        return ""
    g["razao_social"] = clean(lab(GENERAL_LABELS["razao_social"]))
    cn = CNPJ_RE.search(head) or CNPJ_RE.search(txt)
    g["cnpj"] = fmt_cnpj(cn.group()) if cn else ""
    m = re.search(r"ano[\s\-]*base\s*[:\-]?\s*(\d{4})", fold(txt)) or re.search(r"(?:exercicio|ano[\s\-]*calendario)\s*[:\-]?\s*(\d{4})", fold(txt))
    g["ano_base"] = m.group(1) if m else ""
    g["remetente"] = clean(lab(GENERAL_LABELS["remetente"]))
    cp = None
    ft = fold(txt)
    mm = re.search(r"(?:remetente|responsavel)[^\n]{0,80}?(" + CPF_RE.pattern + ")", txt, re.I)
    if mm: cp = mm.group(1)
    g["cpf_remetente"] = cp or (CPF_RE.search(head).group() if CPF_RE.search(head) else "")
    m = re.search(r"(?:expedi\w+|envi\w+|transmiss\w+)[^\n]{0,30}?(\d{2}/\d{2}/\d{4})[\s,às as]*(\d{2}:\d{2}(?::\d{2})?)?", txt, re.I)
    g["expedicao"] = (m.group(1) + (" " + m.group(2) if m and m.group(2) else "")) if m else ""
    g["autenticidade"] = doc.get("autenticidade") or ""
    m = re.search(r"(?:numero|n[º°o.])\s*do\s*formul[aá]rio\s*[:\-]?\s*([A-Za-z0-9./\-]+)", txt, re.I)
    g["formulario"] = m.group(1) if m else ""
    return g

# ---------------- projetos ----------------
def _project_headings(doc):
    L = all_lines(doc)
    cands = []
    for i, (t, p, top) in enumerate(L):
        f = fold(t).strip()
        m = PROJ_HEAD.match(f)
        if m and len(f) < 130 and not match_label(t):
            cands.append((i, m.group(1), t.strip()[m.start(2):].strip() if m.group(2) else ""))
    good = []
    for j, (i, num, rest) in enumerate(cands):
        end = cands[j + 1][0] if j + 1 < len(cands) else len(L)
        hits = sum(1 for t, _, _ in L[i + 1:min(end, i + 80)] if match_label(t))
        if hits >= 2: good.append((i, str(int(num)), rest))
    if not good and cands:           # formulário sem blocos nomeados: um único projeto implícito
        pass
    return L, good

def extract_projetos(doc):
    L, heads = _project_headings(doc)
    projs = []
    if not heads:
        if any(match_label(t) and match_label(t)[0] in ("nome", "barreira", "elemento_novo") for t, _, _ in L):
            heads = [(0, "1", "")]
    for j, (i, num, rest) in enumerate(heads):
        end = heads[j + 1][0] if j + 1 < len(heads) else len(L)
        block = L[i:end]
        fields, cur, buf = {}, None, []
        def flush():
            if cur and buf:
                v = "\n".join(buf).strip()
                if v and not fields.get(cur): fields[cur] = v
        for t, p, top in block[1:]:
            ml = match_label(t)
            if ml:
                flush(); cur, buf = ml[0], ([ml[1]] if ml[1] else [])
                continue
            if cur and (_is_cat_heading(t) or fold(t).startswith(("total", "dispendios"))):
                flush(); cur, buf = None, []
                continue
            if cur: buf.append(t.strip())
        flush()
        for k in fields: fields[k] = re.sub(r"\s*\n\s*", " ", fields[k]) if k in ("nome", "classificacao", "natureza", "area", "continuidade", "data_inicio", "data_termino", "situacao") else fields[k]
        if not fields.get("nome") and rest: fields["nome"] = rest
        core = ["nome", "classificacao", "objetivo", "descricao", "barreira", "metodologia", "atividades", "resultados"]
        found = sum(1 for k in core if fields.get(k))
        conf = found / len(core)
        projs.append({"numero": num, "pagina": block[0][1], "campos": fields,
                      "confianca": "Alta" if conf >= .75 else "Média" if conf >= .4 else "Baixa",
                      "nao_localizados": [k for k in core if not fields.get(k)]})
    return projs, [(L[i][1], L[i][2], n) for i, n, _ in heads]

# ---------------- dispêndios ----------------
def _row_total_label(cells):
    for c in cells:
        if c and fold(c).strip().startswith(("total", "subtotal", "soma")): return c
    return None

def _item_from_row(row, cmap):
    d, extra = {}, {}
    for i, c in enumerate(row):
        if i in cmap: d[cmap[i]] = c.strip()
        elif c.strip(): extra[i] = c.strip()
    # CPF/CNPJ embutidos
    return d

def extract_dispendios(doc, proj_heads):
    ev = []  # eventos ordenados
    for p in doc["pages"]:
        tbl_boxes = [(t["top"], t["bottom"]) for t in p["tables"]]
        for t in p["tables"]: ev.append((p["n"], t["top"], "table", t))
        for l in p["lines"]:
            inside = any(a - 1 <= l["top"] <= b + 1 for a, b in tbl_boxes)
            ev.append((p["n"], l["top"], "line_in" if inside else "line", l["text"]))
    ev.sort(key=lambda e: (e[0], e[1], 0 if e[2] == "table" else 1))
    heads = {(p, round(t, 1)): n for p, t, n in proj_heads}
    cur_proj, cur_cat, last_map, last_cols = "", None, None, 0
    proj_col = False
    itens, totais, avisos = [], [], []
    for pg, top, kind, data in ev:
        if kind == "line_in": continue
        if kind == "line":
            if (pg, round(top, 1)) in heads: cur_proj = heads[(pg, round(top, 1))]; continue
            cat = _is_cat_heading(data)
            if cat: cur_cat = cat; last_map = None; continue
            f = fold(data).strip()
            mm = list(MONEY_RE.finditer(data))
            if mm and (f.startswith(("total", "subtotal")) or INCENTIVE_RE.search(f)) and not match_label(data):
                lab = clean(data[:mm[0].start()]).rstrip(": R$").strip() or clean(data)
                totais.append({"rotulo": lab, "valor": parse_brl(mm[-1].group()), "pagina": pg, "projeto": cur_proj, "categoria": cur_cat[2] if cur_cat else ""})
                continue
            m = re.match(r"^(\d{1,4})\s+(.+?)\s+(?:R\$\s*)?(-?[\d.]+,\d{2})\s*$", data.strip())
            if m and cur_cat and not PROJ_HEAD.match(f):
                desc = m.group(2)
                it = {"item": m.group(1), "descricao": desc, "valor_total": parse_brl(m.group(3)), "projeto": cur_proj, "pagina": pg,
                      "cat": cur_cat, "confianca": "Baixa", "fonte": "linha"}
                cn = CNPJ_RE.search(desc); cp = CPF_RE.search(desc)
                if cn: it["cnpj_cpf"] = fmt_cnpj(cn.group()); desc = desc.replace(cn.group(), "")
                elif cp: it["cpf"] = it["cnpj_cpf"] = cp.group(); desc = desc.replace(cp.group(), "")
                it["descricao"] = clean(desc)
                itens.append(it)
            continue
        # tabela
        rows = [r for r in data["rows"] if any(c.strip() for c in r)]
        if not rows: continue
        cmap, start = {}, 0
        for ri in range(min(2, len(rows))):
            m = map_header(rows[ri])
            if len(m) >= 2 and len(m) > len(cmap): cmap, start = m, ri + 1
        if not cmap:
            if last_map and len(rows[0]) == last_cols and re.match(r"^\d+$", (rows[0][0] or "").strip()): cmap, start = last_map, 0
            else: continue
        last_map, last_cols = cmap, len(rows[0])
        # tabela de rótulo/valor de projeto (sem colunas de dispêndio) é ignorada
        if not (set(cmap.values()) & {"valor_total", "item", "cpf", "cnpj_cpf", "horas", "quantidade", "valor_unit"}): continue
        for r in rows[start:]:
            tl = _row_total_label(r)
            if tl:
                vals = [parse_brl(c) for c in r if parse_brl(c) is not None and MONEY_RE.search(c)]
                if vals: totais.append({"rotulo": clean(tl), "valor": vals[-1], "pagina": pg, "projeto": cur_proj, "categoria": cur_cat[2] if cur_cat else ""})
                continue
            d = _item_from_row(r, cmap)
            if not any(v for v in d.values()): continue
            if "valor_total" in d: d["valor_total"] = parse_brl(d["valor_total"])
            for k in ("valor_unit", "remuneracao", "encargos", "depreciacao"):
                if k in d and d[k]: d[k] = parse_brl(d[k]) if MONEY_RE.search(str(d[k])) else d[k]
            if "horas" in d: d["horas"] = parse_num(d["horas"]) if d["horas"] else None
            if "quantidade" in d: d["quantidade"] = parse_num(d["quantidade"]) if d["quantidade"] else None
            d["item"] = re.sub(r"\D", "", d.get("item", "")) or ""
            if d.get("projeto"): proj_col = True
            d["projeto"] = _proj_num(d.get("projeto")) or cur_proj
            if d.get("razao") and not d.get("nome") and cur_cat and cur_cat[1] != "RH": pass
            if "razao" in d and cur_cat and cur_cat[1] == "RH": d["nome"] = d.get("nome") or d.pop("razao")
            if d.get("cnpj_cpf"):
                d["cnpj_cpf"] = fmt_cnpj(d["cnpj_cpf"]) if len(digits(d["cnpj_cpf"])) == 14 else d["cnpj_cpf"]
            if cur_cat and cur_cat[1] == "RH" and not d.get("cpf") and CPF_RE.search(d.get("cnpj_cpf", "") or ""): d["cpf"] = d["cnpj_cpf"]
            d.update({"pagina": pg, "cat": cur_cat or ("", "Outros Dispêndios", "Categoria não identificada"),
                      "confianca": "Alta" if (d.get("valor_total") is not None and (d.get("descricao") or d.get("nome") or d.get("razao"))) else "Média", "fonte": "tabela"})
            if not cur_cat: avisos.append(f"Tabela na p. {pg} sem título de categoria reconhecível; item enviado para 'Outros Dispêndios'.")
            itens.append(d)
    if proj_col:                       # itens trazem coluna de projeto: totais não pertencem a um projeto específico
        for t in totais: t["projeto"] = ""
    return itens, totais, sorted(set(avisos))

def extract_espelho(doc):
    geral = extract_geral(doc)
    projetos, heads = extract_projetos(doc)
    itens, totais, avisos = extract_dispendios(doc, heads)
    geral["n_projetos"] = len(projetos)
    return {"geral": geral, "projetos": projetos, "itens": itens, "totais": totais, "avisos": avisos, "n_paginas": doc["n_pages"]}
