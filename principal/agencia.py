'''
Módulo: agencia.py
Autores: Luisa Costa, Murilo Santana e Sarah Beatriz
Descrição: Classe Agencia. O banco tem várias agências; cada agência tem seus clientes
e cada cliente tem suas contas. As contas da agência são calculadas a partir dos clientes.
'''

from cliente import Cliente

# Classe que representa uma agência bancária. Guarda os clientes; as contas ficam dentro de cada cliente
class Agencia:
    # Método para inicializar a agência
    def __init__(self, numero="", nome="", endereco="",
                 clientes=None):
        self.numero = numero
        self.nome = nome
        self.endereco = endereco
        self.clientes = []
        self.clientes_encerrados = []
        for cliente in clientes or []:
            self.adicionar_cliente(cliente)

    # Método para adicionar um cliente (objeto ou CPF) à agência
    def adicionar_cliente(self, cliente):
        if not isinstance(cliente, Cliente):
            cliente = self._buscar_no_banco(cliente)
        if cliente is None:
            return
        # Se o cliente já está na agência, não faz nada (não duplica)
        if cliente in self.clientes:
            return
        # Outro cliente com o mesmo CPF na mesma agência é recusado
        if any(existente.cpf == cliente.cpf for existente in self.clientes):
            return
        # Se o cliente estava em outra agência, ele é movido: sai da anterior e entra nesta
        anterior = cliente.agencia
        if anterior is not None and anterior is not self:
            anterior.remover_cliente(cliente)
        self.clientes.append(cliente)
        cliente.agencia = self
        # As contas do cliente passam a pertencer a esta agência
        for conta in cliente.contas:
            conta.agencia = self

    # Método para tirar um cliente da agência
    def remover_cliente(self, cliente):
        if cliente in self.clientes:
            self.clientes.remove(cliente)
            cliente.agencia = None

    # Método para encerrar um cliente sem apagar o histórico dele
    def encerrar_cliente(self, cliente):
        self.remover_cliente(cliente)
        cliente.ativo = False
        cliente.agencia = self
        self.clientes_encerrados.append(cliente)

    # Método para devolver a lista de clientes
    def get_clientes(self):
        return list(self.clientes)

    # Método para juntar as contas de todos os clientes
    def listar_contas(self):
        return [conta for cliente in self.clientes for conta in cliente.contas]

    # Método para somar os saldos da agência
    def montante_total(self):
        return sum(conta.saldo for conta in self.listar_contas())

    # Método para converter a agência em dicionário (JSON)
    def to_dict(self):
        return {
            "numero": self.numero,
            "nome": self.nome,
            "endereco": self.endereco,
            "clientes": [cliente.to_dict() for cliente in self.clientes + self.clientes_encerrados],
        }

    # Método para recriar a agência a partir do JSON
    @staticmethod
    def from_dict(dados):
        agencia = Agencia(
            numero=dados["numero"],
            nome=dados.get("nome", ""),
            endereco=dados.get("endereco", ""),
        )
        for dados_cliente in dados.get("clientes", []):
            cliente = Cliente.from_dict(dados_cliente, agencia=agencia)
            if cliente.ativo:
                agencia.adicionar_cliente(cliente)
            else:
                cliente.agencia = agencia
                agencia.clientes_encerrados.append(cliente)
        return agencia

    # Método para procurar o cliente no Banco pelo CPF
    @staticmethod
    def _buscar_no_banco(cpf):
        from banco import Banco
        cliente = Banco.get_instancia().procurar_cliente(cpf)
        return cliente
