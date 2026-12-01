'''
Módulo: agencia.py
Descrição: Classe Agencia. O banco tem várias agências; cada agência tem seus clientes
e cada cliente tem suas contas. As contas da agência são calculadas a partir dos clientes.
'''

from __future__ import annotations
from typing import TYPE_CHECKING, List, Union
from cliente import Cliente
from excecoes import OperacaoInvalidaError

if TYPE_CHECKING:
    from conta import Conta


# Classe que representa uma agência bancária. Guarda os clientes; as contas ficam dentro de cada cliente
class Agencia:
    # Método construtor que inicializa os atributos da agência e adiciona os clientes recebidos (se houver)
    def __init__(self, numero: str = "", nome: str = "", endereco: str = "",
                 clientes: List[Cliente] = None) -> None:
        self.numero = numero
        self.nome = nome
        self.endereco = endereco
        self.clientes: List[Cliente] = []
        for cliente in clientes or []:
            self.adicionar_cliente(cliente)

    # Adiciona um cliente à agência. Aceita um objeto Cliente ou um CPF (nesse caso, busca o cliente no Banco)
    def adicionar_cliente(self, cliente: Union[Cliente, str]) -> None:
        if not isinstance(cliente, Cliente):
            cliente = self._buscar_no_banco(cliente)
        # Se o cliente já está na agência, não faz nada (não duplica)
        if cliente in self.clientes:
            return
        # Outro cliente com o mesmo CPF na mesma agência é recusado
        if any(existente.cpf == cliente.cpf for existente in self.clientes):
            raise OperacaoInvalidaError("Este CPF já está cadastrado nesta agência!")
        # Se o cliente estava em outra agência, ele é movido: sai da anterior e entra nesta
        anterior = cliente.agencia
        if anterior is not None and anterior is not self:
            anterior.remover_cliente(cliente)
        self.clientes.append(cliente)
        cliente.agencia = self
        # As contas do cliente passam a pertencer a esta agência
        for conta in cliente.contas:
            conta.agencia = self

    # Tira o cliente da agência (e solta a agência do cliente)
    def remover_cliente(self, cliente: Cliente) -> None:
        if cliente in self.clientes:
            self.clientes.remove(cliente)
            cliente.agencia = None

    # Retorna uma cópia da lista de clientes da agência
    def get_clientes(self) -> List[Cliente]:
        return list(self.clientes)

    # As contas da agência são calculadas a partir dos clientes (não ficam guardadas aqui)
    def listar_contas(self) -> List[Conta]:
        return [conta for cliente in self.clientes for conta in cliente.contas]

    # Soma os saldos de todas as contas da agência
    def montante_total(self) -> float:
        return sum(conta.saldo for conta in self.listar_contas())

    # Converte a agência em dicionário (para salvar em JSON): os clientes vão dentro, e as contas dentro dos clientes
    def to_dict(self) -> dict:
        return {
            "numero": self.numero,
            "nome": self.nome,
            "endereco": self.endereco,
            "clientes": [cliente.to_dict() for cliente in self.clientes],
        }

    # Recria uma Agencia a partir de um dicionário (lido do JSON), com clientes e contas
    @staticmethod
    def from_dict(dados: dict) -> Agencia:
        agencia = Agencia(
            numero=dados["numero"],
            nome=dados.get("nome", ""),
            endereco=dados.get("endereco", ""),
        )
        for dados_cliente in dados.get("clientes", []):
            agencia.adicionar_cliente(Cliente.from_dict(dados_cliente, agencia=agencia))
        return agencia

    # Procura o cliente pelo CPF no Banco. O import fica dentro do método para evitar import circular
    @staticmethod
    def _buscar_no_banco(cpf: str) -> Cliente:
        from banco import Banco
        cliente = Banco.get_instancia().procurar_cliente(cpf)
        if cliente is None:
            raise OperacaoInvalidaError("Cliente não encontrado.")
        return cliente
