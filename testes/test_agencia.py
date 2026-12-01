"""
Módulo: test_agencia.py
Descrição: Testes da classe Agencia: clientes, contas calculadas a partir dos clientes e serialização aninhada.
"""

import pytest

from agencia import Agencia
from banco import Banco
from cliente import Cliente
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from cpf import limpar_cpf
from excecoes import OperacaoInvalidaError


class BancoFalso:
    def __init__(self, *agencias):
        self.agencias = list(agencias)

    def procurar_cliente(self, cpf):
        cpf = limpar_cpf(str(cpf))
        for agencia in self.agencias:
            for cliente in agencia.get_clientes():
                if cliente.cpf == cpf:
                    return cliente
        return None


def usar_banco(monkeypatch, *agencias):
    falso = BancoFalso(*agencias)
    monkeypatch.setattr(Banco, "get_instancia", staticmethod(lambda: falso))
    return falso


def nova_agencia():
    return Agencia(numero="0001", nome="Sede", endereco="Rua Principal, 123. Centro, Aracaju, Sergipe.")


def novo_cliente(nome="Alice", cpf="529.982.247-25"):
    return Cliente(nome=nome, cpf=cpf, email="a@a.com", telefone="79999123456")


# Verifica se a agência nova tem número, nome e endereço (sem telefone) e começa sem clientes nem contas
def test_agencia_nova_tem_os_campos_e_esta_vazia():
    agencia = nova_agencia()
    assert agencia.numero == "0001"
    assert agencia.nome == "Sede"
    assert agencia.endereco == "Rua Principal, 123. Centro, Aracaju, Sergipe."
    assert not hasattr(agencia, "telefone")
    assert agencia.get_clientes() == []
    assert agencia.listar_contas() == []
    assert agencia.montante_total() == 0


# Verifica se adicionar_cliente liga cliente e agência e passa as contas do cliente para a agência
def test_adicionar_cliente_liga_os_dois_lados():
    agencia = nova_agencia()
    cliente = novo_cliente()
    conta = ContaCorrente("1")
    cliente.adicionar_conta(conta)
    agencia.adicionar_cliente(cliente)
    assert cliente in agencia.get_clientes()
    assert cliente.agencia is agencia
    assert conta.agencia is agencia


# Verifica se adicionar o mesmo cliente mais de uma vez não gera duplicidade
def test_adicionar_o_mesmo_cliente_duas_vezes_nao_duplica():
    agencia = nova_agencia()
    cliente = novo_cliente()
    agencia.adicionar_cliente(cliente)
    agencia.adicionar_cliente(cliente)
    assert len(agencia.get_clientes()) == 1


# Verifica se outro cliente com o mesmo CPF na mesma agência é recusado
def test_outro_cliente_com_o_mesmo_cpf_e_recusado():
    agencia = nova_agencia()
    agencia.adicionar_cliente(novo_cliente())
    with pytest.raises(OperacaoInvalidaError):
        agencia.adicionar_cliente(novo_cliente(nome="Outra Alice"))
    assert len(agencia.get_clientes()) == 1


# Verifica se adicionar por CPF busca o cliente no Banco e o move da agência anterior para a nova
def test_adicionar_cliente_por_cpf_busca_no_banco(monkeypatch):
    centro = nova_agencia()
    sul = Agencia(numero="0002", nome="Sul")
    cliente = novo_cliente()
    conta = ContaCorrente("1", saldo=10.0)
    cliente.adicionar_conta(conta)
    centro.adicionar_cliente(cliente)
    usar_banco(monkeypatch, centro, sul)
    sul.adicionar_cliente("529.982.247-25")
    assert cliente in sul.get_clientes()
    assert cliente not in centro.get_clientes()
    assert cliente.agencia is sul
    assert conta.agencia is sul


# Verifica se o CPF sem pontuação também encontra o cliente no Banco
def test_adicionar_cliente_por_cpf_aceita_cpf_sem_pontuacao(monkeypatch):
    centro = nova_agencia()
    sul = Agencia(numero="0002")
    centro.adicionar_cliente(novo_cliente())
    usar_banco(monkeypatch, centro, sul)
    sul.adicionar_cliente("52998224725")
    assert len(sul.get_clientes()) == 1


# Verifica se um CPF que não está no Banco levanta erro e não altera a agência
def test_adicionar_cliente_por_cpf_inexistente_levanta_erro(monkeypatch):
    agencia = nova_agencia()
    usar_banco(monkeypatch, agencia)
    with pytest.raises(OperacaoInvalidaError):
        agencia.adicionar_cliente("529.982.247-25")
    assert agencia.get_clientes() == []


# Verifica se remover_cliente tira o cliente da agência e solta a agência do cliente
def test_remover_cliente_solta_os_dois_lados():
    agencia = nova_agencia()
    cliente = novo_cliente()
    agencia.adicionar_cliente(cliente)
    agencia.remover_cliente(cliente)
    assert agencia.get_clientes() == []
    assert cliente.agencia is None


