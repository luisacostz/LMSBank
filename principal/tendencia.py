"""
Módulo: tendencia.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Tendência do saldo de uma conta. Ajusta uma reta (regressão linear OLS, com statsmodels, como no notebook do professor)
sobre o saldo ao longo dos dias e calcula em quantos meses a conta chega a um valor-alvo.
"""

import statsmodels.api as sm

# Quando a inclinação é menor que isso (R$ por dia), o saldo está praticamente parado
INCLINACAO_MINIMA = 0.01
DIAS_POR_MES = 30


# Função para montar a lista de dias e a lista de saldos de uma conta
def dados_saldo(conta):
    if not conta.transacoes:
        return [], []
    saldos = conta.saldos_apos_transacoes()
    primeiro_dia = conta.transacoes[0].data
    # O dia 0 é a data da primeira transação da conta
    dias = [(transacao.data - primeiro_dia).days for transacao in conta.transacoes]
    return dias, saldos


# Função para calcular a reta de mínimos quadrados (inclinação e intercepto)
def calcular_reta(dias, saldos):
    if len(dias) < 2 or len(set(dias)) < 2:
        # Menos de dois pontos, ou todas as transações no mesmo dia: não dá para traçar uma reta
        return None, None
    # OLS (mínimos quadrados) com constante: params = [intercepto, inclinação]
    resultado = sm.OLS(saldos, sm.add_constant(dias)).fit()
    intercepto, inclinacao = resultado.params
    return float(inclinacao), float(intercepto)


# Função para devolver a reta da conta (inclinação e intercepto), ou (None, None) se não houver
def reta_da_conta(conta):
    dias, saldos = dados_saldo(conta)
    return calcular_reta(dias, saldos)


# Função para calcular em quantos meses a conta chega ao valor-alvo (None se não chega)
def meses_para_atingir(conta, valor_alvo):
    dias, saldos = dados_saldo(conta)
    inclinacao, intercepto = calcular_reta(dias, saldos)
    if inclinacao is None or abs(inclinacao) < INCLINACAO_MINIMA:
        return None
    # Na reta: saldo = inclinacao * dia + intercepto. Isolando o dia: dia = (alvo - intercepto) / inclinacao
    dia_do_alvo = (valor_alvo - intercepto) / inclinacao
    # Quantos dias faltam a partir da última transação
    dias_restantes = dia_do_alvo - dias[-1]
    if dias_restantes < 0:
        return None
    return dias_restantes / DIAS_POR_MES
