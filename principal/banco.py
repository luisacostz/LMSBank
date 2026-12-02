# Permite usar anotações de tipo que referenciam a própria classe Banco.
from __future__ import annotations
# Fornece List para indicar os tipos das coleções de agências, clientes e contas.
from typing import List

# Importa a entidade que representa cada agência do banco.
from agencia import Agencia
# Importa as funções e o caminho padrão usados para ler e gravar os dados JSON.
from armazenamento import CAMINHO_PADRAO, gravar_json, ler_json
# Importa a entidade que representa cada cliente.
from cliente import Cliente
# Importa a classe base das contas bancárias.
from conta import Conta
# Importa a função que normaliza a representação do CPF.
from cpf import limpar_cpf
# Importa a estrutura usada para apresentar os indicadores do banco.
from dashboard import Dashboard
# Importa a exceção usada para sinalizar operações incompatíveis com os dados.
from excecoes import OperacaoInvalidaError


# Centraliza os dados e as operações de cadastro, consulta e persistência do banco.
# O banco guarda apenas a lista de agências: os clientes ficam dentro de cada agência
# e as contas ficam dentro de cada cliente (a mesma hierarquia do JSON do professor).
class Banco:
    _instancia = None

    def __init__(self) -> None:
        # Inicializa a lista de agências, que é a única coleção guardada pelo banco.
        self.agencias: List[Agencia] = []

    @staticmethod
    def get_instancia() -> Banco:
        # Retorna a instância única do banco, criando-a na primeira chamada.
        if Banco._instancia is None:
            Banco._instancia = Banco()
        return Banco._instancia

    @property
    def clientes(self) -> List[Cliente]:
        # Reúne os clientes de todas as agências (calculado na hora, nunca fica desatualizado).
        return [cliente for agencia in self.agencias for cliente in agencia.get_clientes()]

    @property
    def contas(self) -> List[Conta]:
        # Reúne as contas de todas as agências (calculado na hora, nunca fica desatualizado).
        return [conta for agencia in self.agencias for conta in agencia.listar_contas()]

    def iniciar(self, caminho: str = CAMINHO_PADRAO) -> None:
        # Carrega o arquivo e reconstrói a hierarquia agência -> clientes -> contas.
        # O rendimento da poupança NÃO é aplicado aqui: agora ele é manual.
        self.agencias = []
        for dados_agencia in ler_json(caminho):
            agencia = Agencia.from_dict(dados_agencia)
            # Garante que cada conta aponte para o seu titular e para a sua agência.
            for cliente in agencia.get_clientes():
                for conta in cliente.listar_contas():
                    conta.cliente = cliente
                    conta.agencia = agencia
            self.agencias.append(agencia)

    def encerrar(self, caminho: str = CAMINHO_PADRAO) -> None:
        # Converte as agências (com clientes e contas dentro) em dicionários e grava o JSON.
        gravar_json([agencia.to_dict() for agencia in self.agencias], caminho)

    def procurar_agencia(self, numero: str) -> Agencia:
        # Localiza uma agência pelo número ou devolve None se não existir.
        numero_limpo = str(numero).strip()
        for agencia in self.agencias:
            if agencia.numero == numero_limpo:
                return agencia
        return None

    def cadastrar_cliente(self, cliente: Cliente, agencia: Agencia) -> None:
        # Exige uma agência e impede CPFs duplicados em QUALQUER agência do banco.
        if agencia is None:
            raise OperacaoInvalidaError("Escolha a agência do cliente.")
        if self.procurar_cliente(cliente.cpf) is not None:
            raise OperacaoInvalidaError("Este CPF já está cadastrado no sistema!")
        agencia.adicionar_cliente(cliente)

    def procurar_cliente(self, cpf: str) -> Cliente:
        # Normaliza o CPF e procura o cliente em todas as agências.
        cpf_limpo = limpar_cpf(str(cpf))
        for agencia in self.agencias:
            for cliente in agencia.get_clientes():
                if cliente.cpf == cpf_limpo:
                    return cliente
        return None

    def cadastrar_conta(self, conta: Conta, agencia: Agencia) -> None:
        # Valida agência, titular e número da conta antes de ligar tudo.
        if agencia is None:
            raise OperacaoInvalidaError("Escolha a agência da conta.")
        if conta.cliente is None:
            raise OperacaoInvalidaError("A conta precisa de um titular.")
        # O titular precisa estar dentro da agência escolhida (a conta fica dentro do cliente).
        if conta.cliente not in agencia.get_clientes():
            raise OperacaoInvalidaError("O titular não pertence a esta agência.")
        if self.procurar_conta(conta.numero) is not None:
            raise OperacaoInvalidaError("Este número de conta já está no sistema!")
        conta.agencia = agencia
        conta.cliente.adicionar_conta(conta)

    def procurar_conta(self, numero: str) -> Conta:
        # Localiza uma conta pelo número em todas as agências ou devolve None se não existir.
        numero_limpo = str(numero).strip()
        for agencia in self.agencias:
            for conta in agencia.listar_contas():
                if conta.numero == numero_limpo:
                    return conta
        return None

    def montar_dashboard(self) -> Dashboard:
        # Calcula as contagens e os indicadores de saldo somando todas as agências.
        clientes = self.clientes
        contas = self.contas
        dashboard = Dashboard(
            num_clientes=len(clientes),
            num_contas=len(contas),
            num_agencias=len(self.agencias),
        )
        if not contas:
            return dashboard
        maior = max(contas, key=lambda conta: conta.saldo)
        menor = min(contas, key=lambda conta: conta.saldo)
        dashboard.saldo_total = sum(conta.saldo for conta in contas)
        dashboard.saldo_medio = dashboard.saldo_total / len(contas)
        dashboard.maior_saldo = maior.saldo
        dashboard.maior_saldo_conta = maior.numero
        dashboard.menor_saldo = menor.saldo
        dashboard.menor_saldo_conta = menor.numero
        return dashboard
