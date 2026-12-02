import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("DOCFLOW_DATA", os.path.join(BASE_DIR, "data"))
MODEL_PATH = os.path.join(BASE_DIR, "model", "modelo_contestacao.docx")
MAX_UPLOAD_MB = int(os.environ.get("DOCFLOW_MAX_MB", "60"))
JOB_TTL_HOURS = int(os.environ.get("DOCFLOW_TTL_HOURS", "48"))
JUSTIFICATIVA_MAX = int(os.environ.get("DOCFLOW_JUST_MAX", "4000"))   # limite de caracteres por justificativa
SCHEMA_VERSION = "1"
