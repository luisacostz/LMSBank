"""
Módulo: conta_corrente.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Conta corrente. Possui limite de cheque especial, tarifa mensal, chaves Pix e extrato.
"""

from conta import Conta, formatar_moeda
from transacao import PAGAMENTO, SAQUE

LIMITE_PADRAO = 500.0
TARIFA_PADRAO = 12.5


# Classe ContaCorrente
class ContaCorrente(Conta):
    nome_json = "ContaCorrente"

    # Método construtor da conta corrente
    def __init__(self, numero, saldo=0.0, cliente=None, agencia=None,
                 limite_cheque_especial=LIMITE_PADRAO, tarifa_mensal=TARIFA_PADRAO,
                 chaves_pix=None):
        super().__init__(numero, saldo, cliente, agencia)
        self.limite_cheque_especial = limite_cheque_especial
        self.tarifa_mensal = tarifa_mensal
        self.chaves_pix = list(chaves_pix) if chaves_pix else []

    # Método para sacar usando o saldo mais o limite do cheque especial
    def sacar(self, valor):
        saldo_disponivel = self.saldo + self.limite_cheque_especial
        if not self.valor_valido(valor) or valor > saldo_disponivel:
            return False
        self.saldo = round(self.saldo - valor, 2)
        self.registrar_transacao(SAQUE, valor)
        return True

    # Método para devolver o total disponível para saque (saldo + cheque especial)
    def saldo_disponivel(self):
        return self.saldo + self.limite_cheque_especial

    # Método para devolver o tipo da conta
    def tipo(self):
        return "corrente"

    # Método para cobrar a tarifa mensal da conta
    def cobrar_tarifa_mensal(self):
        if self.tarifa_mensal <= 0:
            return
        saldo_disponivel = self.saldo + self.limite_cheque_especial
        if self.tarifa_mensal > saldo_disponivel:
            return
        self.saldo = round(self.saldo - self.tarifa_mensal, 2)
        self.registrar_transacao(PAGAMENTO, self.tarifa_mensal)

    # Método para exibir o extrato da conta no console com sinal e saldo após cada operação
    def emitir_extrato(self):
        print(f"\n--- EXTRATO DA CONTA {self.numero} ---")
        if not self.transacoes:
            print("Nenhuma transação registrada.")
        saldos = self.saldos_apos_transacoes()
        for transacao, saldo_depois in zip(self.transacoes, saldos):
            data = transacao.data.strftime("%d/%m/%Y")
            sinal = "+" if transacao.e_entrada() else "-"
            valor = formatar_moeda(transacao.valor)
            print(f"{data} | {transacao.descricao()} | {sinal} {valor} | Saldo: {formatar_moeda(saldo_depois)}")
        print(f"Saldo atual: {formatar_moeda(self.saldo)}")

    # Método para cadastrar uma nova chave Pix na conta
    def cadastrar_chave_pix(self, chave):
        chave = str(chave).strip()
        if not chave:
            return False
        chaves_minusculas = [c.lower() for c in self.chaves_pix]
        if chave.lower() in chaves_minusculas:
            return False
        self.chaves_pix.append(chave)
        return True

    # Método para converter os dados da conta corrente para dicionário (JSON)
    def to_dict(self):
        dados = super().to_dict()
        transacoes = dados.pop("transacoes")
        dados["limiteChequeEspecial"] = self.limite_cheque_especial
        dados["tarifaMensal"] = self.tarifa_mensal
        dados["chavesPix"] = list(self.chaves_pix)
        dados["transacoes"] = transacoes
        return dados

    # Método para criar uma conta corrente a partir de um dicionário do JSON
    @classmethod
    def from_dict(cls, dados, cliente=None, agencia=None):
        conta = cls(
            numero=dados["numero"],
            saldo=dados.get("saldo", 0.0),
            cliente=cliente,
            agencia=agencia,
            limite_cheque_especial=dados.get("limiteChequeEspecial", LIMITE_PADRAO),
            tarifa_mensal=dados.get("tarifaMensal", TARIFA_PADRAO),
            chaves_pix=dados.get("chavesPix", []),
        )
        conta._carregar_transacoes(dados)
        return conta
