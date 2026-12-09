"""
Módulo: relatorio.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Gráficos do relatório do cliente, com a evolução do saldo, entradas e saídas por mês e distribuição do patrimônio entre as contas.
"""

# Importações de bibliotecas externas
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Importações de módulos internos
from conta import formatar_moeda
from tendencia import dados_saldo, meses_para_atingir, reta_da_conta

# Constantes
NOMES_TIPO = {"corrente": "Corrente", "poupanca": "Poupança"}


# Se não houver dados para o gráfico, exibe uma figura vazia com a mensagem de aviso
def figura_vazia(titulo, aviso):
    fig = go.Figure()
    fig.add_annotation(text=aviso, showarrow=False, font=dict(size=18))
    fig.update_layout(title=titulo, xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig


# Função que gera o gráfico de pizza com a distribuição do patrimônio do cliente entre suas contas
def grafico_pizza(cliente):
    titulo = f"Distribuição de Patrimônio - {cliente.nome}"
    nomes = []
    saldos = []
    for conta in cliente.get_contas():
        # Somente contas com saldo positivo são consideradas para o gráfico de pizza
        if conta.saldo > 0:
            nomes.append(f"{NOMES_TIPO.get(conta.tipo(), conta.tipo())} {conta.numero}")
            saldos.append(conta.saldo)
    if not saldos:
        return figura_vazia(titulo, "Nenhuma conta com saldo positivo")
    df = pd.DataFrame({"Conta": nomes, "Saldo": saldos})
    return px.pie(df, values="Saldo", names="Conta", title=titulo, hole=0.4)


# Função que gera o gráfico de barras com as entradas e saídas por mês de uma conta
def grafico_barras(conta):
    titulo = f"Entradas e saídas por mês - conta {conta.numero}"
    # Aqui, usamos um dicionário para armazenar os totais de entradas e saídas por mês. A chave do dicionário é o mês no formato "YYYY-MM", e o valor é uma lista com dois elementos: o total de entradas e o total de saídas.
    meses = {}
    for transacao in conta.transacoes:
        totais = meses.setdefault(transacao.data.strftime("%Y-%m"), [0.0, 0.0])
        if transacao.e_entrada():
            totais[0] += transacao.valor
        else:
            totais[1] += transacao.valor
    if not meses:
        return figura_vazia(titulo, "Esta conta ainda não tem transações")
    linhas = []
    # Para cada mês, adicionamos duas linhas ao DataFrame: uma para entradas e outra para saídas.
    for chave in sorted(meses):
        mes = f"{chave[5:]}/{chave[:4]}"
        linhas.append({"Mês": mes, "Tipo": "Entradas", "Valor (R$)": round(meses[chave][0], 2)})
        linhas.append({"Mês": mes, "Tipo": "Saídas", "Valor (R$)": round(meses[chave][1], 2)})
    return px.bar(pd.DataFrame(linhas), x="Mês", y="Valor (R$)", color="Tipo", barmode="group",
                  title=titulo, color_discrete_map={"Entradas": "green", "Saídas": "red"})


# Gera o gráfico de linha com a evolução do saldo de uma conta ao longo do tempo, incluindo a reta de tendência
def grafico_linha(conta):
    titulo = f"Evolução do saldo - conta {conta.numero}"
    # Se a conta não tiver transações, exibe uma figura vazia com a mensagem de aviso
    if not conta.transacoes:
        return figura_vazia(titulo, "Esta conta ainda não tem transações")
    df = pd.DataFrame({
        "Data": pd.to_datetime([transacao.data for transacao in conta.transacoes]),
        "Saldo (R$)": conta.saldos_apos_transacoes(),
    })
    fig = px.line(df, x="Data", y="Saldo (R$)", markers=True, title=titulo,
                  color_discrete_sequence=["purple"])
    fig.data[0].name = "Saldo"
    fig.data[0].showlegend = True
    inclinacao, intercepto = reta_da_conta(conta)
    # Se a inclinação da reta de tendência não fot None, adiciona a reta ao gráfico
    if inclinacao is not None:
        dias, saldos = dados_saldo(conta)
        # Calcula a reta de tendência para cada dia e adiciona ao gráfico
        reta = [intercepto + inclinacao * dia for dia in dias]
        fig.add_scatter(x=df["Data"], y=reta, mode="lines", name="Tendência",
                        line=dict(color="red", dash="dash"))
    fig.update_layout(xaxis_title="Período", yaxis_title="Saldo (R$)")
    return fig


# Gera a mensagem com o número de meses necessários para atingir o valor-alvo
def mensagem_meses(conta, valor_alvo):
    meses = meses_para_atingir(conta, valor_alvo)
    if meses is None:
        return "Com a tendência atual, a conta não chega a esse valor."
    texto_meses = f"{meses:.1f}".replace(".", ",")
    return f"Com a tendência atual, a conta chega a {formatar_moeda(valor_alvo)} em {texto_meses} meses."
