"""Importação e validação da planilha revisada."""
import re
from openpyxl import load_workbook
from .schema import *
from .util import norm, parse_brl
from .config import JUSTIFICATIVA_MAX, SCHEMA_VERSION
from .catalog import SHEET_PREFIX

ID_RE = {"Projetos": r"^PRJ-\d{3,}$", "RH": r"^RH-\d{3,}$", "Terceiros": r"^TER-\d{3,}$", "Materiais": r"^MAT-\d{3,}$",
         "Bens e Equipamentos": r"^BEM-\d{3,}$", "Outros Dispêndios": r"^DSP-\d{3,}$"}

def read_workbook(path):
    wb = load_workbook(path, data_only=True)
    model, issues = {"resumo": {}, "sheets": {}, "control_ids": {}}, []
    def I(nivel, local, msg): issues.append({"nivel": nivel, "local": local, "msg": msg})
    if "_controle" not in wb.sheetnames or str(wb["_controle"]["B1"].value) != SCHEMA_VERSION:
        I("bloqueio", "Estrutura", "Planilha não foi gerada pelo FI DocFlow (aba de controle ausente ou versão incompatível). Use a planilha baixada do sistema.")
        return model, issues
    cs = wb["_controle"]; model["processamento_id"] = cs["B2"].value
    for r in cs.iter_rows(min_row=4, values_only=True):
        if r[0]: model["control_ids"][str(r[0])] = r[1]
    if "Resumo" not in wb.sheetnames: I("bloqueio", "Resumo", "Aba 'Resumo' ausente.")
    else:
        lab2key = {norm(l): k for k, l, _ in RESUMO}
        for row in wb["Resumo"].iter_rows(min_row=4, max_col=2, values_only=True):
            if row[0] and norm(row[0]) in lab2key: model["resumo"][lab2key[norm(row[0])]] = row[1] if row[1] is not None else ""
    for name, cols in list(SHEETS.items()):
        if name not in wb.sheetnames: I("bloqueio", name, f"Aba '{name}' ausente."); continue
        ws = wb[name]; hdr = [norm(c.value) for c in ws[1]]
        idx = {}
        for k, h, t, w in cols:
            if norm(h) in hdr: idx[k] = hdr.index(norm(h))
            elif k in ("id", "justificativa", "incluir") : I("bloqueio", name, f"Coluna obrigatória '{h}' não encontrada.")
        rows = []
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not any(v not in (None, "") for v in r): continue
            d = {k: (r[i] if i < len(r) and r[i] is not None else "") for k, i in idx.items()}
            for k in d:
                if k in MONEY and d[k] != "": d[k] = parse_brl(d[k])
                elif isinstance(d[k], str): d[k] = d[k].strip()
            rows.append(d)
        model["sheets"][name] = rows
    return model, issues

def validate(model, issues=None):
    issues = list(issues or [])
    def I(nivel, local, msg): issues.append({"nivel": nivel, "local": local, "msg": msg})
    if any(i["nivel"] == "bloqueio" and i["local"] == "Estrutura" for i in issues): return issues
    seen = set()
    for name, rx in ID_RE.items():
        for r in model["sheets"].get(name, []):
            rid = str(r.get("id", ""))
            if not re.match(rx, rid): I("bloqueio", name, f"ID inválido ou alterado: '{rid}'."); continue
            if rid in seen: I("bloqueio", name, f"ID duplicado: {rid}.")
            seen.add(rid)
            if rid not in model["control_ids"]: I("bloqueio", name, f"ID {rid} não existe no processamento original (linha criada manualmente?).")
            inc = str(r.get("incluir", "")).strip()
            if inc not in ("Sim", "Não", ""): I("aviso", f"{name} {rid}", f"Valor inválido em 'Incluir no Word': '{inc}'.")
            just = str(r.get("justificativa", "") or "")
            if inc == "Sim":
                ok_sug = name == "Projetos" and str(r.get("aprovar_sugestao", "")) == "Sim" and r.get("sugestao")
                if not just.strip() and not ok_sug: I("bloqueio", f"{name} {rid}", "Marcado 'Incluir no Word = Sim' sem Justificativa do Consultor.")
            if len(just) > JUSTIFICATIVA_MAX: I("bloqueio", f"{name} {rid}", f"Justificativa com {len(just)} caracteres (limite {JUSTIFICATIVA_MAX}).")
            if name != "Projetos" and inc == "Sim" and r.get("id_projeto"):
                p = next((x for x in model["sheets"].get("Projetos", []) if x["id"] == r["id_projeto"]), None)
                if p and p.get("incluir") != "Sim": I("aviso", f"{name} {rid}", f"Item incluído, mas o projeto {r['id_projeto']} não está marcado para inclusão.")
    for cid in model["control_ids"]:
        if cid not in seen: I("aviso", "Integridade", f"A linha {cid} do processamento original não está mais na planilha.")
    rs = model["resumo"]
    for k, l in (("empresa_word", "Razão social para o Word"), ("cnpj_word", "CNPJ para o Word")):
        if not str(rs.get(k, "")).strip(): I("bloqueio", "Resumo", f"Preencha '{l}'.")
    for k, l in (("endereco", "Endereço da empresa"), ("responsavel", "Responsável / consultor")):
        if not str(rs.get(k, "")).strip(): I("aviso", "Resumo", f"'{l}' não preenchido; o campo ficará fora do Word.")
    if not any(r.get("incluir") == "Sim" for n in ["Projetos"] + ITEM_SHEETS for r in model["sheets"].get(n, [])): I("bloqueio", "Geral", "Nenhuma linha marcada com 'Incluir no Word = Sim'.")
    for r in model["sheets"].get("Validações", []):
        if r.get("criticidade") == "Crítica" and r.get("status") not in ("Tratado", "Resolvido", "Revisado", "Não se aplica"):
            I("aviso", f"Validação {r.get('id')}", f"Pendência crítica em aberto: {r.get('tipo')}.")
    return issues
