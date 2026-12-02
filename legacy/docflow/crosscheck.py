"""Cruzamento Espelho x Parecer: monta o conjunto de dados que alimenta o Excel."""
import difflib, re
from .util import *
from .catalog import *
from .schema import ITEM_SHEETS

ALIAS = {"Terceiros": {}, "Materiais": {"razao": "fornecedor"}, "Bens e Equipamentos": {"razao": "fornecedor"},
         "Outros Dispêndios": {"razao": "beneficiario"}, "RH": {}}
CONTESTADO = "Contestado no parecer"

def _similar(a, b):
    a, b = norm(re.sub(r"[.,\-]", " ", a or "")), norm(re.sub(r"[.,\-]", " ", b or ""))
    return difflib.SequenceMatcher(None, a, b).ratio() if a and b else 1.0

def suggest_project(p, enq, motivo):
    s = []
    f = fold(" ".join([enq or "", motivo or ""]))
    if re.search(r"rotina|rotineir|melhoria", f): s.append("Diferenciar o desenvolvimento experimental de atividade rotineira, indicando o que ultrapassa o estado da arte conhecido.")
    if not p.get("incerteza") or re.search(r"incerteza|nao demonstr", f): s.append("Demonstrar a incerteza tecnológica: o que não se sabia se seria possível atingir e por quê.")
    if not p.get("barreira") or re.search(r"barreira|desafio", f): s.append("Descrever a barreira/desafio tecnológico superável e as hipóteses testadas.")
    s.append("Vincular as atividades executadas no ano-base às barreiras descritas, com evidências (relatórios de testes, protótipos, registros).")
    return " ".join(f"{i}) {t}" for i, t in enumerate(s, 1))

