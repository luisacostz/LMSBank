'''
Módulo: cliente.py
Autores: Luisa Costa, Murilo Santana e Sarah Beatriz
Descrição: Classe Cliente. Um cliente pode ter N contas; cada conta tem 1 cliente.
O cliente fica dentro de uma agência e carrega as próprias contas.
'''

# Importa a data usada no encerramento das contas
from datetime import date
# Importa os tipos de conta para recriar as contas do cliente a partir do JSON
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from cpf import formatar_cpf, limpar_cpf


# Classe que representa um cliente do banco. O cliente guarda as próprias contas e sabe em que agência está
class Cliente:
    # Método para inicializar o cliente
    def __init__(self, nome, cpf, email="", telefone="",
                 contas=None, agencia=None):
        cpf_limpo = limpar_cpf(str(cpf))
        self.nome = nome
        self.cpf = cpf_limpo
        self.email = email
        self.telefone = telefone
        self.contas = contas if contas is not None else []
        # A agência é preenchida quando o cliente é adicionado a uma agência (não vai para o JSON)
        self.agencia = agencia
        self.ativo = True
        self.contas_encerradas = []

    # Método para vincular uma conta ao cliente
    def adicionar_conta(self, conta):
        if conta not in self.contas:
            self.contas.append(conta)
        conta.cliente = self

    # Método para remover uma conta do cliente pelo número
    def remover_conta(self, numero):
        numero = str(numero).strip()
        for conta in self.contas:
            # Só sai conta zerada, para não sumir dinheiro nem dívida do cheque especial
            if conta.numero == numero and round(conta.saldo, 2) == 0:
                self.contas.remove(conta)
                # A conta mantém o titular e o extrato para consulta
                conta.ativa = False
                conta.data_encerramento = date.today().isoformat()
                self.contas_encerradas.append(conta)
                return

    # Método para atualizar nome, telefone e e-mail
    def atualizar_cadastro(self, nome, telefone, email):
        nome = str(nome).strip()
        if not nome:
            return
        self.nome = nome
        self.telefone = str(telefone).strip()
        self.email = str(email).strip()

    # Método para devolver a lista de contas do cliente
    def get_contas(self):
        return list(self.contas)

    # Método para listar as contas do cliente
    def listar_contas(self):
        return self.get_contas()

    # Método para somar o saldo das contas
    def saldo_total(self):
        return sum(conta.saldo for conta in self.contas)

    # Método para converter o cliente em dicionário (JSON)
    def to_dict(self):
        return {
            "nome": self.nome,
            "cpf": formatar_cpf(self.cpf),
            "telefone": self.telefone,
            "email": self.email,
            "ativo": self.ativo,
            # Grava as ativas e as encerradas, para não perder o histórico
            "contas": [conta.to_dict() for conta in self.contas + self.contas_encerradas],
        }

    # Método para recriar o cliente e as contas a partir do JSON
    @staticmethod
    def from_dict(dados, agencia=None):
        cliente = Cliente(
            nome=dados["nome"],
            cpf=dados["cpf"],
            email=dados.get("email", ""),
            telefone=dados.get("telefone", ""),
        )
        cliente.ativo = dados.get("ativo", True)
        # Recria cada conta e já liga a conta ao titular
        for dados_conta in dados.get("contas", []):
            if dados_conta.get("tipo") == "ContaPoupanca":
                conta = ContaPoupanca.from_dict(dados_conta, cliente, agencia)
            else:
                conta = ContaCorrente.from_dict(dados_conta, cliente, agencia)
            if conta.ativa:
                cliente.adicionar_conta(conta)
            else:
                cliente.contas_encerradas.append(conta)
        return cliente
