"""Gerador do Word de contestação a partir do MODELO do consultor – sem bookmarks.

O modelo marca o que deve ser preenchido com texto destacado em AMARELO (runs com w:highlight). O gerador:
  * localiza cada parágrafo pelo seu rótulo ("Número do item:", "Valor Total Declarado (R$):" ...);
  * troca só o trecho destacado pelo valor, mantendo a formatação do rótulo;
  * clona o bloco do modelo para cada projeto / item contestado e remove o que não foi contestado;
  * confere ao final quantos marcadores amarelos ficaram sem preenchimento.
Funciona com qualquer empresa porque só depende do texto dos rótulos, nunca de posições fixas.
"""
import copy, re, datetime
import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from .espelho_mcti import fold, cat_code, clean
from .dados import money, resumo_dict, PROGRAMA_SECOES

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


# ------------------------------------------------------------------ utilidades XML
def is_p(el): return el.tag == W + "p"
def ptext(el): return "".join(t.text or "" for t in el.iter(W + "t") if not any(a.tag == W + "del" for a in t.iterancestors()))
def pstyle(el):
    s = el.find(W + "pPr/" + W + "pStyle")
    return s.get(W + "val") if s is not None else ""
def hlevel(el):
    m = re.match(r"^(?:Ttulo|Heading)(\d)$", pstyle(el)) if is_p(el) else None
    return int(m.group(1)) if m else 0
def is_hl(r): return r.find(W + "rPr/" + W + "highlight") is not None
def has_pagebreak(el): return is_p(el) and el.find(".//" + W + "br[@" + W + "type='page']") is not None
def f(v):
    if v is None or v == "": return ""
    if isinstance(v, (int, float)): return "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".")
    return str(v)
def fill_year(p, ano):
    """Placeholders de ano ('20XX' ou 'XX' destacados): preenche com o ano-base."""
    if not ano: return
    vals = []
    for g in groups(p):
        gt = "".join(t.text or "" for r in g for t in r.findall(W + "t")).upper()
        vals.append(ano if "20" in gt or len(gt) > 2 else ano[2:])
    fill_groups(p, vals)


def fm(v): return f(money(v)) if money(v) is not None else ""


def remove(el):
    p = el.getparent()
    if p is not None: p.remove(el)


def clone(els): return [copy.deepcopy(e) for e in els]


def insert_after(anchor, els):
    for e in els:
        anchor.addnext(e); anchor = e
    return anchor


def _set_text(r, text):
    ts = r.findall(W + "t")
    for t in ts[1:]: r.remove(t)
    if not ts:
        t = OxmlElement("w:t"); r.append(t); ts = [t]
    ts[0].text = text; ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")


def _clean_fmt(r):
    """Remove o destaque amarelo do run preenchido; a cor passa a ser a do texto vizinho (rótulo)."""
    rp = r.find(W + "rPr")
    if rp is None: return
    for tag in ("highlight", "shd", "color"):
        for x in rp.findall(W + tag): rp.remove(x)
    prev = r.getprevious()
    while prev is not None:
        if prev.tag == W + "r" and prev.find(W + "t") is not None and not is_hl(prev):
            pc = prev.find(W + "rPr/" + W + "color")
            if pc is not None: rp.append(copy.deepcopy(pc))
            break
        prev = prev.getprevious()
    par = r.getparent()
    if par is not None and par.tag == W + "p":
        for x in par.findall(W + "pPr/" + W + "rPr/" + W + "highlight"): x.getparent().remove(x)


def groups(p):
    out, cur = [], []
    for r in p.iter(W + "r"):
        if r.find(W + "t") is None: continue
        if is_hl(r): cur.append(r)
        else:
            if cur: out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def fill_groups(p, values):
    """Substitui cada grupo de runs destacados, na ordem, pelos valores (None = mantém)."""
    gs = groups(p); n = 0
    for g, v in zip(gs, values):
        if v is None or v == "": continue
        _set_text(g[0], str(v)); _clean_fmt(g[0])
        for r in g[1:]: remove(r)
        n += 1
    return n


