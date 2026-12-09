"""
Módulo: app.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Aplicação web em Flask do LMS Bank, gerenciando rotas, filtros, consultas e operações bancárias.
"""

# Importações de bibliotecas e módulos
import atexit
import math
import os
import sys
from datetime import date

# Importações do Flask
from flask import Flask, flash, redirect, render_template, request, url_for

# Configuração do caminho do projeto e importação dos módulos principais
RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(RAIZ_PROJETO, "principal"))

from banco import Banco
from cliente import Cliente
from conta import Conta, formatar_moeda
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from cpf import formatar_cpf, limpar_cpf, validar_cpf
from relatorio import grafico_barras, grafico_linha, grafico_pizza, mensagem_meses
from excecoes import BancoError, OperacaoInvalidaError, ValorInvalidoError

# Configurações globais do Flask e do banco de dados
CAMINHO_JSON = os.path.join(RAIZ_PROJETO, "dados_bancarios.json")
NOMES_TIPO = {"corrente": "Corrente", "poupanca": "Poupança"}
POR_PAGINA = 50
# "cdn" carrega o Plotly da internet; troque por True para funcionar sem internet (a página fica mais pesada)
PLOTLY_JS = "cdn"

app = Flask(__name__)
app.secret_key = "lmsbank-etapa5"

# Registra o filtro para formatar valores no padrão brasileiro nos templates
app.jinja_env.filters["moeda"] = formatar_moeda

# Inicializa a instância do banco e registra a função de encerramento para salvar os dados no arquivo JSON
banco = Banco.get_instancia()
banco.iniciar(CAMINHO_JSON)
atexit.register(lambda: banco.encerrar(CAMINHO_JSON))


# Função para formatar o CPF com pontos e traço nos templates
@app.template_filter("cpf")
def filtro_cpf(valor):
    return formatar_cpf(valor)


# Função para formatar datas no padrão brasileiro (DD/MM/AAAA) nos templates
@app.template_filter("data_br")
def filtro_data_br(valor):
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    try:
        return date.fromisoformat(str(valor)).strftime("%d/%m/%Y")
    except ValueError:
        return str(valor)


# Função para converter um valor textual (aceita "1234,56") para float; devolve None se for inválido
def ler_valor(texto):
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        return None


# Função para converter a quantidade de meses para inteiro positivo
def ler_meses(texto):
    try:
        meses = int(str(texto).strip())
    except ValueError:
        raise ValorInvalidoError("Quantidade de meses inválida. Digite um número inteiro.")
    if meses <= 0:
        raise ValorInvalidoError("A quantidade de meses deve ser maior que zero.")
    return meses


# Função para buscar uma agência pelo número
def obter_agencia(numero):
    agencia = banco.procurar_agencia(numero)
    if agencia is None:
        raise OperacaoInvalidaError("Agência não encontrada.")
    return agencia


# Função para buscar uma conta pelo número
def obter_conta(numero):
    conta = banco.procurar_conta(numero)
    if conta is None:
        raise OperacaoInvalidaError("Conta não encontrada.")
    return conta


# Função para buscar uma conta e validar se é conta corrente
def obter_conta_corrente(numero):
    conta = obter_conta(numero)
    if not isinstance(conta, ContaCorrente):
        raise OperacaoInvalidaError("Esta operação só existe para conta corrente.")
    return conta


# Função para buscar uma conta e validar se é conta poupança
def obter_conta_poupanca(numero):
    conta = obter_conta(numero)
    if not isinstance(conta, ContaPoupanca):
        raise OperacaoInvalidaError("Esta operação só existe para conta poupança.")
    return conta


# Função para buscar um cliente pelo CPF
def obter_cliente(cpf):
    cliente = banco.procurar_cliente(cpf)
    if cliente is None:
        raise OperacaoInvalidaError("Cliente não encontrado.")
    return cliente


# Função para buscar uma conta ativa ou encerrada pelo número (o extrato de conta encerrada continua disponível)
def procurar_conta_ou_encerrada(numero):
    numero = str(numero).strip()
    conta = banco.procurar_conta(numero)
    if conta is not None:
        return conta
    for conta_encerrada in banco.contas_encerradas():
        if conta_encerrada.numero == numero:
            return conta_encerrada
    return None


