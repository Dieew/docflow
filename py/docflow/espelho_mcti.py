"""Extrator GENÉRICO do Espelho (Recibo do FormP&D / MCTI – Lei do Bem).

Não usa posições fixas nem nomes de empresas. Usa a estrutura tipográfica do formulário:
  * negrito  = rótulo / título de seção;  texto normal = valor;
  * títulos de 8pt abrem blocos (projeto, terceiro, pesquisador...), de 10pt abrem categorias;
  * tabelas de RH são lidas por padrão de linha (item, CPF, sexo, titulação, horas, dedicação, valor).
Todo rótulo desconhecido é preservado em "extras" (nada se perde) e o resultado é conferido por somas cruzadas.
"""
import re, unicodedata, collections
import pdfplumber

MONEY = re.compile(r"-?\d{1,3}(?:\.\d{3})*,\d{2}")
CNPJ = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
DATE = re.compile(r"\d{2}/\d{2}/\d{4}")
TITULACOES = ["Técnico de Nível Médio", "Pós-Graduado", "Tecnólogo", "Graduado", "Doutor", "Mestre", "Ensino Médio", "Ensino Fundamental", "Especialista", "Pós-Doutor"]


class NeedsOCR(Exception):
    pass


def fold(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9%&/ ]+", " ", s)).strip()  # hífen/pontuação viram espaço


def brl(s):
    m = MONEY.search(str(s or ""))
    return float(m.group().replace(".", "").replace(",", ".")) if m else None


def clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


# ---------------------------------------------------------------- leitura de linhas
def read_lines(path, progress=None):
    """Lista de linhas {page, top, x0, words[{t,b,s,x0,x1}]} já sem rodapé/cabeçalho repetido."""
    lines, total = [], 0
    with pdfplumber.open(path) as pdf:
        n = len(pdf.pages)
        for pi, pg in enumerate(pdf.pages, 1):
            if progress: progress(pi, n)
            ws = pg.extract_words(extra_attrs=["fontname", "size"], use_text_flow=False)
            total += len(ws)
            ws.sort(key=lambda w: ((w["top"] + w["bottom"]) / 2, w["x0"]))
            cur, cc = [], None
            groups = []
            for w in ws:
                c = (w["top"] + w["bottom"]) / 2
                if cc is None or abs(c - cc) > 3.2:
                    if cur: groups.append(cur)
                    cur, cc = [w], c
                else:
                    cur.append(w); cc = (cc * (len(cur) - 1) + c) / len(cur)
            if cur: groups.append(cur)
            for g in groups:
                g.sort(key=lambda w: w["x0"])
                words = [{"t": w["text"], "b": "Bold" in w["fontname"], "s": w["size"], "x0": w["x0"], "x1": w["x1"]} for w in g]
                txt = " ".join(w["t"] for w in words)
                top = min(w["top"] for w in g)
                if top > 812 or re.match(r"^GERADO EM", txt):  # rodapé (data, autenticidade, nº da página)
                    continue
                lines.append({"page": pi, "top": top, "x0": words[0]["x0"], "words": words, "text": txt})
    if total < 40 * max(1, n):
        raise NeedsOCR("O PDF não tem camada de texto selecionável (parece digitalizado). Converta com OCR e envie novamente.")
    return lines, n


def is_heading(line):
    w = line["words"]
    return all(x["b"] for x in w) and min(x["s"] for x in w) >= 7.9


