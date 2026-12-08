"""
Módulo: transacao.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Registro de uma movimentação da conta (tipo, valor, data e contraparte).
"""

from datetime import date

DEPOSITO = "DEPOSITO"
SAQUE = "SAQUE"
RENDIMENTO = "RENDIMENTO"
PIX_ENVIADO = "PIX_ENVIADO"
PIX_RECEBIDO = "PIX_RECEBIDO"
PAGAMENTO = "PAGAMENTO"
TRANSFERENCIA_ENVIADA = "TRANSFERENCIA_ENVIADA"
TRANSFERENCIA_RECEBIDA = "TRANSFERENCIA_RECEBIDA"

TIPOS_VALIDOS = (DEPOSITO, SAQUE, RENDIMENTO, PIX_ENVIADO, PIX_RECEBIDO, PAGAMENTO,
                 TRANSFERENCIA_ENVIADA, TRANSFERENCIA_RECEBIDA)

ENTRADAS = (DEPOSITO, RENDIMENTO, PIX_RECEBIDO, TRANSFERENCIA_RECEBIDA)

NOMES_TIPO = {
    DEPOSITO: "Depósito",
    SAQUE: "Saque",
    RENDIMENTO: "Rendimento",
    PIX_ENVIADO: "Pix enviado",
    PIX_RECEBIDO: "Pix recebido",
    PAGAMENTO: "Pagamento",
    TRANSFERENCIA_ENVIADA: "Transferência enviada",
    TRANSFERENCIA_RECEBIDA: "Transferência recebida",
}


# Classe Transacao
class Transacao:
    # Método construtor da transação
    def __init__(self, tipo, valor, data=None, contraparte=""):
        self.tipo = tipo
        self.valor = valor
        self.data = data or date.today()
        self.contraparte = contraparte

    # Método para verificar se a transação aumenta o saldo da conta
    def e_entrada(self):
        return self.tipo in ENTRADAS

    # Método para devolver o valor com sinal (+ entrada, - saída)
    def valor_com_sinal(self):
        if self.e_entrada():
            return self.valor
        return -self.valor

    # Método para devolver a descrição formatada da transação para o extrato
    def descricao(self):
        nome = NOMES_TIPO.get(self.tipo, self.tipo)
        if self.contraparte:
            return f"{nome} - {self.contraparte}"
        return nome

    # Método para converter a transação para dicionário (JSON)
    def to_dict(self):
        dados = {
            "tipo": self.tipo,
            "valor": self.valor,
            "data": self.data.isoformat(),
        }
        if self.contraparte:
            dados["contraparte"] = self.contraparte
        return dados

    # Método para criar uma transação a partir de um dicionário do JSON
    @staticmethod
    def from_dict(dados):
        return Transacao(
            tipo=dados["tipo"],
            valor=dados["valor"],
            data=date.fromisoformat(dados["data"]),
            contraparte=dados.get("contraparte", ""),
        )

    # Método para representar a transação em texto
    def __repr__(self):
        return f"Transacao({self.tipo}, {self.valor:.2f}, {self.data.isoformat()})"
