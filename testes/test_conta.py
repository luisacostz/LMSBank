"""
Módulo: test_conta.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Testes unitários de Conta, ContaCorrente e ContaPoupanca (operações e transações).
"""

import pytest
from conta import Conta
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca


# Função auxiliar para listar os tipos das transações registradas na conta
def tipos(conta):
    return [t.tipo for t in conta.transacoes]


# Função para testar se a classe abstrata Conta impede instanciação direta
def test_conta_abstrata_nao_pode_ser_instanciada():
    with pytest.raises(TypeError):
        Conta("1")


# Função para testar depósito válido e recusa de valor inválido
def test_depositar_registra_transacao_e_valor_invalido():
    conta = ContaCorrente("1")
    conta.depositar(150.0)
    assert conta.saldo == pytest.approx(150.0)
    assert tipos(conta) == ["DEPOSITO"]
    assert conta.transacoes[0].valor == pytest.approx(150.0)
    conta.depositar(-5)
    assert conta.saldo == pytest.approx(150.0)
    assert tipos(conta) == ["DEPOSITO"]


# Função para testar saque válido e registro de transação SAQUE
def test_sacar_registra_transacao():
    conta = ContaCorrente("1", saldo=100.0)
    assert conta.sacar(30.0) == True
    assert conta.saldo == pytest.approx(70.0)
    assert tipos(conta) == ["SAQUE"]


# Função para testar saque recusado sem alterar saldo ou extrato
def test_saque_recusado_nao_registra_transacao():
    conta = ContaPoupanca("2", saldo=10.0)
    assert conta.sacar(50.0) == False
    assert conta.saldo == pytest.approx(10.0)
    assert conta.transacoes == []


# Função para testar o limite do cheque especial na conta corrente
def test_corrente_usa_cheque_especial_ate_o_limite():
    conta = ContaCorrente("1", saldo=100.0)
    assert conta.sacar(600.0) == True
    assert conta.saldo == pytest.approx(-500.0)
    assert conta.sacar(0.01) == False
    assert conta.saldo == pytest.approx(-500.0)


# Função para testar que a conta poupança não usa cheque especial
def test_poupanca_nao_tem_cheque_especial():
    conta = ContaPoupanca("2", saldo=100.0)
    assert conta.sacar(100.01) == False
    assert conta.saldo == pytest.approx(100.0)


# Função para testar os métodos get_saldo e consultar_saldo
def test_get_saldo_e_consultar_saldo():
    conta = ContaCorrente("1", saldo=42.5)
    assert conta.get_saldo() == pytest.approx(42.5)
    assert conta.consultar_saldo() == pytest.approx(42.5)


# Função para testar transferência comum entre contas
def test_transferir_ok_registra_nas_duas_contas():
    origem = ContaCorrente("1", saldo=100.0)
    destino = ContaPoupanca("2", saldo=10.0)
    assert origem.transferir(destino, 60.0) == True
    assert origem.saldo == pytest.approx(40.0)
    assert destino.saldo == pytest.approx(70.0)
    assert tipos(origem) == ["TRANSFERENCIA_ENVIADA"]
    assert tipos(destino) == ["TRANSFERENCIA_RECEBIDA"]


# Função para testar transferência via Pix entre contas
def test_transferir_por_pix():
    origem = ContaCorrente("1", saldo=100.0)
    destino = ContaPoupanca("2")
    assert origem.transferir(destino, 60.0, pix=True) == True
    assert tipos(origem) == ["PIX_ENVIADO"]
    assert tipos(destino) == ["PIX_RECEBIDO"]


# Função para testar transferência recusada por falta de saldo
def test_transferir_sem_saldo_nao_mexe_no_destino():
    origem = ContaPoupanca("2", saldo=10.0)
    destino = ContaCorrente("1")
    assert origem.transferir(destino, 50.0) == False
    assert origem.saldo == pytest.approx(10.0)
    assert destino.saldo == pytest.approx(0.0)
    assert origem.transacoes == []
    assert destino.transacoes == []


# Função para testar recusa de transferência para a mesma conta ou destino vazio
def test_transferir_para_a_mesma_conta_e_recusado():
    conta = ContaCorrente("1", saldo=100.0)
    assert conta.transferir(conta, 10.0) == False
    assert conta.transferir(None, 10.0) == False
    assert conta.saldo == pytest.approx(100.0)
    assert conta.transacoes == []


# Função para testar a cobrança da tarifa mensal na conta corrente
def test_corrente_cobra_tarifa_mensal():
    conta = ContaCorrente("1", saldo=100.0, tarifa_mensal=29.9)
    conta.cobrar_tarifa_mensal()
    assert conta.saldo == pytest.approx(70.1)
    assert tipos(conta) == ["PAGAMENTO"]


