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


# Classe ContaFactory. Só ela conhece as classes concretas de conta.
class ContaFactory:
    # Para criar um novo tipo de conta põe aqui. Aceita o nome do JSON ("ContaCorrente")
    # e o nome usado nos formulários ("corrente").
    _TIPOS = {
        "contacorrente": ContaCorrente,
        "contapoupanca": ContaPoupanca,
        "corrente": ContaCorrente,
        "poupanca": ContaPoupanca,
    }

    # Retorna a classe da conta correspondente ao tipo informado.
    @staticmethod
    def _classe_do_tipo(tipo: str):
        # Aceita "Corrente", " poupança ", "Conta_Corrente" etc.: tira espaços, acentos e maiúsculas.
        nome = (str(tipo).strip().lower()
                .replace("ç", "c").replace("ã", "a")
                .replace("_", "").replace(" ", ""))
        classe = ContaFactory._TIPOS.get(nome)
        # Se não encontrou, levanta exceção. Quem chama deve tratar.
        if classe is None:
            raise TipoContaInvalidoError(
                f'Tipo de conta "{tipo}" inválido. Use "ContaCorrente" ou "ContaPoupanca" '
                f'(ou "corrente" e "poupanca" nos formulários).'
            )
        return classe

    # Cria uma conta nova (usada no cadastro). Limite, tarifa e taxa vêm do padrão.
    @staticmethod
    def criar(tipo: str, numero: str, cliente: Cliente = None,
              agencia: Agencia = None, saldo: float = 0.0) -> Conta:
        classe = ContaFactory._classe_do_tipo(tipo)
        return classe(numero=numero, saldo=saldo, cliente=cliente, agencia=agencia)

    # Recria uma conta que veio do JSON. O cliente e a agência já devem ter sido encontrados
    # por quem chama. Se o JSON não disser o tipo, assume conta corrente.
    @staticmethod
    def from_dict(dados: dict, cliente: Cliente = None, agencia: Agencia = None) -> Conta:
        classe = ContaFactory._classe_do_tipo(dados.get("tipo", "ContaCorrente"))
        return classe.from_dict(dados, cliente, agencia)
