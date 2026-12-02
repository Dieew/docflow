"""Gerador do Word a partir da planilha revisada e do modelo documental (cópia; o modelo nunca é sobrescrito)."""
import copy, re, shutil, os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from .mapping import *
from .schema import ITEM_SHEETS

def brl(v):
    try: return "R$ " + f"{float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError): return ""

def _all_roots(doc):
    roots = [doc.element.body]
    for s in doc.sections:
        for part in (s.header, s.footer, s.first_page_header, s.first_page_footer):
            try: roots.append(part._element)
            except Exception: pass
    return roots

def set_bookmarks(doc, resumo, rep):
    found = set()
    for root in _all_roots(doc):
        for st in list(root.iter(qn("w:bookmarkStart"))):
            name = (st.get(qn("w:name")) or "").lower()
            if name not in BOOKMARKS: continue
            key = BOOKMARKS[name]; text = str(resumo.get(key, "") or "")
            parent, bid = st.getparent(), st.get(qn("w:id"))
            rpr, sib = None, st.getnext()
            while sib is not None and not (sib.tag == qn("w:bookmarkEnd") and sib.get(qn("w:id")) == bid):
                nxt = sib.getnext()
                if sib.tag == qn("w:r"):
                    if rpr is None and sib.find(qn("w:rPr")) is not None: rpr = copy.deepcopy(sib.find(qn("w:rPr")))
                    parent.remove(sib)
                sib = nxt
            r = OxmlElement("w:r")
            if rpr is not None: r.append(rpr)
            t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
            st.addnext(r)
            found.add(name)
            (rep["campos_preenchidos"] if text else rep["campos_ignorados"]).append(f"bookmark {name} ← {key}" + ("" if text else " (vazio)"))
    for name in sorted(set(BOOKMARKS) - found):
        if name.startswith("bm_"): rep["bookmarks_nao_encontrados"].append(name)

def _paragraphs(doc):
    for root in _all_roots(doc):
        for p in root.iter(qn("w:p")): yield p

def set_placeholders(doc, resumo, rep):
    from docx.text.paragraph import Paragraph
    for pe in _paragraphs(doc):
        p = Paragraph(pe, None)
        txt = p.text
        if "{{" not in txt: continue
        new = txt
        for tok, key in PLACEHOLDERS.items():
            if "{{" + tok + "}}" in new:
                val = str(resumo.get(key, "") or ""); new = new.replace("{{" + tok + "}}", val)
                (rep["campos_preenchidos"] if val else rep["campos_ignorados"]).append(f"{{{{{tok}}}}} ← {key}" + ("" if val else " (vazio)"))
        if new != txt and p.runs:
            p.runs[0].text = new
            for r in p.runs[1:]: r.text = ""

# ---------- helpers de construção ----------
def _shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), color); tcPr.append(sh)

def _borders(tbl):
    tblPr = tbl._tbl.tblPr; b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), "4"); x.set(qn("w:color"), "8A94A6"); b.append(x)
    tblPr.append(b)

class Builder:
    def __init__(self, doc): self.doc = doc; self.n = 1; self.styles = {s.name for s in doc.styles}
    def heading(self, text, level=1):
        name = f"Heading {level}"
        p = self.doc.add_paragraph(text, style=name if name in self.styles else None)
        if name not in self.styles:
            for r in p.runs: r.bold = True; r.font.size = Pt(14 - 2 * (level - 1))
        return p
    def section(self, title): self.n += 1; return self.heading(f"{self.n}. {title}", 1)
    def text(self, text, bold_label=None, italic=False):
        for i, line in enumerate([l for l in str(text).split("\n") if l.strip()] or [""]):
            p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if bold_label and i == 0: p.add_run(bold_label + " ").bold = True
            r = p.add_run(line.strip()); r.italic = italic
    def label(self, text):
        p = self.doc.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F); p.paragraph_format.keep_with_next = True
    def kv(self, pairs):
        pairs = [(a, b) for a, b in pairs if b not in (None, "")]
        if not pairs: return
        t = self.doc.add_table(rows=len(pairs), cols=2)
        if "Table Grid" in self.styles: t.style = "Table Grid"
        else: _borders(t)
        for i, (a, b) in enumerate(pairs):
            c0, c1 = t.rows[i].cells; c0.text = ""; c1.text = ""
            c0.paragraphs[0].add_run(a).bold = True; c1.paragraphs[0].add_run(str(b)); _shade(c0, "E8EEF7")
            c0.width = 1800000; c1.width = 4200000
        self.doc.add_paragraph()
    def grid(self, header, rows):
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        if "Table Grid" in self.styles: t.style = "Table Grid"
        else: _borders(t)
        for j, h in enumerate(header):
            c = t.rows[0].cells[j]; c.text = ""; c.paragraphs[0].add_run(h).bold = True; _shade(c, "D9E2F3")
        for i, r in enumerate(rows, 1):
            for j, v in enumerate(r): t.rows[i].cells[j].text = str(v if v is not None else "")
        self.doc.add_paragraph()

