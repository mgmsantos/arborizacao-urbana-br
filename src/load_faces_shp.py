import geopandas as gpd
from sqlalchemy import text
from src.config import DATABASE_URL
from src.db import criar_engine

def executar_carga(gdf: gpd.GeoDataFrame, nome_tabela:str) -> None:
    """Envia um GeoDataFrame já transformado para o PostGIS"""
    engine = criar_engine()

    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))

    gdf.to_postgis(
        name = nome_tabela,
        con = engine,
        if_exists = "replace",
        index = False,
        chunksize = 1000
    )
    print(f"Tabela '{nome_tabela}' salva no banco de dados com sucesso: ({len(gdf)} linhas).")