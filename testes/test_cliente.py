"""
Módulo: test_cliente.py
Descrição: Testes da classe Cliente: criação, CPF, contas, atualização de cadastro, remoção de conta e serialização (JSON).
"""

import pytest

from cliente import Cliente
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from excecoes import BancoError, CpfInvalidoError, OperacaoInvalidaError


def novo_cliente():
    return Cliente(
        nome="Alice Barreto Costa",
        cpf="529.982.247-25",
        email="abc@gmail.com",
        telefone="79999123456",
    )


# Verifica se o CPF válido com pontuação é armazenado apenas com dígitos numéricos
def test_cliente_com_cpf_valido_guarda_so_numeros():
    cliente = Cliente(nome="Murilo", cpf="529.982.247-25")
    assert cliente.cpf == "52998224725"
    assert cliente.nome == "Murilo"


# Verifica se o CPF sem pontuação é aceito e mantido corretamente
def test_cliente_com_cpf_sem_pontuacao():
    assert Cliente(nome="Murilo", cpf="52998224725").cpf == "52998224725"


# Testa vários CPFs inválidos garantindo o lançamento de CpfInvalidoError
@pytest.mark.parametrize("cpf", ["111.111.111-11", "529.982.247-24", "123456", "5299822472A", ""])
def test_cliente_com_cpf_invalido_levanta_erro(cpf):
    with pytest.raises(CpfInvalidoError):
        Cliente(nome="Murilo", cpf=cpf)


# Verifica se CpfInvalidoError herda da exceção base BancoError
def test_cpf_invalido_e_um_banco_error():
    with pytest.raises(BancoError):
        Cliente(nome="Murilo", cpf="111.111.111-11")


# Verifica se o cliente não tem mais data de nascimento nem endereço
def test_cliente_nao_tem_mais_nascimento_nem_endereco():
    cliente = novo_cliente()
    assert not hasattr(cliente, "data_nascimento")
    assert not hasattr(cliente, "endereco")


# Verifica se um cliente novo começa sem contas, com saldo zerado e sem agência
def test_cliente_novo_nao_tem_contas_nem_agencia():
    cliente = novo_cliente()
    assert cliente.listar_contas() == []
    assert cliente.get_contas() == []
    assert cliente.saldo_total() == 0
    assert cliente.agencia is None


# Verifica se adicionar_conta estabelece a associação entre cliente e conta
def test_adicionar_conta_liga_os_dois_lados():
    cliente = novo_cliente()
    conta = ContaCorrente("1")
    cliente.adicionar_conta(conta)
    assert conta in cliente.contas
    assert conta.cliente is cliente


# Verifica se adicionar a mesma conta mais de uma vez não gera duplicidade
def test_adicionar_a_mesma_conta_duas_vezes_nao_duplica():
    cliente = novo_cliente()
    conta = ContaCorrente("1")
    cliente.adicionar_conta(conta)
    cliente.adicionar_conta(conta)
    assert len(cliente.contas) == 1


# Verifica se listar_contas retorna uma cópia protegida da lista interna do cliente
def test_listar_contas_devolve_copia():
    cliente = novo_cliente()
    cliente.adicionar_conta(ContaCorrente("1"))
    lista = cliente.listar_contas()
    lista.clear()
    assert len(cliente.contas) == 1


# Verifica se saldo_total soma os saldos de todas as contas do cliente
def test_saldo_total_soma_todas_as_contas():
    cliente = novo_cliente()
    cliente.adicionar_conta(ContaCorrente("1", saldo=100.0))
    cliente.adicionar_conta(ContaPoupanca("2", saldo=200.0))
    assert cliente.saldo_total() == pytest.approx(300.0)


# Verifica se saldo_total contabiliza saldos negativos (uso do cheque especial)
def test_saldo_total_considera_saldo_negativo():
    cliente = novo_cliente()
    cliente.adicionar_conta(ContaCorrente("1", saldo=-50.0))
    cliente.adicionar_conta(ContaPoupanca("2", saldo=200.0))
    assert cliente.saldo_total() == pytest.approx(150.0)


# Verifica se saldo_total reflete movimentações feitas diretamente nas contas
def test_saldo_total_acompanha_operacoes():
    cliente = novo_cliente()
    conta = ContaCorrente("1", saldo=100.0)
    cliente.adicionar_conta(conta)
    conta.depositar(50.0)
    assert cliente.saldo_total() == pytest.approx(150.0)


# Verifica se atualizar_cadastro troca nome, telefone e email (sem espaços sobrando) e mantém o CPF
def test_atualizar_cadastro_troca_nome_telefone_e_email():
    cliente = novo_cliente()
    cliente.atualizar_cadastro("  Alice Costa ", " 79988887777 ", " alice@email.com ")
    assert cliente.nome == "Alice Costa"
    assert cliente.telefone == "79988887777"
    assert cliente.email == "alice@email.com"
    assert cliente.cpf == "52998224725"