def _just(r):
    j = str(r.get("justificativa", "") or "").strip()
    if not j and str(r.get("aprovar_sugestao", "")) == "Sim": j = str(r.get("sugestao", "") or "").strip()
    return j

def _inc(rows): return [r for r in rows if str(r.get("incluir", "")) == "Sim"]

def block_projetos(b, rows, rep):
    for p in _inc(rows):
        b.heading(f"Projeto {p.get('numero', '')} – {p.get('nome', '') or 'sem nome informado'}", 2)
        per = " a ".join(x for x in [p.get("data_inicio"), p.get("data_termino")] if x)
        b.kv([("Classificação de PD&I", p.get("classificacao")), ("Natureza da inovação", p.get("natureza")), ("Área tecnológica", p.get("area")),
              ("Continuidade", p.get("continuidade")), ("Período", per), ("Enquadramento no parecer", p.get("enquadramento")),
              ("Valor declarado", brl(p.get("valor_declarado")) if p.get("valor_declarado") not in (None, "") else "")])
        if p.get("motivo"): b.label("Motivo da não recomendação (parecer técnico)"); b.text(p["motivo"])
        hist = [("Objetivo", "objetivo"), ("Descrição geral", "descricao"), ("Elemento tecnologicamente novo ou inovador", "elemento_novo"), ("Barreira ou desafio tecnológico", "barreira"),
                ("Incerteza tecnológica", "incerteza"), ("Metodologia", "metodologia"), ("Atividades realizadas no ano-base", "atividades"), ("Testes e validações", "testes"), ("Resultados alcançados", "resultados")]
        if any(p.get(k) for _, k in hist):
            b.label("Histórico do FormP&D")
            for lab, k in hist:
                if p.get(k): b.text(p[k], bold_label=lab + ":")
        b.label("Contestação"); b.text(_just(p)); rep["blocos_duplicados"]["Projetos"] += 1

def _items(b, rows, rep, sheet, title, fields):
    for r in _inc(rows):
        b.heading(title(r), 3)
        b.kv([(lab, (brl(r.get(k)) if k.startswith("valor") or k in ("remuneracao", "encargos") and r.get(k) not in ("", None) else r.get(k))) for lab, k in fields])
        if r.get("motivo"): b.text(r["motivo"], bold_label="Motivo da contestação (parecer):")
        b.label("Justificativa"); b.text(_just(r)); rep["blocos_duplicados"][sheet] += 1

def block_rh(b, rows, rep):
    _items(b, rows, rep, "RH", lambda r: f"Item {r.get('item', '')} – {r.get('nome', '')}" + (f" ({r['cargo']})" if r.get("cargo") else "") + (f" – Projeto {r['projeto']}" if r.get("projeto") else ""),
           [("CPF", "cpf"), ("Titulação / formação", "titulacao"), ("Vínculo", "vinculo"), ("Horas anuais", "horas"), ("Período", "periodo"), ("Atividade declarada", "atividade"), ("Valor total declarado", "valor_total"), ("Valor glosado", "valor_glosado")])

def block_terceiros(b, rows, rep):
    inc = _inc(rows)
    for cat in dict.fromkeys(r.get("categoria", "") or "Serviços de terceiros" for r in inc):
        b.heading(cat, 2)
        _items(b, [r for r in inc if (r.get("categoria", "") or "Serviços de terceiros") == cat], rep, "Terceiros",
               lambda r: f"Item {r.get('item', '')} – {r.get('razao', '')}" + (f" – Projeto {r['projeto']}" if r.get("projeto") else ""),
               [("CNPJ/CPF", "cnpj_cpf"), ("Serviço declarado", "descricao"), ("Atividade executada", "atividade"), ("Período", "periodo"), ("Valor total declarado", "valor_total"),
                ("Valor glosado", "valor_glosado"), ("Necessidade técnica", "necessidade"), ("Vínculo com a barreira tecnológica", "vinculo_barreira"), ("Responsabilidade da beneficiária", "responsabilidade")])

def block_materiais(b, rows, rep):
    _items(b, rows, rep, "Materiais", lambda r: f"Item {r.get('item', '')} – {r.get('descricao', '')}",
           [("Finalidade", "finalidade"), ("Quantidade", "quantidade"), ("Fornecedor", "fornecedor"), ("Valor total", "valor_total"), ("Valor glosado", "valor_glosado")])