# ---------------------------------------------------------------- rótulos conhecidos
# (regex sobre o rótulo normalizado) -> chave. A primeira que casar vale. Rótulo desconhecido vira slug em "extras".
RULES = [
    (r"^razao social$", "razao_social"), (r"^cnpj$", "cnpj"), (r"^nome$", "remetente_nome"), (r"^cpf$", "remetente_cpf"),
    (r"^expedicao", "expedicao"), (r"^codigo de autenticidade", "autenticidade"),
    (r"tipo de empresa", "tipo_empresa"), (r"situacao da empresa", "situacao_empresa"),
    (r"8 248|informatica e automacao", "beneficia_lei_8248"), (r"origem do capital", "origem_capital"),
    (r"relacao da empresa com o grupo", "relacao_grupo"), (r"receita operacional bruta", "receita_bruta"),
    (r"receita liquida", "receita_liquida"), (r"total de funcionarios", "n_funcionarios"), (r"prejuizo fiscal", "prejuizo_fiscal"),
    (r"estrutura organizacional", "estrutura_pd"),
    (r"item/titulo|titulo do projeto|nome do projeto", "titulo"), (r"^descricao do projeto", "descricao"),
    (r"categoria predominante", "categoria"), (r"^inicial$", "trl_inicial"), (r"^final$", "trl_final"),
    (r"justifique.*maturidade|justifique.*niveis", "justificativa_trl"), (r"indicacao do nivel de maturidade", "_trl"),
    (r"especificacao da area", "especificacao_area"), (r"^area ", "area"), (r"^palavras chave", "palavras_chave"),
    (r"natureza predominante", "natureza"), (r"elemento tecnologicamente", "elemento_novo"),
    (r"barreira ou desafio", "barreira"), (r"metodologia", "metodologia"), (r"projeto e continuo|continuo", "continuo"),
    (r"data de inicio", "data_inicio"), (r"previsao de termino", "data_termino"),
    (r"atividades de pd&i desenvolvidas|atividades.*ano base", "atividades_ano_base"),
    (r"detalhamentos adicionais", "detalhamentos"), (r"resultado economico", "resultado_economico"),
    (r"resultado de inovacao", "resultado_inovacao"), (r"^justificativa ods", "ods_justificativa"),
    (r"objetivos de desenvolvimento sustentavel", "ods"), (r"politicas publicas", "alinha_politicas"),
    (r"alinhamento do projeto com politicas", "alinhamento_politicas"),
    (r"tipo de servico", "tipo_servico"), (r"cnpj / razao social / situacao|cnpj/razao social/situacao", "_id_terceiro"),
    (r"credenciada embrapii|embrapii", "embrapii"), (r"^valor total r$|^valor total r $|^valor total$", "valor_total"),
    (r"centro departamento ou grupo", "centro_pesquisa"), (r"caracterizar o servico", "descricao_servico"),
    (r"descricao das atividades realizadas pelo", "descricao_servico"),
    (r"recursos proprios", "recursos_proprios_pct"), (r"^financiamentos", "financiamentos_pct"),
    (r"^fontes de financiamento$", "fontes_financiamento"), (r"especificacao dos gastos", "especificacao_gastos"),
    (r"contratou pesquisadores em regime", "contratou_exclusivos"), (r"houve aumento no numero de pesquisadores", "aumento_exclusivos"),
    (r"^cpf / nome", "_cpf_nome"), (r"data de admissao", "admissao_demissao"), (r"titulacao / dedicacao", "_tit_ded"),
    (r"meses trabalhados", "meses_trabalhados"), (r"receita fazenda|in11872011|instrucao normativa", "aumento_exclusivos"),
]
RULES = [(re.compile(a), b) for a, b in RULES]
LIST_KEYS = {"palavras_chave"}


def nice_title(t):
    if not t.isupper(): return t
    small = {"de", "da", "do", "das", "dos", "e", "a", "o", "em"}
    return " ".join(w.lower() if (i and w.lower() in small) else w.capitalize() for i, w in enumerate(t.split()))


def cat_code(text):
    """Código estável da categoria de dispêndio (usado no espelho e no modelo Word)."""
    f = fold(text)
    if "universidade" in f: return "universidade"
    if "instituicao de pesquisa" in f: return "instituicao_pesquisa"
    if "inventor" in f: return "inventor_independente"
    if "microempresa" in f: return "microempresa"
    if "pequeno porte" in f: return "epp"
    if "apoio tecnico" in f: return "apoio_tecnico_pj" if "pessoa juridica" in f else "apoio_tecnico"
    if "materia" in f: return "material_consumo"
    if "exclusiv" in f and "recursos humanos" in f: return "rh_exclusivo"
    if "parcia" in f and "recursos humanos" in f: return "rh_parcial"
    return ""