# Função para recortar uma lista de itens conforme a página atual
def paginar(itens, pagina):
    total = len(itens)
    total_paginas = max(1, math.ceil(total / POR_PAGINA))
    try:
        pagina = int(pagina)
    except (TypeError, ValueError):
        pagina = 1
    pagina = min(max(pagina, 1), total_paginas)
    inicio = (pagina - 1) * POR_PAGINA
    return {
        "itens": itens[inicio:inicio + POR_PAGINA],
        "pagina": pagina,
        "total_paginas": total_paginas,
        "total": total,
    }


# Função para redirecionar a rota inicial para o dashboard
@app.route("/")
def index():
    return redirect(url_for("dashboard"))


# Função para listar as agências com paginação
@app.route("/agencias")
def agencias():
    return render_template(
        "agencias.html",
        ativo="agencias",
        pagina=paginar(banco.agencias, request.args.get("pagina")),
        filtros={},
    )


# Função para exibir os dados de uma agência e seus clientes
@app.route("/agencias/<numero>")
def agencia_detalhe(numero):
    agencia = banco.procurar_agencia(numero)
    if agencia is None:
        flash("Agência não encontrada.", "erro")
        return redirect(url_for("agencias"))
    return render_template(
        "agencia.html",
        ativo="agencias",
        agencia=agencia,
        pagina=paginar(agencia.get_clientes(), request.args.get("pagina")),
        filtros={"numero": agencia.numero},
    )


# Função para listar os clientes com filtros por CPF, agência e nome
@app.route("/clientes")
def clientes():
    # Obtém os filtros de busca da requisição
    cpf_buscado = request.args.get("cpf", "").strip()
    agencia_buscada = request.args.get("agencia", "").strip()
    nome_buscado = request.args.get("nome", "").strip()
    linhas = []
    if cpf_buscado:
        encontrado = banco.procurar_cliente(cpf_buscado)
        if encontrado is not None:
            for agencia in banco.agencias:
                if encontrado in agencia.get_clientes():
                    linhas.append((agencia, encontrado))
    else:
        for agencia in banco.agencias:
            if agencia_buscada and agencia.numero != agencia_buscada:
                continue
            for cliente in agencia.get_clientes():
                linhas.append((agencia, cliente))
    if nome_buscado:
        linhas = [linha for linha in linhas if nome_buscado.lower() in linha[1].nome.lower()]
    filtros = {}
    if nome_buscado:
        filtros["nome"] = nome_buscado
    if cpf_buscado:
        filtros["cpf"] = cpf_buscado
    if agencia_buscada and not cpf_buscado:
        filtros["agencia"] = agencia_buscada
    return render_template(
        "clientes.html",
        ativo="clientes",
        pagina=paginar(linhas, request.args.get("pagina")),
        filtros=filtros,
        agencias=banco.agencias,
        cpf_buscado=cpf_buscado,
        nome_buscado=nome_buscado,
        agencia_buscada=agencia_buscada,
        total_clientes=len(banco.clientes),
    )


# Função para exibir o formulário e processar o cadastro de um novo cliente
@app.route("/clientes/novo", methods=["GET", "POST"])
def cliente_novo():
    if request.method == "GET":
        return render_template("cliente_novo.html", ativo="clientes", agencias=banco.agencias)
    try:
        agencia = obter_agencia(request.form.get("agencia", ""))
        cliente = Cliente(
            nome=request.form.get("nome", "").strip(),
            cpf=request.form.get("cpf", ""),
            email=request.form.get("email", "").strip(),
            telefone=request.form.get("telefone", "").strip(),
        )
        if not validar_cpf(cliente.cpf):
            raise OperacaoInvalidaError("CPF inválido!")
        if not banco.cadastrar_cliente(cliente, agencia):
            raise OperacaoInvalidaError("Este CPF já está cadastrado no sistema!")
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("cliente_novo"))
    flash("Cliente cadastrado com sucesso!", "ok")
    return redirect(url_for("clientes", agencia=agencia.numero))


