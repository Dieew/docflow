"""Prestação de contas, Cronograma técnico (financiamento): gera a planilha no layout do modelo."""
import io, datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

COLS = [  # chave, título, largura, limite de caracteres (None = sem limite)
    ("atividade", "Atividades (Máx. 60 caracteres)", 38, 60), ("detalhe", "Detalhamento da atividade (Máx. 150 caracteres)", 44, 150),
    ("indicador", "Indicador físico (Máx. 150 caracteres)", 34, 150), ("inicio", "Início", 11, None), ("fim", "Fim", 11, None), ("progresso", "Progresso", 11, None),
    ("efetiva", "Data efetiva de finalização da atividade", 17, None), ("desenvolvimento", "Descreva o desenvolvimento da atividade, relacionando os recursos utilizados", 52, None),
    ("resultado", "Comente sobre o resultado", 44, None), ("justificativa", "Justifique o eventual atraso ou adiantamento da execução da atividade, em relação à previsão inicial", 52, None),
]
MIN_LINHAS = 35


def _num(v):
    try:
        s = str(v).replace("%", "").replace(",", ".").strip()
        return float(s) if s != "" else None
    except ValueError:
        return None


def conferir(d):
    erros, avisos = [], []
    if not str(d.get("empresa", "")).strip(): erros.append("Nome da empresa: preencha.")
    cn = "".join(c for c in str(d.get("cnpj", "")) if c.isdigit())
    if len(cn) != 14: erros.append("CNPJ: informe os 14 dígitos.")
    if d.get("tipo") not in ("Parcial", "Final"): erros.append("Tipo de prestação de contas: escolha Parcial ou Final.")
    if not d.get("meses") or _num(d.get("meses")) is None or _num(d.get("meses")) <= 0: avisos.append("Quantidade de meses do projeto não informada.")
    ini, fim = _data(d.get("data_inicio")), _data(d.get("data_fim"))
    if ini and fim and fim < ini: erros.append("Período de referência: a data fim é anterior à data de início.")
    ats = [a for a in d.get("atividades", []) if any(str(a.get(k, "")).strip() for k, *_ in COLS)]
    if not ats: erros.append("Inclua ao menos uma atividade no cronograma.")
    for i, a in enumerate(ats, 1):
        for k, t, w, lim in COLS:
            if lim and len(str(a.get(k, ""))) > lim: erros.append("Atividade %d: '%s' passa de %d caracteres (%d)." % (i, t.split(" (")[0], lim, len(str(a.get(k, "")))))
        if not str(a.get("atividade", "")).strip(): erros.append("Atividade %d: informe o nome da atividade." % i)
        p = _num(a.get("progresso"))
        if str(a.get("progresso", "")).strip() and (p is None or p < 0 or p > 100): erros.append("Atividade %d: progresso deve ficar entre 0 e 100." % i)
        i1, f1 = _data(a.get("inicio")), _data(a.get("fim"))
        if i1 and f1 and f1 < i1: erros.append("Atividade %d: o fim é anterior ao início." % i)
        ef = _data(a.get("efetiva"))
        if ef and f1 and ef > f1 and not str(a.get("justificativa", "")).strip(): avisos.append("Atividade %d: finalizada depois do prazo previsto, sem justificativa." % i)
        if p is not None and p >= 100 and not ef: avisos.append("Atividade %d: progresso 100% sem data efetiva de finalização." % i)
        if d.get("tipo") == "Final" and (p is None or p < 100) and not str(a.get("justificativa", "")).strip(): avisos.append("Atividade %d: prestação final com atividade não concluída; justifique." % i)
    return erros, avisos, ats


def _data(v):
    if not v: return None
    if isinstance(v, (datetime.date, datetime.datetime)): return v if isinstance(v, datetime.date) else v.date()
    s = str(v).strip()
    for f in ("%Y-%m-%d", "%d/%m/%Y"):
        try: return datetime.datetime.strptime(s, f).date()
        except ValueError: pass
    return None


