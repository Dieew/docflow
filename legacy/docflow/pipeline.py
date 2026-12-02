import os, json
from .pdf_reader import read_pdf, NeedsOCR
from .extract_espelho import extract_espelho
from .extract_parecer import extract_parecer
from .crosscheck import build
from .excel_out import build_workbook
from .excel_in import read_workbook, validate
from .word_gen import generate
from .build_template import build_default_template
from .config import MODEL_PATH

def processar(espelho_path, parecer_path, job_dir, job_id, nome_espelho, nome_parecer):
    esp = extract_espelho(read_pdf(espelho_path))
    par = extract_parecer(read_pdf(parecer_path))
    ds = build(esp, par, {"id": job_id, "arq_espelho": nome_espelho, "arq_parecer": nome_parecer})
    build_workbook(ds, os.path.join(job_dir, "planilha.xlsx"))
    r = ds["Resumo"]
    return {"resumo": {k: r[k] for k in ("razao_espelho", "razao_parecer", "cnpj_espelho", "cnpj_parecer", "ano_base", "numero_parecer", "n_projetos", "n_contestados",
                                         "valor_declarado", "valor_glosado", "status_geral", "n_pendencias")},
            "alertas": [{"criticidade": a, "tipo": b, "descricao": c} for a, b, c in ds["Alertas"]],
            "contagens": {k: len(ds[k]) for k in ("Projetos", "RH", "Terceiros", "Materiais", "Bens e Equipamentos", "Outros Dispêndios", "Validações", "Documentos")}}

def importar(xlsx_path):
    model, issues = read_workbook(xlsx_path)
    return model, validate(model, issues)

def gerar_word(model, out_path, modelo=None):
    """modelo: caminho de um .docx próprio (opcional). Sem ele, usa model/modelo_contestacao.docx ou gera o modelo base."""
    if modelo is None:
        modelo = MODEL_PATH
        if not os.path.exists(modelo):
            modelo = os.path.join(os.path.dirname(out_path) or ".", "_modelo_base.docx"); build_default_template(modelo)
    return generate(model, modelo, out_path)
