# Arborização Urbana: São Carlos (IBGE - Censo 2022)

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-4169E1?logo=postgresql&logoColor=white)](https://neon.tech/)
[![PostGIS](https://img.shields.io/badge/PostGIS-Spatial_DB-1B6B44?logo=postgresql&logoColor=white)](https://postgis.net/)
[![GeoPandas](https://img.shields.io/badge/GeoPandas-ETL_Geoespacial-139C5A)](https://geopandas.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-Engine-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![IBGE](https://img.shields.io/badge/IBGE-Censo_2022_WFS-005CA9)](https://www.ibge.gov.br/)

Pipeline ETL geoespacial em Python que coleta, padroniza e armazena no **PostgreSQL / PostGIS (Neon)** os dados de arborização viária por **face de quadra** da *Pesquisa Urbanística do Entorno dos Domicílios* do **Censo 2022 (IBGE)**, tendo **São Carlos - SP** (`3548906`) como município piloto.

## Resumo da base carregada

| Indicador | Valor |
| :--- | :---: |
| Faces de quadra (`EPSG:4326`) | **12.896** |
| Moradores urbanos cobertos | **242.267** |
| Moradores em vias arborizadas (`1+` árvores) | **86,87%** (210.461) |
| Moradores em arborização densa (`5+` árvores) | **46,40%** (112.422) |
| Moradores em vias sem árvores | **13,13%** (31.806 em 3.882 faces) |

## Arquitetura do pipeline

O pipeline desacopla ingestão, tratamento e carga (`Extract -> Transform -> Load`), orquestrados por `main.py` com foco em confiabilidade e reprodutibilidade:

- **Ingestão resiliente e idempotente (`Extract`):** filtra por município diretamente no GeoServer via `CQL_FILTER`, detecta erros XML retornados sob HTTP `200`, aplica *retry* configurável, grava de forma atômica (`.zip.part` -> `.zip`) e pula o download se o arquivo já existir em `data/raw/`.
- **Padronização geoespacial e tipagem (`Transform`):** reprojeta de `EPSG:4674` para `EPSG:4326`, renomeia colunas truncadas do Shapefile para `snake_case`, preserva zeros à esquerda em códigos IBGE/CEP e converte contagens com segurança para `Int64`.
- **Enriquecimento analítico (`Transform`):** traduz o código `v4001` para `classe_arborizacao`, gera o indicador booleano `tem_arborizacao` e consolida o nome completo da via em `logradouro`.
- **Carga espacial em nuvem (`Load`):** conecta via SQLAlchemy + `psycopg` v3 com `pool_pre_ping` e `pool_recycle` (adequado ao Neon serverless), habilita a extensão `postgis` automaticamente e grava em lotes (`chunksize=1000`).

```text
GeoServer WFS do IBGE (CGEO:entorno_face_cd22_<uf>_4001)
        │  CQL_FILTER por município + retry + validação anti-XML
        ▼
main.py (orquestrador ETL)
        │
        ├── 1. Extract   (src/extract_faces_shp.py)   -> data/raw/*.zip (.zip.part)
        ├── 2. Transform (src/transform_faces_shp.py) -> GeoDataFrame EPSG:4326 + derivadas
        └── 3. Load      (src/load_faces_shp.py)      -> PostGIS em lotes (chunksize=1000)
        │
        ▼
Neon PostgreSQL + PostGIS (tabela faces_sao_carlos_sp · 12.896 faces)
```

## Estrutura do repositório

```text
├── main.py                      # Orquestra Extract -> Transform -> Load
├── src/
│   ├── __init__.py
│   ├── config.py                # Variáveis de ambiente, caminhos e município piloto
│   ├── extract_faces_shp.py     # Ingestão via WFS do IBGE
│   ├── transform_faces_shp.py   # Padronização e enriquecimento geoespacial
│   └── load_faces_shp.py        # Conexão e carga no PostGIS (Neon)
├── .env.example                 # Modelo de configuração sem credenciais
├── .gitignore
├── requirements.txt
└── README.md
```

## Como executar localmente

```powershell
git clone https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
cd SEU_REPOSITORIO
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Copie .env.example para .env e preencha DATABASE_URL
python main.py
```

Para rodar outro município, ajuste `COD_MUNICIPIO` e `UF` em [`src/config.py`](src/config.py) e o nome da tabela em [`main.py`](main.py).

## Cuidados metodológicos

- **Arborização viária vs. NDVI:** mede apenas árvores na face de quadra (calçada/canteiro central), não área total de copa ou parques.
- **Base experimental (dez/2026):** os dados por face têm pequena diferença (~0,8%) frente ao agregado oficial da Tabela 6591 do SIDRA (`244.175` moradores em São Carlos).
- **Média ponderada:** percentuais consolidados devem sempre dividir a soma dos moradores da classe pela soma total de moradores.

## Conecte-se Comigo

<div>
  <a href="mailto:miguel.gms31@gmail.com"><img src="https://img.shields.io/badge/-Gmail-%23333?style=for-the-badge&logo=gmail&logoColor=white" target="_blank"></a>
  <a href="https://www.linkedin.com/in/miguelgms31/" target="_blank"><img src="https://img.shields.io/badge/-LinkedIn-%230077B5?style=for-the-badge&logo=linkedin&logoColor=white" target="_blank"></a>
  <a href="http://lattes.cnpq.br/2943203054995050" target="_blank"><img src="https://img.shields.io/badge/-Lattes-%230077B5?style=for-the-badge&logo=google-scholar&logoColor=white" target="_blank"></a>
</div>
