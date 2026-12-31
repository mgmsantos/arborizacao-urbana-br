import requests
import pandas as pd
from src.config import URL_DIM_MUNICIPIO_IBGE

def carregar_dim_municipios_br(url: str = URL_DIM_MUNICIPIO_IBGE) -> pd.DataFrame:
    try:
        with requests.get(url, timeout = 30) as resposta:
            resposta.raise_for_status()
            dados = resposta.json()
    except requests.RequestException as erro:
            raise RuntimeError(f"Erro ao consultar API de municípios do IBGE: {erro}") from erro
    registros = []
    for m in dados:
        uf_info = m["regiao-imediata"]["regiao-intermediaria"]["UF"]
        registros.append({
            "codigo_municipio": str(m["id"]),
            "nome_municipio": m["nome"],
            "codigo_uf": str(uf_info["id"]),
            "uf_sigla": uf_info["sigla"],
            "uf_nome": uf_info["nome"],
            "regiao": uf_info["regiao"]["nome"]
            })
    df = pd.DataFrame(registros)
    return df


