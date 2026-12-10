"""Lê o Comprovante de Inscrição e de Situação Cadastral (CNPJ, Receita Federal) em PDF com texto."""
import re
import pdfplumber

ROTULOS = {
    "razao": r"NOME EMPRESARIAL", "fantasia": r"T[ÍI]TULO DO ESTABELECIMENTO", "cnae": r"C[ÓO]DIGO E DESCRI[ÇC][ÃA]O DA ATIVIDADE ECON[ÔO]MICA PRINCIPAL",
    "natureza": r"C[ÓO]DIGO E DESCRI[ÇC][ÃA]O DA NATUREZA JUR[ÍI]DICA", "logradouro": r"LOGRADOURO", "numero": r"N[ÚU]MERO", "complemento": r"COMPLEMENTO",
    "cep": r"CEP", "bairro": r"BAIRRO/DISTRITO", "municipio": r"MUNIC[ÍI]PIO", "uf": r"UF", "situacao": r"SITUA[ÇC][ÃA]O CADASTRAL", "data_situacao": r"DATA DA SITUA[ÇC][ÃA]O CADASTRAL",
    "abertura": r"DATA DE ABERTURA", "porte": r"PORTE",
}
TODOS = "|".join("(?:%s)" % v for v in ROTULOS.values()) + r"|NÚMERO DE INSCRIÇÃO|CÓDIGO E DESCRIÇÃO DAS ATIVIDADES|ENTE FEDERATIVO|TELEFONE|ENDEREÇO ELETRÔNICO|MOTIVO DE SITUAÇÃO|SITUAÇÃO ESPECIAL"


LABELS = [  # (chave, regex do rótulo em palavras)
    ("inscricao", r"N[ÚU]MERO DE INSCRI[ÇC][ÃA]O"), ("abertura", r"DATA DE ABERTURA"), ("razao", r"NOME EMPRESARIAL"),
    ("fantasia", r"T[ÍI]TULO DO ESTABELECIMENTO \(NOME DE FANTASIA\)"), ("porte", r"PORTE"),
    ("cnae", r"C[ÓO]DIGO E DESCRI[ÇC][ÃA]O DA ATIVIDADE ECON[ÔO]MICA PRINCIPAL"), ("cnaes_sec", r"C[ÓO]DIGO E DESCRI[ÇC][ÃA]O DAS ATIVIDADES ECON[ÔO]MICAS SECUND[ÁA]RIAS"),
    ("natureza", r"C[ÓO]DIGO E DESCRI[ÇC][ÃA]O DA NATUREZA JUR[ÍI]DICA"), ("logradouro", r"LOGRADOURO"), ("numero", r"N[ÚU]MERO"), ("complemento", r"COMPLEMENTO"),
    ("cep", r"CEP"), ("bairro", r"BAIRRO/DISTRITO"), ("municipio", r"MUNIC[ÍI]PIO"), ("uf", r"UF"), ("email", r"ENDERE[ÇC]O ELETR[ÔO]NICO"), ("telefone", r"TELEFONE"),
    ("ente", r"ENTE FEDERATIVO RESPONS[ÁA]VEL \(EFR\)"), ("situacao", r"SITUA[ÇC][ÃA]O CADASTRAL"), ("data_situacao", r"DATA DA SITUA[ÇC][ÃA]O CADASTRAL"),
    ("motivo", r"MOTIVO DE SITUA[ÇC][ÃA]O CADASTRAL"), ("sit_especial", r"SITUA[ÇC][ÃA]O ESPECIAL"), ("data_especial", r"DATA DA SITUA[ÇC][ÃA]O ESPECIAL"),
]


def _linhas(path):
    out = []
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages[:3]:
            ws = pg.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=2, y_tolerance=2)
            ws.sort(key=lambda w: (round(w["top"]), w["x0"]))
            cur, y = [], None
            for w in ws:
                if y is None or abs(w["top"] - y) > 5:
                    if cur: out.append(sorted(cur, key=lambda a: a["x0"]))
                    cur, y = [], w["top"]
                cur.append(w)
            if cur: out.append(sorted(cur, key=lambda a: a["x0"]))
    return out


def _rotulos_da_linha(ws):
    """Rótulos da linha: (chave, início, fim, x0, índices das palavras)."""
    txt = " ".join(w["text"] for w in ws); achados = []; pos = 0; offs = []
    for w in ws: offs.append(pos); pos += len(w["text"]) + 1
    for key, rx in sorted(LABELS, key=lambda kv: -len(kv[1])):
        for m in re.finditer(r"(?<![\w])(?:%s)(?![\w])" % rx, txt, re.I):
            if any(not (m.end() <= a[1] or m.start() >= a[2]) for a in achados): continue
            idx = [k for k, o in enumerate(offs) if o < m.end() and o + len(ws[k]["text"]) > m.start()]
            achados.append((key, m.start(), m.end(), ws[idx[0]]["x0"], idx))
    return sorted(achados, key=lambda a: a[3])


def ler(path):
    linhas = _linhas(path)
    texto = "\n".join(" ".join(w["text"] for w in l) for l in linhas)
    if not re.search(r"SITUA[ÇC][ÃA]O CADASTRAL", texto, re.I) or not re.search(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", texto):
        raise ValueError("Não parece o Comprovante de Inscrição e de Situação Cadastral (CNPJ). Baixe-o no site da Receita Federal em PDF.")
    rots, livres = [], []
    for ws in linhas:
        ach = _rotulos_da_linha(ws); usados = set()
        for key, _, _, x0, idx in ach:
            rots.append((key, x0, min(ws[i]["top"] for i in idx))); usados.update(idx)
        livres += [w for i, w in enumerate(ws) if i not in usados]
    out = {}
    for w in sorted(livres, key=lambda w: (round(w["top"]), w["x0"])):
        cand = [r for r in rots if r[2] < w["top"] - 1 and r[1] <= w["x0"] + 8]
        if not cand: continue
        melhor = min(cand, key=lambda r: (max(0, w["x0"] - r[1]) // 10, w["top"] - r[2]))
        out.setdefault(melhor[0], []).append(w["text"])
    res = {k: " ".join(v).strip() for k, v in out.items() if k not in ("cnaes_sec", "ente")}
    m = re.search(r"(\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})", texto)
    res["cnpj"] = m.group(1); res.pop("inscricao", None)
    if "inscricao" in out: res["tipo_estab"] = " ".join(w for w in out["inscricao"] if "/" not in w)
    if "cnae" in res: res["cnae_codigo"] = (re.match(r"^\s*([\d.\-/]+)", res["cnae"]) or [None, ""])[1]
    res["ativa"] = bool(re.search(r"\bATIVA\b", res.get("situacao", ""), re.I))
    return {k: v for k, v in res.items() if v}