def key_for(label):
    f = fold(label)
    for rx, k in RULES:
        if rx.search(f): return k
    return "x_" + re.sub(r"\W+", "_", f)[:60].strip("_")


# ---------------------------------------------------------------- campos rótulo/valor
TITLE_LINE = re.compile(r"^(MINIST[ÉE]RIO .*|Formul[áa]rio para informa.*|RECIBO DE ENTREGA.*|ANO BASE \d{4}|DADOS DA EMPRESA|DADOS DO REMETENTE)$")


def parse_fields(lines):
    """Lê uma sequência de linhas (não-título) e devolve [(rotulo, valor, linhas_do_valor)] preservando a ordem."""
    out, label, vals, mode = [], [], [], "start"
    vline = []
    def commit():
        nonlocal label, vals, vline
        if label:
            out.append((clean(" ".join(label)), vals, vline))
        label, vals, vline = [], [], []
    for ln in lines:
        if TITLE_LINE.match(ln["text"].strip()) and all(w["b"] for w in ln["words"]):
            if mode == "val" or label: commit()
            mode = "start"; continue
        cur_val_line = []
        for w in ln["words"]:
            if w["b"]:
                if mode == "val": commit()
                if mode in ("start", "val", "lab_done"):
                    label = [] if mode != "lab" else label
                mode = "lab"
                label.append(w["t"])
                if w["t"].endswith((":", "?")): mode = "lab_done"
            else:
                if mode in ("lab", "lab_done"): mode = "val"
                if mode == "val": cur_val_line.append(w["t"])
                elif mode == "start": pass
        if cur_val_line:
            vals.append(" ".join(cur_val_line))
    commit()
    # corrige: um rótulo "lab_done" seguido de outro rótulo sem valor
    return out


def set_field(d, extras, section, label, vals):
    k = key_for(label)
    v = clean(" ".join(vals)) if k not in LIST_KEYS else "; ".join(clean(x) for x in vals if clean(x))
    if k == "_trl": return
    if k == "_id_terceiro":
        cn = CNPJ.search(v)
        d["cnpj"] = cn.group() if cn else ""
        parts = [p.strip() for p in v.split(" / ")]
        d["situacao"] = parts[-1] if len(parts) >= 2 else ""
        mid = clean(" ".join(parts[1:-1])) if len(parts) >= 3 else clean(parts[1] if len(parts) == 2 else "")
        mid = re.sub(CNPJ.pattern, "", mid).strip(" /")
        h = len(mid.split()) // 2
        if h and mid.split()[:h] == mid.split()[h:]: mid = " ".join(mid.split()[:h])  # texto duplicado pela anonimização
        d["razao_social"] = mid
        if not cn and len(parts) == 1:
            d["razao_social"] = v
        return
    if k == "_cpf_nome":
        c = CPF.search(v); d["cpf"] = c.group() if c else ""
        d["nome"] = clean(v.split("/", 1)[1]) if "/" in v else ""
        return
    if k == "_tit_ded":
        a = [x.strip() for x in v.split("/")]
        d["titulacao"] = a[0]; d["dedicacao"] = a[1] if len(a) > 1 else ""
        return
    if k == "item" or (k == "titulo" and "titulo" in d and d["titulo"]): return
    if k.startswith("x_"):
        extras.append({"secao": section, "rotulo": label.rstrip(": ").strip(), "valor": v})
        return
    if k in ("valor_total", "receita_bruta", "receita_liquida"):
        d[k] = brl(v) if brl(v) is not None else v
        return
    if k == "autenticidade": v = v.split(" ")[0] if v else v
    if k not in d or not d[k]:
        d[k] = v