# Função para exibir o formulário e atualizar os dados cadastrais de um cliente
@app.route("/clientes/<cpf>/atualizar", methods=["GET", "POST"])
def cliente_atualizar(cpf):
    try:
        cliente = obter_cliente(cpf)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("clientes"))
    if request.method == "GET":
        return render_template("cliente_atualizar.html", ativo="clientes", cliente=cliente)
    try:
        if not request.form.get("nome", "").strip():
            raise OperacaoInvalidaError("O nome não pode ficar vazio.")
        cliente.atualizar_cadastro(
            nome=request.form.get("nome", "").strip(),
            telefone=request.form.get("telefone", "").strip(),
            email=request.form.get("email", "").strip(),
        )
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("cliente_atualizar", cpf=cliente.cpf))
    flash("Cadastro atualizado com sucesso!", "ok")
    return redirect(url_for("clientes", cpf=cliente.cpf))


# Função para remover um cliente: recusa se alguma conta tem saldo e pede confirmação nos outros casos
@app.route("/clientes/<cpf>/remover", methods=["POST"])
def cliente_remover(cpf):
    cliente = banco.procurar_cliente(cpf)
    if cliente is None:
        flash("Cliente não encontrado.", "erro")
        return redirect(url_for("clientes"))
    situacao = banco.situacao_remocao(cliente)

    # Conta com saldo (positivo ou negativo) impede a remoção do cliente
    if situacao == "contas_com_saldo":
        contas_com_saldo = [conta for conta in cliente.get_contas() if round(conta.saldo, 2) != 0]
        texto_contas = ", ".join(f"{conta.numero} ({formatar_moeda(conta.saldo)})" for conta in contas_com_saldo)
        flash(f"Não é possível remover {cliente.nome}. Contas com saldo: {texto_contas}. "
              "Saque, resgate ou deposite para zerar antes.", "erro")
        return redirect(url_for("clientes", cpf=cliente.cpf))

    # Sem confirmação ainda: mostra a tela perguntando (com a lista de contas, se houver)
    if request.form.get("confirmar") != "sim":
        return render_template(
            "cliente_remover.html",
            ativo="clientes",
            cliente=cliente,
            contas=cliente.get_contas(),
        )

    quantidade_contas = len(cliente.get_contas())
    banco.remover_cliente(cliente.cpf)
    if quantidade_contas > 0:
        flash(f"Cliente {cliente.nome} removido. {quantidade_contas} conta(s) encerrada(s).", "ok")
    else:
        flash(f"Cliente {cliente.nome} removido.", "ok")
    return redirect(url_for("clientes"))


# Função para listar as contas encerradas (inclusive as de clientes removidos), da mais recente para a mais antiga
@app.route("/contas/encerradas")
def contas_encerradas():
    encerradas = sorted(banco.contas_encerradas(), key=lambda conta: str(conta.data_encerramento), reverse=True)
    return render_template(
        "contas_encerradas.html",
        ativo="contas",
        pagina=paginar(encerradas, request.args.get("pagina")),
        filtros={},
    )


# Função para listar as contas com filtros por número, CPF, nome, agência e saldo positivo
@app.route("/contas")
def contas():
    somente_positivas = request.args.get("saldo") == "positivo"
    agencia_buscada = request.args.get("agencia", "").strip()
    numero_buscado = request.args.get("numero", "").strip()
    cpf_buscado = request.args.get("cpf", "").strip()
    nome_buscado = request.args.get("nome", "").strip()
    resultado = banco.contas
    if numero_buscado:
        resultado = [conta for conta in resultado if conta.numero == numero_buscado]
    if cpf_buscado:
        cpf = limpar_cpf(cpf_buscado)
        resultado = [conta for conta in resultado
                     if conta.cliente is not None and limpar_cpf(conta.cliente.cpf) == cpf]
    if nome_buscado:
        resultado = [conta for conta in resultado
                     if conta.cliente is not None and nome_buscado.lower() in conta.cliente.nome.lower()]
    if agencia_buscada:
        resultado = [conta for conta in resultado
                     if conta.agencia is not None and conta.agencia.numero == agencia_buscada]
    if somente_positivas:
        resultado = list(filter(lambda conta: conta.saldo > 0, resultado))
    filtros = {}
    if agencia_buscada:
        filtros["agencia"] = agencia_buscada
    if somente_positivas:
        filtros["saldo"] = "positivo"
    buscas = {"numero": numero_buscado, "cpf": cpf_buscado, "nome": nome_buscado}
    for campo, texto in buscas.items():
        if texto:
            filtros[campo] = texto
    return render_template(
        "contas.html",
        ativo="contas",
        pagina=paginar(resultado, request.args.get("pagina")),
        filtros=filtros,
        agencias=banco.agencias,
        agencia_buscada=agencia_buscada,
        somente_positivas=somente_positivas,
        total_contas=len(banco.contas),
        buscas=buscas,
    )


