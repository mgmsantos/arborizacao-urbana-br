import time
import requests
from pathlib import Path
from src.config import RAW_DIR, URL_BASE, COD_MUNICIPIO, UF

def baixar_arborizacao_municipio(cod_municipio: int | str = COD_MUNICIPIO,
                                 uf: str = UF,
                                 max_tentativas: int = 5,
                                 espera:int = 15,
                                 sobrescrever: bool = False
                                 ) -> Path:
    params = {
    "service": "WFS",
    "version": "1.0.0",
    "request": "GetFeature",
    "typeName": f"CGEO:entorno_face_cd22_{uf.lower()}_4001",
    "CQL_FILTER": f"cod_munici = '{cod_municipio}'",
    "outputFormat": "SHAPE-ZIP"
    }

    destino = RAW_DIR / f"entorno_arborizacao_{cod_municipio}.zip"
    destino.parent.mkdir(parents = True, exist_ok = True)

    if destino.exists() and not sobrescrever:
        print(f"Arquivo já existe localmente, pulando download: {destino}")
        return destino

    for tentativa in range(1, max_tentativas + 1):
        print(f"Tentativa {tentativa}/{max_tentativas} - baixando município {cod_municipio}...")
        try:
            with requests.get(URL_BASE,
                              params = params,
                              timeout = 120,
                              stream = True) as resposta:
                resposta.raise_for_status()
                content_type = resposta.headers.get("Content-Type", "").lower()
                if "xml" in content_type:
                    print("Servidor do IBGE devolveu erro XML:", resposta.text[:250])
                else:
                    tmp = destino.with_suffix(".zip.part")
                    with open(tmp, "wb") as arquivo:
                        for chunk in resposta.iter_content(chunk_size = 8192):
                            if chunk:
                                arquivo.write(chunk)
                    tmp.replace(destino)
                    print(f"Download concluído: {destino}")
                    return destino
        except requests.RequestException as erro:
            print(f"Erro na tentativa {tentativa}: {erro}")

        if tentativa < max_tentativas:
            print(f"Aguardando {espera}s para tentar novamente...")
            time.sleep(espera)

    raise RuntimeError("Não foi possivel baixar do GeoServer após todas as tentativas")