# ---------------------------------------------------------------- tabela de RH
def parse_rh_row(words):
    t = [w["t"] for w in words]
    if len(t) < 6 or not re.fullmatch(r"\d{1,4}", t[0]): return None
    ci = next((i for i, x in enumerate(t) if CPF.fullmatch(x) or re.fullmatch(r"[\d.\-*Xx]{11,14}", x)), None)
    if ci is None: return None
    # valor: últimos tokens "R$ 1.234,56"
    mv = [i for i, x in enumerate(t) if MONEY.fullmatch(x)]
    if not mv: return None
    vi = mv[-1]
    rest = t[:vi]
    if rest and rest[-1] == "R$": rest = rest[:-1]
    ded = rest[-1] if rest and re.fullmatch(r"(?i)parcial|exclusiva|integral", rest[-1]) else ""
    if ded: rest = rest[:-1]
    horas = rest[-1] if rest and re.fullmatch(r"\d+(?:[.,]\d+)?", rest[-1]) else ""
    if horas: rest = rest[:-1]
    mid = rest[ci + 1:]
    si = next((i for i, x in enumerate(mid) if x in ("M", "F")), None)
    nome, sexo, tail = "", "", mid
    if si is not None:
        nome, sexo, tail = " ".join(mid[:si]), mid[si], mid[si + 1:]
    tl = " ".join(tail)
    tit = next((x for x in TITULACOES if tl.lower().startswith(x.lower())), "")
    func = clean(tl[len(tit):]) if tit else tl
    return {"item": str(int(t[0])), "cpf": t[ci], "nome": nome, "sexo": sexo, "titulacao": tit, "funcao": func,
            "horas": float(horas.replace(".", "").replace(",", ".")) if horas else None, "dedicacao": ded.capitalize(), "valor": float(t[vi].replace(".", "").replace(",", "."))}


def is_rh_header(line):
    f = fold(line["text"])
    return ("nome completo" in f and "funcao desempenhada" in f) or (f.startswith("item cpf") and "profissional" in f) or "pago ao profissional" in f or f.startswith("nome completo do")


# ---------------------------------------------------------------- lista do programa (pág. 1-2)
def parse_program_list(lines):
    """Tabela 'PROGRAMA/ATIVIDADE DE PD&I' (item, nome, palavras-chave, valor). Cada célula é centralizada na vertical,
    então as palavras são atribuídas à linha (item) de centro vertical mais próximo."""
    body = [l for l in lines if not re.match(r"^item\b.*(nome|palavra)", fold(l["text"])) and not fold(l["text"]).startswith("total")]
    items = []
    for l in body:
        w = l["words"]
        if re.fullmatch(r"\d{1,3}", w[0]["t"]) and any(MONEY.fullmatch(x["t"]) for x in w):
            items.append(l)
    if not items: return [], None
    rows = {int(l["words"][0]["t"]): {"item": str(int(l["words"][0]["t"])), "_y": l["top"], "nome": [], "kw": [], "valor": None} for l in items}
    for l in items:
        r = rows[int(l["words"][0]["t"])]
        mv = [x for x in l["words"] if MONEY.fullmatch(x["t"])]
        r["valor"] = float(mv[-1]["t"].replace(".", "").replace(",", "."))
    ys = sorted((r["_y"], k) for k, r in rows.items())
    # fronteira entre coluna 'nome' e 'palavras-chave': maior vazio horizontal típico -> usa x do 1º item como referência
    xs_all = sorted({round(w["x0"]) for l in body for w in l["words"][1:] if not MONEY.fullmatch(w["t"]) and w["t"] != "R$"})
    names_x0 = min((w["x0"] for l in items for w in l["words"][1:2]), default=None)
    # coluna de palavras-chave começa onde o conjunto de x0 'salta' (>= 40% da largura útil)
    pg_xs = [w["x0"] for l in body for w in l["words"] if not re.fullmatch(r"\d+", w["t"])]
    split = None
    hdr = next((l for l in lines if "palavras" in fold(l["text"]) and "nome" in fold(l["text"])), None)
    if hdr:
        pw = next(w for w in hdr["words"] if fold(w["t"]).startswith("palavras"))
        nw = next(w for w in hdr["words"] if fold(w["t"]).startswith("nome"))
        split = (nw["x0"] + pw["x0"]) / 2 + (pw["x0"] - nw["x0"]) * 0.12
    for l in body:
        if l in items:
            ws = l["words"][1:]
        else:
            ws = l["words"]
        if not ws or fold(l["text"]).startswith("total") : continue
        near = min(ys, key=lambda a: abs(a[0] - l["top"]))[1]
        for w in ws:
            if MONEY.fullmatch(w["t"]) or w["t"] == "R$": continue
            if split is not None and w["x0"] >= split: rows[near]["kw"].append(w["t"])
            else: rows[near]["nome"].append(w["t"])
    out = []
    for k in sorted(rows):
        r = rows[k]
        out.append({"item": r["item"], "nome": clean(" ".join(r["nome"])), "palavras_chave": clean(" ".join(r["kw"])), "valor_total": r["valor"]})
    tot = None
    for l in lines:
        if fold(l["text"]).startswith("total") and MONEY.search(l["text"]): tot = brl(l["text"])
    return out, tot


