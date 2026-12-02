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