def fill_inline(p, value):
    gs = groups(p)
    if not gs or value in (None, ""): return False
    fill_groups(p, [value] + [""] * (len(gs) - 1));
    for g in gs[1:]:
        for r in g: remove(r)
    return True


def set_par_text(p, text):
    """Troca TODO o texto do parágrafo (usado em campos de texto livre). Várias linhas -> vários parágrafos."""
    lines = [l for l in re.split(r"\r?\n", str(text)) if l.strip() != ""] or [""]
    rs = [r for r in p.iter(W + "r") if r.find(W + "t") is not None]
    if not rs:
        r = OxmlElement("w:r"); p.append(r); rs = [r]
    _set_text(rs[0], lines[0]); _clean_fmt(rs[0])
    for r in rs[1:]: remove(r)
    for pp in p.findall(W + "proofErr"): remove(pp)
    anchor = p
    for ln in lines[1:]:
        c = copy.deepcopy(p)
        _set_text(next(r for r in c.iter(W + "r") if r.find(W + "t") is not None), ln)
        anchor.addnext(c); anchor = c


def next_text_par(els, i):
    for k in range(i + 1, len(els)):
        if is_p(els[k]) and ptext(els[k]).strip(): return k
    return None


def label(el): return fold(ptext(el).split(":")[0])


def fill_block(els, vals, nxt=None, just=None, limit_report=None):
    """vals: {rótulo normalizado -> valor} (campo na própria linha); nxt: {início do rótulo -> valor} (valor no parágrafo seguinte)."""
    nxt = nxt or {}
    for i, el in enumerate(list(els)):
        if not is_p(el) or el.getparent() is None: continue
        t = ptext(el); ft = fold(t)
        if ft.startswith("justificativa da contestacao"):
            m = re.search(r"m[áa]x\.?\s*([\d.]+)", t)
            lim = int(m.group(1).replace(".", "")) if m else None
            k = next_text_par(els, i)
            if k is not None and just not in (None, ""):
                if limit_report is not None and lim and len(just) > lim: limit_report.append((len(just), lim))
                set_par_text(els[k], just)
            continue
        for pre, v in nxt.items():
            if ft.startswith(pre) and v not in (None, ""):
                k = next_text_par(els, i)
                if k is not None: set_par_text(els[k], v)
                break
        else:
            lab = label(el)
            if lab in vals and vals[lab] not in (None, ""): fill_inline(el, str(vals[lab]))


def count_placeholders(root):
    out = []; fim = False
    for p in root.iter(W + "p"):
        if any(a.tag == W + "sdt" for a in p.iterancestors()): continue       # sumário (atualizado pelo Word)
        if fold(ptext(p)) == "orientacao final": fim = True
        if fim: continue                                                          # texto-guia do modelo
        if groups(p): out.append(clean(ptext(p))[:110])
    return out


def drop_empty_headings(els):
    """Depois de remover blocos, apaga títulos (H2..H4) sem conteúdo abaixo."""
    live = [e for e in els if e.getparent() is not None]
    for i, e in enumerate(live):
        lv = hlevel(e)
        if lv < 2: continue
        j = i + 1; empty = True
        while j < len(live):
            nl = hlevel(live[j])
            if 0 < nl <= lv: break
            if is_p(live[j]) and ptext(live[j]).strip(): empty = False; break
            if not is_p(live[j]): empty = False; break
            j += 1
        if empty:
            for k in range(i, j):
                remove(live[k])


# ------------------------------------------------------------------ geração
def incl(r, todos): return todos or fold(r.get("incluir") or "") == "sim"