# ---------------------------------------------------------------- principal
def parse(path, progress=None):
    lines, npages = read_lines(path, progress)
    R = {"meta": {"n_paginas": npages}, "empresa": {}, "programa": [], "total_programa": None, "projetos": [], "dispendios_programa": {},
         "exclusivos": [], "incentivos": [], "relatorio_rh": [], "relatorio_dispendios": [], "apoio_tecnico": {}, "sugestoes": [], "extras": [], "avisos": []}
    # 1) quebrar em blocos por título (8pt abre bloco; 10pt categoria)
    blocks, cur = [], {"h8": "", "h10": "", "lines": [], "page": 1}
    i = 0
    while i < len(lines):
        l = lines[i]
        if is_heading(l):
            size = max(w["s"] for w in l["words"])
            txt = l["text"]
            while i + 1 < len(lines) and is_heading(lines[i + 1]) and abs(max(w["s"] for w in lines[i + 1]["words"]) - size) < 0.3 and lines[i + 1]["top"] - l["top"] < 16 and txt.endswith("-"):
                i += 1; txt += " " + lines[i]["text"]
            if size >= 9.5:
                blocks.append(cur); cur = {"h8": cur["h8"], "h10": clean(txt), "lines": [], "page": l["page"]}
            elif size >= 7.9 and l["words"][0]["s"] < 9.5:
                blocks.append(cur); cur = {"h8": clean(txt), "h10": "", "lines": [], "page": l["page"]}
            else:
                cur["lines"].append(l)
        else:
            cur["lines"].append(l)
        i += 1
    blocks.append(cur)
    proj = None; terc = None; sect = "empresa"; pesq = None; origem = ""
    rh_seen = collections.defaultdict(dict)
    for b in blocks:
        h8, h10, L = fold(b["h8"]), fold(b["h10"]), b["lines"]
        if not L and not h10: continue
        m = re.match(r"^programa/atividades de pd&i (\d+)$", h8)
        if m:
            proj = {"numero": str(int(m.group(1))), "pagina": b["page"], "campos": {}, "terceiros": [], "rh": [], "rh_total": None, "extras": []}
            R["projetos"].append(proj); terc = None; sect = "projeto"
        elif h8.startswith("identificacao"):
            sect = "empresa"
        elif h8 == "programa/atividade de pd&i":
            sect = "lista"
        elif h8.startswith("relacao dos servicos de terceiros"):
            sect = "terceiros"; terc = None
            origem = "Contratados" if "contratados" in h8 else "Valores Transferidos"
        elif h8.startswith("dispendios do programa"):
            sect = "dispendios"; proj = None
        elif h8.startswith("pesquisador exclusivo"):
            sect = "exclusivo"
        elif h8.startswith("pesquisadores ano base"):
            sect = "exclusivo"; pesq = {"numero": re.findall(r"\d+", h8)[-1] if re.findall(r"\d+", h8) else "", "pagina": b["page"]}
            R["exclusivos"].append(pesq)
        elif h8.startswith("incentivos fiscais"):
            sect = "incentivos"
        elif h8.startswith("relatorio de preenchimento"):
            sect = "relatorio"
        elif h8.startswith("aperfeicoamento"):
            sect = "sugestoes"
        elif re.search(r" \d+$", h8) and sect in ("terceiros", "projeto"):
            tipo = re.sub(r"\s*-\s*\d+$", "", b["h8"]).strip()
            terc = {"tipo": nice_title(tipo), "origem": origem, "numero": re.findall(r"(\d+)$", h8)[0], "pagina": b["page"], "campos": {}, "grupo": ""}
            if proj is not None: proj["terceiros"].append(terc)
            sect = "terceiros"
        # ---- conteúdo
        if sect == "empresa":
            d = R["empresa"]
            for l in L:
                mm = re.match(r"^ANO BASE (\d{4})$", l["text"].strip())
                if mm and mm.group(1): d.setdefault("ano_base", mm.group(1))
            for lab, vals, _ in parse_fields([l for l in L]):
                set_field(d, R["extras"], "Empresa", lab, vals)
            continue
        if sect == "lista":
            lst, tot = parse_program_list(L)
            if lst: R["programa"] += lst
            if tot: R["total_programa"] = tot
            continue
        if sect == "projeto" and proj is not None and not h10:
            for lab, vals, _ in parse_fields(L):
                set_field(proj["campos"], proj["extras"], "Projeto " + proj["numero"], lab, vals)
            continue
        if sect == "terceiros":
            if "recursos humanos" in h10 or any(is_rh_header(l) for l in L):
                _parse_rh_block(L, proj, R, rh_seen)
                continue
            if terc is None and not h10:
                continue
            if terc is None:
                continue
            if h10 and terc and not terc.get("grupo"): terc["grupo"] = b["h10"]
            for lab, vals, _ in parse_fields(L):
                set_field(terc["campos"], proj["extras"] if proj else R["extras"], "Terceiro " + terc["tipo"], lab, vals)
            continue
        if sect == "projeto" and h10 and "recursos humanos" in h10:
            _parse_rh_block(L, proj, R, rh_seen); continue
        if sect == "dispendios":
            d = R["dispendios_programa"]
            for lab, vals, _ in parse_fields(L):
                set_field(d, R["extras"], "Dispêndios do programa", lab, vals)
            continue
        if sect == "exclusivo":
            tgt = pesq if (pesq is not None and h8.startswith("pesquisadores ano base")) else R["dispendios_programa"]
            for lab, vals, _ in parse_fields(L):
                set_field(tgt, R["extras"], "Pesquisadores exclusivos", lab, vals)
            continue
        if sect == "incentivos":
            _parse_incentivos(L, R); continue
        if sect == "relatorio":
            _parse_relatorio(b, L, R); continue
        if sect == "sugestoes":
            for lab, vals, _ in parse_fields(L):
                R["sugestoes"].append({"titulo": lab.rstrip(": "), "texto": clean(" ".join(vals))})
    _finalize(R)
    return R


