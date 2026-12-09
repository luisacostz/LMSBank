"""
Módulo: conta.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Classe abstrata Conta. Guarda o que é comum a todas as contas (número, saldo,
titular, agência e transações). O que muda de um tipo para outro fica nas subclasses.
"""

import math
from abc import ABC, abstractmethod
from transacao import (DEPOSITO, PIX_ENVIADO, PIX_RECEBIDO, TRANSFERENCIA_ENVIADA,
                       TRANSFERENCIA_RECEBIDA, Transacao)


# Função para formatar um valor no padrão brasileiro (ex: 1234.5 -> R$ 1234,50)
def formatar_moeda(valor):
    return f"R$ {valor:.2f}".replace(".", ",")


# Classe abstrata Conta
class Conta(ABC):
    nome_json = ""

    # Método construtor da conta
    def __init__(self, numero, saldo=0.0, cliente=None, agencia=None):
        self.numero = numero
        self.saldo = saldo
        self.cliente = cliente
        self.agencia = agencia
        self.transacoes = []
        # Conta encerrada não é apagada: só deixa de estar ativa
        self.ativa = True
        self.data_encerramento = None

    # Método para registrar uma transação no histórico da conta
    def registrar_transacao(self, tipo, valor, data=None, contraparte=""):
        transacao = Transacao(tipo, valor, data, contraparte)
        self.transacoes.append(transacao)
        return transacao

    # Método para depositar um valor na conta
    def depositar(self, valor):
        if not self.valor_valido(valor):
            return
        self._creditar(valor)
        self.registrar_transacao(DEPOSITO, valor)

    # Método abstrato para sacar da conta (implementado nas subclasses)
    @abstractmethod
    def sacar(self, valor):
        pass

    # Método para transferir valor entre contas (Pix ou transferência comum)
    def transferir(self, destino, valor, pix=False):
        if destino is None or destino is self:
            return False
        if not self.sacar(valor):
            return False

        tipo_enviado = TRANSFERENCIA_ENVIADA
        tipo_recebido = TRANSFERENCIA_RECEBIDA
        if pix:
            tipo_enviado = PIX_ENVIADO
            tipo_recebido = PIX_RECEBIDO

        # Troca o tipo do saque registrado para transferência e salva o destinatário
        envio = self.transacoes[-1]
        envio.tipo = tipo_enviado
        envio.contraparte = destino.nome_titular()

        destino._creditar(valor)
        destino.registrar_transacao(tipo_recebido, valor, contraparte=self.nome_titular())
        return True

    # Método para devolver o saldo atual da conta
    def get_saldo(self):
        return self.saldo

    # Método para consultar o saldo da conta
    def consultar_saldo(self):
        return self.get_saldo()

    # Método para devolver o nome do titular da conta
    def nome_titular(self):
        if self.cliente is None:
            return ""
        return self.cliente.nome

    # Método para calcular o saldo da conta após cada transação na ordem do extrato
    def saldos_apos_transacoes(self):
        saldos = []
        saldo = self.saldo
        for transacao in reversed(self.transacoes):
            saldos.append(saldo)
            saldo = round(saldo - transacao.valor_com_sinal(), 2)
        saldos.reverse()
        return saldos

    # Método auxiliar para somar um valor ao saldo
    def _creditar(self, valor):
        self.saldo = round(self.saldo + valor, 2)

    # Método abstrato para devolver o saldo disponível para gasto
    @abstractmethod
    def saldo_disponivel(self):
        pass

    # Método abstrato para devolver o tipo da conta para exibição
    @abstractmethod
    def tipo(self):
        pass

    # Método para converter os dados da conta para dicionário (JSON)
    def to_dict(self):
        return {
            "tipo": self.nome_json,
            "numero": self.numero,
            "saldo": self.saldo,
            "agencia": getattr(self.agencia, "numero", None),
            "ativa": self.ativa,
            "data_encerramento": self.data_encerramento,
            "transacoes": [t.to_dict() for t in self.transacoes],
        }

    # Método auxiliar para carregar as transações de um dicionário do JSON
    def _carregar_transacoes(self, dados):
        self.transacoes = [Transacao.from_dict(t) for t in dados.get("transacoes", [])]
        # JSON antigo não tem esses campos, então a conta é considerada ativa
        self.ativa = dados.get("ativa", True)
        self.data_encerramento = dados.get("data_encerramento")

    # Método para verificar se o valor informado é um número positivo válido
    @staticmethod
    def valor_valido(valor):
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            return False
        if not math.isfinite(valor):
            return False
        return valor > 0
