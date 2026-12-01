'''
Módulo: transacao.py
Descrição: Registro de uma movimentação da conta (tipo, valor e data).
'''

from __future__ import annotations
import math
from datetime import date
from excecoes import OperacaoInvalidaError, ValorInvalidoError

# Tipos de transação aceitos (os mesmos nomes que aparecem no JSON do professor)
DEPOSITO = "DEPOSITO"
SAQUE = "SAQUE"
RENDIMENTO = "RENDIMENTO"
PIX_ENVIADO = "PIX_ENVIADO"
PIX_RECEBIDO = "PIX_RECEBIDO"
PAGAMENTO = "PAGAMENTO"

# Tupla usada para conferir se o tipo informado é válido
TIPOS_VALIDOS = (DEPOSITO, SAQUE, RENDIMENTO, PIX_ENVIADO, PIX_RECEBIDO, PAGAMENTO)


# Classe que representa uma movimentação da conta: tipo, valor e data
class Transacao:
    # Método construtor: valida o tipo e o valor. Se a data não for informada, usa a data de hoje
    def __init__(self, tipo: str, valor: float, data: date = None) -> None:
        if tipo not in TIPOS_VALIDOS:
            raise OperacaoInvalidaError(f'Tipo de transação "{tipo}" inválido.')
        if (isinstance(valor, bool)
                or not isinstance(valor, (int, float))
                or not math.isfinite(valor)
                or valor <= 0):
            raise ValorInvalidoError("O valor da transação deve ser um número positivo.")
        self.tipo = tipo
        self.valor = valor
        self.data = data or date.today()

    # Converte a transação em dicionário para gravar no JSON (a data vira texto AAAA-MM-DD)
    def to_dict(self) -> dict:
        return {
            "tipo": self.tipo,
            "valor": self.valor,
            "data": self.data.isoformat(),
        }

    # Recria a transação a partir de um dicionário lido do JSON
    @staticmethod
    def from_dict(dados: dict) -> Transacao:
        return Transacao(
            tipo=dados["tipo"],
            valor=dados["valor"],
            data=date.fromisoformat(dados["data"]),
        )

    # Texto usado para mostrar a transação no console e nos testes
    def __repr__(self) -> str:
        return f"Transacao({self.tipo}, {self.valor:.2f}, {self.data.isoformat()})"