def _parse_rh_block(L, proj, R, seen):
    if proj is None: return
    cur = None; desc = None; rowline = None
    for l in L:
        if is_rh_header(l):
            desc = None; continue
        f = fold(l["text"])
        w = l["words"]
        if f.startswith("descreva"):
            desc = []
            rest = [x["t"] for x in w if not x["b"]]
            if rest: desc.append(" ".join(rest))
            continue
        row = parse_rh_row(w)
        if row:
            desc = None; cur = row
            if row["item"] in seen[proj["numero"]]:
                ex = seen[proj["numero"]][row["item"]]
                for k in ("nome", "titulacao", "funcao", "sexo"):
                    if not ex.get(k) and row.get(k): ex[k] = row[k]
                cur = ex
            else:
                seen[proj["numero"]][row["item"]] = row; proj["rh"].append(row)
            rowline = l
            continue
        if f.startswith("total") and MONEY.search(l["text"]):
            proj["rh_total"] = brl(l["text"]); cur = None; continue
        if desc is not None:
            desc.append(" ".join(x["t"] for x in w))
            if cur is not None: cur["atividade"] = clean(" ".join(desc))
        elif cur is not None and not cur.get("nome") and len(w) <= 3 and rowline and abs(l["top"] - rowline["top"]) < 14:
            cur["nome"] = clean(l["text"])


