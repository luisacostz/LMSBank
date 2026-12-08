"""
Módulo: conta_poupanca.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Conta poupança. Possui taxa de rendimento mensal, projeção de ganhos e resgate total.
"""

from conta import Conta
from transacao import RENDIMENTO, SAQUE

TAXA_PADRAO = 0.005


# Classe ContaPoupanca
class ContaPoupanca(Conta):
    nome_json = "ContaPoupanca"

    # Método construtor da conta poupança
    def __init__(self, numero, saldo=0.0, cliente=None, agencia=None, taxa_rendimento=TAXA_PADRAO):
        super().__init__(numero, saldo, cliente, agencia)
        self.taxa_rendimento = taxa_rendimento

    # Método para sacar apenas até o limite do saldo disponível
    def sacar(self, valor):
        saldo_disponivel = self.saldo
        if not self.valor_valido(valor) or valor > saldo_disponivel:
            return False
        self.saldo = round(self.saldo - valor, 2)
        self.registrar_transacao(SAQUE, valor)
        return True

    # Método para devolver o saldo disponível para saque
    def saldo_disponivel(self):
        return self.saldo

    # Método para devolver o tipo da conta
    def tipo(self):
        return "poupanca"

    # Método para aplicar o rendimento de um mês sobre o saldo
    def aplicar_rendimento(self):
        ganho = round(self.saldo * self.taxa_rendimento, 2)
        if ganho <= 0:
            return
        self.saldo = round(self.saldo + ganho, 2)
        self.registrar_transacao(RENDIMENTO, ganho)

    # Método para calcular a projeção de rendimento em juros compostos por N meses
    def consultar_projecao_rendimento(self, meses):
        if isinstance(meses, bool) or not isinstance(meses, int) or meses < 1:
            return 0.0
        fator_do_periodo = (1 + self.taxa_rendimento) ** meses
        return round(self.saldo * (fator_do_periodo - 1), 2)

    # Método para resgatar todo o saldo da conta poupança
    def resgate_total(self):
        if self.saldo <= 0:
            return 0.0
        valor = self.saldo
        self.saldo = 0.0
        self.registrar_transacao(SAQUE, valor)
        return valor

    # Método para converter os dados da conta poupança para dicionário (JSON)
    def to_dict(self):
        dados = super().to_dict()
        transacoes = dados.pop("transacoes")
        dados["taxaRendimento"] = self.taxa_rendimento
        dados["transacoes"] = transacoes
        return dados

    # Método para criar uma conta poupança a partir de um dicionário do JSON
    @classmethod
    def from_dict(cls, dados, cliente=None, agencia=None):
        conta = cls(
            numero=dados["numero"],
            saldo=dados.get("saldo", 0.0),
            cliente=cliente,
            agencia=agencia,
            taxa_rendimento=dados.get("taxaRendimento", TAXA_PADRAO),
        )
        conta._carregar_transacoes(dados)
        return conta
