'''
Arquivo: test_conta.py
Descrição: Testes de Conta, ContaCorrente e ContaPoupanca (operações e transações).
Rodar na raiz do projeto: python -m pytest
'''
import pytest

from conta import Conta
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from excecoes import (OperacaoInvalidaError, SaldoInsuficienteError, ValorInvalidoError)


def tipos(conta):
    return [t.tipo for t in conta.transacoes]


# Verifica se a classe abstrata Conta não pode ser instanciada diretamente
def test_conta_abstrata_nao_pode_ser_instanciada():
    with pytest.raises(TypeError):
        Conta("1")


# Verifica se o depósito soma ao saldo, registra um DEPOSITO e recusa valor inválido sem registrar nada
def test_depositar_registra_transacao_e_valor_invalido():
    conta = ContaCorrente("1")
    conta.depositar(150.0)
    assert conta.saldo == pytest.approx(150.0)
    assert tipos(conta) == ["DEPOSITO"]
    assert conta.transacoes[0].valor == pytest.approx(150.0)
    with pytest.raises(ValorInvalidoError):
        conta.depositar(-5)
    assert tipos(conta) == ["DEPOSITO"]


# Verifica se o saque subtrai do saldo e registra um SAQUE
def test_sacar_registra_transacao():
    conta = ContaCorrente("1", saldo=100.0)
    conta.sacar(30.0)
    assert conta.saldo == pytest.approx(70.0)
    assert tipos(conta) == ["SAQUE"]


# Verifica se um saque recusado por falta de saldo não registra transação
def test_saque_recusado_nao_registra_transacao():
    conta = ContaPoupanca("2", saldo=10.0)
    with pytest.raises(SaldoInsuficienteError):
        conta.sacar(50.0)
    assert conta.transacoes == []


# Verifica se a conta corrente pode ficar negativa até o limite do cheque especial, e não além dele
def test_corrente_usa_cheque_especial_ate_o_limite():
    conta = ContaCorrente("1", saldo=100.0)
    conta.sacar(600.0)
    assert conta.saldo == pytest.approx(-500.0)
    with pytest.raises(SaldoInsuficienteError):
        conta.sacar(0.01)


# Verifica se a poupança não deixa sacar mais do que o saldo
def test_poupanca_nao_tem_cheque_especial():
    conta = ContaPoupanca("2", saldo=100.0)
    with pytest.raises(SaldoInsuficienteError):
        conta.sacar(100.01)


# Verifica se get_saldo() e consultar_saldo() devolvem o mesmo saldo
def test_get_saldo_e_consultar_saldo():
    conta = ContaCorrente("1", saldo=42.5)
    assert conta.get_saldo() == pytest.approx(42.5)
    assert conta.consultar_saldo() == pytest.approx(42.5)


# Verifica se a transferência move o dinheiro e registra PIX_ENVIADO na origem e PIX_RECEBIDO no destino
def test_transferir_ok_registra_pix_nas_duas_contas():
    origem = ContaCorrente("1", saldo=100.0)
    destino = ContaPoupanca("2", saldo=10.0)
    origem.transferir(destino, 60.0)
    assert origem.saldo == pytest.approx(40.0)
    assert destino.saldo == pytest.approx(70.0)
    assert tipos(origem) == ["PIX_ENVIADO"]
    assert tipos(destino) == ["PIX_RECEBIDO"]


# Verifica se uma transferência sem saldo não altera o destino nem registra transações
def test_transferir_sem_saldo_nao_mexe_no_destino():
    origem = ContaPoupanca("2", saldo=10.0)
    destino = ContaCorrente("1")
    with pytest.raises(SaldoInsuficienteError):
        origem.transferir(destino, 50.0)
    assert destino.saldo == pytest.approx(0.0)
    assert origem.transacoes == []
    assert destino.transacoes == []


# Verifica se transferir para a própria conta (ou para nenhuma) é recusado
def test_transferir_para_a_mesma_conta_e_recusado():
    conta = ContaCorrente("1", saldo=100.0)
    with pytest.raises(OperacaoInvalidaError):
        conta.transferir(conta, 10.0)
    with pytest.raises(OperacaoInvalidaError):
        conta.transferir(None, 10.0)


# Verifica se a tarifa mensal é descontada do saldo e registrada como PAGAMENTO
def test_corrente_cobra_tarifa_mensal():
    conta = ContaCorrente("1", saldo=100.0, tarifa_mensal=29.9)
    assert conta.cobrar_tarifa_mensal() == pytest.approx(29.9)
    assert conta.saldo == pytest.approx(70.1)
    assert tipos(conta) == ["PAGAMENTO"]