def vals_money(r, todos=False):
    d, g, a, c = money(r.get("valor_declarado")), money(r.get("valor_glosado")), money(r.get("valor_aprovado")), money(r.get("valor_contestacao"))
    if g is not None and a is None and d is not None: a = round(d - g, 2)
    if g is not None and c is None: c = g
    return {"valor total declarado r": f(d) if d is not None else "", "valor total glosado r": f(g) if g is not None else "",
            "valor total aprovado r": f(a) if a is not None else "", "valor da contestacao solicitacao r": f(c) if c is not None else "",
            "valor da contestacao r": f(c) if c is not None else "",
            "total declarado": (f(d) + " %") if d is not None else "", "total glosado": (f(g) + " %") if g is not None else "",
            "total aprovado": (f(a) + " %") if a is not None else "", "total da contestacao": (f(c) + " %") if c is not None else ""}


def sigla_pa(cat):
    c = fold(cat)
    if "basica" in c: return "PB – Pesquisa Básica"
    if "aplicada" in c: return "PA – Pesquisa Aplicada"
    if "experimental" in c: return "DE – Desenvolvimento Experimental"
    return cat


def _put_logo(p, logo_path, rep, doc):
    """Troca o marcador 'Logo da Empresa' pela imagem enviada (centralizada, até 7 cm x 3,5 cm)."""
    set_par_text(p, "")
    for pr in p.findall(W + "pPr"):
        for h in pr.findall(W + "shd"): pr.remove(h)
    if not logo_path: return
    try:
        par = docx.text.paragraph.Paragraph(p, doc._body)
        par.alignment = 1
        run = par.add_run()
        pic = run.add_picture(logo_path, width=docx.shared.Cm(7))
        if pic.height > docx.shared.Cm(3.5):
            k = docx.shared.Cm(3.5) / pic.height; pic.width = int(pic.width * k); pic.height = docx.shared.Cm(3.5)
    except Exception as e:
        rep["avisos"].append("Não foi possível inserir a logo (use PNG ou JPG): %s" % e)


