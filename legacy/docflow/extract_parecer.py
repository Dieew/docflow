"""Extrator genérico do Parecer Técnico. Interpreta referências coletivas (itens 1 a 47, projetos 1, 2 e 3...)."""
import re
from .util import *
from .catalog import *
from .pdf_reader import all_lines
from .extract_espelho import PROJ_HEAD

_LIST = r"(?:\d+\s*(?:a|ao|ate|-|–)\s*\d+|\d+)(?:\s*(?:,|;|\be\b)\s*(?:\d+\s*(?:a|ao|ate|-|–)\s*\d+|\d+))*"
ITEM_RE = re.compile(r"\b(?:itens|item)\s*(?:n[o°.]*s?\s*)?(" + _LIST + ")")
PROJ_RE = re.compile(r"\bprojetos?\s*(?:n[o°.]*s?\s*)?(" + _LIST + ")")
ALL_RE = re.compile(r"todos os (?:itens|dispendios|servicos)|totalidade dos (?:itens|dispendios)|integralidade dos itens")
KINDS = [("glosa", re.compile(r"glos|nao aceit|nao recomend|nao acat|nao reconhec|nao considerad|desconsiderad")),
         ("recomendado", re.compile(r"recomendad|aceit|reconhecid|acatad")),
         ("declarado", re.compile(r"declarad|informad|pleiteado|apresentad")),]
ENQ_KEYS = re.compile(r"pesquisa basica dirigida|pesquisa aplicada|desenvolvimento experimental")
NEG = re.compile(r"nao (?:se )?(?:enquadr|recomend|atend|demonstr|comprov)|insuficien|nao ficou|nao foram? (?:apresent|demonstr|comprov)|rotina|rotineir")
DOC_TRIGGER = re.compile(r"documentos? solicitad|exigenc|apresentar os seguintes|relacao de documentos|documentacao (?:necessaria|solicitada)|deve(?:ra)? apresentar|devera ser apresentad|comprovacao (?:mediante|por meio)")
BULLET = re.compile(r"^\s*(?:[-•–·*]|\(?[a-z0-9]{1,2}[).]|[ivx]+[).])\s+\S")

def expand_refs(spec):
    out = []
    for tok in re.split(r"\s*(?:,|;|\be\b)\s*", spec.strip()):
        m = re.match(r"(\d+)\s*(?:a|ao|ate|-|–)\s*(\d+)$", tok.strip())
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a <= b and b - a <= 2000: out += [str(i) for i in range(a, b + 1)]
        elif re.match(r"^\d+$", tok.strip()): out.append(str(int(tok)))
    return out

def _paragraphs(doc):
    paras, cur, ctx, start_pg, cur_ctx = [], [], "", 0, ""
    def push():
        nonlocal cur
        if cur: paras.append({"text": clean(" ".join(cur)), "page": start_pg, "proj": cur_ctx}); cur = []
    for t, p, _ in all_lines(doc):
        f = fold(t).strip()
        if re.match(r"^(?:\d+[.)]?\s*)?(?:dispendios|conclusao|consideracoes|analise|fundamentacao|resultado)[^.]{0,40}$", f) and len(f) < 60:
            push(); ctx = ""; cur_ctx = ""; start_pg = p; cur = [t.strip()]; push(); continue
        m = PROJ_HEAD.match(f)
        if m and len(f) < 90 and not f.endswith("."):
            push(); ctx = str(int(m.group(1))); cur_ctx = ctx; start_pg = p; cur = [t.strip()]; push(); continue
        if not cur: start_pg, cur_ctx = p, ctx
        cur.append(t.strip())
        if t.rstrip().endswith((".", ":", ";")) and len(t) < 200 and False: pass
        if t.rstrip().endswith(".") : push()
    push()
    return paras

