"""Leitura de PDF com texto selecionável: páginas, linhas com posição, tabelas e remoção de elementos repetidos."""
import re, collections
import pdfplumber
from .util import norm, fold

class NeedsOCR(Exception):
    pass

PAGE_NUM_RE = re.compile(r"^(p[aá]g(ina)?\.?\s*)?\d+\s*(/|de)\s*\d+$|^p[aá]gina\s+\d+$|^\d{1,4}$", re.I)
AUTH_RE = re.compile(r"(c[oó]digo\s+de\s+autenticidade|autenticidade)\s*[:\-]?\s*([A-Za-z0-9.\-]{8,})", re.I)

def _line_key(t):
    return re.sub(r"\d+", "#", norm(t))

def read_pdf(path):
    """Retorna dict: n_pages, pages[{n, lines[{text,top}], tables[{top,rows}], text}], repeated(list), autenticidade."""
    pages, total_chars = [], 0
    with pdfplumber.open(path) as pdf:
        n = len(pdf.pages)
        for i, pg in enumerate(pdf.pages, 1):
            try:
                lines = [{"text": l["text"].strip(), "top": float(l["top"])} for l in pg.extract_text_lines() if l["text"].strip()]
            except Exception:
                txt = pg.extract_text() or ""
                lines = [{"text": t.strip(), "top": float(k)} for k, t in enumerate(txt.splitlines()) if t.strip()]
            tables = []
            try:
                for t in pg.find_tables():
                    rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in t.extract()]
                    if rows: tables.append({"top": float(t.bbox[1]), "bottom": float(t.bbox[3]), "rows": rows})
            except Exception:
                pass
            total_chars += sum(len(l["text"]) for l in lines)
            pages.append({"n": i, "lines": lines, "tables": tables, "height": float(pg.height)})
    if n == 0 or total_chars < 40 * n:
        raise NeedsOCR("O PDF não possui camada de texto selecionável (parece ser uma imagem digitalizada). "
                       "Esta versão do FI DocFlow não executa OCR: converta o arquivo com OCR e envie novamente.")
    # elementos repetidos (cabeçalho/rodapé/nº de página/autenticidade)
    counter = collections.Counter()
    for p in pages:
        for k in {_line_key(l["text"]) for l in p["lines"]}:
            counter[k] += 1
    limit = max(2, int(0.5 * n + 0.5)) if n >= 3 else 99
    rep_keys = {k for k, c in counter.items() if c >= limit and len(k) > 3}
    auth = None
    for p in pages:
        for l in p["lines"]:
            m = AUTH_RE.search(l["text"])
            if m and not auth: auth = m.group(2)
    for p in pages:
        keep, dropped = [], []
        for l in p["lines"]:
            k = _line_key(l["text"])
            if k in rep_keys or PAGE_NUM_RE.match(l["text"].strip()) or AUTH_RE.search(l["text"]) and len(l["text"]) < 120 and not re.search(r"parecer|formul", fold(l["text"])):
                dropped.append(l)
            else:
                keep.append(l)
        p["lines"], p["dropped"] = keep, dropped
        p["text"] = "\n".join(l["text"] for l in keep)
    return {"n_pages": n, "pages": pages, "autenticidade": auth,
            "repeated": sorted(rep_keys)[:30]}

def all_lines(doc):
    """Lista de (texto, página, top) na ordem do documento."""
    return [(l["text"], p["n"], l["top"]) for p in doc["pages"] for l in p["lines"]]

def full_text(doc):
    return "\n".join(p["text"] for p in doc["pages"])