def build(esp, par, meta):
    ds = {s: [] for s in ["Projetos"] + ITEM_SHEETS + ["Incentivos e Totais", "Validações", "Documentos"]}
    val, vc = ds["Validações"], [0]
    def V(tipo, crit, fonte, rel, desc, acao, ve=None, vp=None, vcalc=None, pg=None):
        vc[0] += 1
        val.append({"id": f"VAL-{vc[0]:03d}", "tipo": tipo, "criticidade": crit, "fonte": fonte, "relacionado": rel, "descricao": desc,
                    "valor_espelho": ve, "valor_parecer": vp, "valor_calculado": vcalc, "pagina": pg, "acao": acao, "status": "Pendente"})
    ge, gp = esp["geral"], par["geral"]
    # ---- projetos
    pid = {}
    for i, p in enumerate(esp["projetos"], 1):
        c = p["campos"]; pid[p["numero"]] = f"PRJ-{i:03d}"
        info = par["projetos"].get(p["numero"], {})
        row = {k: c.get(k, "") for k in ["nome", "classificacao", "natureza", "area", "continuidade", "data_inicio", "data_termino", "objetivo", "descricao",
               "elemento_novo", "barreira", "incerteza", "metodologia", "atividades", "testes", "resultados", "resultados_nao", "dificuldades", "riscos", "conhecimentos", "situacao"]}
        row.update({"id": pid[p["numero"]], "numero": p["numero"], "pagina": p["pagina"], "confianca": p["confianca"],
                    "enquadramento": " – ".join(x for x in [info.get("enq", ""), info.get("conclusao", "")] if x),
                    "obs_parecer": "\n".join(info.get("obs", []))[:3000], "motivo": "\n".join(info.get("motivo", []))[:3000],
                    "pagina_parecer": info.get("pagina", ""), "status": "Revisão obrigatória" if p["confianca"] == "Baixa" else "Pendente"})
        row["sugestao"] = suggest_project(c, row["enquadramento"], row["motivo"])
        ds["Projetos"].append(row)
        if not c.get("nome"): V("Projeto sem nome", "Pendência de revisão", "Espelho", pid[p["numero"]], f"Nome do projeto {p['numero']} não localizado.", "Preencher/validar manualmente no Excel.", pg=p["pagina"])
        for k in p["nao_localizados"]:
            if k != "nome": V("Campo não localizado", "Pendência de revisão", "Espelho", pid[p["numero"]], f"Campo '{k}' não localizado no projeto {p['numero']}.", "Conferir no PDF e completar.", pg=p["pagina"])
    # ---- itens
    cnt = {s: 0 for s in ITEM_SHEETS}
    for it in esp["itens"]:
        key, sheet, label = it["cat"]
        cnt[sheet] += 1
        row = {}
        for k, v in it.items():
            if k in ("cat", "fonte"): continue
            row[ALIAS[sheet].get(k, k)] = v
        pref = {"RH": "RH", "Terceiros": "TER", "Materiais": "MAT", "Bens e Equipamentos": "BEM", "Outros Dispêndios": "DSP"}[sheet]
        row["id"] = f"{pref}-{cnt[sheet]:03d}"
        row["id_projeto"] = pid.get(it.get("projeto", ""), "")
        row["_cat"] = key
        if sheet in ("Terceiros", "Outros Dispêndios"): row["categoria"] = label
        if sheet == "Bens e Equipamentos": row["tipo"] = row.get("tipo") or label
        if sheet == "Outros Dispêndios": row["subcategoria"] = ""
        row["status"] = "Pendente"; row["incluir"] = "Não"; row["situacao_parecer"] = ""
        ds[sheet].append(row)
        if sheet == "RH" and not row.get("cpf"): V("Colaborador sem CPF", "Pendência de revisão", "Espelho", row["id"], "CPF não localizado.", "Completar o CPF.", pg=it["pagina"])
        if sheet == "Terceiros" and not row.get("cnpj_cpf"): V("Terceiro sem CNPJ/CPF", "Pendência de revisão", "Espelho", row["id"], "CNPJ/CPF do prestador não localizado.", "Completar o documento do prestador.", pg=it["pagina"])
        if not any(row.get(k) for k in ("descricao", "nome", "razao", "fornecedor", "beneficiario", "atividade")): V("Descrição vazia", "Pendência de revisão", "Espelho", row["id"], "Item sem descrição.", "Conferir no PDF.", pg=it["pagina"])
        if row.get("valor_total") is None: V("Valor total ausente", "Divergência financeira", "Espelho", row["id"], "Valor total do item não localizado.", "Conferir no PDF.", pg=it["pagina"])
    allitems = [(s, r) for s in ITEM_SHEETS for r in ds[s]]
    # ---- parecer x espelho
    def targets(cr, num):
        cat = cr["categoria"]
        out = []
        for s, r in allitems:
            if cat and cat[1] != s: continue
            if r.get("item") != num: continue
            out.append((s, r))
        pj = set(cr["projetos"])
        f = [x for x in out if not pj or not x[1].get("projeto") or x[1]["projeto"] in pj]
        return f or out
    for cr in par["contestacoes"]:
        hits = set()
        if cr["todos"]:
            for s, r in allitems:
                if cr["categoria"] and cr["categoria"][1] == s and (not cr["projetos"] or r.get("projeto") in cr["projetos"] or not r.get("projeto")): hits.add((s, r["id"]))
            if not hits: V("Referência coletiva sem itens", "Alto risco", "Parecer", "", f"Parecer contesta 'todos os itens' mas nenhum item da categoria foi localizado no Espelho. Trecho: {cr['motivo'][:200]}", "Verificar manualmente.", pg=cr["pagina"])
        for num in cr["itens"]:
            t = targets(cr, num)
            if not t:
                V("Item citado no parecer e não localizado no Espelho FormP&D", "Alto risco", "Parecer", f"Item {num}" + (f" – {cr['categoria'][2]}" if cr["categoria"] else ""),
                  f"O parecer cita o item {num} e ele não foi localizado no Espelho.", "Conferir numeração no Espelho e no parecer.", pg=cr["pagina"])
            else:
                if not cr["categoria"] and len({s for s, _ in t}) > 1:
                    V("Referência ambígua", "Pendência de revisão", "Parecer", f"Item {num}", f"Item {num} citado sem categoria e existe em mais de uma aba.", "Confirmar a qual categoria se refere.", pg=cr["pagina"])
                for s, r in t: hits.add((s, r["id"]))
        for s, r in allitems:
            if (s, r["id"]) in hits:
                r["situacao_parecer"] = CONTESTADO; r["incluir"] = "Sim"
                r["motivo"] = (r.get("motivo", "") + ("\n" if r.get("motivo") else "") + cr["motivo"]).strip()
                r["pagina_parecer"] = cr["pagina"]
        for pn in cr["projetos"]:
            if pn not in pid and cr["itens"] == [] and False: pass
    for pn in par["geral"]["projetos_mencionados"]:
        if pn not in pid: V("Projeto citado no parecer e ausente no Espelho", "Alto risco", "Parecer", f"Projeto {pn}", f"Projeto {pn} aparece no parecer, mas não foi localizado no Espelho.", "Conferir numeração.")
    contested_proj = {r.get("projeto") for _, r in allitems if r["situacao_parecer"]}
    for p in ds["Projetos"]:
        nao_rec = "não recomendado" in fold(p["enquadramento"]).replace("nao", "não") or "nao recomendado" in fold(p["enquadramento"])
        p["incluir"] = "Sim" if (nao_rec or p["numero"] in contested_proj) else "Não"
        tot = [r["valor_total"] for _, r in allitems if r.get("projeto") == p["numero"] and r.get("valor_total") is not None]
        p["valor_declarado"] = round(sum(tot), 2) if tot else None
    # ---- identificação
    if ge["cnpj"] and gp["cnpj"] and digits(ge["cnpj"]) != digits(gp["cnpj"]): V("CNPJ divergente", "Crítica", "Espelho x Parecer", "", "CNPJ do Espelho difere do parecer.", "Verificar se os documentos pertencem à mesma empresa.", ge["cnpj"], gp["cnpj"])
    if ge["razao_social"] and gp["razao_social"] and _similar(ge["razao_social"], gp["razao_social"]) < .85: V("Razão social divergente", "Crítica", "Espelho x Parecer", "", "Razão social do Espelho difere do parecer.", "Verificar se os documentos pertencem à mesma empresa.", ge["razao_social"], gp["razao_social"])
    if ge["ano_base"] and gp["ano_base"] and ge["ano_base"] != gp["ano_base"]: V("Ano-base divergente", "Crítica", "Espelho x Parecer", "", "Ano-base do Espelho difere do parecer.", "Conferir os arquivos enviados.", ge["ano_base"], gp["ano_base"])
    for k, lbl in (("cnpj", "CNPJ"), ("razao_social", "Razão social"), ("ano_base", "Ano-base")):
        if not ge[k]: V(f"{lbl} não localizado (Espelho)", "Pendência de revisão", "Espelho", "", f"{lbl} não localizado no Espelho.", "Preencher na aba Resumo.")
        if not gp[k]: V(f"{lbl} não localizado (parecer)", "Pendência de revisão", "Parecer", "", f"{lbl} não localizado no parecer.", "Preencher na aba Resumo.")
    if not esp["projetos"]: V("Nenhum projeto identificado", "Alto risco", "Espelho", "", "Nenhum bloco de projeto foi reconhecido.", "Verificar o layout do PDF.")
    if not esp["itens"]: V("Nenhum dispêndio identificado", "Alto risco", "Espelho", "", "Nenhuma tabela/linha de dispêndio reconhecida.", "Verificar o layout do PDF.")
    if gp["n_projetos"] and esp["projetos"] and gp["n_projetos"] != len(esp["projetos"]): V("Quantidade de projetos diferente", "Pendência de revisão", "Espelho x Parecer", "", f"Espelho: {len(esp['projetos'])} projeto(s); parecer menciona {gp['n_projetos']}.", "Conferir.")
    for a in esp["avisos"]: V("Aviso de extração", "Pendência de revisão", "Espelho", "", a, "Conferir no PDF.")
    # ---- totais
    tot = ds["Incentivos e Totais"]; tc = [0]
    def T(rotulo, ve=None, vp=None, vc_=None, pg=None):
        tc[0] += 1
        d = None if (ve is None or vc_ is None) else round(ve - vc_, 2)
        st = "Sem base de cálculo" if vc_ is None else ("OK" if abs(d) < .01 else "Divergente")
        if st == "Divergente": V("Divergência financeira", "Divergência financeira", "Espelho", rotulo, f"Total declarado difere da soma dos itens em {d:,.2f}.", "Conferir itens e total.", ve, None, vc_, pg)
        tot.append({"id": f"TOT-{tc[0]:03d}", "rotulo": rotulo, "valor_espelho": ve, "valor_parecer": vp, "valor_calculado": vc_, "diferenca": d, "status_validacao": st, "pagina": pg, "incluir": "Sim" if st != "OK" else "Não"})
    def calc_for(t):
        f = fold(t["rotulo"] + " " + t["categoria"])
        base = allitems
        if re.search(r"total (?:geral|de dispendios)|dispendios totais|total dos dispendios", f): sel = base
        else:
            cat = detect_category(f)
            if not cat: return None
            sel = [(s, r) for s, r in base if (r["_cat"] == cat[0]) or (cat[0] == "ter" and r["_cat"].startswith("ter")) or (r["_cat"].startswith("ter") is False and False)]
            if not sel: sel = [(s, r) for s, r in base if s == cat[1]]
            if not sel: return None
        if t["projeto"] and "projeto" in f:
            sel = [x for x in sel if x[1].get("projeto") == t["projeto"]]
        v = [r["valor_total"] for _, r in sel if r.get("valor_total") is not None]
        return round(sum(v), 2) if v else None
    for t in esp["totais"]:
        lab = t["rotulo"] + (f" – {t['categoria']}" if t["categoria"] and fold(t["rotulo"]).strip() in ("total", "subtotal") else "") + (f" (Projeto {t['projeto']})" if t["projeto"] else "")
        T(lab, t["valor"], None, calc_for(t), t["pagina"])
    for k, d in par["valores_cat"].items():
        cl = CAT_BY_KEY[k][2]
        sheet = CAT_BY_KEY[k][1]
        calc = round(sum(r["valor_total"] for s, r in allitems if s == sheet and r.get("valor_total") is not None and (r["_cat"] == k or k == "ter" and r["_cat"].startswith("ter"))), 2)
        for kind, lbl in (("declarado", "Declarado"), ("recomendado", "Recomendado"), ("glosa", "Não aceito/glosado")):
            if kind in d:
                v, pg = d[kind][0]
                tc[0] += 1
                dif = round(v - calc, 2) if kind == "declarado" and calc else None
                tot.append({"id": f"TOT-{tc[0]:03d}", "rotulo": f"{cl} – {lbl} (parecer)", "valor_espelho": None, "valor_parecer": v,
                            "valor_calculado": calc if kind == "declarado" else None, "diferenca": dif,
                            "status_validacao": ("OK" if dif is not None and abs(dif) < .01 else "Divergente" if dif is not None else "Informativo"), "pagina": pg, "incluir": "Sim" if kind == "glosa" else "Não"})
                if dif is not None and abs(dif) >= .01: V("Divergência financeira", "Divergência financeira", "Espelho x Parecer", cl, f"Valor declarado no parecer difere da soma dos itens do Espelho em {dif:,.2f}.", "Conferir.", None, v, calc, pg)
    for g in par["valores_gerais"]:
        tc[0] += 1
        tot.append({"id": f"TOT-{tc[0]:03d}", "rotulo": {"glosa": "Valor não aceito/glosado", "recomendado": "Valor recomendado", "declarado": "Valor declarado", "deducao_glosa": "Dedução adicional – não recomendada", "deducao_recomendado": "Dedução adicional recomendada", "deducao_declarado": "Dedução adicional declarada"}.get(g["kind"], g["kind"]) + " (parecer)",
                    "valor_parecer": g["valor"], "status_validacao": "Informativo", "pagina": g["pagina"], "incluir": "Não"})
    # ---- documentos
    reqdocs = {}
    for dr in par["docs_solicitados"]:
        reqdocs.setdefault(dr["categoria"][1] if dr["categoria"] else None, []).extend(dr["documentos"])
    dc = 0
    for s, r in allitems:
        if not r["situacao_parecer"]: continue
        base = list(DOCS_SUGERIDOS.get(s, []))
        extra = [(d, "Exigido no parecer") for d in reqdocs.get(s, []) + reqdocs.get(None, [])]
        names = {fold(d) for d, _ in base}
        docs = base + [e for e in extra if fold(e[0]) not in names]
        r["docs_sugeridos"] = "; ".join(d for d, _ in docs)
        rel = r.get("razao") or r.get("nome") or r.get("fornecedor") or r.get("beneficiario") or r.get("descricao", "")
        for d, ob in docs:
            dc += 1
            ds["Documentos"].append({"id": f"DOC-{dc:03d}", "id_item": r["id"], "projeto": r.get("projeto", ""), "categoria": s, "item": r.get("item", ""),
                                     "relacionado": rel, "motivo": (r.get("motivo") or "")[:300], "documento": d, "obrigatoriedade": ob, "recebido": "Não"})
    # ---- resumo
    cats_g = [x for x in par["valores_gerais"] if x["kind"] == "glosa"]
    def sumcat(kind):
        v = [d[kind][0][0] for d in par["valores_cat"].values() if kind in d]
        return round(sum(v), 2) if v else None
    glosa = next((x["valor"] for x in cats_g if x.get("total")), None) or sumcat("glosa") or (cats_g[0]["valor"] if cats_g else None)
    rec = next((x["valor"] for x in par["valores_gerais"] if x["kind"] == "recomendado" and x.get("total")), None) or sumcat("recomendado")
    decl_tot = next((t["valor"] for t in esp["totais"] if re.search(r"total (?:geral|de dispendios)|total dos dispendios", fold(t["rotulo"]))), None)
    soma = round(sum(r["valor_total"] for _, r in allitems if r.get("valor_total") is not None), 2)
    n_pend = len(val)
    crit = any(v["criticidade"] == "Crítica" for v in val)
    res = {"processamento_id": meta["id"], "arq_espelho": meta["arq_espelho"], "arq_parecer": meta["arq_parecer"],
           "razao_espelho": ge["razao_social"], "razao_parecer": gp["razao_social"], "cnpj_espelho": ge["cnpj"], "cnpj_parecer": gp["cnpj"],
           "ano_base": ge["ano_base"] or gp["ano_base"], "numero_parecer": gp["numero"], "data_parecer": gp["data_parecer"],
           "n_projetos": len(esp["projetos"]), "n_contestados": sum(1 for _, r in allitems if r["situacao_parecer"]),
           "valor_declarado": decl_tot if decl_tot is not None else soma, "valor_glosado": glosa, "valor_recomendado": rec,
           "status_geral": "Crítico – divergência de identificação" if crit else ("Revisão necessária" if n_pend else "OK"), "n_pendencias": n_pend,
           "empresa_word": ge["razao_social"] or gp["razao_social"], "cnpj_word": ge["cnpj"] or gp["cnpj"], "endereco": "", "responsavel": "", "lote": "", "data_documento": ""}
    ds["Resumo"] = res
    ds["Alertas"] = [(v["criticidade"], v["tipo"], v["descricao"]) for v in val if v["criticidade"] in ("Crítica", "Alto risco", "Divergência financeira")][:25]
    return ds
