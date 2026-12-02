"""Ponte entre o navegador (Pyodide) e o motor FI DocFlow. Tudo roda localmente, sem servidor."""
import os, sys, json, shutil, types, traceback
sys.modules.setdefault("pypdfium2", types.ModuleType("pypdfium2"))   # usado só para renderizar imagens; não é necessário
from docflow import pipeline
from docflow.pdf_reader import NeedsOCR
W = "/tmp/job"

def reset():
    shutil.rmtree(W, ignore_errors=True); os.makedirs(W)

def processar(ne, np_):
    try:
        res = pipeline.processar(W + "/espelho.pdf", W + "/parecer.pdf", W, "local0000000", ne, np_)
        return json.dumps({"ok": True, "res": res}, default=str)
    except NeedsOCR as e:
        return json.dumps({"ok": False, "erro": str(e)})
    except Exception:
        return json.dumps({"ok": False, "erro": "Não foi possível ler os PDFs (arquivo corrompido, com senha ou layout não reconhecido).", "detalhe": traceback.format_exc()[-600:]})

def importar():
    try:
        model, issues = pipeline.importar(W + "/revisada.xlsx")
        bl = [i for i in issues if i["nivel"] == "bloqueio"]
        return json.dumps({"ok": True, "bloqueios": bl, "avisos": [i for i in issues if i["nivel"] != "bloqueio"], "pode_gerar": not bl})
    except Exception:
        return json.dumps({"ok": False, "erro": "Não foi possível abrir a planilha. Use o .xlsx baixado do FI DocFlow.", "detalhe": traceback.format_exc()[-600:]})

def gerar():
    try:
        model, issues = pipeline.importar(W + "/revisada.xlsx")
        if any(i["nivel"] == "bloqueio" for i in issues): return json.dumps({"ok": False, "erro": "Há pendências bloqueantes na planilha."})
        modelo = W + "/modelo.docx" if os.path.exists(W + "/modelo.docx") else None
        rep = pipeline.gerar_word(model, W + "/contestacao.docx", modelo)
        return json.dumps({"ok": True, "relatorio": rep}, default=str)
    except Exception:
        return json.dumps({"ok": False, "erro": "Falha ao gerar o Word.", "detalhe": traceback.format_exc()[-600:]})
