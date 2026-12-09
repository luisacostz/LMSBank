"""
Módulo: test_relatorio.py
Descrição: Testes dos números da agência: contas listadas a partir dos clientes e montante total.
"""

import pytest

from agencia import Agencia
from cliente import Cliente
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca


def nova_agencia():
    return Agencia(numero="0001", nome="Sede", endereco="Rua Principal, 123. Centro, Aracaju, Sergipe.")


# Verifica se uma agência recém-criada inicia sem contas e com montante zerado
def test_agencia_nova_esta_vazia():
    agencia = nova_agencia()
    assert agencia.listar_contas() == []
    assert agencia.montante_total() == 0


# Verifica se a conta de um cliente da agência aparece em listar_contas e aponta para a agência
def test_conta_do_cliente_aparece_na_agencia():
    agencia = nova_agencia()
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    conta = ContaCorrente("1")
    alice.adicionar_conta(conta)
    agencia.adicionar_cliente(alice)
    assert conta in agencia.listar_contas()
    assert conta.agencia is agencia


# Verifica se listar_contas retorna uma cópia protegida
def test_listar_contas_devolve_copia():
    agencia = nova_agencia()
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    alice.adicionar_conta(ContaCorrente("1"))
    agencia.adicionar_cliente(alice)
    lista = agencia.listar_contas()
    lista.clear()
    assert len(agencia.listar_contas()) == 1


# Verifica se montante_total soma os saldos de todas as contas da agência
def test_montante_total_soma_os_saldos():
    agencia = nova_agencia()
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    alice.adicionar_conta(ContaCorrente("1", saldo=100.0))
    alice.adicionar_conta(ContaPoupanca("2", saldo=50.0))
    alice.adicionar_conta(ContaCorrente("3", saldo=25.0))
    agencia.adicionar_cliente(alice)
    assert agencia.montante_total() == pytest.approx(175.0)


# Verifica se montante_total contabiliza saldos negativos (uso do cheque especial)
def test_montante_total_com_saldo_negativo():
    agencia = nova_agencia()
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    bento = Cliente(nome="Bento", cpf="111.444.777-35")
    alice.adicionar_conta(ContaCorrente("1", saldo=-45.0))
    alice.adicionar_conta(ContaPoupanca("3", saldo=20.0))
    bento.adicionar_conta(ContaCorrente("2", saldo=5025.0))
    agencia.adicionar_cliente(alice)
    agencia.adicionar_cliente(bento)
    assert agencia.montante_total() == pytest.approx(5000.0)


# Verifica se montante_total acompanha transferências e depósitos feitos nas contas
def test_montante_total_acompanha_transferencias_e_depositos():
    agencia = nova_agencia()
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    origem = ContaCorrente("1", saldo=100.0)
    destino = ContaPoupanca("2", saldo=10.0)
    alice.adicionar_conta(origem)
    alice.adicionar_conta(destino)
    agencia.adicionar_cliente(alice)
    origem.transferir(destino, 60.0)
    assert agencia.montante_total() == pytest.approx(110.0)
    origem.depositar(40.0)
    assert agencia.montante_total() == pytest.approx(150.0)


# Verifica se o montante da agência equivale à soma dos saldos totais dos clientes
def test_montante_da_agencia_bate_com_a_soma_dos_clientes():
    agencia = nova_agencia()
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    bento = Cliente(nome="Bento", cpf="111.444.777-35")
    alice.adicionar_conta(ContaCorrente("1", saldo=100.0))
    alice.adicionar_conta(ContaPoupanca("2", saldo=200.0))
    bento.adicionar_conta(ContaCorrente("3", saldo=-30.0))
    agencia.adicionar_cliente(alice)
    agencia.adicionar_cliente(bento)
    assert agencia.montante_total() == pytest.approx(alice.saldo_total() + bento.saldo_total())


# Verifica se o montante diminui quando uma conta é removida do cliente
def test_montante_some_quando_a_conta_e_removida():
    agencia = nova_agencia()
    alice = Cliente(nome="Alice", cpf="529.982.247-25")
    alice.adicionar_conta(ContaCorrente("1", saldo=100.0))
    alice.adicionar_conta(ContaCorrente("2", saldo=40.0))
    agencia.adicionar_cliente(alice)
    # Zera a conta antes de remover
    alice.contas[1].saldo = 0.0
    alice.remover_conta("2")
    assert agencia.montante_total() == pytest.approx(100.0)
