# Arborização Urbana no Brasil: Dados por Face de Quadra (Censo 2022)

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-4169E1?logo=postgresql&logoColor=white)](https://neon.tech/)
[![PostGIS](https://img.shields.io/badge/PostGIS-Spatial_DB-1B6B44?logo=postgresql&logoColor=white)](https://postgis.net/)
[![GeoPandas](https://img.shields.io/badge/GeoPandas-ETL_Geoespacial-139C5A)](https://geopandas.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-Engine-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![IBGE](https://img.shields.io/badge/IBGE-Censo_2022-005CA9)](https://www.ibge.gov.br/)

Diagnóstico da arborização viária em **nível de trecho de rua** usando os *Resultados Experimentais por Face de Quadra* do **Censo Demográfico 2022 (IBGE, dez/2026)**, estruturado em pipeline ETL geoespacial para **PostgreSQL / PostGIS (Neon)**.

O projeto transforma dados abertos oficiais em uma base espacial pronta para apoiar planejamento urbano, conforto térmico e priorização técnica de plantio, tendo **São Carlos - SP** (`3548906`) como município piloto escalável.

## Resumo do piloto (São Carlos - SP)

| Indicador | Valor |
| :--- | :---: |
| Faces de quadra mapeadas (`EPSG:4326`) | **12.896** (414 setores · 258 localidades) |
| Moradores urbanos cobertos | **242.267** |
| Moradores em vias arborizadas (`1+` árvores) | **86,87%** (vs. ~66,0% Brasil) |
| Moradores em arborização densa (`5+` árvores) | **46,40%** (vs. 32,1% Brasil) |
| Moradores em vias sem árvores | **13,13%** (31.806 pessoas) |

## Principais insights

- **Forte desigualdade intraurbana:** entre localidades consolidadas (`>= 1.000` moradores e `>= 30` faces), a cobertura arborizada vai de **100,0%** (*Jardim São Carlos V*) e **99,9%** (*Parque Santa Mônica*) a **30,9%** (*Vila Isabel*).
- **Assimetria entre rua e população:** **30,10%** das faces não têm árvores, mas concentram **13,13%** dos moradores, reforçando a importância de ponderar indicadores por população em vez de contar apenas trechos.
- **Priorização objetiva de plantio:** o banco permite ranquear ruas sem árvores por impacto populacional direto (ex.: um único trecho da *Rua Coronel José Augusto de Oliveira Salles*, na *Vila Isabel*, concentra **587 moradores** sem arborização viária).

## Arquitetura

Fluxo ETL modular (`Extract -> Transform -> Load`), parametrizado por município e pronto para escalar para outras localidades:

- **Ingestão:** coleta direta do serviço WFS do IBGE filtrada por município, com novas tentativas automáticas e cache local.
- **Tratamento:** reprojeção para `EPSG:4326`, padronização de nomes/tipos e criação das colunas analíticas de arborização e logradouro.
- **Carga:** armazenamento geoespacial pronto para consultas no PostgreSQL/PostGIS (Neon).

```text
IBGE GeoServer (WFS - Censo 2022)
        │
        ▼
main.py (Extract -> Transform -> Load)
        │
        ▼
Neon PostgreSQL + PostGIS (faces_sao_carlos_sp)
```

## Estrutura do repositório

```text
├── main.py                      # Orquestra Extract -> Transform -> Load
├── src/
│   ├── config.py                # Variáveis de ambiente, caminhos e município piloto
│   ├── extract_faces_shp.py     # Ingestão via WFS do IBGE
│   ├── transform_faces_shp.py   # Padronização e enriquecimento geoespacial
│   └── load_faces_shp.py        # Conexão e carga no PostGIS (Neon)
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Como executar

```powershell
git clone https://github.com/mgmsantos/arborizacao-urbana-br.git
cd arborizacao-urbana-br
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Copie .env.example para .env e preencha DATABASE_URL
python main.py
```

Para processar outro município, ajuste `COD_MUNICIPIO` e `UF` em [`src/config.py`](src/config.py) e o nome da tabela em [`main.py`](main.py).

## Limitações e cuidados

- **Arborização viária:** a variável `v4001` mede apenas árvores na face de quadra (calçada/canteiro central), não área total de copa, parques ou quintais.
- **Base experimental (dez/2026):** os dados por face apresentam diferença de ~0,8% frente ao agregado oficial da Tabela 6591 do SIDRA (`244.175` moradores em São Carlos).
- **Média ponderada:** percentuais consolidados devem sempre dividir a soma dos moradores da classe pela soma total de moradores.

## Próximas evoluções

- Escalar a carga no PostGIS para múltiplos municípios em tabela unificada com índices espaciais.
- Cruzar arborização com camadas irmãs do Entorno 2022 (calçadas, pavimentação e iluminação pública).
- Desenvolver análises espaciais e visualização interativa sobre a base consolidada.

## Conecte-se Comigo

Siga os links abaixo para saber mais sobre minha trajetória profissional e me contatar:

<div>
  <a href="mailto:miguel.gms31@gmail.com"><img src="https://img.shields.io/badge/-Gmail-%23333?style=for-the-badge&logo=gmail&logoColor=white" target="_blank"></a>
  <a href="https://www.linkedin.com/in/miguelgms31/" target="_blank"><img src="https://img.shields.io/badge/-LinkedIn-%230077B5?style=for-the-badge&logo=linkedin&logoColor=white" target="_blank"></a>
  <a href="http://lattes.cnpq.br/2943203054995050" target="_blank"><img src="https://img.shields.io/badge/-Lattes-%230077B5?style=for-the-badge&logo=google-scholar&logoColor=white" target="_blank"></a>
</div>
