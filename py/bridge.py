"""Ponte entre o navegador (Pyodide) e o motor FI DocFlow. Tudo roda localmente, sem servidor."""
import os, sys, json, shutil, types, traceback, datetime
sys.modules.setdefault("pypdfium2", types.ModuleType("pypdfium2"))   # pdfplumber importa, mas só usamos texto
from docflow import espelho_mcti, dados, word_mcti
W = "/tmp/job"
MODELO = "/pkg/model/modelo_contestacao.docx"
STATE = {"T": None}


def reset():
    shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
    STATE["T"] = None


def _resumo_front(T, R=None):
    res = dados.resumo_dict(T)
    ok = sum(1 for v in T["Validações"] if v["status"] == "OK")
    div = [v for v in T["Validações"] if v["status"] not in ("OK", "Não verificável") and not v["status"].startswith("Revisar")]
    rev = [v for v in T["Validações"] if v["status"].startswith("Revisar")]
    return {
        "empresa": {k: res.get(k, "") for k in ("Razão social", "CNPJ", "Ano-base", "Remetente", "Expedição", "Receita operacional bruta (R$)", "Funcionários")},
        "contagens": {"Projetos": len(T["Projetos"]), "RH (profissionais)": len(T["RH"]), "Terceiros": len(T["Terceiros"]), "Incentivos": len(T["Incentivos"]),
                      "Páginas": res.get("Páginas do PDF", "")},
        "total_programa": res.get("Total do programa (R$)", ""),
        "validacoes": {"ok": ok, "divergentes": div, "revisar": rev, "total": len(T["Validações"])},
        "projetos": [{"numero": p["numero"], "titulo": p["titulo"], "valor": p["valor_total"], "rh": p["valor_rh"], "terceiros": p["valor_terceiros"]} for p in T["Projetos"]],
    }


def _write_all(T):
    dados.write_xlsx(T, W + "/dados.xlsx"); dados.write_csv_zip(T, W + "/dados_csv.zip")


