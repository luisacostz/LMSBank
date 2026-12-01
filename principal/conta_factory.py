'''
Módulo: conta_factory.py
Descrição: Fábrica de contas.
Padrão de projeto: FACTORY METHOD. Quem precisa de uma conta pede para a fábrica
e informa só o tipo. Só este arquivo conhece as classes concretas,
então o resto do sistema nunca escreve "if tipo == ...".
'''

from __future__ import annotations
from typing import TYPE_CHECKING
from conta import Conta
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from excecoes import TipoContaInvalidoError

if TYPE_CHECKING:
    from agencia import Agencia
    from cliente import Cliente


class ContaFactory:
    _TIPOS = {
        "contacorrente": ContaCorrente,
        "contapoupanca": ContaPoupanca,
        "corrente": ContaCorrente,
        "poupanca": ContaPoupanca,
    }

    @staticmethod
    def _classe_do_tipo(tipo: str):
        nome = (str(tipo).strip().lower()
                .replace("ç", "c").replace("ã", "a")
                .replace("_", "").replace(" ", ""))
        classe = ContaFactory._TIPOS.get(nome)
        if classe is None:
            raise TipoContaInvalidoError(
                f'Tipo de conta "{tipo}" inválido. Use "ContaCorrente" ou "ContaPoupanca" '
                f'(ou "corrente" e "poupanca" nos formulários).'
            )
        return classe

    @staticmethod
    def criar(tipo: str, numero: str, cliente: Cliente = None,
              agencia: Agencia = None, saldo: float = 0.0) -> Conta:
        classe = ContaFactory._classe_do_tipo(tipo)
        return classe(numero=numero, saldo=saldo, cliente=cliente, agencia=agencia)

    @staticmethod
    def from_dict(dados: dict, cliente: Cliente = None, agencia: Agencia = None) -> Conta:
        classe = ContaFactory._classe_do_tipo(dados.get("tipo", "ContaCorrente"))
        return classe.from_dict(dados, cliente, agencia)