# Função para exibir o formulário e cadastrar uma nova conta para um cliente
@app.route("/contas/novo", methods=["GET", "POST"])
def conta_novo():
    if request.method == "GET":
        return render_template("conta_novo.html", ativo="contas", agencias=banco.agencias)
    try:
        agencia = obter_agencia(request.form.get("agencia", ""))
        numero = request.form.get("numero", "").strip()
        if numero == "":
            raise OperacaoInvalidaError("Número da conta inválido.")
        cliente = obter_cliente(limpar_cpf(request.form.get("cpf", "")))
        tipo = request.form.get("tipo", "corrente")
        conta = banco.criar_conta(tipo, numero, cliente=cliente, agencia=agencia)
        if not banco.cadastrar_conta(conta, agencia):
            raise OperacaoInvalidaError("Conta não cadastrada: número repetido ou titular de outra agência.")
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("conta_novo"))
    flash(f"Conta {NOMES_TIPO[conta.tipo()]} cadastrada com sucesso!", "ok")
    return redirect(url_for("contas", agencia=agencia.numero))


# Função para juntar cada transação ao saldo depois dela, da mais recente para a mais antiga
def montar_linhas_extrato(conta):
    # Primeiro junta (zip) e só depois inverte; se invertesse antes, o saldo ficaria na linha errada
    linhas = list(zip(conta.transacoes, conta.saldos_apos_transacoes()))
    linhas.reverse()
    return linhas


# Função para exibir o extrato de transações de uma conta
@app.route("/contas/<numero>/extrato")
def conta_extrato(numero):
    conta = procurar_conta_ou_encerrada(numero)
    if conta is None:
        flash("Conta não encontrada.", "erro")
        return redirect(url_for("contas"))
    return render_template(
        "extrato.html",
        ativo="contas",
        conta=conta,
        linhas=montar_linhas_extrato(conta),
        eh_corrente=isinstance(conta, ContaCorrente),
    )


# Função para remover uma conta do titular
@app.route("/contas/<numero>/remover", methods=["POST"])
def conta_remover(numero):
    conta = banco.procurar_conta(numero)
    if conta is None:
        flash("Conta não encontrada.", "erro")
    elif conta.cliente is None:
        flash("Esta conta não tem titular.", "erro")
    # A conta precisa estar zerada: saldo positivo é dinheiro do cliente e saldo negativo é dívida
    elif round(conta.saldo, 2) > 0:
        flash("Saque ou resgate o saldo antes.", "erro")
    elif round(conta.saldo, 2) < 0:
        flash("Deposite para zerar a conta antes.", "erro")
    else:
        conta.cliente.remover_conta(conta.numero)
        flash(f"Conta {numero} removida com sucesso! O histórico fica em Contas encerradas.", "ok")
    return redirect(request.referrer or url_for("contas"))


