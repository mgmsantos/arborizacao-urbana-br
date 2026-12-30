from src.config import COD_MUNICIPIO, UF
from src.extract_faces_shp import baixar_arborizacao_municipio
from src.transform_faces_shp import executar_transformacoes
from src.load_faces_shp import executar_carga


def executar_pipeline():
    caminho_zip = baixar_arborizacao_municipio(cod_municipio = COD_MUNICIPIO, uf = UF)
    gdf = executar_transformacoes(caminho_zip)
    executar_carga(gdf, nome_tabela="faces_sao_carlos_sp")


if __name__ == "__main__":
    executar_pipeline()