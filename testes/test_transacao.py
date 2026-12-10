'''
Arquivo: test_transacao.py
Descrição: Testes da classe Transacao.
Rodar na raiz do projeto: python -m pytest
'''
from datetime import date

import pytest

from transacao import ENTRADAS, TIPOS_VALIDOS, Transacao


# Verifica se a transação guarda tipo, valor e a data informada
def test_cria_transacao_com_data_informada():
    t = Transacao("DEPOSITO", 100.0, date(2026, 9, 4))
    assert t.tipo == "DEPOSITO"
    assert t.valor == pytest.approx(100.0)
    assert t.data == date(2026, 9, 4)


# Verifica se, sem data informada, a transação usa a data de hoje
def test_data_padrao_e_hoje():
    assert Transacao("SAQUE", 10.0).data == date.today()


# Verifica se os oito tipos de transação existentes são aceitos
def test_aceita_os_oito_tipos():
    assert set(TIPOS_VALIDOS) == {
        "DEPOSITO", "SAQUE", "RENDIMENTO", "PIX_ENVIADO", "PIX_RECEBIDO", "PAGAMENTO",
        "TRANSFERENCIA_ENVIADA", "TRANSFERENCIA_RECEBIDA",
    }
    for tipo in TIPOS_VALIDOS:
        assert Transacao(tipo, 1.0).tipo == tipo


# Verifica quais tipos aumentam o saldo (entradas) e quais diminuem (saídas)
def test_e_entrada_separa_entradas_e_saidas():
    assert set(ENTRADAS) == {"DEPOSITO", "RENDIMENTO", "PIX_RECEBIDO", "TRANSFERENCIA_RECEBIDA"}
    for tipo in TIPOS_VALIDOS:
        assert Transacao(tipo, 1.0).e_entrada() == (tipo in ENTRADAS)


# Verifica se o valor com sinal é positivo na entrada e negativo na saída
def test_valor_com_sinal():
    assert Transacao("DEPOSITO", 50.0).valor_com_sinal() == pytest.approx(50.0)
    assert Transacao("SAQUE", 50.0).valor_com_sinal() == pytest.approx(-50.0)
    assert Transacao("PIX_ENVIADO", 20.0).valor_com_sinal() == pytest.approx(-20.0)
    assert Transacao("TRANSFERENCIA_RECEBIDA", 20.0).valor_com_sinal() == pytest.approx(20.0)


# Verifica se a descrição usa o nome do tipo e, quando há, o nome da contraparte
def test_descricao_com_e_sem_contraparte():
    assert Transacao("DEPOSITO", 10.0).descricao() == "Depósito"
    assert Transacao("PIX_ENVIADO", 10.0, contraparte="Bento").descricao() == "Pix enviado - Bento"
    assert Transacao("TRANSFERENCIA_RECEBIDA", 10.0, contraparte="Alice").descricao() == "Transferência recebida - Alice"


# Verifica se a transação não valida o valor: quem valida é a conta, antes de registrar
def test_transacao_nao_valida_valor_nem_tipo():
    assert Transacao("DEPOSITO", 0).valor == 0
    assert Transacao("TED", 10.0).tipo == "TED"


# Verifica se o to_dict grava a data como texto AAAA-MM-DD
def test_to_dict_usa_data_em_texto():
    t = Transacao("PAGAMENTO", 29.9, date(2026, 9, 4))
    assert t.to_dict() == {"tipo": "PAGAMENTO", "valor": 29.9, "data": "2026-09-04"}


# Verifica se o to_dict só inclui a contraparte quando ela existe
def test_to_dict_guarda_contraparte():
    t = Transacao("PIX_ENVIADO", 15.0, date(2026, 9, 4), "Bento")
    assert t.to_dict() == {"tipo": "PIX_ENVIADO", "valor": 15.0, "data": "2026-09-04", "contraparte": "Bento"}


# Verifica se from_dict reconstrói a transação e o to_dict devolve o mesmo dicionário
def test_from_dict_e_inverso_do_to_dict():
    dados = {"tipo": "PIX_RECEBIDO", "valor": 1359.11, "data": "2026-10-19"}
    t = Transacao.from_dict(dados)
    assert t.data == date(2026, 10, 19)
    assert t.to_dict() == dados


# Verifica se from_dict também recupera a contraparte
def test_from_dict_com_contraparte():
    dados = {"tipo": "TRANSFERENCIA_ENVIADA", "valor": 80.0, "data": "2026-11-02", "contraparte": "Alice"}
    t = Transacao.from_dict(dados)
    assert t.contraparte == "Alice"
    assert t.to_dict() == dados
