'''
Módulo: armazenamento.py
Autores: Luísa Costa, Murilo Santana e Sarah Beatriz
Descrição: Salva e carrega os dados do banco. O arquivo JSON é uma lista de agências,
cada uma com seus clientes e cada cliente com suas contas.
'''

import json
import os

# Define o nome e caminho padrão do arquivo de armazenamento do banco (o arquivo do professor)
CAMINHO_PADRAO = "dados_bancarios.json"


# Lê os dados do arquivo JSON. O arquivo é uma LISTA de agências; se não existir, devolve lista vazia
def ler_json(caminho: str = CAMINHO_PADRAO) -> list:
    if not os.path.exists(caminho):
        return []
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


# Grava a lista de agências no arquivo JSON
def gravar_json(dados: list, caminho: str = CAMINHO_PADRAO) -> None:
    # Grava primeiro num arquivo temporário e depois troca pelo original,
    # para não estragar o JSON se der erro no meio da gravação
    temporario = caminho + ".tmp"
    with open(temporario, "w", encoding="utf-8") as arquivo:
        # indent=2 mantém o mesmo formato do arquivo do professor
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
    os.replace(temporario, caminho)