# Verifica se get_clientes retorna uma cópia protegida da lista interna da agência
def test_get_clientes_devolve_copia():
    agencia = nova_agencia()
    agencia.adicionar_cliente(novo_cliente())
    lista = agencia.get_clientes()
    lista.clear()
    assert len(agencia.clientes) == 1


# Verifica se listar_contas acompanha as contas dos clientes (ao adicionar ou remover uma conta)
def test_listar_contas_e_calculada_a_partir_dos_clientes():
    agencia = nova_agencia()
    alice = novo_cliente()
    bento = novo_cliente("Bento", "111.444.777-35")
    alice.adicionar_conta(ContaCorrente("1"))
    bento.adicionar_conta(ContaPoupanca("2"))
    agencia.adicionar_cliente(alice)
    agencia.adicionar_cliente(bento)
    assert [c.numero for c in agencia.listar_contas()] == ["1", "2"]
    alice.adicionar_conta(ContaCorrente("3"))
    assert [c.numero for c in agencia.listar_contas()] == ["1", "3", "2"]
    alice.remover_conta("1")
    assert [c.numero for c in agencia.listar_contas()] == ["3", "2"]


# Verifica se listar_contas retorna uma cópia e não a lista do cliente
def test_listar_contas_devolve_copia():
    agencia = nova_agencia()
    alice = novo_cliente()
    alice.adicionar_conta(ContaCorrente("1"))
    agencia.adicionar_cliente(alice)
    agencia.listar_contas().clear()
    assert len(alice.contas) == 1


# Verifica se montante_total soma os saldos (inclusive negativos) de todos os clientes da agência
def test_montante_total_soma_os_saldos_de_todos_os_clientes():
    agencia = nova_agencia()
    alice = novo_cliente()
    bento = novo_cliente("Bento", "111.444.777-35")
    alice.adicionar_conta(ContaCorrente("1", saldo=-45.0))
    alice.adicionar_conta(ContaPoupanca("2", saldo=20.0))
    bento.adicionar_conta(ContaCorrente("3", saldo=5025.0))
    agencia.adicionar_cliente(alice)
    agencia.adicionar_cliente(bento)
    assert agencia.montante_total() == pytest.approx(5000.0)


# Verifica se to_dict grava clientes e contas dentro da agência, na ordem do JSON e com CPF formatado
def test_to_dict_e_aninhado_com_cpf_formatado():
    agencia = nova_agencia()
    cliente = novo_cliente()
    cliente.adicionar_conta(ContaPoupanca("2", saldo=20.0))
    agencia.adicionar_cliente(cliente)
    dados = agencia.to_dict()
    assert list(dados) == ["numero", "nome", "endereco", "clientes"]
    assert dados["numero"] == "0001"
    assert dados["nome"] == "Sede"
    assert dados["endereco"] == "Rua Principal, 123. Centro, Aracaju, Sergipe."
    assert len(dados["clientes"]) == 1
    assert dados["clientes"][0]["cpf"] == "529.982.247-25"
    assert dados["clientes"][0]["contas"][0]["numero"] == "2"
    assert dados["clientes"][0]["contas"][0]["agencia"] == "0001"


# Verifica se from_dict lê clientes e contas e liga cada conta ao seu titular e à agência
def test_from_dict_cria_a_agencia_com_clientes_e_contas_ligados():
    dados = {
        "numero": "0002", "nome": "Agência Sul", "endereco": "Rua A",
        "clientes": [{
            "nome": "Gustavo", "cpf": "100.000.025-77", "telefone": "(41) 97815-3414",
            "email": "g@email.com",
            "contas": [{"tipo": "ContaPoupanca", "numero": "10032-6", "saldo": 300.0,
                        "agencia": "0002", "taxaRendimento": 0.005, "transacoes": []}],
        }],
    }
    agencia = Agencia.from_dict(dados)
    assert agencia.numero == "0002"
    assert agencia.nome == "Agência Sul"
    assert agencia.endereco == "Rua A"
    cliente = agencia.get_clientes()[0]
    assert cliente.agencia is agencia
    conta = cliente.contas[0]
    assert conta.cliente is cliente
    assert conta.agencia is agencia
    assert agencia.montante_total() == pytest.approx(300.0)


# Verifica se from_dict aceita uma agência sem clientes e sem endereço
def test_from_dict_sem_clientes():
    agencia = Agencia.from_dict({"numero": "0003", "nome": "Filial"})
    assert agencia.get_clientes() == []
    assert agencia.endereco == ""


# Verifica se converter para dicionário e reconstruir a agência preserva todos os dados
def test_to_dict_e_from_dict_sao_inversos():
    agencia = nova_agencia()
    cliente = novo_cliente()
    conta = ContaCorrente("1", saldo=10.0)
    cliente.adicionar_conta(conta)
    conta.depositar(5.0)
    cliente.adicionar_conta(ContaPoupanca("2", saldo=20.0))
    agencia.adicionar_cliente(cliente)
    copia = Agencia.from_dict(agencia.to_dict())
    assert copia.to_dict() == agencia.to_dict()