# Função para exibir o relatório de um cliente: pizza do patrimônio e, escolhendo uma conta, extrato, barras, linha e tendência
@app.route("/relatorio-cliente")
def relatorio_cliente():
    cpf_buscado = request.args.get("cpf", "").strip()
    alvo_texto = request.args.get("alvo", "").strip()
    cliente = None
    conta = None
    graficos = {}
    linhas = []
    mensagem_alvo = ""
    if cpf_buscado:
        cliente = banco.procurar_cliente(cpf_buscado)
        if cliente is None:
            flash("Cliente não encontrado.", "erro")
    if cliente is not None:
        # O Plotly só precisa ser carregado uma vez por página: nos outros gráficos fica False
        graficos["pizza"] = grafico_pizza(cliente).to_html(full_html=False, include_plotlyjs=PLOTLY_JS)
        numero = request.args.get("conta", "").strip()
        for candidata in cliente.get_contas() + cliente.contas_encerradas:
            if candidata.numero == numero:
                conta = candidata
        if numero and conta is None:
            flash("Essa conta não pertence ao cliente.", "erro")
    if conta is not None:
        graficos["barras"] = grafico_barras(conta).to_html(full_html=False, include_plotlyjs=False)
        graficos["linha"] = grafico_linha(conta).to_html(full_html=False, include_plotlyjs=False)
        linhas = montar_linhas_extrato(conta)
        if alvo_texto:
            alvo = ler_valor(alvo_texto)
            if alvo is None:
                mensagem_alvo = "Valor-alvo inválido. Digite apenas números."
            else:
                mensagem_alvo = mensagem_meses(conta, alvo)
    return render_template(
        "relatorio_cliente.html",
        ativo="dashboard",
        cpf_buscado=cpf_buscado,
        cliente=cliente,
        conta=conta,
        graficos=graficos,
        linhas=linhas,
        alvo_texto=alvo_texto,
        mensagem_alvo=mensagem_alvo,
    )


# Função para exibir a página de operações bancárias
@app.route("/operacoes")
def operacoes():
    return render_template("operacoes.html", ativo="operacoes", resultado_saldo={})


# Função para processar a operação de depósito em uma conta
@app.route("/operacoes/depositar", methods=["POST"])
def op_depositar():
    conta = banco.procurar_conta(request.form.get("numero_conta", ""))
    valor = ler_valor(request.form.get("valor", ""))
    if conta is None:
        flash("Conta não encontrada.", "erro")
    # O depósito não devolve nada, então o valor é conferido antes de chamar
    elif not Conta.valor_valido(valor):
        flash("Valor inválido. Digite um número maior que zero, como 1234,56.", "erro")
    else:
        conta.depositar(valor)
        flash(f"Depósito realizado. Saldo atual: {formatar_moeda(conta.saldo)}", "ok")
    return redirect(url_for("operacoes"))


# Função para processar a operação de saque em uma conta
@app.route("/operacoes/sacar", methods=["POST"])
def op_sacar():
    conta = banco.procurar_conta(request.form.get("numero_conta", ""))
    valor = ler_valor(request.form.get("valor", ""))
    if conta is None:
        flash("Conta não encontrada.", "erro")
    # O sacar devolve True quando o saque foi feito e False quando o valor é inválido ou falta saldo
    elif conta.sacar(valor):
        flash(f"Saque realizado. Saldo atual: {formatar_moeda(conta.saldo)}", "ok")
    else:
        flash("Saque não realizado: valor inválido ou saldo insuficiente.", "erro")
    return redirect(url_for("operacoes"))


# Função para processar a transferência entre duas contas
@app.route("/operacoes/transferir", methods=["POST"])
def op_transferir():
    origem = banco.procurar_conta(request.form.get("numero_origem", ""))
    destino = banco.procurar_conta(request.form.get("numero_destino", ""))
    valor = ler_valor(request.form.get("valor", ""))
    if origem is None:
        flash("Conta de origem não encontrada.", "erro")
    elif destino is None:
        flash("Conta de destino não encontrada.", "erro")
    # O transferir devolve False se as contas forem a mesma, se o valor for inválido ou se faltar saldo
    elif origem.transferir(destino, valor):
        flash(f"Transferência realizada. Saldo atual da origem: {formatar_moeda(origem.saldo)}", "ok")
    else:
        flash("Transferência não realizada: confira as contas, o valor e o saldo.", "erro")
    return redirect(url_for("operacoes"))