def _money_kind(f, pos):
    win = f[max(0, pos - 110):pos]
    best, bi = None, -1
    for k, rx in KINDS:
        for m in rx.finditer(win):
            if m.end() > bi or (m.end() == bi and best is None): best, bi = k, m.end()
    if re.search(r"deducao", win[-60:]): return "deducao_" + (best or "declarado")
    return best

def extract_parecer(doc):
    lines = all_lines(doc)
    txt = "\n".join(t for t, _, _ in lines); ft = fold(txt)
    g = {}
    m = re.search(r"parecer\s+tecnico\s*(?:n[o°.]*|numero)?\s*[:\-]?\s*([\d]{1,6}\s*/\s*\d{4}|[\d.]{1,12}(?:/\d{2,4})?)", ft)
    g["numero"] = re.sub(r"\s+", "", txt[m.start(1):m.end(1)]) if m else ""
    mm = re.search(r"parecer[^\n]{0,40}?(\d{4})", ft)
    g["ano_parecer"] = (re.search(r"/(\d{4})", g["numero"]).group(1) if re.search(r"/(\d{4})", g["numero"]) else (mm.group(1) if mm else ""))
    cn = CNPJ_RE.search(txt); g["cnpj"] = fmt_cnpj(cn.group()) if cn else ""
    g["razao_social"] = ""
    for i, (t, _, _) in enumerate(lines[:80]):
        f = fold(t)
        m = re.match(r"^\s*(?:razao social|empresa|interessad[ao]|beneficiari[ao]|nome empresarial)\s*:?\s*(.*)$", f)
        if m:
            v = t[m.start(1):].strip() if m.group(1).strip() else (lines[i + 1][0].strip() if i + 1 < len(lines) else "")
            v = re.sub(r"[-–(,]?\s*cnpj.*$", "", CNPJ_RE.sub("", v), flags=re.I).strip(" -–:,()")
            if v: g["razao_social"] = clean(v); break
    m = re.search(r"ano[\s\-]*base\s*[:\-]?\s*(\d{4})", ft) or re.search(r"(?:exercicio|ano[\s\-]*calendario)\s*[:\-]?\s*(\d{4})", ft)
    g["ano_base"] = m.group(1) if m else ""
    g["orgao"] = next((clean(t) for t, _, _ in lines[:40] if "ministerio" in fold(t)), "")
    g["autenticidade"] = doc.get("autenticidade") or ""
    ass = re.search(r"assinad[oa][^\n]{0,60}?(\d{2}/\d{2}/\d{4})", ft)
    g["data_assinatura"] = ass.group(1) if ass else (DATE_RE.findall(txt)[-1] if DATE_RE.findall(txt) else "")
    g["data_parecer"] = g["data_assinatura"]
    g["assinaturas"] = list(dict.fromkeys(re.sub(r"\s+em$", "", clean(txt[m.start(1):m.end(1)])) for m in re.finditer(r"assinad[oa]\s+(?:eletronicamente|digitalmente)?\s*por\s*:?\s*([^\n,\d]{5,70})", ft)))

    paras = _paragraphs(doc)
    contest, cat_vals, gen_vals, docs_req, proj_info, avisos = [], {}, [], [], {}, []
    last_cat = None
    for pi, pr in enumerate(paras):
        t = pr["text"]; f = fold(t)
        cat = detect_category(f)
        if cat: last_cat = cat
        use_cat = cat or (last_cat if pi and paras[pi-1]["page"] == pr["page"] else None)
        projs = []
        for m in PROJ_RE.finditer(f): projs += expand_refs(m.group(1))
        if not projs and pr["proj"]: projs = [pr["proj"]]
        # valores
        for m in MONEY_RE.finditer(t):
            if not re.search(r"R\$|\d,\d{2}", m.group()) : continue
            k = _money_kind(f, m.start())
            if not k: continue
            v = parse_brl(m.group())
            if k.startswith("deducao"): gen_vals.append({"kind": k, "valor": v, "pagina": pr["page"]}); continue
            if use_cat:
                cat_vals.setdefault(use_cat[0], {}).setdefault(k, []).append((v, pr["page"]))
            else: gen_vals.append({"kind": k, "valor": v, "pagina": pr["page"], "total": "total" in f})
        # itens contestados
        refs = []
        for m in ITEM_RE.finditer(f): refs += expand_refs(m.group(1))
        todos = bool(ALL_RE.search(f))
        if refs or todos:
            nxt = paras[pi + 1]["text"] if len(t) < 160 and pi + 1 < len(paras) else ""
            contest.append({"categoria": cat or use_cat, "itens": list(dict.fromkeys(refs)), "todos": todos and not refs,
                            "projetos": projs, "motivo": clean(t + " " + nxt)[:1500], "pagina": pr["page"]})
        # enquadramento dos projetos
        if projs and (ENQ_KEYS.search(f) or NEG.search(f) or "recomend" in f or "enquadr" in f):
            for pn in projs:
                d = proj_info.setdefault(pn, {"enq": "", "conclusao": "", "motivo": [], "obs": [], "pagina": pr["page"]})
                if not d["enq"]:
                    d["enq"] = "Não recomendado" if NEG.search(f) and "nao" in f else ("Recomendado" if re.search(r"recomend|enquadr", f) else "")
                mt = ENQ_KEYS.search(f)
                if mt and not d["conclusao"]: d["conclusao"] = mt.group().capitalize()
                (d["motivo"] if NEG.search(f) else d["obs"]).append(t[:900])
        elif pr["proj"] and len(t) > 60:
            proj_info.setdefault(pr["proj"], {"enq": "", "conclusao": "", "motivo": [], "obs": [], "pagina": pr["page"]})["obs"].append(t[:900])
    # documentos solicitados (listas após gatilho)
    L = [(t, p) for t, p, _ in lines]
    for i, (t, p) in enumerate(L):
        if DOC_TRIGGER.search(fold(t)):
            cat = detect_category(fold(t)) or last_cat
            items, j = [], i + 1
            inline = re.split(r":", t, 1)[1].strip() if ":" in t else ""
            if inline and len(inline) > 8 and not BULLET.match(inline): items.append(inline)
            while j < len(L) and len(items) < 25:
                tj = L[j][0]
                if BULLET.match(tj): items.append(re.sub(r"^\s*(?:[-•–·*]|\(?[a-z0-9]{1,2}[).]|[ivx]+[).])\s+", "", tj).strip())
                elif items and not tj.rstrip().endswith((".", ";", ":")) and len(tj) < 160 and tj[:1].islower(): items[-1] += " " + tj.strip()
                elif items: break
                j += 1
            if items: docs_req.append({"categoria": cat, "documentos": items, "pagina": p})
    # conclusão geral
    concl = ""
    for i, (t, p) in enumerate(L):
        f = fold(t).strip().rstrip(":")
        if re.match(r"^(?:\d+[.)]?\s*)?conclus[ao]o?(?:\s+geral)?$", f) or f.startswith("conclusao"):
            concl = clean(" ".join(x[0] for x in L[i + 1:i + 14]))[:2500]
    g["conclusao_geral"] = concl
    projetos_ref = sorted(set(proj_info) | {p for c in contest for p in c["projetos"]}, key=lambda x: int(x))
    g["n_projetos"] = len(projetos_ref)
    g["projetos_mencionados"] = projetos_ref
    pm = re.search(r"(\d+)\s+projetos?", ft)
    ded = None
    mp = re.search(r"deducao[^%]{0,120}?(\d{1,3}(?:,\d+)?)\s*%", ft)
    g["percentual_deducao"] = mp.group(1) + "%" if mp else ""
    return {"geral": g, "contestacoes": contest, "valores_cat": cat_vals, "valores_gerais": gen_vals,
            "projetos": proj_info, "docs_solicitados": docs_req, "avisos": avisos, "n_paginas": doc["n_pages"]}