def gerar(d, path, logo_path=None):
    erros, avisos, ats = conferir(d)
    if erros: raise ValueError("; ".join(erros))
    AZ = "1B1F6B"; fina = Side(style="thin", color=AZ); borda = Border(left=fina, right=fina, top=fina, bottom=fina)
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Cronograma-Técnico"; ws.sheet_view.showGridLines = False
    for i, (k, t, w, lim) in enumerate(COLS, 2): ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    ws.column_dimensions["A"].width = 2
    f = Font(name="Century Gothic", size=10, color=AZ); fb = Font(name="Century Gothic", size=10, bold=True, color=AZ)
    ws["B7"] = "CRONOGRAMA TÉCNICO"; ws["B7"].font = Font(name="Century Gothic", size=12, bold=True, color=AZ)
    ws["B8"] = "Datas informadas devem se referir à quantidade de meses"; ws["B8"].font = f
    ws["C8"] = d.get("meses"); ws["C8"].font = f; ws["C8"].border = borda; ws["C8"].alignment = Alignment(horizontal="left")
    ws.merge_cells("B10:C10"); ws["B10"] = "Dados Cadastrais"; ws["B10"].font = fb; ws["B10"].alignment = Alignment(horizontal="center")
    ws["B11"] = "Nome da Empresa:"; ws["C11"] = d["empresa"]; ws["B12"] = "CNPJ:"; ws["C12"] = _cnpj(d["cnpj"])
    for r in (10, 11, 12):
        for c in "BC": ws[c + str(r)].border = borda; ws[c + str(r)].font = fb if r == 10 else f
    ws.merge_cells("B14:G14"); ws["B14"] = "Período de Referência"; ws["B14"].font = fb; ws["B14"].alignment = Alignment(horizontal="center")
    ws.merge_cells("B15:B16"); ws["B15"] = "Tipo de prestação de contas:"; ws["B15"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    par, fin = d.get("tipo") == "Parcial", d.get("tipo") == "Final"
    ws["C15"] = ("(X) " if par else "(  ) ") + "Parcial"; ws["C16"] = ("(X) " if fin else "(  ) ") + "Final"
    ws["D15"] = "Data de início:"; ws["E15"] = _data(d.get("data_inicio")); ws["D16"] = "Data fim:"; ws["E16"] = _data(d.get("data_fim"))
    for r in (14, 15, 16):
        for c in "BCDEFG": ws[c + str(r)].border = borda; ws[c + str(r)].font = fb if r == 14 else f
    for c in ("E15", "E16"): ws[c].number_format = "dd/mm/yyyy"; ws[c].alignment = Alignment(horizontal="left")
    ws.merge_cells("B19:K19"); ws["B19"] = "CRONOGRAMA"; ws["B19"].font = fb; ws["B19"].alignment = Alignment(horizontal="center")
    for i, (k, t, w, lim) in enumerate(COLS, 2):
        c = ws.cell(20, i, t); c.font = fb; c.border = borda; c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    ws.row_dimensions[20].height = 54
    n = max(len(ats), MIN_LINHAS)
    for r in range(21, 21 + n):
        a = ats[r - 21] if r - 21 < len(ats) else {}
        for i, (k, t, w, lim) in enumerate(COLS, 2):
            c = ws.cell(r, i); c.border = borda; c.font = f; c.alignment = Alignment(wrap_text=True, vertical="top")
            v = a.get(k, "")
            if k in ("inicio", "fim", "efetiva"):
                dv = _data(v); c.value = dv; c.number_format = "dd/mm/yyyy"; c.alignment = Alignment(horizontal="center", vertical="top")
            elif k == "progresso":
                p = _num(v); c.value = (p / 100.0) if p is not None else None; c.number_format = "0%"; c.alignment = Alignment(horizontal="center", vertical="top")
            else: c.value = v or None
    dvl = DataValidation(type="textLength", operator="lessThanOrEqual", formula1="60", showErrorMessage=True, errorTitle="Limite", error="Máximo de 60 caracteres."); ws.add_data_validation(dvl); dvl.add("B21:B%d" % (20 + n))
    for col, lim in (("C", 150), ("D", 150)):
        dd = DataValidation(type="textLength", operator="lessThanOrEqual", formula1=str(lim), showErrorMessage=True, errorTitle="Limite", error="Máximo de %d caracteres." % lim); ws.add_data_validation(dd); dd.add("%s21:%s%d" % (col, col, 20 + n))
    if logo_path:
        try:
            from openpyxl.drawing.image import Image
            from PIL import Image as PI
            with PI.open(logo_path) as im: w0, h0 = im.size
            img = Image(logo_path); esc = min(160.0 / w0, 80.0 / h0, 1.0); img.width, img.height = int(w0 * esc), int(h0 * esc); ws.add_image(img, "B2")
        except Exception: avisos.append("Não foi possível inserir a logo.")
    ws.freeze_panes = "B21"; ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    wb.save(path); return {"avisos": avisos, "atividades": len(ats)}


def _cnpj(v):
    d = "".join(c for c in str(v) if c.isdigit())
    return "%s.%s.%s/%s-%s" % (d[:2], d[2:5], d[5:8], d[8:12], d[12:]) if len(d) == 14 else v
