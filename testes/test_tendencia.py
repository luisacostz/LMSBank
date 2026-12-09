"""
Módulo: test_tendencia.py
Autores: Luisa Costa, Murilo Santana e Sarah Beatriz
Descrição: Testes unitários do módulo tendencia (reta do saldo e meses para atingir um valor-alvo).
"""

from datetime import date, timedelta

import pytest
from conta_corrente import ContaCorrente
from tendencia import calcular_reta, dados_saldo, meses_para_atingir, reta_da_conta

PRIMEIRO_DIA = date(2026, 1, 1)


# Função para montar uma conta com depósitos (valor positivo) ou saques (valor negativo) a cada 30 dias
def conta_com_movimentos(valores):
    conta = ContaCorrente("1")
    for indice, valor in enumerate(valores):
        data = PRIMEIRO_DIA + timedelta(days=30 * indice)
        if valor >= 0:
            conta._creditar(valor)
            conta.registrar_transacao("DEPOSITO", valor, data)
        else:
            conta.saldo -= -valor
            conta.registrar_transacao("SAQUE", -valor, data)
    return conta


# Função para testar a lista de dias e de saldos de uma conta
def test_dados_saldo_conta_com_deposito_a_cada_30_dias():
    dias, saldos = dados_saldo(conta_com_movimentos([100, 100, 100]))
    assert dias == [0, 30, 60]
    assert saldos == [100, 200, 300]


# Função para testar que conta sem transações não tem dados
def test_dados_saldo_conta_sem_transacoes():
    assert dados_saldo(ContaCorrente("1")) == ([], [])


# Função para testar a reta de saldos que sobem R$ 100 a cada 30 dias
def test_calcular_reta_saldo_subindo():
    inclinacao, intercepto = calcular_reta([0, 30, 60], [100, 200, 300])
    assert inclinacao == pytest.approx(100 / 30)
    assert intercepto == pytest.approx(100)


# Função para testar que não há reta com menos de dois pontos ou no mesmo dia
def test_calcular_reta_sem_pontos_suficientes():
    assert calcular_reta([], []) == (None, None)
    assert calcular_reta([0], [100]) == (None, None)
    assert calcular_reta([5, 5], [100, 200]) == (None, None)


# Função para testar a reta devolvida a partir da conta
def test_reta_da_conta():
    inclinacao, intercepto = reta_da_conta(conta_com_movimentos([100, 100, 100]))
    assert inclinacao == pytest.approx(100 / 30)
    assert intercepto == pytest.approx(100)


# Função para testar o caso do alvo atingido: saldo 100, 200, 300 e alvo de R$ 800
def test_meses_para_atingir_saldo_subindo():
    conta = conta_com_movimentos([100, 100, 100])
    assert meses_para_atingir(conta, 800) == pytest.approx(5.0)


# Função para testar que saldo caindo nunca chega a um alvo maior
def test_meses_para_atingir_saldo_caindo_devolve_none():
    conta = conta_com_movimentos([300, -100, -100])
    assert meses_para_atingir(conta, 1000) is None


# Função para testar que o alvo já ultrapassado devolve None
def test_meses_para_atingir_alvo_ja_ultrapassado_devolve_none():
    conta = conta_com_movimentos([100, 100, 100])
    assert meses_para_atingir(conta, 150) is None


# Função para testar que saldo praticamente parado devolve None
def test_meses_para_atingir_saldo_parado_devolve_none():
    conta = conta_com_movimentos([100, 0, 0])
    assert meses_para_atingir(conta, 1000) is None


# Função para testar que com menos de dois pontos devolve None
def test_meses_para_atingir_com_menos_de_dois_pontos_devolve_none():
    assert meses_para_atingir(ContaCorrente("1"), 1000) is None
    assert meses_para_atingir(conta_com_movimentos([100]), 1000) is None