def generate(T, template_path, out_path, incluir_todos=False, logo_path=None):
    doc = docx.Document(template_path)
    body = doc.element.body
    rep = {"projetos": 0, "itens": 0, "secoes_removidas": [], "avisos": [], "limites": [], "marcadores_restantes": []}
    res = resumo_dict(T)
    R = lambda h: str(res.get(h, "") or "").strip()
    razao, cnpj = R("Razão social para o Word"), R("CNPJ para o Word")
    ano = str(res.get("Ano-base", "") or "")
    els0 = list(body)

    # ---------- capa, texto de abertura e rodapés
    for p in [e for e in els0 if is_p(e)]:
        t = ptext(p); ft = fold(t)
        if ft == "nome da empresa": fill_inline(p, razao)
        elif ft == "logo da empresa": _put_logo(p, logo_path, rep, doc)
        elif ft.startswith("referente a lei do bem"): fill_year(p, ano)
        elif ft.startswith("empresa ") and groups(p): fill_inline(p, razao)
        elif ft.startswith("cnpj/mf") and groups(p) and len(ft) < 40: fill_inline(p, cnpj)
        elif ft.startswith("parecer tecnico n") and len(ft) < 40: fill_inline(p, R("Parecer técnico nº (ex.: 1234/2025)"))
        elif re.match(r"^ano base 20xx", ft): fill_year(p, ano)
        elif ft.startswith("numero do lote"): fill_inline(p, R("Número do lote de liberação"))
        elif ft.startswith("a empresa razao social"):
            cidade, uf = R("Cidade"), R("Estado (UF)")
            fill_groups(p, [razao, cnpj, R("Logradouro (Rua/Avenida/Estrada)"), R("Número"), R("CEP"), (cidade + " – " + uf) if cidade and uf else (cidade or uf),
                            R("Parecer técnico nº (ex.: 1234/2025)"), ano[2:] if len(ano) == 4 else ""])
        elif ft.startswith("estado xx de mes"):
            d = _parse_date(R("Data do documento (dd/mm/aaaa)")) or datetime.date.today()
            set_par_text(p, "%s, %d de %s de %d." % (R("Cidade") or "Cidade", d.day, MESES[d.month - 1], d.year))
        elif ft.startswith("nome responsavel"): fill_inline(p, R("Responsável (conforme cadastro no FormPD)"))
    for rel in doc.part.rels.values():
        if "footer" in rel.reltype or "header" in rel.reltype:
            part = rel.target_part; root = part.element if hasattr(part, "element") else part._element
            for t in root.iter(W + "t"):
                new = {"Empresa": R("Sigla/nome curto (rodapé)") or razao, "xx": ano[-2:] if ano else "xx", "Estado": R("Cidade") or R("Estado (UF)") or "Estado"}.get(t.text)
                if new is not None:
                    t.text = new
                    r = t.getparent()
                    if r is not None and r.tag == W + "r": _clean_fmt(r)

    # ---------- unidade "projeto"
    els = list(body)
    i0 = next(i for i, e in enumerate(els) if is_p(e) and hlevel(e) == 2 and fold(ptext(e)).startswith("nome do projeto"))
    i1 = next(i for i, e in enumerate(els) if i > i0 and is_p(e) and hlevel(e) == 3 and fold(ptext(e)).startswith("observacoes gerais"))
    unit = els[i0:i1]
    anchor = els[i0 - 1]
    for e in unit: remove(e)
    projetos = [p for p in T["Projetos"] if incl(p, incluir_todos)]
    if not projetos: rep["avisos"].append("Nenhum projeto marcado com 'Incluir no Word = Sim' (aba Projetos).")
    seq = 0
    for p in projetos:
        seq += 1
        cl = clone(unit); anchor = insert_after(anchor, cl)
        _build_project(doc, cl, p, T, incluir_todos, rep, seq)
        rep["projetos"] += 1

    # ---------- seções do programa
    els = list(body)
    _obs_programa(els, R("Observações gerais do programa (máx. 20.000)"), rep)
    els = list(body)
    for sec in PROGRAMA_SECOES:
        rows = [r for r in T.get("Programa", []) if fold(r.get("secao")) == fold(sec) and incl(r, incluir_todos and False)]
        _program_section(els, sec, rows, rep)
    _incentivos(list(body), T.get("Incentivos", []), incluir_todos, rep)
    _obs_finais(list(body), R("Observações finais (máx. 4.000)"), T.get("Anexos", []), rep)
    els = list(body)
    drop_empty_headings([e for e in els if e.getparent() is not None])
    _drop_orphan_pagebreaks(body)

    # atualizar sumário/legendas ao abrir
    st = doc.settings.element
    if st.find(W + "updateFields") is None:
        u = OxmlElement("w:updateFields"); u.set(qn("w:val"), "true"); st.append(u)
    left = count_placeholders(body)
    rep["marcadores_restantes"] = left
    doc.save(out_path)
    return rep


def _drop_orphan_pagebreaks(body):
    els = list(body)
    for i, e in enumerate(els[:-1]):
        if has_pagebreak(e) and not ptext(e).strip():
            nxt = next((x for x in els[i + 1:] if is_p(x) and (ptext(x).strip() or hlevel(x))), None)
            if nxt is None: continue
        # parágrafos de quebra seguidos de outra quebra
    prev = None
    for e in list(body):
        if has_pagebreak(e) and prev is not None and has_pagebreak(prev): remove(e); continue
        if e.tag != W + "sectPr": prev = e


def _replace_in_runs(p, old, new, last=False):
    runs = [r for r in p.iter(W + "r") if r.find(W + "t") is not None]
    hits = [r for r in runs if old in "".join(t.text or "" for t in r.findall(W + "t"))]
    if not hits: return False
    r = hits[-1] if last else hits[0]
    _set_text(r, "".join(t.text or "" for t in r.findall(W + "t")).replace(old, new, 1))
    if new: _clean_fmt(r)
    return True


