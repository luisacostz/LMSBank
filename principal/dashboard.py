'''
Módulo: dashboard.py
Descrição: Classe só com os números do painel. De_agencias calcula tudo a partir da lista de agências.
'''


# Classe que armazena as métricas financeiras do painel geral
class Dashboard:
    # Método para inicializar os números do painel
    def __init__(self, num_clientes=0,
                 num_contas=0,
                 saldo_total=0.0,
                 saldo_medio=0.0,
                 maior_saldo=0.0,
                 maior_saldo_conta="",
                 menor_saldo=0.0,
                 menor_saldo_conta="",
                 num_agencias=0):
        self.num_clientes = num_clientes
        self.num_contas = num_contas
        self.saldo_total = saldo_total
        self.saldo_medio = saldo_medio
        self.maior_saldo = maior_saldo
        self.maior_saldo_conta = maior_saldo_conta
        self.menor_saldo = menor_saldo
        self.menor_saldo_conta = menor_saldo_conta
        self.num_agencias = num_agencias

    # Método para comparar dois painéis pelos números
    def __eq__(self, outro):
        return vars(self) == vars(outro)

    # Método para calcular o painel a partir das agências
    @classmethod
    def de_agencias(cls, agencias):
        agencias = list(agencias)
        clientes = [cliente for agencia in agencias for cliente in agencia.get_clientes()]
        contas = [conta for agencia in agencias for conta in agencia.listar_contas()]
        dados = cls(
            num_clientes=len(clientes),
            num_contas=len(contas),
            num_agencias=len(agencias),
        )
        # Sem contas, devolve só as contagens e deixa os saldos zerados
        if not contas:
            return dados
        maior = max(contas, key=lambda conta: conta.saldo)
        menor = min(contas, key=lambda conta: conta.saldo)
        dados.saldo_total = sum(conta.saldo for conta in contas)
        dados.saldo_medio = dados.saldo_total / len(contas)
        dados.maior_saldo = maior.saldo
        dados.maior_saldo_conta = maior.numero
        dados.menor_saldo = menor.saldo
        dados.menor_saldo_conta = menor.numero
        return dados
