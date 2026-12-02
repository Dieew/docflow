"""Geração da planilha .xlsx (sem macros) a partir do conjunto de dados cruzado."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Protection, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L
from .schema import *
from .config import SCHEMA_VERSION

HDR_X = PatternFill("solid", fgColor="1F3A5F"); HDR_C = PatternFill("solid", fgColor="B45309")
CELL_X = PatternFill("solid", fgColor="F1F3F7"); CELL_C = PatternFill("solid", fgColor="FFF7E0"); CELL_MISS = PatternFill("solid", fgColor="FFE08A")
WHITE = Font(bold=True, color="FFFFFF"); THIN = Side(style="thin", color="D5D9E2"); BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
ORDER = ["Resumo", "Projetos", "RH", "Terceiros", "Materiais", "Bens e Equipamentos", "Outros Dispêndios", "Incentivos e Totais", "Validações", "Documentos", "Instruções"]
CORE_MISS = {"nome", "classificacao", "objetivo", "descricao", "barreira", "metodologia", "atividades", "resultados"}
CRIT_FILL = {"Crítica": "FCA5A5", "Alto risco": "FDBA74", "Divergência financeira": "FDE68A", "Pendência de revisão": "E5E7EB"}

def _protect(ws):
    p = ws.protection; p.sheet = True; p.autoFilter = False; p.sort = False; p.formatColumns = False; p.formatRows = False

def _dv(ws, values, col, n):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"{L(col)}2:{L(col)}{max(n + 1, 2)}")

def _table(wb, name, cols, rows):
    ws = wb.create_sheet(name)
    for j, (k, h, t, w) in enumerate(cols, 1):
        c = ws.cell(1, j, h); c.fill = HDR_C if t == "c" else HDR_X; c.font = WHITE; c.border = BORDER
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center"); ws.column_dimensions[L(j)].width = w
    ws.row_dimensions[1].height = 42
    for i, r in enumerate(rows, 2):
        for j, (k, h, t, w) in enumerate(cols, 1):
            v = r.get(k)
            c = ws.cell(i, j, v if v not in (None, "") else None)
            c.border = BORDER; c.alignment = Alignment(wrap_text=True, vertical="top")
            if k in MONEY: c.number_format = '"R$" #,##0.00'
            if t == "c":
                c.fill = CELL_C; c.protection = Protection(locked=False)
            else:
                c.fill = CELL_MISS if (name == "Projetos" and k in CORE_MISS and not v) else CELL_X
        if name == "Validações":
            f = CRIT_FILL.get(r.get("criticidade"))
            if f: ws.cell(i, 3).fill = PatternFill("solid", fgColor=f)
    ws.freeze_panes = "C2"; ws.auto_filter.ref = f"A1:{L(len(cols))}{max(len(rows) + 1, 2)}"
    keys = [c[0] for c in cols]
    for k, vals in (("status", STATUS_LIST), ("incluir", SIM_NAO), ("aprovar_sugestao", SIM_NAO), ("recebido", SIM_NAO)):
        if k in keys: _dv(ws, vals, keys.index(k) + 1, len(rows))
    _protect(ws)
    return ws

def build_workbook(ds, path):
    wb = Workbook(); ws = wb.active; ws.title = "Resumo"
    ws["A1"] = "FI DocFlow – Resumo do processamento"; ws["A1"].font = Font(bold=True, size=15, color="1F3A5F")
    ws["A2"] = "Campos em laranja podem ser editados. Os demais foram extraídos dos PDFs e estão protegidos (sem senha)."
    ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 70; ws.column_dimensions["C"].width = 60
    r = 4
    for k, lab, ed in RESUMO:
        a = ws.cell(r, 1, lab); a.font = Font(bold=True); a.fill = HDR_C if ed else HDR_X; a.font = WHITE; a.border = BORDER
        v = ds["Resumo"].get(k); b = ws.cell(r, 2, v if v not in (None, "") else None); b.border = BORDER; b.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
        if k.startswith("valor_"): b.number_format = '"R$" #,##0.00'
        b.fill = CELL_C if ed else CELL_X
        if ed: b.protection = Protection(locked=False)
        r += 1
    r += 1; ws.cell(r, 1, "Quadro de alertas").font = Font(bold=True, size=12, color="1F3A5F"); r += 1
    if not ds["Alertas"]: ws.cell(r, 1, "Nenhum alerta crítico, de alto risco ou financeiro.")
    for crit, tipo, desc in ds["Alertas"]:
        ws.cell(r, 1, f"{crit} – {tipo}").fill = PatternFill("solid", fgColor=CRIT_FILL.get(crit, "E5E7EB"))
        c = ws.cell(r, 2, desc); c.alignment = Alignment(wrap_text=True, vertical="top"); r += 1
    _protect(ws)
    for name in ORDER[1:-1]:
        rows = ds[name]
        _table(wb, name, SHEETS[name], rows)
    ws = wb.create_sheet("Instruções"); ws.column_dimensions["A"].width = 120
    for i, t in enumerate(INSTRUCOES, 1):
        ws.cell(i, 1, t).alignment = Alignment(wrap_text=True, vertical="top")
        if t.isupper() or i == 1: ws.cell(i, 1).font = Font(bold=True, size=12, color="1F3A5F")
    _protect(ws)
    cs = wb.create_sheet("_controle"); cs["A1"] = "schema"; cs["B1"] = SCHEMA_VERSION; cs["A2"] = "processamento_id"; cs["B2"] = ds["Resumo"]["processamento_id"]
    n = 4
    for name in ["Projetos"] + ITEM_SHEETS:
        for r_ in ds[name]: cs.cell(n, 1, r_["id"]); cs.cell(n, 2, name); n += 1
    cs.sheet_state = "hidden"
    wb.save(path)

INSTRUCOES = [
 "INSTRUÇÕES DE USO DA PLANILHA",
 "1. Colunas com cabeçalho azul foram extraídas dos PDFs e estão bloqueadas (proteção leve, sem senha). Colunas com cabeçalho laranja e fundo creme são suas.",
 "2. Não altere, apague nem reordene os identificadores (PRJ-001, RH-001, TER-001, MAT-001, BEM-001, DSP-001). Eles ligam cada justificativa ao projeto/item correto quando a planilha é reenviada.",
 "3. 'Incluir no Word': escolha Sim para que a linha entre na contestação; Não para omiti-la. Linhas marcadas Sim sem 'Justificativa do Consultor' serão bloqueadas na importação.",
 "4. 'Justificativa do Consultor' é o único texto de argumentação usado no Word. Em Projetos, a 'Sugestão inicial do sistema' só será usada se você marcar 'Aprovar sugestão = Sim' e deixar a justificativa vazia.",
 "5. 'Status da revisão' aceita: Pendente, Em revisão, Revisado, Revisão obrigatória, Não se aplica.",
 "6. Células amarelas fortes na aba Projetos indicam campo importante não localizado no PDF: confira o PDF original e complete se necessário (o Word usa o que estiver na planilha).",
 "7. Aba Validações: divergências de empresa, CNPJ, ano-base, itens do parecer ausentes no Espelho e diferenças de valores. Trate-as antes de gerar o Word.",
 "8. Aba Documentos: checklist orientativo de evidências. Marque 'Recebido = Sim' e informe o arquivo. Os documentos recebidos entram na relação de anexos do Word.",
 "9. Aba Resumo: os campos laranja (razão social/CNPJ para o Word, endereço, responsável, lote, data) alimentam a capa e a identificação do documento.",
 "10. Limite de caracteres por justificativa: 4.000 (configurável no servidor). A importação avisa quando for excedido.",
 "11. Salve o arquivo como .xlsx (sem macros) e reenvie ao FI DocFlow.",
 "Mapeamento: Resumo → capa/identificação | Projetos → blocos de projeto | RH → seção de recursos humanos | Terceiros → serviços contratados | Materiais, Bens e Equipamentos, Outros Dispêndios → seções próprias | Incentivos e Totais → quadro consolidado | Documentos → anexos.",
]
