import re, unicodedata

def fold(s):
    """minúsculas sem acentos, preservando o comprimento (posições coincidem com o texto original)."""
    return "".join((unicodedata.normalize("NFKD", c)[0] if c else c) for c in str(s or "")).lower()

def norm(s):
    s = fold(s)
    s = re.sub(r"[\s\u00a0]+", " ", s).strip()
    return s.rstrip(":").strip()

MONEY_RE = re.compile(r"(?:R\$\s*)?(-?\d{1,3}(?:\.\d{3})*,\d{2}|-?\d+,\d{2})")

def parse_brl(s):
    if s is None or s == "": return None
    if isinstance(s, (int, float)): return float(s)
    m = MONEY_RE.search(str(s))
    if not m:
        try: return float(str(s).replace(".", "").replace(",", "."))
        except ValueError: return None
    return float(m.group(1).replace(".", "").replace(",", "."))

def parse_num(s):
    if s in (None, ""): return None
    if isinstance(s, (int, float)): return float(s)
    t = re.sub(r"[^\d,.-]", "", str(s))
    if not t: return None
    if "," in t: t = t.replace(".", "").replace(",", ".")
    try: return float(t)
    except ValueError: return None

CNPJ_RE = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")
CPF_RE = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|\*{3}\.\d{3}\.\d{3}-\*{2}")
DATE_RE = re.compile(r"\b\d{2}/\d{2}/\d{4}\b")

def fmt_cnpj(c):
    d = re.sub(r"\D", "", c or "")
    return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}" if len(d) == 14 else (c or "")

def digits(s): return re.sub(r"\D", "", str(s or ""))

def clean(s):
    return re.sub(r"[ \t]+", " ", str(s or "")).strip()