def extrair(nome, report_progress=None):
    try:
        def prog(i, n):
            if report_progress and (i == 1 or i % 5 == 0 or i == n): report_progress("Lendo página %d de %d…" % (i, n))
        R = espelho_mcti.parse(W + "/espelho.pdf", prog)
        T = dados.to_tables(R, {"arquivo": nome, "gerado_em": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")})
        STATE["T"] = T
        _write_all(T)
        return json.dumps({"ok": True, "res": _resumo_front(T)}, default=str)
    except espelho_mcti.NeedsOCR as e:
        return json.dumps({"ok": False, "erro": str(e)})
    except Exception:
        return json.dumps({"ok": False, "erro": "Não foi possível ler o PDF (arquivo corrompido, com senha ou layout não reconhecido).", "detalhe": traceback.format_exc()[-800:]})


def importar(nome):
    try:
        ext = os.path.splitext(nome)[1].lower() or ".xlsx"
        T, issues = dados.read_any(W + "/revisada" + ext, nome)
        issues = dados.validate_tables(T, issues)
        bl = [i for i in issues if i[0] == "bloqueio"]
        if not bl: STATE["T"] = T
        marcados = {"projetos": sum(1 for p in T["Projetos"] if str(p.get("incluir", "")).lower().startswith("s")),
                    "terceiros": sum(1 for p in T["Terceiros"] if str(p.get("incluir", "")).lower().startswith("s")),
                    "rh": sum(1 for p in T["RH"] if str(p.get("incluir", "")).lower().startswith("s"))}
        return json.dumps({"ok": True, "bloqueios": [{"local": a[1], "msg": a[2]} for a in bl], "avisos": [{"local": a[1], "msg": a[2]} for a in issues if a[0] != "bloqueio"],
                           "pode_gerar": not bl, "marcados": marcados})
    except Exception:
        return json.dumps({"ok": False, "erro": "Não foi possível abrir a planilha. Use o .xlsx ou o .zip de CSVs baixados do FI DocFlow.", "detalhe": traceback.format_exc()[-800:]})


def gerar(todos, tem_modelo, logo=None):
    try:
        if STATE["T"] is None: return json.dumps({"ok": False, "erro": "Extraia o Espelho ou reenvie a planilha antes de gerar o Word."})
        modelo = W + "/modelo.docx" if tem_modelo and os.path.exists(W + "/modelo.docx") else MODELO
        rep = word_mcti.generate(STATE["T"], modelo, W + "/contestacao.docx", incluir_todos=bool(todos), logo_path=(W + "/" + logo) if logo else None)
        return json.dumps({"ok": True, "relatorio": rep}, default=str)
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar o Word. O modelo enviado precisa ter a mesma estrutura do modelo base.", "detalhe": traceback.format_exc()[-800:]})


def rh():
    try:
        if STATE["T"] is None: return json.dumps({"ok": False, "erro": "Nenhum dado carregado ainda."})
        dados.write_rh_xlsx(STATE["T"], W + "/planilha_rh.xlsx")
        return json.dumps({"ok": True})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar a planilha de RH.", "detalhe": traceback.format_exc()[-800:]})


# ---------------------------------------------------------------- MOVER
from docflow import mover
mover.TEMPLATE = "/pkg/model/mover_relatorio_template_v3.xlsx" if os.path.exists("/pkg/model") else mover.TEMPLATE
MV = {"E": None}


def mover_modelo(exemplo=False):
    try:
        open(W + "/coleta.xlsx", "wb").write(mover.exemplo() if exemplo else mover.montar_coleta())
        return json.dumps({"ok": True})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao montar a planilha de coleta.", "detalhe": traceback.format_exc()[-800:]})


def mover_conferir(nome):
    try:
        rows, un, extras = mover.ler_coleta(W + "/mover_in.xlsx")
        if not rows: return json.dumps({"ok": False, "erro": "Nenhuma empresa encontrada na aba Empresas. Preencha ao menos uma linha."})
        E = mover.conferir(rows, un); MV["E"] = E
        emp = [{"nome": e["nome"], "arquivo": e["arquivo"], "erros": e["erros"], "avisos": e["avisos"], "pendencias": e["pendencias"], "preenchidas": e["preenchidas"],
                "unidades": len(e["unidades"]), "linha": e["linha"]} for e in E]
        return json.dumps({"ok": True, "empresas": emp, "total_verif": len(mover.CHECKS), "colunas_ignoradas": extras[:8]})
    except Exception as ex:
        return json.dumps({"ok": False, "erro": str(ex) if isinstance(ex, ValueError) else "Não foi possível abrir a planilha de coleta.", "detalhe": traceback.format_exc()[-800:]})


def mover_gerar():
    try:
        if not MV["E"]: return json.dumps({"ok": False, "erro": "Confira a planilha de coleta antes de gerar."})
        z, feitos = mover.gerar_zip(MV["E"]); open(W + "/mover.zip", "wb").write(z)
        return json.dumps({"ok": True, "arquivos": feitos})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar os arquivos MOVER.", "detalhe": traceback.format_exc()[-800:]})


def mover_oficiais(n):
    try:
        arq = [(open(W + "/of_%d.name" % i).read(), open(W + "/of_%d.xlsx" % i, "rb").read()) for i in range(n)]
        b, av = mover.coleta_de_oficiais(arq); open(W + "/coleta.xlsx", "wb").write(b)
        return json.dumps({"ok": True, "avisos": av})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao ler os arquivos oficiais.", "detalhe": traceback.format_exc()[-800:]})


# ---------------------------------------------------------------- MOVER por formulário
def _row(d):
    r = dict(d.get("valores", {})); r["_linha"] = 1
    return r


def mover_revisar(js):
    """Confere uma empresa preenchida no formulário. Devolve erros, avisos, pendências e as 19 verificações."""
    try:
        d = json.loads(js)
        E = mover.conferir([_row(d)], [(d["valores"].get("cnpj", ""), u.get("loc", ""), u.get("atv", "")) for u in d.get("unidades", []) if u.get("loc") or u.get("atv")])[0]
        verif = [{"nome": r, "ok": all(k in E["valores"] for k in ks)} for r, ks in mover.CHECKS]
        return json.dumps({"ok": True, "erros": E["erros"], "avisos": E["avisos"], "pendencias": E["pendencias"], "verif": verif, "arquivo": E["arquivo"]})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao conferir o relatório.", "detalhe": traceback.format_exc()[-800:]})


def mover_arquivo(js, nome_saida="mover.xlsx"):
    try:
        d = json.loads(js)
        E = mover.conferir([_row(d)], [(d["valores"].get("cnpj", ""), u.get("loc", ""), u.get("atv", "")) for u in d.get("unidades", []) if u.get("loc") or u.get("atv")])[0]
        if E["erros"]: return json.dumps({"ok": False, "erro": "Corrija os erros antes de gerar.", "erros": E["erros"]})
        open(W + "/" + nome_saida, "wb").write(mover.gerar_arquivo(E))
        return json.dumps({"ok": True, "arquivo": E["arquivo"]})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar o arquivo MOVER.", "detalhe": traceback.format_exc()[-800:]})


def mover_lote(js):
    try:
        itens = json.loads(js)
        E = [mover.conferir([_row(d)], [(d["valores"].get("cnpj", ""), u.get("loc", ""), u.get("atv", "")) for u in d.get("unidades", []) if u.get("loc") or u.get("atv")])[0] for d in itens]
        z, feitos = mover.gerar_zip(E); open(W + "/lote.zip", "wb").write(z)
        return json.dumps({"ok": True, "arquivos": feitos, "ignoradas": [e["nome"] for e in E if e["erros"]]})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar o lote.", "detalhe": traceback.format_exc()[-800:]})


def mover_abrir():
    try:
        d, un = mover.ler_oficial(open(W + "/oficial.xlsx", "rb").read())
        return json.dumps({"ok": True, "valores": d, "unidades": [{"loc": a, "atv": b} for a, b in un]}, default=str)
    except Exception as ex:
        return json.dumps({"ok": False, "erro": str(ex) if isinstance(ex, ValueError) else "Não foi possível ler o arquivo MOVER.", "detalhe": traceback.format_exc()[-800:]})


def situacao_ler():
    try:
        from docflow import situacao
        return json.dumps({"ok": True, "dados": situacao.ler(W + "/situacao.pdf")})
    except ValueError as ex:
        return json.dumps({"ok": False, "erro": str(ex)})
    except Exception:
        return json.dumps({"ok": False, "erro": "Não foi possível ler o PDF da situação cadastral.", "detalhe": traceback.format_exc()[-800:]})


def aplicar_situacao_resumo(js):
    """Contestação: preenche no Resumo os campos de endereço/CNPJ que estiverem vazios, a partir da situação cadastral."""
    try:
        s = json.loads(js); T = STATE["T"]
        if T is None: return json.dumps({"ok": False, "erro": "Extraia o Espelho antes."})
        mapa = {"Razão social para o Word": s.get("razao"), "CNPJ para o Word": s.get("cnpj"), "Logradouro (Rua/Avenida/Estrada)": s.get("logradouro"), "Número": s.get("numero"),
                "CEP": s.get("cep"), "Cidade": (s.get("municipio") or "").title(), "Estado (UF)": s.get("uf")}
        n = 0
        for r in T["Resumo"]:
            v = mapa.get(r["campo"])
            if v and not str(r.get("valor", "") or "").strip(): r["valor"] = v; n += 1
        _write_all(T)
        return json.dumps({"ok": True, "preenchidos": n})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao aplicar a situação cadastral.", "detalhe": traceback.format_exc()[-800:]})


# ---------------------------------------------------------------- Financiamento: Cronograma técnico
def cronograma(js, logo=None):
    try:
        from docflow import cronograma as cr
        d = json.loads(js)
        er, av, ats = cr.conferir(d)
        if er: return json.dumps({"ok": False, "erro": "Corrija os itens antes de gerar.", "erros": er, "avisos": av})
        rep = cr.gerar(d, W + "/cronograma.xlsx", (W + "/" + logo) if logo else None)
        return json.dumps({"ok": True, "avisos": rep["avisos"], "atividades": rep["atividades"]})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar o Cronograma técnico.", "detalhe": traceback.format_exc()[-800:]})


def cronograma_conferir(js):
    try:
        from docflow import cronograma as cr
        er, av, ats = cr.conferir(json.loads(js))
        return json.dumps({"ok": True, "erros": er, "avisos": av})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao conferir.", "detalhe": traceback.format_exc()[-800:]})


# ---------------------------------------------------------------- Prestação de contas (Finep, BNDES)
def prestacao_conferir(js):
    try:
        from docflow import prestacao as pc
        C = pc.conferir(json.loads(js)); R = C["res"]
        return json.dumps({"ok": True, "erros": C["erros"], "avisos": C["avisos"], "res": R})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao conferir a prestação de contas.", "detalhe": traceback.format_exc()[-800:]})


def prestacao_xlsx(js):
    try:
        from docflow import prestacao as pc
        d = json.loads(js); C = pc.conferir(d)
        if C["erros"]: return json.dumps({"ok": False, "erro": "Corrija os itens antes de gerar.", "erros": C["erros"], "avisos": C["avisos"]})
        data, _ = pc.gerar_xlsx(d)
        with open(W + "/prestacao.xlsx", "wb") as f: f.write(data)
        return json.dumps({"ok": True, "avisos": C["avisos"]})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar a planilha.", "detalhe": traceback.format_exc()[-800:]})


def prestacao_docx(js):
    try:
        from docflow import prestacao as pc
        d = json.loads(js); C = pc.conferir(d)
        if C["erros"]: return json.dumps({"ok": False, "erro": "Corrija os itens antes de gerar.", "erros": C["erros"], "avisos": C["avisos"]})
        data, _ = pc.gerar_docx(d)
        with open(W + "/prestacao.docx", "wb") as f: f.write(data)
        return json.dumps({"ok": True, "avisos": C["avisos"]})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar o relatório técnico.", "detalhe": traceback.format_exc()[-800:]})


def prestacao_documento(nome, tipo, ctx_js):
    """Lê um documento de apoio (PDF, XLSX ou CSV) e devolve o que dá para preencher no formulário."""
    try:
        from docflow import documentos as dc
        ext = os.path.splitext(nome)[1].lower() or ".pdf"
        res = dc.processar(W + "/doc" + ext, nome, tipo or None, json.loads(ctx_js or "{}"))
        return json.dumps(res, default=str)
    except ValueError as ex:
        return json.dumps({"ok": False, "erro": str(ex)})
    except Exception:
        return json.dumps({"ok": False, "erro": "Não foi possível ler o documento.", "detalhe": traceback.format_exc()[-800:]})


def prestacao_conciliar(js):
    try:
        from docflow import documentos as dc
        d = json.loads(js)
        r = dc.conciliar(d["despesas"], d["pagamentos"], bool(d.get("sobrescrever")))
        return json.dumps({"ok": True, "itens": r})
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao conciliar os pagamentos.", "detalhe": traceback.format_exc()[-800:]})