def _parse_date(s):
    m = re.match(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$", s or "")
    try: return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except ValueError: return None


# ---------------------------------------------------------------- projeto
BLOCK_KEYS = {"terceiro": ("numero do item", "situacao", "cnpj", "nome do fornecedor", "caracterizar servico realizado"),
              "material": ("numero do item", "descricao"),
              "rh": ("numero do item", "cpf", "nome", "titulacao", "total de horas anual", "dedicacao")}


def _item_vals(kind, r):
    if kind == "rh":
        v = {"numero do item": r.get("item"), "cpf": r.get("cpf"), "nome": r.get("nome"), "titulacao": r.get("titulacao"),
             "total de horas anual": (str(int(r["horas"])) if isinstance(r.get("horas"), (int, float)) else r.get("horas")), "dedicacao": r.get("dedicacao")}
    elif kind == "material":
        v = {"numero do item": r.get("numero"), "descricao": r.get("descricao_servico") or r.get("razao_social")}
    else:
        v = {"numero do item": r.get("numero"), "situacao": r.get("situacao"), "cnpj": r.get("cnpj"), "nome do fornecedor": r.get("razao_social"),
             "caracterizar servico realizado": r.get("descricao_servico")}
    v.update(vals_money(r))
    return v


def _build_project(doc, els, p, T, todos, rep, seq):
    num = str(p["numero"])
    cat = sigla_pa(p.get("categoria", ""))
    vals = {"numero do projeto": num, "nome da atividade de pd&i": p.get("titulo"), "pb pa e de": cat,
            "natureza do projeto no formpd produto processo ou servico": p.get("natureza"),
            "motivo": p.get("motivo_parecer"), "justificativa": p.get("justificativa_parecer"), "encerramento da justificativa": p.get("encerramento_parecer")}
    nxt = {"destaque o elemento": p.get("elemento_novo"), "qual a barreira": p.get("barreira"), "qual a metodologia": p.get("metodologia"),
           "a atividade e continua": p.get("continuo"), "data de inicio da atividade": p.get("data_inicio"), "previsao de termino": p.get("data_termino")}
    for e in els:
        if is_p(e) and hlevel(e) == 2 and fold(ptext(e)).startswith("nome do projeto"):
            gs = groups(e)                      # 1º grupo = rótulo "Nome do Projeto" (destacado no modelo); 2º = valor
            if len(gs) >= 2:
                for r in gs[0]: _clean_fmt(r)
                fill_groups(e, [p.get("titulo")])      # após limpar o rótulo, o único grupo restante é o valor
                for g in groups(e):                    # restos do texto-guia ("/ Sistema de contestação")
                    for r in g: remove(r)
    # a justificativa do projeto é o 1º "Justificativa da contestação" do bloco, antes da seção "Dispêndios"
    k_disp = next(i for i, e in enumerate(els) if is_p(e) and hlevel(e) == 3 and fold(ptext(e)).startswith("dispendios"))
    head = els[:k_disp]
    lim = []
    fill_block(head, vals, nxt, p.get("justificativa"), lim)
    for n, l in lim: rep["limites"].append("Projeto %s: justificativa com %d caracteres (máx. %d)." % (num, n, l))
    # ----- dispêndios
    rest = els[k_disp:]
    items = []   # (categoria legível, código, item, valores)
    terc = [r for r in T.get("Terceiros", []) if str(r["projeto"]) == num and incl(r, todos)]
    rhs = [r for r in T.get("RH", []) if str(r["projeto"]) == num and incl(r, todos)]
    placed = 0
    # blocos do modelo: H4 + cabeçalhos de categoria
    blocks = []   # dict(head=el, els=[...], code, group, h4)
    cur_h4 = None
    idx = [i for i, e in enumerate(rest) if is_p(e) and (hlevel(e) == 4 or (pstyle(e) == "PargrafodaLista" and cat_code(ptext(e))))]
    for a, i in enumerate(idx):
        e = rest[i]; j = idx[a + 1] if a + 1 < len(idx) else len(rest)
        if hlevel(e) == 4: cur_h4 = e; continue
        blocks.append({"head": e, "body": rest[i + 1:j], "code": cat_code(ptext(e)), "group": fold(ptext(cur_h4)) if cur_h4 is not None else "", "h4": cur_h4, "rows": []})
    def pick(code, origem=None):
        cands = [b for b in blocks if b["code"] == code]
        if origem:
            ex = [b for b in cands if ("transferid" in b["group"]) == ("transferid" in fold(origem))]
            if ex: return ex[0]
        return cands[0] if cands else None
    summary = []
    for r in terc:
        code = r.get("categoria_modelo") or cat_code(r.get("tipo", ""))
        b = pick(code, r.get("origem")); kind = "material" if code == "material_consumo" else "terceiro"
        if b is None: rep["avisos"].append("Projeto %s: não há bloco no modelo para '%s' (item %s)." % (num, r.get("tipo"), r.get("id"))); continue
        b["rows"].append((kind, r)); summary.append((b["code"], r.get("razao_social") or r.get("descricao_servico") or "", r))
    for r in rhs:
        code = "rh_exclusivo" if fold(r.get("dedicacao")).startswith("exclusiv") else "rh_parcial"
        b = pick(code)
        if b is None: rep["avisos"].append("Projeto %s: sem bloco de RH '%s' no modelo." % (num, code)); continue
        b["rows"].append(("rh", r)); summary.append((b["code"], "%s – %s" % (r.get("item"), r.get("nome") or r.get("funcao") or ""), r))
    for b in blocks:
        if not b["rows"]:
            remove(b["head"])
            for e in b["body"]: remove(e)
            continue
        template = list(b["body"]); anchor = b["body"][-1] if b["body"] else b["head"]
        copies = []
        for n, (kind, r) in enumerate(b["rows"]):
            c = clone(template) if n else template
            if n: anchor = insert_after(anchor, c)
            lim = []
            fill_block(c, _item_vals(kind, r), None, r.get("justificativa"), lim)
            for a, l in lim: rep["limites"].append("%s: justificativa com %d caracteres (máx. %d)." % (r.get("id"), a, l))
            rep["itens"] += 1
    drop_empty_headings(rest)
    # ----- tabela-resumo (substitui o objeto Excel embutido do modelo) + legenda
    _summary_table(doc, els, summary, num, seq)


def _summary_table(doc, els, summary, num, seq):
    cap = next((e for e in els if e.getparent() is not None and is_p(e) and pstyle(e) == "Legenda"), None)
    if cap is None: return
    # legenda: "Tabela N. ... projeto X"
    _replace_in_runs(cap, "X", num, last=True)
    state = None
    for r in cap.iter(W + "r"):
        fc = r.find(W + "fldChar")
        if fc is not None: state = fc.get(W + "fldCharType")
        elif state == "separate" and r.find(W + "t") is not None: _set_text(r, str(seq)); state = "done"
    ole = None
    for e in els:
        if e.getparent() is not None and is_p(e) and e.find(".//" + W + "object") is not None: ole = e
    # tabela nativa com o MESMO layout do objeto Excel do modelo (11 categorias fixas + Total);
    # o que não puder ser preenchido fica em branco.
    LINHAS = [("Universidades", "universidade"), ("Inst. Pesquisa", "instituicao_pesquisa"), ("Inventor Independente", "inventor_independente"),
              ("Microempresa", "microempresa"), ("Empresa de Peq. Porte", "epp"), ("Inventor Independente", None),
              ("Serv Apoio Tec., Tec Ind Basica e Viagens", "apoio_tecnico"), ("Serv Apoio Tec., Tec Ind Basica e Viagens - PJ", "apoio_tecnico_pj"),
              ("Material de Consumo", "material_consumo"), ("RH Exclusivos", "rh_exclusivo"), ("RH Parciais", "rh_parcial")]
    acc = {}
    for code, nome, r in summary:
        a = acc.setdefault(code, [None, None, None])
        for k, key in enumerate(("valor_declarado", "valor_glosado", "valor_contestacao")):
            v = money(r.get(key))
            if v is not None: a[k] = (a[k] or 0.0) + v
    nl = len(LINHAS) + 3
    t = doc.add_table(rows=nl, cols=4)
    tbl = t._tbl
    FONT, SZ = "Book Antiqua", 10
    def shade(cell, fill="D9D9D9"):
        tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill); tcPr.append(sh)
    def put(cell, text, bold=False, italic=False, align=0):
        p = cell.paragraphs[0]; p.alignment = align; p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = docx.shared.Pt(2); p.paragraph_format.space_after = docx.shared.Pt(2)
        r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = docx.shared.Pt(SZ); r.font.name = FONT
        r._r.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), FONT)
    # bordas
    tblPr = tbl.tblPr; bd = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + side); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000"); bd.append(e)
    tblPr.append(bd)
    widths = [docx.shared.Cm(6.2), docx.shared.Cm(3.4), docx.shared.Cm(3.4), docx.shared.Cm(3.4)]
    t.autofit = False
    for row in t.rows:
        for j, c in enumerate(row.cells): c.width = widths[j]
    h = t.cell(0, 0).merge(t.cell(1, 0)); shade(h); put(h, "Dispêndio", bold=True, align=1)
    for j, nm in enumerate(("Declarado", "Glosado", "Contestado"), 1):
        shade(t.cell(0, j)); put(t.cell(0, j), nm, bold=True, align=1)
        shade(t.cell(1, j)); put(t.cell(1, j), "R$", italic=True, align=1)
    tot = [0.0, 0.0, 0.0]; has = [False] * 3
    for i, (nome, code) in enumerate(LINHAS, 2):
        put(t.cell(i, 0), nome)
        vals = acc.get(code, [None] * 3) if code else [None] * 3
        for k in range(3):
            put(t.cell(i, k + 1), f(vals[k]) if vals[k] is not None else "", align=2)
            if vals[k] is not None: tot[k] += vals[k]; has[k] = True
    last = nl - 1
    shade(t.cell(last, 0)); put(t.cell(last, 0), "Total", bold=True)
    for k in range(3):
        shade(t.cell(last, k + 1)); put(t.cell(last, k + 1), "R$" + f(tot[k]) if has[k] else "R$0,00", bold=True, align=1)
    # tabela no lugar do objeto Excel (mantém a legenda)
    if ole is not None: ole.addprevious(tbl); remove(ole)
    else: cap.addprevious(tbl)


