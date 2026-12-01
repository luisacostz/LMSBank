"""
Módulo: test_dashboard.py
Descrição: Testes do Dashboard e do cálculo dos números a partir da lista de agências.
"""

import pytest

from agencia import Agencia
from cliente import Cliente
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from dashboard import Dashboard


# Verifica se um Dashboard padrão inicia com todos os indicadores zerados ou vazios (inclusive agências)
def test_dashboard_vazio_tem_tudo_zerado():
    dados = Dashboard()
    assert dados.num_clientes == 0
    assert dados.num_agencias == 0
    assert dados.num_contas == 0
    assert dados.saldo_total == 0.0
    assert dados.saldo_medio == 0.0
    assert dados.maior_saldo == 0.0
    assert dados.menor_saldo == 0.0
    assert dados.maior_saldo_conta == ""
    assert dados.menor_saldo_conta == ""


# Verifica se o Dashboard guarda os valores passados na inicialização
def test_dashboard_guarda_os_valores_informados():
    dados = Dashboard(
        num_clientes=2, num_contas=3, saldo_total=5000.0, saldo_medio=5000.0 / 3,
        maior_saldo=5025.0, maior_saldo_conta="2",
        menor_saldo=-45.0, menor_saldo_conta="1", num_agencias=2,
    )
    assert dados.num_clientes == 2
    assert dados.num_agencias == 2
    assert dados.num_contas == 3
    assert dados.saldo_total == 5000.0
    assert dados.maior_saldo_conta == "2"
    assert dados.menor_saldo_conta == "1"


# Verifica a comparação de igualdade e desigualdade gerada pela dataclass Dashboard
def test_dashboards_com_os_mesmos_dados_sao_iguais():
    assert Dashboard(num_clientes=1, saldo_total=10.0) == Dashboard(num_clientes=1, saldo_total=10.0)
    assert Dashboard(num_clientes=1) != Dashboard(num_clientes=2)


def montar_agencias():
    centro = Agencia(numero="0001", nome="Centro")
    sul = Agencia(numero="0002", nome="Sul")
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    bento = Cliente(nome="Bento", cpf="111.444.777-35")
    alice.adicionar_conta(ContaCorrente("1", saldo=-45.0))
    alice.adicionar_conta(ContaPoupanca("3", saldo=20.0))
    bento.adicionar_conta(ContaCorrente("2", saldo=5025.0))
    centro.adicionar_cliente(alice)
    sul.adicionar_cliente(bento)
    return [centro, sul]


# Verifica se de_agencias conta de verdade as agências, os clientes e as contas
def test_de_agencias_conta_agencias_clientes_e_contas():
    dados = Dashboard.de_agencias(montar_agencias())
    assert dados.num_agencias == 2
    assert dados.num_clientes == 2
    assert dados.num_contas == 3


# Verifica o cálculo da soma total e da média dos saldos de todas as agências
def test_de_agencias_saldo_total_e_medio():
    dados = Dashboard.de_agencias(montar_agencias())
    assert dados.saldo_total == pytest.approx(5000.0)
    assert dados.saldo_medio == pytest.approx(5000.0 / 3)


# Verifica a identificação do maior saldo e do número da conta
def test_de_agencias_maior_saldo():
    dados = Dashboard.de_agencias(montar_agencias())
    assert dados.maior_saldo == pytest.approx(5025.0)
    assert dados.maior_saldo_conta == "2"


# Verifica a identificação do menor saldo (inclusive negativo) e do número da conta
def test_de_agencias_menor_saldo_negativo():
    dados = Dashboard.de_agencias(montar_agencias())
    assert dados.menor_saldo == pytest.approx(-45.0)
    assert dados.menor_saldo_conta == "1"


# Verifica se, sem agências, o resultado é um Dashboard zerado
def test_de_agencias_sem_agencias_devolve_tudo_zerado():
    assert Dashboard.de_agencias([]) == Dashboard()


# Verifica se uma agência sem clientes ainda é contada, com saldos zerados
def test_de_agencias_com_agencia_sem_contas_conta_a_agencia():
    dados = Dashboard.de_agencias([Agencia(numero="0001")])
    assert dados.num_agencias == 1
    assert dados.num_clientes == 0
    assert dados.num_contas == 0
    assert dados.saldo_total == 0.0
    assert dados.maior_saldo_conta == ""
