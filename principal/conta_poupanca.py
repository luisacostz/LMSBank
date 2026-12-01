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


# Classe ContaPoupanca. O rendimento é aplicado manualmente e rende 1 mês por vez.
class ContaPoupanca(Conta):
    nome_json = "ContaPoupanca"

    # Método construtor: além dos dados da Conta, guarda a taxa de rendimento (taxa MENSAL).
    def __init__(self, numero: str, saldo: float = 0.0, cliente: Cliente = None,
                 agencia: Agencia = None, taxa_rendimento: float = TAXA_PADRAO) -> None:
        super().__init__(numero, saldo, cliente, agencia)
        self.taxa_rendimento = taxa_rendimento

    # Saldo disponível é o que a conta pode gastar agora (a poupança não tem cheque especial).
    def saldo_disponivel(self) -> float:
        return self.saldo

    # O tipo da conta é usado na exibição para o usuário.
    def tipo(self) -> str:
        return "poupanca"

    # Aplica 1 mês de rendimento (saldo * taxa) e registra um RENDIMENTO.
    # Se o saldo for zero, não rende nada e não registra transação.
    def aplicar_rendimento(self) -> float:
        ganho = round(self.saldo * self.taxa_rendimento, 2)
        if ganho <= 0:
            return 0.0
        self.saldo = round(self.saldo + ganho, 2)
        self.registrar_transacao(RENDIMENTO, ganho)
        return ganho

    # Calcula quanto a conta renderia em N meses (juros compostos) SEM alterar o saldo.
    def consultar_projecao_rendimento(self, meses: int) -> float:
        if isinstance(meses, bool) or not isinstance(meses, int) or meses < 1:
            raise ValorInvalidoError("Informe um número inteiro de meses maior que zero.")
        return round(self.saldo * ((1 + self.taxa_rendimento) ** meses - 1), 2)

    # Saca todo o saldo da poupança e registra um SAQUE. Sem saldo, lança erro.
    def resgate_total(self) -> float:
        if self.saldo <= 0:
            raise OperacaoInvalidaError("Não há saldo para resgatar.")
        valor = self.saldo
        self.saldo = 0.0
        self.registrar_transacao(SAQUE, valor)
        return valor

    # Conversão para o JSON. Adiciona a taxa de rendimento ao dicionário.
    def to_dict(self) -> dict:
        dados = super().to_dict()
        # Mantém as transações por último, como no arquivo do professor.
        transacoes = dados.pop("transacoes")
        dados["taxaRendimento"] = self.taxa_rendimento
        dados["transacoes"] = transacoes
        return dados

    # Cria uma conta poupança a partir de um dicionário. O cliente e a agência podem ser passados como argumentos.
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
