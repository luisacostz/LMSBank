'''
Módulo: cliente.py
Descrição: Classe Cliente. Um cliente pode ter N contas; cada conta tem 1 cliente.
O cliente fica dentro de uma agência e carrega as próprias contas.
'''

from __future__ import annotations
from typing import TYPE_CHECKING, List
# Importa a fábrica para recriar as contas do cliente a partir do JSON
from conta_factory import ContaFactory
from cpf import formatar_cpf, limpar_cpf, validar_cpf
from excecoes import CpfInvalidoError, OperacaoInvalidaError

if TYPE_CHECKING:
    from agencia import Agencia
    from conta import Conta


# Classe que representa um cliente do banco. O cliente guarda as próprias contas e sabe em que agência está
class Cliente:
    # Método construtor que valida o CPF e inicializa os atributos do cliente
    def __init__(self, nome: str, cpf: str, email: str = "", telefone: str = "",
                 contas: List[Conta] = None, agencia: Agencia = None) -> None:
        cpf_limpo = limpar_cpf(str(cpf))
        if not validar_cpf(cpf_limpo):
            raise CpfInvalidoError(
                "CPF inválido! Precisa ter 11 números e os 2 últimos dígitos (verificadores) corretos."
            )
        self.nome = nome
        self.cpf = cpf_limpo
        self.email = email
        self.telefone = telefone
        self.contas = contas if contas is not None else []
        # A agência é preenchida quando o cliente é adicionado a uma agência (não vai para o JSON)
        self.agencia = agencia

    # Método para vincular uma conta ao cliente (1 cliente pode ter N contas)
    def adicionar_conta(self, conta: Conta) -> None:
        if conta not in self.contas:
            self.contas.append(conta)
        conta.cliente = self

    # Remove a conta do cliente pelo número e devolve a conta removida. Lança erro se o cliente não tiver essa conta
    def remover_conta(self, numero: str) -> Conta:
        numero = str(numero).strip()
        for conta in self.contas:
            if conta.numero == numero:
                self.contas.remove(conta)
                conta.cliente = None
                return conta
        raise OperacaoInvalidaError("Este cliente não tem uma conta com esse número.")

    # Atualiza nome, telefone e email do cliente. O nome não pode ficar vazio e o CPF não muda
    def atualizar_cadastro(self, nome: str, telefone: str, email: str) -> None:
        nome = str(nome).strip()
        if not nome:
            raise OperacaoInvalidaError("O nome não pode ficar vazio.")
        self.nome = nome
        self.telefone = str(telefone).strip()
        self.email = str(email).strip()

    # Retorna uma cópia da lista de contas do cliente
    def get_contas(self) -> List[Conta]:
        return list(self.contas)

    # Mantido por compatibilidade: faz o mesmo que get_contas()
    def listar_contas(self) -> List[Conta]:
        return self.get_contas()

    # Soma o saldo de todas as contas do cliente
    def saldo_total(self) -> float:
        return sum(conta.saldo for conta in self.contas)

    # Converte o cliente em dicionário (para salvar em JSON). As contas vão dentro do cliente
    # e o CPF sai formatado (529.982.247-25), como no arquivo do professor
    def to_dict(self) -> dict:
        return {
            "nome": self.nome,
            "cpf": formatar_cpf(self.cpf),
            "telefone": self.telefone,
            "email": self.email,
            "contas": [conta.to_dict() for conta in self.contas],
        }

    # Recria um Cliente a partir de um dicionário (lido do JSON), junto com as contas dele
    @staticmethod
    def from_dict(dados: dict, agencia: Agencia = None) -> Cliente:
        cliente = Cliente(
            nome=dados["nome"],
            cpf=dados["cpf"],
            email=dados.get("email", ""),
            telefone=dados.get("telefone", ""),
        )
        # Recria cada conta e já liga a conta ao titular
        for dados_conta in dados.get("contas", []):
            conta = ContaFactory.from_dict(dados_conta, cliente=cliente, agencia=agencia)
            cliente.adicionar_conta(conta)
        return cliente