# Função para consultar o saldo atual e disponível de uma conta
@app.route("/operacoes/saldo", methods=["POST"])
def op_saldo():
    numero = request.form.get("numero_conta", "").strip()
    try:
        conta = obter_conta(numero)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("operacoes"))
    texto = (
        f"Saldo: {formatar_moeda(conta.get_saldo())}\n"
        f"Disponível para uso: {formatar_moeda(conta.saldo_disponivel())}"
    )
    return render_template(
        "operacoes.html",
        ativo="operacoes",
        resultado_saldo={"numero": conta.numero, "texto": texto},
    )


# Função para redirecionar ao extrato da conta informada
@app.route("/operacoes/extrato", methods=["POST"])
def op_extrato():
    numero = request.form.get("numero_conta", "").strip()
    try:
        conta = obter_conta(numero)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("operacoes"))
    return redirect(url_for("conta_extrato", numero=conta.numero))


# Função para cadastrar uma chave Pix em uma conta corrente
@app.route("/operacoes/pix", methods=["POST"])
def op_chave_pix():
    conta = banco.procurar_conta(request.form.get("numero_conta", ""))
    if conta is None:
        flash("Conta não encontrada.", "erro")
    elif not isinstance(conta, ContaCorrente):
        flash("Esta operação só existe para conta corrente.", "erro")
    # O cadastro devolve False quando a chave está vazia ou já existe na conta
    elif conta.cadastrar_chave_pix(request.form.get("chave", "").strip()):
        flash(f"Chave Pix cadastrada. A conta tem {len(conta.chaves_pix)} chave(s).", "ok")
    else:
        flash("Chave Pix não cadastrada: está vazia ou já existe nesta conta.", "erro")
    return redirect(url_for("operacoes"))


# Função para cobrar a tarifa mensal de uma conta corrente
@app.route("/operacoes/tarifa", methods=["POST"])
def op_tarifa():
    try:
        conta = obter_conta_corrente(request.form.get("numero_conta", ""))
        conta.cobrar_tarifa_mensal()
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Tarifa mensal cobrada. Saldo atual: {formatar_moeda(conta.saldo)}", "ok")
    return redirect(url_for("operacoes"))


# Função para aplicar 1 mês de rendimento em uma conta poupança
@app.route("/operacoes/rendimento", methods=["POST"])
def op_rendimento():
    try:
        conta = obter_conta_poupanca(request.form.get("numero_conta", ""))
        conta.aplicar_rendimento()
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Rendimento aplicado. Saldo atual: {formatar_moeda(conta.saldo)}", "ok")
    return redirect(url_for("operacoes"))


# Função para calcular a projeção de rendimento de uma conta poupança
@app.route("/operacoes/projecao", methods=["POST"])
def op_projecao():
    try:
        conta = obter_conta_poupanca(request.form.get("numero_conta", ""))
        meses = ler_meses(request.form.get("meses", ""))
        projecao = conta.consultar_projecao_rendimento(meses)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("operacoes"))
    texto = (
        f"Saldo atual: {formatar_moeda(conta.saldo)}\n"
        f"Saldo projetado em {meses} mês(es): {formatar_moeda(projecao)}"
    )
    return render_template(
        "operacoes.html",
        ativo="operacoes",
        resultado_saldo={"numero": conta.numero, "texto": texto, "titulo": "Projeção de rendimento"},
    )


# Função para realizar o resgate total de uma conta poupança
@app.route("/operacoes/resgate", methods=["POST"])
def op_resgate():
    try:
        conta = obter_conta_poupanca(request.form.get("numero_conta", ""))
        saldo_antes = conta.saldo
        conta.resgate_total()
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Resgate total realizado: {formatar_moeda(saldo_antes)}. Saldo atual: {formatar_moeda(conta.saldo)}", "ok")
    return redirect(url_for("operacoes"))


# Função para exibir o dashboard com os indicadores gerais do banco
@app.route("/dashboard")
def dashboard():
    return render_template(
        "dashboard.html",
        ativo="dashboard",
        dados=banco.montar_dashboard(),
        agencias=banco.agencias,
        total_positivas=len([conta for conta in banco.contas if conta.saldo > 0]),
    )


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