# Verifica se um nome vazio é recusado e os dados antigos continuam iguais
def test_atualizar_cadastro_recusa_nome_vazio_e_nao_muda_nada():
    cliente = novo_cliente()
    with pytest.raises(OperacaoInvalidaError):
        cliente.atualizar_cadastro("   ", "1", "a@a.com")
    assert cliente.nome == "Alice Barreto Costa"
    assert cliente.telefone == "79999123456"


# Verifica se remover_conta tira a conta da lista do cliente, devolve a conta e solta o titular
def test_remover_conta_tira_da_lista_e_solta_o_titular():
    cliente = novo_cliente()
    conta = ContaCorrente("1")
    outra = ContaPoupanca("2")
    cliente.adicionar_conta(conta)
    cliente.adicionar_conta(outra)
    removida = cliente.remover_conta(" 1 ")
    assert removida is conta
    assert cliente.contas == [outra]
    assert conta.cliente is None


# Verifica se remover uma conta que o cliente não tem levanta erro e não altera a lista
def test_remover_conta_inexistente_levanta_erro():
    cliente = novo_cliente()
    cliente.adicionar_conta(ContaCorrente("1"))
    with pytest.raises(OperacaoInvalidaError):
        cliente.remover_conta("99")
    assert len(cliente.contas) == 1


# Verifica se to_dict leva as contas junto, formata o CPF e não tem mais nascimento nem endereço
def test_to_dict_leva_as_contas_e_formata_o_cpf():
    cliente = novo_cliente()
    cliente.adicionar_conta(ContaPoupanca("2", saldo=20.0))
    dados = cliente.to_dict()
    assert list(dados) == ["nome", "cpf", "telefone", "email", "contas"]
    assert dados["nome"] == "Alice Barreto Costa"
    assert dados["cpf"] == "529.982.247-25"
    assert dados["telefone"] == "79999123456"
    assert dados["email"] == "abc@gmail.com"
    assert "data_nascimento" not in dados
    assert "endereco" not in dados
    assert len(dados["contas"]) == 1
    assert dados["contas"][0]["tipo"] == "ContaPoupanca"
    assert dados["contas"][0]["numero"] == "2"


# Verifica se from_dict reconstrói um cliente sem contas a partir de um dicionário
def test_from_dict_cria_o_cliente_sem_contas():
    cliente = Cliente.from_dict({"nome": "Bento", "cpf": "111.444.777-35", "email": "b@b.com"})
    assert isinstance(cliente, Cliente)
    assert cliente.nome == "Bento"
    assert cliente.cpf == "11144477735"
    assert cliente.email == "b@b.com"
    assert cliente.telefone == ""
    assert cliente.contas == []


# Verifica se from_dict lê as contas do JSON e liga cada uma ao seu titular
def test_from_dict_le_as_contas_e_liga_ao_cliente():
    dados = {
        "nome": "Fernanda", "cpf": "100.000.016-86", "telefone": "(51) 99505-9666",
        "email": "f@email.com",
        "contas": [
            {"tipo": "ContaCorrente", "numero": "10020-3", "saldo": 100.0, "agencia": "0001",
             "limiteChequeEspecial": 2000.0, "tarifaMensal": 29.9, "chavesPix": ["f@email.com"],
             "transacoes": [{"tipo": "DEPOSITO", "valor": 100.0, "data": "2026-09-23"}]},
            {"tipo": "ContaPoupanca", "numero": "10021-4", "saldo": 50.0, "agencia": "0001",
             "taxaRendimento": 0.006, "transacoes": []},
        ],
    }
    cliente = Cliente.from_dict(dados)
    assert cliente.cpf == "10000001686"
    assert [c.numero for c in cliente.contas] == ["10020-3", "10021-4"]
    assert all(conta.cliente is cliente for conta in cliente.contas)
    assert cliente.saldo_total() == pytest.approx(150.0)
    assert len(cliente.contas[0].transacoes) == 1


# Verifica se from_dict rejeita dicionários com CPF inválido
def test_from_dict_com_cpf_invalido_levanta_erro():
    with pytest.raises(CpfInvalidoError):
        Cliente.from_dict({"nome": "Bento", "cpf": "111.111.111-11"})


# Verifica se converter para dicionário e reconstruir o cliente preserva todos os dados
def test_to_dict_e_from_dict_sao_inversos():
    cliente = novo_cliente()
    conta = ContaCorrente("1", saldo=10.0)
    cliente.adicionar_conta(conta)
    conta.depositar(5.0)
    cliente.adicionar_conta(ContaPoupanca("2", saldo=20.0))
    copia = Cliente.from_dict(cliente.to_dict())
    assert copia.to_dict() == cliente.to_dict()
