'''
Módulo: conta.py
Descrição: Classe Abstrata Conta. Guarda o que é comum a todas as contas e define o
fluxo das operações. O que muda de um tipo para outro (saldo disponível e tipo)
fica nas subclasses: ContaCorrente e ContaPoupanca.

Padrão de projeto: TEMPLATE METHOD. O saque define os passos (validar, conferir
saldo, debitar) e chama saldo_disponivel(), que cada subclasse implementa.
'''

from __future__ import annotations
import math
from abc import ABC, abstractmethod
from datetime import date
from typing import TYPE_CHECKING, List
from excecoes import OperacaoInvalidaError, SaldoInsuficienteError, ValorInvalidoError
from transacao import (DEPOSITO, PIX_ENVIADO, PIX_RECEBIDO, SAQUE, Transacao)

if TYPE_CHECKING:
    from agencia import Agencia
    from cliente import Cliente


class Conta(ABC):
    nome_json = ""

    def __init__(self, numero: str, saldo: float = 0.0,
                 cliente: Cliente = None, agencia: Agencia = None) -> None:
        self.numero = numero
        self.saldo = saldo
        self.cliente = cliente
        self.agencia = agencia
        self.transacoes: List[Transacao] = []

    def registrar_transacao(self, tipo: str, valor: float, data: date = None) -> Transacao:
        transacao = Transacao(tipo, valor, data)
        self.transacoes.append(transacao)
        return transacao

    def depositar(self, valor: float) -> None:
        self._creditar(valor)
        self.registrar_transacao(DEPOSITO, valor)

    def sacar(self, valor: float) -> None:
        self._debitar(valor)
        self.registrar_transacao(SAQUE, valor)

    def transferir(self, destino: Conta, valor: float) -> None:
        if destino is None or destino is self:
            raise OperacaoInvalidaError("Escolha uma conta de destino diferente da origem.")
        self._debitar(valor)
        destino._creditar(valor)
        self.registrar_transacao(PIX_ENVIADO, valor)
        destino.registrar_transacao(PIX_RECEBIDO, valor)

    def get_saldo(self) -> float:
        return self.saldo

    def consultar_saldo(self) -> float:
        return self.get_saldo()

    def _debitar(self, valor: float) -> None:
        self._validar_valor(valor)
        disponivel = self.saldo_disponivel()
        if valor > disponivel:
            raise SaldoInsuficienteError(
                f"Saldo insuficiente. Disponível: R$ {disponivel:.2f}."
            )
        self.saldo = round(self.saldo - valor, 2)

    def _creditar(self, valor: float) -> None:
        self._validar_valor(valor)
        self.saldo = round(self.saldo + valor, 2)

    @abstractmethod
    def saldo_disponivel(self) -> float:
        '''Quanto a conta pode gastar agora (a corrente soma o cheque especial).'''

    @abstractmethod
    def tipo(self) -> str:
        '''Nome do tipo para exibição: "corrente" ou "poupanca".'''

    def to_dict(self) -> dict:
        return {
            "tipo": self.nome_json,
            "numero": self.numero,
            "saldo": self.saldo,
            "agencia": getattr(self.agencia, "numero", None),
            "transacoes": [t.to_dict() for t in self.transacoes],
        }

    def _carregar_transacoes(self, dados: dict) -> None:
        self.transacoes = [Transacao.from_dict(t) for t in dados.get("transacoes", [])]

    @staticmethod
    def _validar_valor(valor) -> None:
        if (isinstance(valor, bool)
                or not isinstance(valor, (int, float))
                or not math.isfinite(valor)
                or valor <= 0):
            raise ValorInvalidoError("O valor deve ser um número positivo.")
