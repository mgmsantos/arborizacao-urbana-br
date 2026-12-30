import pandas as pd
import geopandas as gpd
from pathlib import Path

from src.config import PROJECAO

# Dicionário de padronização dos valores de arborização
MAPA_ARBORIZACAO = {
    0: "Não declarado",
    1: "Sem árvores",
    2: "1 a 2 árvores",
    3: "3 a 4 árvores",
    4: "5 ou mais árvores",
}

# Dicionário de renomeação das colunas
COLUNAS_RENAME = {
    "id_face": "id_face",
    "cod_uf": "codigo_uf",
    "cod_munici": "codigo_municipio",
    "cod_setor": "codigo_setor",
    "cd_quadra": "codigo_quadra",
    "cd_face": "codigo_face",
    "dsc_locali": "localidade",
    "nm_tipo_lo": "tipo_logradouro",
    "nm_titulo_": "titulo_logradouro",
    "nm_nome_lo": "nome_logradouro",
    "cd_cep": "cep",
    "v4001": "codigo_arborizacao",
    "tot_dpp": "total_domicilios",
    "total_pess": "total_moradores",
    "tot_endere": "total_enderecos"
}

# Funções auxiliares

def _ler_shp(caminho_shp: Path) -> gpd.GeoDataFrame:
    """Lê o arquivo vetorial e padroniza o nome das colunas"""
    if not caminho_shp.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_shp}")
    gdf = gpd.read_file(caminho_shp)
    gdf.columns = gdf.columns.str.strip().str.lower()
    return gdf

def _converter_crs(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Converte o gpd para o EPSG configurado em config.py"""
    return gdf.to_crs(epsg = PROJECAO)

def _renomear_colunas(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Padroniza os nomes truncados do shapefile para nomes legíveis"""
    return gdf.rename(columns = COLUNAS_RENAME)

def _corrigir_tipos(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    gdf = gdf.copy()
    colunas_int = ["fid", "codigo_arborizacao", "total_domicilios", "total_moradores", "total_enderecos"]
    for col in colunas_int:
        gdf[col] = pd.to_numeric(gdf[col], errors = "coerce").astype("Int64")
    colunas_texto = ["localidade", "tipo_logradouro", "titulo_logradouro", "nome_logradouro"]
    for col in colunas_texto:
        gdf[col] = gdf[col].str.strip()
    return gdf

def _enriquecer_dados(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Cria colunas derivadas para análise e visualização"""
    gdf = gdf.copy()
    # Tradução dos códigos de arborização
    gdf["classe_arborizacao"] = gdf["codigo_arborizacao"].map(MAPA_ARBORIZACAO)
    # Criação de coluna booleana para facilitar filtros em SQL
    gdf["tem_arborizacao"] = gdf["codigo_arborizacao"].isin([2, 3, 4])
    # Junção de tipo + título + nome da rua
    partes = (
        gdf["tipo_logradouro"].fillna("")
        + " "
        + gdf["titulo_logradouro"].fillna("")
        + " "
        + gdf["nome_logradouro"].fillna("")
    )
    gdf["logradouro"] = partes.str.replace(r"\s+", " ", regex = True).str.strip()

    return gdf

def executar_transformacoes(caminho_shp: Path) -> gpd.GeoDataFrame:
    gdf = _ler_shp(caminho_shp)
    gdf = _converter_crs(gdf)
    gdf = _renomear_colunas(gdf)
    gdf = _corrigir_tipos(gdf)
    gdf = _enriquecer_dados(gdf)
    return gdf
