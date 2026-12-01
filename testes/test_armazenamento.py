"""
Módulo: test_armazenamento.py
Descrição: Testes da leitura e da gravação do arquivo JSON (lista de agências).
"""

import json
import os

from armazenamento import CAMINHO_PADRAO, gravar_json, ler_json


# Verifica se o caminho padrão é o arquivo do professor (dados_bancarios.json)
def test_caminho_padrao_e_o_arquivo_do_professor():
    assert CAMINHO_PADRAO == "dados_bancarios.json"


# Verifica se a leitura de um arquivo inexistente retorna uma lista vazia de agências
def test_ler_arquivo_inexistente_devolve_lista_vazia(tmp_path):
    assert ler_json(str(tmp_path / "nao_existe.json")) == []


# Verifica se as agências gravadas no JSON são recuperadas exatamente iguais na leitura
def test_gravar_e_ler_devolvem_as_mesmas_agencias(tmp_path):
    caminho = str(tmp_path / "dados.json")
    dados = [
        {
            "numero": "0001", "nome": "Agência Centro", "endereco": "Avenida Brasil, 112",
            "clientes": [{"nome": "Maria Conceição", "cpf": "529.982.247-25", "contas": []}],
        },
        {"numero": "0002", "nome": "Agência Sul", "endereco": "Rua A", "clientes": []},
    ]
    gravar_json(dados, caminho)
    assert ler_json(caminho) == dados


# Verifica se caracteres acentuados são salvos diretamente em UTF-8, sem escapar
def test_gravar_mantem_acentos_legiveis(tmp_path):
    caminho = tmp_path / "dados.json"
    gravar_json([{"nome": "Conceição"}], str(caminho))
    assert "Conceição" in caminho.read_text(encoding="utf-8")


# Verifica se o arquivo é gravado com indentação de 2 espaços, como o arquivo do professor
def test_gravar_usa_indentacao_de_dois_espacos(tmp_path):
    caminho = tmp_path / "dados.json"
    gravar_json([{"numero": "0001"}], str(caminho))
    assert caminho.read_text(encoding="utf-8") == '[\n  {\n    "numero": "0001"\n  }\n]'


# Verifica se uma nova gravação sobrescreve completamente o conteúdo anterior
def test_gravar_substitui_o_conteudo_anterior(tmp_path):
    caminho = str(tmp_path / "dados.json")
    gravar_json([{"numero": "1"}, {"numero": "2"}], caminho)
    gravar_json([], caminho)
    assert ler_json(caminho) == []


# Verifica se a gravação não deixa o arquivo temporário na pasta
def test_gravar_nao_deixa_arquivo_temporario(tmp_path):
    caminho = str(tmp_path / "dados.json")
    gravar_json([], caminho)
    assert os.listdir(str(tmp_path)) == ["dados.json"]


# Verifica se ler_json carrega corretamente uma lista JSON válida
def test_ler_devolve_o_json_cru(tmp_path):
    caminho = tmp_path / "dados.json"
    caminho.write_text(json.dumps([{"x": 1}]), encoding="utf-8")
    assert ler_json(str(caminho)) == [{"x": 1}]
