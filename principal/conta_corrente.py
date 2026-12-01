'''
Módulo: conta_corrente.py
Descrição: Conta corrente. Tem cheque especial, tarifa mensal, chaves Pix e extrato.
'''

from __future__ import annotations
from typing import TYPE_CHECKING, List
from conta import Conta
from excecoes import OperacaoInvalidaError, ValorInvalidoError
from transacao import PAGAMENTO, Transacao

if TYPE_CHECKING:
    from agencia import Agencia
    from cliente import Cliente

# Valores padrão de uma conta corrente nova: limite do cheque especial e tarifa mensal (em reais)
LIMITE_PADRAO = 500.0
TARIFA_PADRAO = 12.5


# Classe ContaCorrente.
class ContaCorrente(Conta):
    nome_json = "ContaCorrente"

    # Método construtor: além dos dados da Conta, guarda o limite de cheque especial,
    # a tarifa mensal e a lista de chaves Pix.
    def __init__(self, numero: str, saldo: float = 0.0, cliente: Cliente = None,
                 agencia: Agencia = None, limite_cheque_especial: float = LIMITE_PADRAO,
                 tarifa_mensal: float = TARIFA_PADRAO,
                 chaves_pix: List[str] = None) -> None:
        super().__init__(numero, saldo, cliente, agencia)
        self.limite_cheque_especial = limite_cheque_especial
        self.tarifa_mensal = tarifa_mensal
        self.chaves_pix = list(chaves_pix) if chaves_pix else []

    # Saldo disponível é o que a conta pode gastar agora (a corrente soma o cheque especial).
    # Ex.: saldo 100 e limite 500 = pode gastar 600.
    def saldo_disponivel(self) -> float:
        return self.saldo + self.limite_cheque_especial

    # O tipo da conta é usado na exibição para o usuário.
    def tipo(self) -> str:
        return "corrente"

    # Cobra a tarifa mensal do saldo e registra um PAGAMENTO.
    # Conta com tarifa zero é isenta: não cobra nem registra nada.
    def cobrar_tarifa_mensal(self) -> float:
        if self.tarifa_mensal <= 0:
            return 0.0
        self._debitar(self.tarifa_mensal)
        self.registrar_transacao(PAGAMENTO, self.tarifa_mensal)
        return self.tarifa_mensal

    # Devolve uma cópia da lista de transações (mexer na cópia não muda o extrato da conta).
    def emitir_extrato(self) -> List[Transacao]:
        return list(self.transacoes)

    # Cadastra uma chave Pix na conta. Recusa chave vazia ou repetida (sem diferenciar maiúsculas de minúsculas).
    def cadastrar_chave_pix(self, chave: str) -> None:
        chave = str(chave).strip()
        if not chave:
            raise ValorInvalidoError("Informe a chave Pix.")
        if chave.lower() in (c.lower() for c in self.chaves_pix):
            raise OperacaoInvalidaError("Essa chave Pix já está cadastrada nesta conta.")
        self.chaves_pix.append(chave)

    # Conversão para o JSON, com as chaves em camelCase como no arquivo do professor.
    def to_dict(self) -> dict:
        dados = super().to_dict()
        # Tira as transações e coloca de volta no fim, para manter a mesma ordem de chaves do arquivo do professor.
        transacoes = dados.pop("transacoes")
        dados["limiteChequeEspecial"] = self.limite_cheque_especial
        dados["tarifaMensal"] = self.tarifa_mensal
        dados["chavesPix"] = list(self.chaves_pix)
        dados["transacoes"] = transacoes
        return dados

    # Cria uma conta corrente a partir de um dicionário. O cliente e a agência podem ser passados como argumentos.
    @classmethod
    def from_dict(cls, dados: dict, cliente: Cliente = None,
                  agencia: Agencia = None) -> ContaCorrente:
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
