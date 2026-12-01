'''
Arquivo: test_transacao.py
Descrição: Testes da classe Transacao.
Rodar na raiz do projeto: python -m pytest
'''
from datetime import date

import pytest

from excecoes import OperacaoInvalidaError, ValorInvalidoError
from transacao import TIPOS_VALIDOS, Transacao


# Verifica se a transação guarda tipo, valor e a data informada
def test_cria_transacao_com_data_informada():
    t = Transacao("DEPOSITO", 100.0, date(2026, 9, 4))
    assert t.tipo == "DEPOSITO"
    assert t.valor == pytest.approx(100.0)
    assert t.data == date(2026, 9, 4)


# Verifica se, sem data informada, a transação usa a data de hoje
def test_data_padrao_e_hoje():
    assert Transacao("SAQUE", 10.0).data == date.today()


# Verifica se os seis tipos de transação combinados são aceitos
def test_aceita_os_seis_tipos():
    assert set(TIPOS_VALIDOS) == {
        "DEPOSITO", "SAQUE", "RENDIMENTO", "PIX_ENVIADO", "PIX_RECEBIDO", "PAGAMENTO"
    }
    for tipo in TIPOS_VALIDOS:
        assert Transacao(tipo, 1.0).tipo == tipo


# Verifica se um tipo de transação desconhecido é recusado
def test_recusa_tipo_invalido():
    with pytest.raises(OperacaoInvalidaError):
        Transacao("TED", 10.0)


# Verifica se valores zero, negativos, NaN, infinito, booleano e texto são recusados
@pytest.mark.parametrize("valor", [0, -5, float("nan"), float("inf"), True, "10"])
def test_recusa_valor_invalido(valor):
    with pytest.raises(ValorInvalidoError):
        Transacao("DEPOSITO", valor)


# Verifica se o to_dict grava a data como texto AAAA-MM-DD
def test_to_dict_usa_data_em_texto():
    t = Transacao("PAGAMENTO", 29.9, date(2026, 9, 4))
    assert t.to_dict() == {"tipo": "PAGAMENTO", "valor": 29.9, "data": "2026-09-04"}


# Verifica se from_dict reconstrói a transação e o to_dict devolve o mesmo dicionário
def test_from_dict_e_inverso_do_to_dict():
    dados = {"tipo": "PIX_RECEBIDO", "valor": 1359.11, "data": "2026-10-19"}
    t = Transacao.from_dict(dados)
    assert t.data == date(2026, 10, 19)
    assert t.to_dict() == dados
