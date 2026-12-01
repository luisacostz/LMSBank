'''
Arquivo: test_factory.py
Descrição: Testes da ContaFactory (criação e leitura do formato JSON do professor).
Rodar na raiz do projeto: python -m pytest
'''
from types import SimpleNamespace

import pytest

from conta_corrente import ContaCorrente
from conta_factory import ContaFactory
from conta_poupanca import ContaPoupanca
from excecoes import TipoContaInvalidoError


# Verifica se a fábrica cria ContaCorrente com o nome do JSON, o nome do formulário e com espaços
@pytest.mark.parametrize("nome", ["ContaCorrente", "corrente", " Corrente "])
def test_cria_conta_corrente(nome):
    assert isinstance(ContaFactory.criar(nome, "1"), ContaCorrente)


# Verifica se a fábrica cria ContaPoupanca com o nome do JSON, o nome do formulário e com acento
@pytest.mark.parametrize("nome", ["ContaPoupanca", "poupanca", "Poupança"])
def test_cria_conta_poupanca(nome):
    assert isinstance(ContaFactory.criar(nome, "2"), ContaPoupanca)


# Verifica se um tipo de conta desconhecido levanta TipoContaInvalidoError
def test_recusa_tipo_invalido():
    with pytest.raises(TipoContaInvalidoError):
        ContaFactory.criar("salario", "3")


# Verifica se a fábrica repassa saldo, cliente e agência para a conta criada
def test_criar_aceita_saldo_cliente_e_agencia():
    agencia = SimpleNamespace(numero="0001")
    conta = ContaFactory.criar("corrente", "1", cliente="titular", agencia=agencia, saldo=50.0)
    assert conta.saldo == pytest.approx(50.0)
    assert conta.cliente == "titular"
    assert conta.agencia is agencia


# Verifica se uma conta corrente no formato do JSON do professor (camelCase) é lida corretamente
def test_from_dict_conta_corrente_do_json_do_professor():
    dados = {
        "tipo": "ContaCorrente", "numero": "10020-3", "saldo": 21992.39, "agencia": "0001",
        "limiteChequeEspecial": 2000.0, "tarifaMensal": 29.9,
        "chavesPix": ["a@email.com", "100.000.016-86"],
        "transacoes": [{"tipo": "DEPOSITO", "valor": 23328.02, "data": "2026-09-23"}],
    }
    conta = ContaFactory.from_dict(dados)
    assert isinstance(conta, ContaCorrente)
    assert conta.limite_cheque_especial == pytest.approx(2000.0)
    assert conta.tarifa_mensal == pytest.approx(29.9)
    assert conta.chaves_pix == ["a@email.com", "100.000.016-86"]
    assert len(conta.transacoes) == 1


# Verifica se uma conta poupança no formato do JSON do professor (camelCase) é lida corretamente
def test_from_dict_conta_poupanca_do_json_do_professor():
    dados = {
        "tipo": "ContaPoupanca", "numero": "10021-4", "saldo": 3112.85, "agencia": "0001",
        "taxaRendimento": 0.006,
        "transacoes": [{"tipo": "SAQUE", "valor": 6796.88, "data": "2026-10-05"}],
    }
    conta = ContaFactory.from_dict(dados)
    assert isinstance(conta, ContaPoupanca)
    assert conta.taxa_rendimento == pytest.approx(0.006)
    assert conta.transacoes[0].tipo == "SAQUE"


# Verifica se converter para dicionário e reconstruir a conta preserva todos os dados
def test_to_dict_e_from_dict_sao_inversos():
    agencia = SimpleNamespace(numero="0001")
    corrente = ContaCorrente("1", saldo=10.0, agencia=agencia,
                             limite_cheque_especial=300.0, tarifa_mensal=5.0)
    corrente.cadastrar_chave_pix("a@email.com")
    corrente.depositar(40.0)
    poupanca = ContaPoupanca("2", saldo=20.0, agencia=agencia, taxa_rendimento=0.01)
    poupanca.aplicar_rendimento()
    for original in (corrente, poupanca):
        copia = ContaFactory.from_dict(original.to_dict(), agencia=agencia)
        assert copia.to_dict() == original.to_dict()


# Verifica se o to_dict grava o tipo do JSON e o número da agência, e não grava mais o CPF do titular
def test_to_dict_grava_tipo_e_numero_da_agencia():
    agencia = SimpleNamespace(numero="0007")
    assert ContaCorrente("1", agencia=agencia).to_dict()["tipo"] == "ContaCorrente"
    assert ContaPoupanca("2", agencia=agencia).to_dict()["tipo"] == "ContaPoupanca"
    assert ContaCorrente("1", agencia=agencia).to_dict()["agencia"] == "0007"
    assert "cliente_cpf" not in ContaCorrente("1").to_dict()
