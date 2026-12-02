'''
Arquivo: conftest.py 
Descrição: Configura o caminho das pastas "principal" e "web" para o pytest
encontrar os módulos, não importa de onde o pytest for chamado.
'''

# Importa módulos do sistema e o pytest para configuração de caminhos e fixtures
import os
import shutil
import sys

import pytest

# Obtém o diretório raiz do projeto e inclui as pastas principais no sys.path para permitir importações diretas
raiz = os.path.dirname(os.path.abspath(__file__))

for pasta in reversed([raiz, os.path.join(raiz, "principal"), os.path.join(raiz, "web")]):
    if pasta not in sys.path:
        sys.path.insert(0, pasta)

# Caminho do arquivo de dados do professor (fica na raiz do projeto)
CAMINHO_DADOS_REAIS = os.path.join(raiz, "dados_bancarios.json")


# Fixture executada automaticamente antes e depois de cada teste para limpar a instância Singleton do Banco
@pytest.fixture(autouse=True)
def resetar_banco():
    from banco import Banco
    Banco._instancia = None
    yield
    Banco._instancia = None


# Fixture que fornece uma instância padrão de Cliente válido para uso nos testes
@pytest.fixture
def cliente_exemplo():
    from cliente import Cliente
    return Cliente(
        nome="Alice Barreto Costa",
        cpf="529.982.247-25",
        email="abc@gmail.com",
        telefone="79999123456",
    )


# Fixture que fornece uma instância padrão de Agencia para uso nos testes
@pytest.fixture
def agencia_exemplo():
    from agencia import Agencia
    return Agencia(
        numero="0001",
        nome="Sede",
        endereco="Rua Principal, 123. Centro, Aracaju, Sergipe.",
    )


# Fixture que copia o JSON do professor para uma pasta temporária.
# Os testes usam a cópia, porque Banco.encerrar() sobrescreve o arquivo que recebe.
@pytest.fixture
def copia_dados_reais(tmp_path):
    if not os.path.exists(CAMINHO_DADOS_REAIS):
        pytest.skip("dados_bancarios.json não está na raiz do projeto.")
    destino = tmp_path / "dados_bancarios.json"
    shutil.copyfile(CAMINHO_DADOS_REAIS, destino)
    return str(destino)
