'''
Módulo: conta_poupanca.py
Descrição: Conta poupança. O rendimento é aplicado manualmente e rende 1 mês por vez.
'''

from __future__ import annotations
from typing import TYPE_CHECKING
from conta import Conta
from excecoes import OperacaoInvalidaError, ValorInvalidoError
from transacao import RENDIMENTO, SAQUE

if TYPE_CHECKING:
    from agencia import Agencia
    from cliente import Cliente

TAXA_PADRAO = 0.005  # 0,5% ao mês


class ContaPoupanca(Conta):
    nome_json = "ContaPoupanca"

    def __init__(self, numero: str, saldo: float = 0.0, cliente: Cliente = None,
                 agencia: Agencia = None, taxa_rendimento: float = TAXA_PADRAO) -> None:
        super().__init__(numero, saldo, cliente, agencia)
        self.taxa_rendimento = taxa_rendimento

    def saldo_disponivel(self) -> float:
        return self.saldo

    def tipo(self) -> str:
        return "poupanca"

    def aplicar_rendimento(self) -> float:
        ganho = round(self.saldo * self.taxa_rendimento, 2)
        if ganho <= 0:
            return 0.0
        self.saldo = round(self.saldo + ganho, 2)
        self.registrar_transacao(RENDIMENTO, ganho)
        return ganho

    def consultar_projecao_rendimento(self, meses: int) -> float:
        if isinstance(meses, bool) or not isinstance(meses, int) or meses < 1:
            raise ValorInvalidoError("Informe um número inteiro de meses maior que zero.")
        return round(self.saldo * ((1 + self.taxa_rendimento) ** meses - 1), 2)

    def resgate_total(self) -> float:
        if self.saldo <= 0:
            raise OperacaoInvalidaError("Não há saldo para resgatar.")
        valor = self.saldo
        self.saldo = 0.0
        self.registrar_transacao(SAQUE, valor)
        return valor

    def to_dict(self) -> dict:
        dados = super().to_dict()
        dados["taxaRendimento"] = self.taxa_rendimento
        return dados

    @classmethod
    def from_dict(cls, dados: dict, cliente: Cliente = None,
                  agencia: Agencia = None) -> ContaPoupanca:
        conta = cls(
            numero=dados["numero"],
            saldo=dados.get("saldo", 0.0),
            cliente=cliente,
            agencia=agencia,
            taxa_rendimento=dados.get("taxaRendimento", TAXA_PADRAO),
        )
        conta._carregar_transacoes(dados)
        return conta
