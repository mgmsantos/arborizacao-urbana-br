from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL não encontrada no arquivo .env")

# SISTEMA DE PROJECAO
PROJECAO = 4326

URL_BASE = "https://geoservicos.ibge.gov.br/geoserver/CGEO/ows"
URL_DIM_MUNICIPIO_IBGE = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
COD_MUNICIPIO = 3548906
UF = "SP"