# ---------------------------------------------------------------- seções do programa
def _sections(els, level):
    """Seções por título do nível dado: [(heading_el, [elementos até o próximo título <= nível])]."""
    out = []; i = 0
    live = [e for e in els if e.getparent() is not None]
    for i, e in enumerate(live):
        if is_p(e) and hlevel(e) == level:
            j = i + 1
            while j < len(live) and not (is_p(live[j]) and 0 < hlevel(live[j]) <= level): j += 1
            out.append((e, live[i + 1:j]))
    return out


def _program_section(els, titulo, rows, rep):
    allsec = [s for lv in (2, 1) for s in _sections(els, lv)]
    cand = [s for s in allsec if fold(ptext(s[0])) == fold(titulo)] or [s for s in allsec if fold(ptext(s[0])).startswith(fold(titulo)[:40])]
    if not cand: return
    head, content = cand[0]
    if not rows:
        remove(head)
        for e in content: remove(e)
        rep["secoes_removidas"].append(titulo)
        return
    # parte repetível: do primeiro rótulo de valor/número ao fim
    start = next((i for i, e in enumerate(content) if is_p(e) and re.match(r"^(numero do item|valor total declarado|total declarado)", fold(ptext(e)))), 0)
    template = content[start:]
    anchor = template[-1] if template else head
    for n, r in enumerate(rows):
        c = clone(template) if n else template
        if n: anchor = insert_after(anchor, c)
        v = vals_money(r); v.update({"numero do item": r.get("item"), "identificacao do bem intangivel": r.get("identificacao"), "identificacao do equipamento": r.get("identificacao"),
                                     "nome da ict": r.get("identificacao"), "descricao do projeto": r.get("identificacao")})
        lim = []
        fill_block(c, v, None, r.get("justificativa"), lim)
        for a, l in lim: rep["limites"].append("%s: justificativa com %d caracteres (máx. %d)." % (titulo, a, l))
        rep["itens"] += 1