# Verifica se a conta com tarifa zero é isenta: não cobra nem registra transação
def test_tarifa_zero_nao_cobra_nem_registra():
    conta = ContaCorrente("1", saldo=100.0, tarifa_mensal=0.0)
    assert conta.cobrar_tarifa_mensal() == 0.0
    assert conta.saldo == pytest.approx(100.0)
    assert conta.transacoes == []


# Verifica se a tarifa é recusada quando a conta não tem saldo disponível para pagá-la
def test_tarifa_sem_saldo_disponivel_e_recusada():
    conta = ContaCorrente("1", saldo=-495.0, tarifa_mensal=10.0)
    with pytest.raises(SaldoInsuficienteError):
        conta.cobrar_tarifa_mensal()
    assert conta.transacoes == []


# Verifica se emitir_extrato devolve uma cópia protegida da lista de transações
def test_emitir_extrato_devolve_copia_da_lista():
    conta = ContaCorrente("1")
    conta.depositar(10.0)
    conta.sacar(5.0)
    extrato = conta.emitir_extrato()
    assert [t.tipo for t in extrato] == ["DEPOSITO", "SAQUE"]
    extrato.clear()
    assert len(conta.transacoes) == 2


# Verifica se a chave Pix repetida (mesmo com outras maiúsculas) e a chave vazia são recusadas
def test_cadastrar_chave_pix_recusa_repetida_e_vazia():
    conta = ContaCorrente("1")
    conta.cadastrar_chave_pix("abc@email.com")
    assert conta.chaves_pix == ["abc@email.com"]
    with pytest.raises(OperacaoInvalidaError):
        conta.cadastrar_chave_pix("ABC@email.com")
    with pytest.raises(ValorInvalidoError):
        conta.cadastrar_chave_pix("   ")
    assert conta.chaves_pix == ["abc@email.com"]


# Verifica se o rendimento de 1 mês é somado ao saldo e registrado como RENDIMENTO
def test_rendimento_de_um_mes_registra_transacao():
    conta = ContaPoupanca("2", saldo=1000.0)
    assert conta.aplicar_rendimento() == pytest.approx(5.0)
    assert conta.saldo == pytest.approx(1005.0)
    assert tipos(conta) == ["RENDIMENTO"]
    assert conta.transacoes[0].valor == pytest.approx(5.0)


# Verifica se o rendimento usa a taxa própria da conta
def test_rendimento_com_taxa_propria():
    conta = ContaPoupanca("2", saldo=1000.0, taxa_rendimento=0.006)
    assert conta.aplicar_rendimento() == pytest.approx(6.0)


# Verifica se uma poupança sem saldo não rende nem registra transação
def test_rendimento_sem_saldo_nao_registra():
    conta = ContaPoupanca("2")
    assert conta.aplicar_rendimento() == 0.0
    assert conta.transacoes == []


# Verifica se a projeção usa juros compostos e não altera o saldo nem o extrato
def test_projecao_nao_altera_saldo_e_e_composta():
    conta = ContaPoupanca("2", saldo=1000.0)
    assert conta.consultar_projecao_rendimento(3) == pytest.approx(1000.0 * (1.005 ** 3 - 1), abs=0.01)
    assert conta.saldo == pytest.approx(1000.0)
    assert conta.transacoes == []


# Verifica se a projeção recusa meses zero, negativos, decimais, booleanos e texto
@pytest.mark.parametrize("meses", [0, -1, 1.5, True, "3"])
def test_projecao_recusa_meses_invalidos(meses):
    with pytest.raises(ValorInvalidoError):
        ContaPoupanca("2", saldo=100.0).consultar_projecao_rendimento(meses)


# Verifica se o resgate total zera a poupança, devolve o valor e registra um SAQUE
def test_resgate_total_zera_a_conta_e_registra_saque():
    conta = ContaPoupanca("2", saldo=250.0)
    assert conta.resgate_total() == pytest.approx(250.0)
    assert conta.saldo == pytest.approx(0.0)
    assert tipos(conta) == ["SAQUE"]


# Verifica se o resgate total de uma poupança sem saldo é recusado
def test_resgate_total_sem_saldo_e_recusado():
    conta = ContaPoupanca("2")
    with pytest.raises(OperacaoInvalidaError):
        conta.resgate_total()