def _parse_incentivos(L, R):
    buf = []
    for l in L:
        for w in l["words"]:
            buf.append(w["t"])
            if MONEY.fullmatch(w["t"]) and len(buf) >= 2 and buf[-2] == "R$":
                lab = clean(" ".join(buf[:-2])).rstrip(": ").strip()
                lab = re.sub(r"^(DEDUÇÕES ADICIONAIS|REDUÇÕES DE IPI|DEPRECIAÇÃO ACELERADA|AMORTIZAÇÃO ACELERADA)\s+", "", lab)
                R["incentivos"].append({"rotulo": lab, "valor": float(w["t"].replace(".", "").replace(",", "."))})
                buf = []
    if buf and clean(" ".join(buf)):
        R["extras"].append({"secao": "Incentivos", "rotulo": "Texto sem valor", "valor": clean(" ".join(buf))})


def _parse_relatorio(b, L, R):
    h10 = fold(b["h10"])
    if "quadro analitico" in h10:
        for l in L:
            t = [w["t"] for w in l["words"]]
            nums = [x for x in t if re.fullmatch(r"\d+", x) or MONEY.fullmatch(x)]
            lab = [x for x in t if x not in nums and x != "R$"]
            if len(nums) >= 6 and lab and not fold(" ".join(lab)).startswith("titulo"):
                v = [float(x.replace(".", "").replace(",", ".")) for x in nums]
                keys = ["parcial_n", "parcial_valor", "parcial_horas", "exclusiva_n", "exclusiva_valor", "exclusiva_horas", "total_valor", "total_horas"]
                R["relatorio_rh"].append({"titulo": " ".join(lab), **{k: v[i] for i, k in enumerate(keys[:len(v)])}})
    elif "apoio tecnico" in h10:
        t = " ".join(l["text"] for l in L)
        ms = MONEY.findall(t)
        if len(ms) >= 1: R["apoio_tecnico"]["total_valor"] = brl(ms[0])
        if len(ms) >= 2: R["apoio_tecnico"]["total_horas"] = ms[1] if False else None
        m = re.findall(r"\bR\$ [\d.,]+\s+(\d+)\s*$", t)
        if m: R["apoio_tecnico"]["total_horas"] = float(m[-1])
    elif "itens de dispendio" in h10:
        for l in L:
            mv = [w for w in l["words"] if MONEY.fullmatch(w["t"])]
            if not mv or fold(l["text"]).startswith("dispendio valor"): continue
            lab = clean(" ".join(w["t"] for w in l["words"] if w not in mv and w["t"] != "R$"))
            if lab: R["relatorio_dispendios"].append({"rotulo": lab, "x": round(l["x0"]), "valor": float(mv[-1]["t"].replace(".", "").replace(",", "."))})
        xs = sorted({r["x"] for r in R["relatorio_dispendios"]})
        for r in R["relatorio_dispendios"]:
            r["nivel"] = xs.index(r["x"]); del r["x"]