def _similar(a, b):
    A, B = set(fold(a).split()), set(fold(b).split())
    return len(A & B) / max(1, len(A | B))


def _incentivos(els, rows, todos, rep):
    secs = [s for s in _sections(els, 1) if fold(ptext(s[0])).startswith("incentivos fiscais")]
    if not secs: return
    head, content = secs[0]
    # grupos: cada parágrafo descritivo longo abre um grupo (junto com o título "Base de exclusão..." que o precede)
    starts = []
    for i, e in enumerate(content):
        if not is_p(e): continue
        t = ptext(e).strip(); ft = fold(t)
        if len(t) > 90 and not ft.startswith(("valor", "justificativa", "adicionalmente", "de acordo")):
            j = i
            k = i - 1
            while k >= 0 and not (is_p(content[k]) and ptext(content[k]).strip()): k -= 1
            if k >= 0 and is_p(content[k]) and (pstyle(content[k]) == "PargrafodaLista" or hlevel(content[k]) >= 2) and starts and starts[-1][0] < k: j = k
            elif k >= 0 and is_p(content[k]) and (pstyle(content[k]) == "PargrafodaLista") : j = k
            starts.append((j, i))
    for a, (s, d) in enumerate(starts):
        end = starts[a + 1][0] if a + 1 < len(starts) else len(content)
        grp = content[s:end]
        desc = ptext(content[d])
        best, sc = None, 0.0
        for r in rows:
            x = _similar(desc, r.get("rotulo", ""))
            if x > sc: best, sc = r, x
        if best is None or sc < 0.45 or not incl(best, False):
            for e in grp: remove(e)
            rep["secoes_removidas"].append("Incentivo: " + clean(desc)[:60]); continue
        v = vals_money(best); lim = []
        fill_block(grp, v, None, best.get("justificativa"), lim)
        for n_, l in lim: rep["limites"].append("Incentivo %s: justificativa com %d caracteres (máx. %d)." % (best.get("id"), n_, l))
        rep["itens"] += 1


