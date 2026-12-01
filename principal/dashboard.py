'''
Módulo: dashboard.py
Descrição: Classe só com os números do painel. De_agencias calcula tudo a partir da lista de agências.
'''

from __future__ import annotations
from dataclasses import dataclass


# Classe que armazena as métricas financeiras do painel geral
@dataclass
class Dashboard:
    num_clientes: int = 0
    num_contas: int = 0
    saldo_total: float = 0.0
    saldo_medio: float = 0.0
    maior_saldo: float = 0.0
    maior_saldo_conta: str = ""
    menor_saldo: float = 0.0
    menor_saldo_conta: str = ""
    # Começa em zero: o número de agências agora é contado de verdade
    num_agencias: int = 0

    # Calcula todos os números do painel a partir da lista de agências (clientes, contas e saldos)
    @classmethod
    def de_agencias(cls, agencias) -> Dashboard:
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
