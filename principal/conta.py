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


# Classe abstrata Conta. Define o que é comum a todas as contas e o fluxo das operações.
class Conta(ABC):
    # Nome do tipo usado no JSON ("ContaCorrente" ou "ContaPoupanca"). Cada subclasse define o seu.
    nome_json = ""

    # Método construtor: guarda número, saldo, titular, agência e a lista de transações
    def __init__(self, numero: str, saldo: float = 0.0,
                 cliente: Cliente = None, agencia: Agencia = None) -> None:
        self.numero = numero
        self.saldo = saldo
        self.cliente = cliente
        self.agencia = agencia
        # Histórico de movimentações da conta (é o que aparece no extrato)
        self.transacoes: List[Transacao] = []

    # Cria uma Transacao e guarda no histórico da conta
    def registrar_transacao(self, tipo: str, valor: float, data: date = None) -> Transacao:
        transacao = Transacao(tipo, valor, data)
        self.transacoes.append(transacao)
        return transacao

    # Depositar pede validar o valor, somar ao saldo e registrar um DEPOSITO.
    def depositar(self, valor: float) -> None:
        self._creditar(valor)
        self.registrar_transacao(DEPOSITO, valor)

    # Sacar pede validar o valor, conferir o saldo disponível, subtrair do saldo e registrar um SAQUE.
    def sacar(self, valor: float) -> None:
        self._debitar(valor)
        self.registrar_transacao(SAQUE, valor)

    # Transferir tira da conta origem e coloca na conta destino.
    # Registra PIX_ENVIADO na origem e PIX_RECEBIDO no destino (não registra saque nem depósito).
    def transferir(self, destino: Conta, valor: float) -> None:
        if destino is None or destino is self:
            raise OperacaoInvalidaError("Escolha uma conta de destino diferente da origem.")
        # Se o débito falhar, a exceção sobe e o destino NÃO recebe nada.
        self._debitar(valor)
        destino._creditar(valor)
        self.registrar_transacao(PIX_ENVIADO, valor)
        destino.registrar_transacao(PIX_RECEBIDO, valor)

    # Devolve o saldo atual da conta (não precisa de validação).
    def get_saldo(self) -> float:
        return self.saldo

    # Mantido por compatibilidade com o console e o Flask: faz o mesmo que get_saldo().
    def consultar_saldo(self) -> float:
        return self.get_saldo()

    # Passo comum do saque e da transferência: valida o valor, confere o saldo disponível
    # (que cada subclasse define) e subtrai do saldo. Não registra transação.
    def _debitar(self, valor: float) -> None:
        self._validar_valor(valor)
        disponivel = self.saldo_disponivel()
        if valor > disponivel:
            raise SaldoInsuficienteError(
                f"Saldo insuficiente. Disponível: R$ {disponivel:.2f}."
            )
        # Arredonda para 2 casas para não gravar valores como 0.30000000000000004
        self.saldo = round(self.saldo - valor, 2)

    # Passo comum do depósito e do recebimento de transferência: valida o valor e soma ao saldo.
    # Não registra transação.
    def _creditar(self, valor: float) -> None:
        self._validar_valor(valor)
        self.saldo = round(self.saldo + valor, 2)

    # O que muda de uma conta para outra fica nas subclasses (ContaCorrente e ContaPoupanca).
    # Saldo disponível é o que a conta pode gastar agora (a corrente soma o cheque especial).
    @abstractmethod
    def saldo_disponivel(self) -> float:
        '''Quanto a conta pode gastar agora (a corrente soma o cheque especial).'''

    # O tipo da conta é usado na exibição para o usuário (o nome do JSON fica em nome_json).
    @abstractmethod
    def tipo(self) -> str:
        '''Nome do tipo para exibição: "corrente" ou "poupanca".'''

    # Conversão para o JSON. A conta não guarda mais o CPF do titular (quem guarda a conta é o cliente),
    # só o número da agência e a lista de transações.
    def to_dict(self) -> dict:
        return {
            "tipo": self.nome_json,
            "numero": self.numero,
            "saldo": self.saldo,
            "agencia": getattr(self.agencia, "numero", None),
            "transacoes": [t.to_dict() for t in self.transacoes],
        }

    # Lê a lista de transações do dicionário do JSON (usado pelo from_dict das subclasses).
    def _carregar_transacoes(self, dados: dict) -> None:
        self.transacoes = [Transacao.from_dict(t) for t in dados.get("transacoes", [])]

    # Validar valor de depósito, saque ou transferência. Lança ValorInvalidoError se inválido.
    # O valor deve ser um número positivo (não zero, não negativo, não infinito, não NaN, não booleano).
    @staticmethod
    def _validar_valor(valor) -> None:
        if (isinstance(valor, bool)
                or not isinstance(valor, (int, float))
                or not math.isfinite(valor)
                or valor <= 0):
            raise ValorInvalidoError("O valor deve ser um número positivo.")
