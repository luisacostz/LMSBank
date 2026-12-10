"""
Módulo: test_graficos.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Testes dos gráficos do relatorio.py (pizza, barras e linha) e da mensagem de meses até o valor-alvo.
"""

from datetime import date, timedelta

import plotly.graph_objects as go
import pytest
from cliente import Cliente
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from relatorio import grafico_barras, grafico_linha, grafico_pizza, mensagem_meses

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


# Função auxiliar para achar uma linha (trace) do gráfico pelo nome
def achar_serie(figura, nome):
    for serie in figura.data:
        if serie.name == nome:
            return serie
    return None


# Função para testar que a pizza devolve uma figura com uma fatia por conta com saldo positivo
def test_pizza_devolve_figura_com_uma_fatia_por_conta_positiva():
    cliente = Cliente(nome="Alice", cpf="529.982.247-25")
    cliente.adicionar_conta(ContaCorrente("1", saldo=100.0))
    cliente.adicionar_conta(ContaPoupanca("2", saldo=300.0))
    # Conta no negativo (cheque especial) não entra na pizza
    cliente.adicionar_conta(ContaCorrente("3", saldo=-20.0))
    figura = grafico_pizza(cliente)
    assert isinstance(figura, go.Figure)
    assert list(figura.data[0].labels) == ["Corrente 1", "Poupança 2"]
    assert list(figura.data[0].values) == [100.0, 300.0]


# Função para testar que cliente sem saldo positivo recebe a figura vazia com aviso
def test_pizza_sem_saldo_positivo_devolve_figura_vazia():
    figura = grafico_pizza(Cliente(nome="Alice", cpf="529.982.247-25"))
    assert isinstance(figura, go.Figure)
    assert len(figura.data) == 0
    assert figura.layout.annotations[0].text == "Nenhuma conta com saldo positivo"


# Função para testar as barras de entradas e saídas somadas por mês
def test_barras_somam_entradas_e_saidas_por_mes():
    conta = ContaCorrente("1")
    conta.registrar_transacao("DEPOSITO", 100.0, date(2026, 1, 10))
    conta.registrar_transacao("SAQUE", 30.0, date(2026, 1, 20))
    conta.registrar_transacao("DEPOSITO", 50.0, date(2026, 2, 5))
    figura = grafico_barras(conta)
    assert isinstance(figura, go.Figure)
    entradas = achar_serie(figura, "Entradas")
    saidas = achar_serie(figura, "Saídas")
    assert list(entradas.x) == ["01/2026", "02/2026"]
    assert list(entradas.y) == [100.0, 50.0]
    assert list(saidas.y) == [30.0, 0.0]


# Função para testar que conta sem transações recebe a figura vazia nas barras
def test_barras_conta_sem_transacoes_devolve_figura_vazia():
    figura = grafico_barras(ContaCorrente("1"))
    assert isinstance(figura, go.Figure)
    assert len(figura.data) == 0
    assert figura.layout.annotations[0].text == "Esta conta ainda não tem transações"


# Função para testar que a linha traz o saldo e a reta de tendência
def test_linha_tem_saldo_e_tendencia():
    figura = grafico_linha(conta_com_movimentos([100, 100, 100]))
    assert isinstance(figura, go.Figure)
    saldo = achar_serie(figura, "Saldo")
    tendencia = achar_serie(figura, "Tendência")
    assert list(saldo.y) == [100, 200, 300]
    assert list(tendencia.y) == pytest.approx([100, 200, 300])


# Função para testar que sem reta possível (uma transação ou todas no mesmo dia) a linha não traz a tendência
def test_linha_sem_reta_nao_tem_tendencia():
    com_uma_transacao = grafico_linha(conta_com_movimentos([100]))
    assert achar_serie(com_uma_transacao, "Saldo") is not None
    assert achar_serie(com_uma_transacao, "Tendência") is None

    mesmo_dia = ContaCorrente("1")
    mesmo_dia._creditar(100.0)
    mesmo_dia.registrar_transacao("DEPOSITO", 100.0, PRIMEIRO_DIA)
    mesmo_dia._creditar(50.0)
    mesmo_dia.registrar_transacao("DEPOSITO", 50.0, PRIMEIRO_DIA)
    assert achar_serie(grafico_linha(mesmo_dia), "Tendência") is None


# Função para testar que conta sem transações recebe a figura vazia na linha
def test_linha_conta_sem_transacoes_devolve_figura_vazia():
    figura = grafico_linha(ContaCorrente("1"))
    assert isinstance(figura, go.Figure)
    assert len(figura.data) == 0
    assert figura.layout.annotations[0].text == "Esta conta ainda não tem transações"


# Função para testar a mensagem quando o saldo está subindo (saldo 100, 200, 300 e alvo de R$ 800)
def test_mensagem_meses_saldo_subindo():
    mensagem = mensagem_meses(conta_com_movimentos([100, 100, 100]), 800)
    assert mensagem == "Com a tendência atual, a conta chega a R$ 800,00 em 5,0 meses."


# Função para testar a mensagem quando o saldo está caindo e a conta não chega ao alvo
def test_mensagem_meses_saldo_caindo():
    mensagem = mensagem_meses(conta_com_movimentos([300, -100, -100]), 1000)
    assert mensagem == "Com a tendência atual, a conta não chega a esse valor."