def _finalize(R):
    for p in R["projetos"]:
        c = p["campos"]
        t = c.get("titulo", "")
        m = re.match(r"^\s*\d+\s*[.\-)]\s*(.*)$", t)
        if m: c["titulo"] = m.group(1)
        c["valor_rh"] = round(sum(r["valor"] for r in p["rh"]), 2)
        c["valor_terceiros"] = round(sum((t_["campos"].get("valor_total") or 0) for t_ in p["terceiros"] if isinstance(t_["campos"].get("valor_total"), (int, float))), 2)
        for t_ in p["terceiros"]:
            t_["campos"].setdefault("valor_total", None)
    lst = {x["item"]: x for x in R["programa"]}
    for p in R["projetos"]:
        x = lst.get(p["numero"])
        if x:
            p["campos"]["valor_total_lista"] = x["valor_total"]
            p["campos"].setdefault("titulo", x["nome"])
            if not p["campos"].get("palavras_chave"): p["campos"]["palavras_chave"] = x["palavras_chave"]
    R["validacoes"] = validate(R)


def validate(R):
    V = []
    def add(chk, rel, esp, calc, tol=0.05, pag=None):
        if esp is None or calc is None:
            V.append({"verificacao": chk, "relacionado": rel, "esperado": esp, "calculado": calc, "diferenca": None, "status": "Não verificável"}); return
        d = round(calc - esp, 2)
        V.append({"verificacao": chk, "relacionado": rel, "esperado": esp, "calculado": calc, "diferenca": d, "status": "OK" if abs(d) <= tol else "Divergente"})
    V.append({"verificacao": "Quantidade de projetos (lista x blocos)", "relacionado": "Programa", "esperado": len(R["programa"]), "calculado": len(R["projetos"]), "diferenca": len(R["projetos"]) - len(R["programa"]),
              "status": "OK" if len(R["programa"]) == len(R["projetos"]) and R["projetos"] else "Divergente"})
    for p in R["projetos"]:
        c = p["campos"]
        if p["rh_total"] is not None: add("Soma do RH x total do RH do projeto", "Projeto " + p["numero"], p["rh_total"], c["valor_rh"])
        if c.get("valor_total_lista") is not None: add("RH + terceiros x valor do projeto na lista", "Projeto " + p["numero"], c["valor_total_lista"], round(c["valor_rh"] + c["valor_terceiros"], 2))
    if R["total_programa"] is not None:
        add("Soma dos projetos x total da lista", "Programa", R["total_programa"], round(sum(x["valor_total"] for x in R["programa"]), 2))
        add("RH + terceiros extraídos x total da lista", "Programa", R["total_programa"], round(sum(p["campos"]["valor_rh"] + p["campos"]["valor_terceiros"] for p in R["projetos"]), 2))
    ded = next((x["valor"] for x in R["incentivos"] if "custeio" in fold(x["rotulo"])), None)
    if ded is not None and R["total_programa"] is not None:
        add("Dedução de custeio (incentivos) x total da lista", "Incentivos", ded, R["total_programa"])
    rel_tot = next((r for r in R["relatorio_rh"] if fold(r["titulo"]) == "total"), None)
    if rel_tot:
        add("RH extraído x quadro analítico (relatório)", "Relatório", rel_tot.get("total_valor"), round(sum(p["campos"]["valor_rh"] for p in R["projetos"]), 2))
    rd = {fold(r["rotulo"]): r["valor"] for r in R["relatorio_dispendios"]}
    if "servicos de terceiros" in rd:
        add("Terceiros extraídos x relatório de dispêndios", "Relatório", rd["servicos de terceiros"], round(sum(p["campos"]["valor_terceiros"] for p in R["projetos"]), 2))
    core = ["titulo", "descricao", "categoria", "barreira", "metodologia", "elemento_novo", "atividades_ano_base"]
    for p in R["projetos"]:
        miss = [k for k in core if not p["campos"].get(k)]
        V.append({"verificacao": "Campos principais preenchidos", "relacionado": "Projeto " + p["numero"], "esperado": len(core), "calculado": len(core) - len(miss),
                  "diferenca": -len(miss), "status": "OK" if not miss else "Revisar: faltam " + ", ".join(miss)})
    return V
