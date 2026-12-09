"""
Módulo: banco.py
Autores: Luisa Costa, Murilo Santana e Sarah Beatriz
Descrição: Gerencia as agências, clientes, contas e os dados do banco.
"""

# Importa a entidade que representa cada agência do banco.
from agencia import Agencia
# Importa as funções e o caminho padrão usados para ler e gravar os dados JSON.
from armazenamento import CAMINHO_PADRAO, gravar_json, ler_json
# Importa a entidade que representa cada cliente.
from cliente import Cliente
# Importa os tipos de conta que o banco cria.
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
# Importa a função que normaliza a representação do CPF.
from cpf import limpar_cpf, validar_cpf
# Importa a estrutura usada para apresentar os indicadores do banco.
from dashboard import Dashboard


# Centraliza os dados e as operações de cadastro, consulta e persistência do banco.
# O banco guarda apenas a lista de agências: os clientes ficam dentro de cada agência
# e as contas ficam dentro de cada cliente (a mesma hierarquia do JSON do professor).
class Banco:
    _instancia = None

    # Método para inicializar o banco
    def __init__(self):
        # Inicializa a lista de agências, que é a única coleção guardada pelo banco.
        self.agencias = []

    # Método para devolver a única instância do banco
    @staticmethod
    def get_instancia():
        # Retorna a instância única do banco, criando-a na primeira chamada.
        if Banco._instancia is None:
            Banco._instancia = Banco()
        return Banco._instancia

    # Método para reunir os clientes de todas as agências
    @property
    def clientes(self):
        # Reúne os clientes de todas as agências (calculado na hora, nunca fica desatualizado).
        return [cliente for agencia in self.agencias for cliente in agencia.get_clientes()]

    # Método para reunir as contas de todas as agências
    @property
    def contas(self):
        # Reúne as contas de todas as agências (calculado na hora, nunca fica desatualizado).
        return [conta for agencia in self.agencias for conta in agencia.listar_contas()]

    # Método para carregar os dados do JSON
    def iniciar(self, caminho=CAMINHO_PADRAO):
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

    # Método para gravar os dados no JSON
    def encerrar(self, caminho=CAMINHO_PADRAO):
        # Converte as agências (com clientes e contas dentro) em dicionários e grava o JSON.
        gravar_json([agencia.to_dict() for agencia in self.agencias], caminho)

    # Método para procurar uma agência pelo número
    def procurar_agencia(self, numero):
        # Localiza uma agência pelo número ou devolve None se não existir.
        numero_limpo = str(numero).strip()
        for agencia in self.agencias:
            if agencia.numero == numero_limpo:
                return agencia
        return None

    # Método para cadastrar um cliente (True ou False)
    def cadastrar_cliente(self, cliente, agencia):
        # Exige uma agência e impede CPFs duplicados em QUALQUER agência do banco.
        if agencia is None:
            return False
        if self.procurar_cliente(cliente.cpf) is not None:
            return False
        if not validar_cpf(cliente.cpf):
            return False
        agencia.adicionar_cliente(cliente)
        return True

    # Método para procurar um cliente pelo CPF
    def procurar_cliente(self, cpf):
        # Normaliza o CPF e procura o cliente em todas as agências.
        cpf_limpo = limpar_cpf(str(cpf))
        for agencia in self.agencias:
            for cliente in agencia.get_clientes():
                if cliente.cpf == cpf_limpo:
                    return cliente
        return None

    # Método para cadastrar uma conta (True ou False)
    def cadastrar_conta(self, conta, agencia):
        # Valida agência, titular e número da conta antes de ligar tudo.
        if agencia is None:
            return False
        if conta.cliente is None:
            return False
        # O titular precisa estar dentro da agência escolhida (a conta fica dentro do cliente).
        if conta.cliente not in agencia.get_clientes():
            return False
        if self.procurar_conta(conta.numero) is not None:
            return False
        # Número de conta encerrada não é reaproveitado
        if any(antiga.numero == conta.numero for antiga in self.contas_encerradas()):
            return False
        conta.agencia = agencia
        conta.cliente.adicionar_conta(conta)
        return True

    # Método para procurar uma conta pelo número
    def procurar_conta(self, numero):
        # Localiza uma conta pelo número em todas as agências ou devolve None se não existir.
        numero_limpo = str(numero).strip()
        for agencia in self.agencias:
            for conta in agencia.listar_contas():
                if conta.numero == numero_limpo:
                    return conta
        return None

    # Método para montar os indicadores do banco
    def montar_dashboard(self):
        # Calcula os indicadores a partir das agências.
        return Dashboard.de_agencias(self.agencias)

    # Método para criar uma conta do tipo escolhido
    def criar_conta(self, tipo, numero, cliente=None, agencia=None, saldo=0.0):
        if tipo == "corrente":
            return ContaCorrente(numero=numero, saldo=saldo, cliente=cliente, agencia=agencia)
        else:
            return ContaPoupanca(numero=numero, saldo=saldo, cliente=cliente, agencia=agencia)

    # Método para dizer se o cliente pode ser removido
    def situacao_remocao(self, cliente):
        contas = cliente.get_contas()
        if not contas:
            return "sem_contas"
        # Conta com saldo (positivo ou negativo) impede a remoção do cliente
        contas_com_saldo = [conta for conta in contas if round(conta.saldo, 2) != 0]
        if contas_com_saldo:
            return "contas_com_saldo"
        return "contas_zeradas"

    # Método para remover o cliente e as contas zeradas
    def remover_cliente(self, cpf):
        cliente = self.procurar_cliente(cpf)
        if cliente is None or self.situacao_remocao(cliente) == "contas_com_saldo":
            return False
        # Encerra as contas antes, para nenhuma ficar sem titular
        for conta in cliente.get_contas():
            cliente.remover_conta(conta.numero)
        cliente.agencia.encerrar_cliente(cliente)
        return True

    # Método para listar as contas encerradas, inclusive as de clientes removidos
    def contas_encerradas(self):
        contas = []
        for agencia in self.agencias:
            for cliente in agencia.clientes + agencia.clientes_encerrados:
                contas.extend(cliente.contas_encerradas)
        return contas