# Função para testar isenção quando a tarifa mensal é zero
def test_tarifa_zero_nao_cobra_nem_registra():
    conta = ContaCorrente("1", saldo=100.0, tarifa_mensal=0.0)
    conta.cobrar_tarifa_mensal()
    assert conta.saldo == pytest.approx(100.0)
    assert conta.transacoes == []


# Função para testar recusa da tarifa quando não há saldo disponível
def test_tarifa_sem_saldo_disponivel_e_recusada():
    conta = ContaCorrente("1", saldo=-495.0, tarifa_mensal=10.0)
    conta.cobrar_tarifa_mensal()
    assert conta.saldo == pytest.approx(-495.0)
    assert conta.transacoes == []


# Função para testar a impressão do extrato no console
def test_emitir_extrato_imprime_as_transacoes(capsys):
    conta = ContaCorrente("1")
    conta.depositar(10.0)
    conta.sacar(5.0)
    conta.emitir_extrato()
    texto = capsys.readouterr().out
    assert "Depósito" in texto
    assert "Saque" in texto
    assert "Saldo atual: R$ 5,00" in texto


# Função para testar se o extrato mostra o saldo depois de cada operação
def test_emitir_extrato_mostra_saldo_depois_de_cada_operacao(capsys):
    conta = ContaCorrente("1")
    conta.depositar(100.0)
    conta.sacar(30.0)
    conta.emitir_extrato()
    texto = capsys.readouterr().out
    assert "Saldo: R$ 100,00" in texto
    assert "Saldo: R$ 70,00" in texto
    assert "Saldo atual: R$ 70,00" in texto


# Função para testar que o extrato do console existe só na conta corrente (diagrama do professor)
def test_extrato_do_console_so_existe_na_corrente():
    assert not hasattr(ContaPoupanca("1"), "emitir_extrato")


# Função para testar cadastro de chave Pix e recusa de chave repetida ou vazia
def test_cadastrar_chave_pix_recusa_repetida_e_vazia():
    conta = ContaCorrente("1")
    assert conta.cadastrar_chave_pix("abc@email.com") == True
    assert conta.cadastrar_chave_pix("ABC@email.com") == False
    assert conta.cadastrar_chave_pix("   ") == False
    assert conta.chaves_pix == ["abc@email.com"]


# Função para testar aplicação de rendimento mensal na poupança
def test_rendimento_de_um_mes_registra_transacao():
    conta = ContaPoupanca("2", saldo=1000.0)
    conta.aplicar_rendimento()
    assert conta.saldo == pytest.approx(1005.0)
    assert tipos(conta) == ["RENDIMENTO"]
    assert conta.transacoes[0].valor == pytest.approx(5.0)


# Função para testar rendimento usando taxa personalizada
def test_rendimento_com_taxa_propria():
    conta = ContaPoupanca("2", saldo=1000.0, taxa_rendimento=0.006)
    conta.aplicar_rendimento()
    assert conta.saldo == pytest.approx(1006.0)


# Função para testar que poupança zerada não aplica rendimento
def test_rendimento_sem_saldo_nao_registra():
    conta = ContaPoupanca("2")
    conta.aplicar_rendimento()
    assert conta.saldo == pytest.approx(0.0)
    assert conta.transacoes == []


# Função para testar projeção composta de rendimento sem alterar o saldo
def test_projecao_nao_altera_saldo_e_e_composta():
    conta = ContaPoupanca("2", saldo=1000.0)
    assert conta.consultar_projecao_rendimento(3) == pytest.approx(1000.0 * (1.005 ** 3 - 1), abs=0.01)
    assert conta.saldo == pytest.approx(1000.0)
    assert conta.transacoes == []


# Função para testar recusa de quantidade de meses inválida na projeção
@pytest.mark.parametrize("meses", [0, -1, 1.5, True, "3"])
def test_projecao_recusa_meses_invalidos(meses):
    conta = ContaPoupanca("2", saldo=100.0)
    assert conta.consultar_projecao_rendimento(meses) == 0.0


# Função para testar resgate total zerando o saldo da poupança
def test_resgate_total_zera_a_conta_e_registra_saque():
    conta = ContaPoupanca("2", saldo=250.0)
    assert conta.resgate_total() == pytest.approx(250.0)
    assert conta.saldo == pytest.approx(0.0)
    assert tipos(conta) == ["SAQUE"]


# Função para testar resgate total quando não há saldo na poupança
def test_resgate_total_sem_saldo_e_recusado():
    conta = ContaPoupanca("2")
    assert conta.resgate_total() == 0.0
    assert conta.saldo == pytest.approx(0.0)
    assert conta.transacoes == []