def _obs_programa(els, texto, rep):
    sec = [s for s in _sections(els, 3) if fold(ptext(s[0])).startswith("observacoes gerais")]
    if not sec: return
    head, content = sec[0]
    if not texto.strip():
        remove(head)
        for e in content: remove(e)
        rep["secoes_removidas"].append("Observações gerais do programa (sem texto)"); return
    fill_block(content, {}, None, texto)


def _obs_finais(els, texto, anexos, rep):
    sec = [s for s in _sections(els, 1) if fold(ptext(s[0])) .startswith("observacoes gerais")]
    if not sec: return
    head, content = sec[-1]
    if texto:
        for i, e in enumerate(content):
            if is_p(e) and fold(ptext(e)).startswith("observacoes finais"):
                k = next_text_par(content, i)
                if k is not None: set_par_text(content[k], texto)
                break
    lst = [e for e in content if is_p(e) and pstyle(e) == "PargrafodaLista" and (fold(ptext(e)).startswith("nome do documento") or ptext(e).strip() == "...")]
    if anexos and lst:
        tpl = lst[0]; anchor = lst[-1]
        for e in lst[1:]: remove(e)
        first = True
        for a in anexos:
            txt = "%s – %s" % (a.get("nome"), a.get("descricao")) if a.get("descricao") else a.get("nome")
            if first: set_par_text(tpl, txt); first = False; anchor = tpl
            else:
                c = copy.deepcopy(tpl); set_par_text(c, txt); anchor.addnext(c); anchor = c
