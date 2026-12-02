"""Cria o modelo documental base (com bookmarks e marcadores de bloco), usado quando não há modelo próprio em /model."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def _bm(p, name, bid, text="[campo]"):
    s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(bid)); s.set(qn("w:name"), name)
    e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(bid))
    r = p.add_run(text)._r
    r.addprevious(s); r.addnext(e)

def build_default_template(path):
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    for s in d.sections: s.left_margin = s.right_margin = Cm(2.5); s.top_margin = s.bottom_margin = Cm(2.5)
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("CONTESTAÇÃO AO PARECER TÉCNICO\nLei do Bem – Lei nº 11.196/2005"); r.bold = True; r.font.size = Pt(18)
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; _bm(p, "bm_empresa", 1); p.runs[0].bold = True; p.runs[0].font.size = Pt(14)
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run("Ano-base: "); _bm(p, "bm_ano_base", 2)
    d.add_page_break()
    d.add_heading("1. Identificação", 1)
    rows = [("Razão social", "bm_empresa", 3), ("CNPJ", "bm_cnpj", 4), ("Ano-base", "bm_ano_base", 5), ("Parecer técnico nº", "bm_num_parecer", 6),
            ("Lote", "bm_lote", 7), ("Endereço", "bm_endereco", 8), ("Responsável", "bm_responsavel", 9), ("Data", "bm_data", 10)]
    t = d.add_table(rows=len(rows), cols=2); t.style = "Table Grid"
    for i, (lab, bm, bid) in enumerate(rows):
        t.rows[i].cells[0].paragraphs[0].add_run(lab).bold = True
        _bm(t.rows[i].cells[1].paragraphs[0], bm, bid)
    d.add_paragraph()
    for mk in ["PROJETOS", "RH", "TERCEIROS", "MATERIAIS", "BENS", "OUTROS", "TOTAIS", "ANEXOS"]:
        d.add_paragraph("{{BLOCO_" + mk + "}}")
    d.save(path)

if __name__ == "__main__":
    import sys; build_default_template(sys.argv[1] if len(sys.argv) > 1 else "modelo_contestacao.docx")