def block_bens(b, rows, rep):
    _items(b, rows, rep, "Bens e Equipamentos", lambda r: f"Item {r.get('item', '')} – {r.get('descricao', '')}",
           [("Tipo", "tipo"), ("Fornecedor", "fornecedor"), ("Data de aquisição", "data_aquisicao"), ("Valor de aquisição", "valor_total"), ("% de utilização em PD&I", "percentual_uso"), ("Valor glosado", "valor_glosado")])

def block_outros(b, rows, rep):
    _items(b, rows, rep, "Outros Dispêndios", lambda r: f"Item {r.get('item', '')} – {r.get('categoria', '')}: {r.get('descricao', '') or r.get('beneficiario', '')}",
           [("Beneficiário", "beneficiario"), ("País", "pais"), ("Finalidade", "finalidade"), ("Valor total", "valor_total"), ("Valor glosado", "valor_glosado")])

def block_totais(b, rows, rep):
    inc = _inc(rows)
    if inc: b.grid(["Descrição", "Espelho", "Parecer", "Soma dos itens", "Diferença"], [[r.get("rotulo"), brl(r.get("valor_espelho")) if r.get("valor_espelho") not in ("", None) else "", brl(r.get("valor_parecer")) if r.get("valor_parecer") not in ("", None) else "", brl(r.get("valor_calculado")) if r.get("valor_calculado") not in ("", None) else "", brl(r.get("diferenca")) if r.get("diferenca") not in ("", None) else ""] for r in inc]); rep["blocos_duplicados"]["Incentivos e Totais"] += len(inc)

def block_anexos(b, rows, rep):
    rec = [r for r in rows if str(r.get("recebido", "")) == "Sim"]
    if rec: b.grid(["Anexo", "Categoria", "Item", "Documento", "Arquivo"], [[f"{i}", r.get("categoria"), r.get("item"), r.get("documento"), r.get("arquivo")] for i, r in enumerate(rec, 1)]); rep["blocos_duplicados"]["Documentos"] += len(rec)

BUILD = {"BLOCO_PROJETOS": block_projetos, "BLOCO_RH": block_rh, "BLOCO_TERCEIROS": block_terceiros, "BLOCO_MATERIAIS": block_materiais,
         "BLOCO_BENS": block_bens, "BLOCO_OUTROS": block_outros, "BLOCO_TOTAIS": block_totais, "BLOCO_ANEXOS": block_anexos}

def generate(model, template_path, out_path):
    from collections import defaultdict
    rep = {"campos_preenchidos": [], "campos_ignorados": [], "bookmarks_nao_encontrados": [], "marcadores_nao_encontrados": [],
           "blocos_duplicados": defaultdict(int), "secoes_omitidas": [], "pendencias": []}
    shutil.copyfile(template_path, out_path)          # o modelo original nunca é alterado
    doc = Document(out_path); resumo = model["resumo"]
    set_bookmarks(doc, resumo, rep); set_placeholders(doc, resumo, rep)
    body = doc.element.body
    markers = {p.text.strip(): p for p in doc.paragraphs if re.fullmatch(r"\{\{BLOCO_[A-Z_]+\}\}", p.text.strip())}
    b = Builder(doc)
    for mk, sheet, title in BLOCKS:
        mp = markers.get("{{" + mk + "}}")
        rows = model["sheets"].get(sheet, [])
        has = any(str(r.get("incluir", "")) == "Sim" for r in rows) if sheet != "Documentos" else any(str(r.get("recebido", "")) == "Sim" for r in rows)
        if mp is None:
            rep["marcadores_nao_encontrados"].append(mk)
            if not has: continue
        if not has:
            mp._p.getparent().remove(mp._p); rep["secoes_omitidas"].append(title)
            if sheet == "Projetos": rep["pendencias"].append("Nenhum projeto marcado para inclusão: seção obrigatória sem conteúdo.")
            continue
        before = list(body)
        b.section(title); BUILD[mk](b, rows, rep)
        new = [e for e in body if e not in before]
        if mp is not None:
            for e in new: mp._p.addprevious(e)
            mp._p.getparent().remove(mp._p)
    doc.save(out_path)
    # verificação final
    d2 = Document(out_path); texts = [p.text for p in d2.paragraphs]
    for t in d2.tables:
        for row in t.rows:
            for c in row.cells: texts.append(c.text)
    for tx in texts:
        m = re.search(LEFTOVER, tx)
        if m: rep["pendencias"].append(f"Texto residual '{m.group()}' em: {tx[:80]}")
    rep["blocos_duplicados"] = dict(rep["blocos_duplicados"])
    return rep
