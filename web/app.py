# Registra o salvamento final do banco quando o processo da aplicação termina.
import atexit
# Calcula quantas páginas a paginação precisa.
import math
# Monta caminhos absolutos a partir do arquivo da aplicação.
import os
# Permite incluir a pasta principal no caminho de busca de módulos Python.
import sys
# Converte datas em texto (AAAA-MM-DD) para exibir no formato brasileiro.
from datetime import date

# Importa a aplicação Flask, as mensagens ao usuário, os redirecionamentos, os templates e os dados das requisições.
from flask import Flask, flash, redirect, render_template, request, url_for

RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(RAIZ_PROJETO, "principal"))

# Importa o banco compartilhado pelas rotas web.
from banco import Banco
# Importa a classe usada para criar novos clientes.
from cliente import Cliente
# Importa os tipos concretos de conta, usados para saber o que cada conta consegue fazer.
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
# Importa a fábrica que cria contas bancárias conforme o tipo solicitado.
from conta_factory import ContaFactory
# Importa as funções que normalizam e formatam o CPF.
from cpf import formatar_cpf, limpar_cpf
# Importa as exceções de regra de negócio tratadas pelas rotas.
from excecoes import BancoError, OperacaoInvalidaError, ValorInvalidoError

# Arquivo de dados do professor (fica na raiz do projeto).
CAMINHO_JSON = os.path.join(RAIZ_PROJETO, "dados_bancarios.json")
NOMES_TIPO = {"corrente": "Corrente", "poupanca": "Poupança"}
# Quantos itens cada página das listagens mostra (são 2.200 clientes e 2.927 contas).
POR_PAGINA = 50

# Nome de cada tipo de transação e se ele aumenta (entrada) ou diminui (saída) o saldo.
NOMES_TRANSACAO = {
    "DEPOSITO": "Depósito",
    "SAQUE": "Saque",
    "RENDIMENTO": "Rendimento",
    "PIX_ENVIADO": "Pix enviado",
    "PIX_RECEBIDO": "Pix recebido",
    "PAGAMENTO": "Pagamento",
}
TRANSACOES_DE_ENTRADA = {"DEPOSITO", "RENDIMENTO", "PIX_RECEBIDO"}

app = Flask(__name__)
app.secret_key = "lmsbank-etapa5"

banco = Banco.get_instancia()
banco.iniciar(CAMINHO_JSON)
atexit.register(lambda: banco.encerrar(CAMINHO_JSON))


@app.template_filter("cpf")
def filtro_cpf(valor):
    # Mostra o CPF com pontos e traço (000.000.000-00) nas páginas.
    return formatar_cpf(valor)


@app.template_filter("data_br")
def filtro_data_br(valor):
    # Mostra a data como DD/MM/AAAA, aceitando objeto date ou texto AAAA-MM-DD.
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    try:
        return date.fromisoformat(str(valor)).strftime("%d/%m/%Y")
    except ValueError:
        return str(valor)


@app.template_filter("tipo_transacao")
def filtro_tipo_transacao(transacao):
    # Devolve o nome amigável do tipo da transação (aceita texto ou enum).
    codigo = str(getattr(transacao.tipo, "value", transacao.tipo))
    return NOMES_TRANSACAO.get(codigo, codigo)


@app.template_filter("eh_entrada")
def filtro_eh_entrada(transacao):
    # Diz se a transação aumentou o saldo da conta (usado para a cor e o sinal).
    codigo = str(getattr(transacao.tipo, "value", transacao.tipo))
    return codigo in TRANSACOES_DE_ENTRADA


def ler_valor(texto):
    # Converte o valor informado para número e transforma entradas inválidas em erro de domínio.
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        raise ValorInvalidoError("Valor inválido. Digite apenas números.")


def ler_meses(texto):
    # Converte a quantidade de meses para inteiro positivo.
    try:
        meses = int(str(texto).strip())
    except ValueError:
        raise ValorInvalidoError("Quantidade de meses inválida. Digite um número inteiro.")
    if meses <= 0:
        raise ValorInvalidoError("A quantidade de meses deve ser maior que zero.")
    return meses


def obter_agencia(numero):
    # Localiza uma agência pelo número e informa quando ela não existe.
    agencia = banco.procurar_agencia(numero)
    if agencia is None:
        raise OperacaoInvalidaError("Agência não encontrada.")
    return agencia


def obter_conta(numero):
    # Localiza uma conta e informa quando o número não existe no banco.
    conta = banco.procurar_conta(numero)
    if conta is None:
        raise OperacaoInvalidaError("Conta não encontrada.")
    return conta


def obter_conta_corrente(numero):
    # Localiza a conta e garante que ela é corrente (tarifa e chave Pix só existem nela).
    conta = obter_conta(numero)
    if not isinstance(conta, ContaCorrente):
        raise OperacaoInvalidaError("Esta operação só existe para conta corrente.")
    return conta


def obter_conta_poupanca(numero):
    # Localiza a conta e garante que ela é poupança (rendimento, projeção e resgate só existem nela).
    conta = obter_conta(numero)
    if not isinstance(conta, ContaPoupanca):
        raise OperacaoInvalidaError("Esta operação só existe para conta poupança.")
    return conta


def obter_cliente(cpf):
    # Localiza um cliente pelo CPF e informa quando ele não está cadastrado.
    cliente = banco.procurar_cliente(cpf)
    if cliente is None:
        raise OperacaoInvalidaError("Cliente não encontrado.")
    return cliente


def paginar(itens, pagina):
    # Recorta a lista na página pedida e devolve também os dados para os botões de navegação.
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


@app.route("/")
def index():
    # Encaminha a página inicial para o painel de indicadores.
    return redirect(url_for("dashboard"))


@app.route("/clientes")
def clientes():
    # Lista os clientes com filtro por CPF e por agência, sempre paginados.
    cpf_buscado = request.args.get("cpf", "").strip()
    agencia_buscada = request.args.get("agencia", "").strip()
    # Cada linha é (agência, cliente), porque o cliente fica dentro da agência.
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
    filtros = {}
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
        agencia_buscada=agencia_buscada,
        total_clientes=len(banco.clientes),
    )


@app.route("/clientes/novo", methods=["GET", "POST"])
def cliente_novo():
    # Exibe o formulário de cliente e processa o cadastro enviado (agência escolhida no formulário).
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
        banco.cadastrar_cliente(cliente, agencia)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("cliente_novo"))
    flash("Cliente cadastrado com sucesso!", "ok")
    return redirect(url_for("clientes", agencia=agencia.numero))


@app.route("/clientes/<cpf>/atualizar", methods=["GET", "POST"])
def cliente_atualizar(cpf):
    # Exibe o formulário com os dados atuais e grava o novo nome, telefone e e-mail.
    try:
        cliente = obter_cliente(cpf)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("clientes"))
    if request.method == "GET":
        return render_template("cliente_atualizar.html", ativo="clientes", cliente=cliente)
    try:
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


@app.route("/contas")
def contas():
    # Lista as contas com filtro por agência e por saldo positivo, sempre paginadas.
    somente_positivas = request.args.get("saldo") == "positivo"
    agencia_buscada = request.args.get("agencia", "").strip()
    resultado = banco.contas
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
    return render_template(
        "contas.html",
        ativo="contas",
        pagina=paginar(resultado, request.args.get("pagina")),
        filtros=filtros,
        agencias=banco.agencias,
        agencia_buscada=agencia_buscada,
        somente_positivas=somente_positivas,
        total_contas=len(banco.contas),
    )


@app.route("/contas/novo", methods=["GET", "POST"])
def conta_novo():
    # Exibe o formulário de conta e cria uma conta vinculada ao cliente e à agência escolhida.
    if request.method == "GET":
        return render_template("conta_novo.html", ativo="contas", agencias=banco.agencias)
    try:
        agencia = obter_agencia(request.form.get("agencia", ""))
        numero = request.form.get("numero", "").strip()
        if numero == "":
            raise OperacaoInvalidaError("Número da conta inválido.")
        cliente = obter_cliente(limpar_cpf(request.form.get("cpf", "")))
        tipo = request.form.get("tipo", "corrente")
        conta = ContaFactory.criar(tipo, numero, cliente=cliente, agencia=agencia)
        banco.cadastrar_conta(conta, agencia)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("conta_novo"))
    flash(f"Conta {NOMES_TIPO[conta.tipo()]} cadastrada com sucesso!", "ok")
    return redirect(url_for("contas", agencia=agencia.numero))


@app.route("/contas/<numero>/extrato")
def conta_extrato(numero):
    # Mostra o extrato da conta: a corrente usa emitir_extrato() e a poupança lista as suas transações.
    try:
        conta = obter_conta(numero)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("contas"))
    if isinstance(conta, ContaCorrente):
        transacoes = conta.emitir_extrato()
    else:
        transacoes = list(conta.transacoes)
    # Mostra a transação mais recente primeiro (a ordenação é estável, então empates mantêm a ordem).
    transacoes = sorted(transacoes, key=lambda t: str(t.data), reverse=True)
    return render_template(
        "extrato.html",
        ativo="contas",
        conta=conta,
        transacoes=transacoes,
        eh_corrente=isinstance(conta, ContaCorrente),
    )


@app.route("/contas/<numero>/remover", methods=["POST"])
def conta_remover(numero):
    # Remove a conta da lista do titular; como a agência calcula as contas pelos clientes, ela some de lá também.
    try:
        conta = obter_conta(numero)
        conta.cliente.remover_conta(conta.numero)
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Conta {numero} removida com sucesso!", "ok")
    return redirect(request.referrer or url_for("contas"))


@app.route("/operacoes")
def operacoes():
    # Exibe a página que reúne as operações bancárias disponíveis.
    return render_template("operacoes.html", ativo="operacoes", resultado_saldo={})


@app.route("/operacoes/depositar", methods=["POST"])
def op_depositar():
    # Processa o depósito informado e mostra o resultado da operação.
    try:
        conta = obter_conta(request.form.get("numero_conta", ""))
        conta.depositar(ler_valor(request.form.get("valor", "")))
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Depósito realizado. Saldo atual: R$ {conta.saldo:.2f}", "ok")
    return redirect(url_for("operacoes"))


@app.route("/operacoes/sacar", methods=["POST"])
def op_sacar():
    # Processa o saque informado e mostra o resultado da operação.
    try:
        conta = obter_conta(request.form.get("numero_conta", ""))
        conta.sacar(ler_valor(request.form.get("valor", "")))
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Saque realizado. Saldo atual: R$ {conta.saldo:.2f}", "ok")
    return redirect(url_for("operacoes"))


@app.route("/operacoes/transferir", methods=["POST"])
def op_transferir():
    # Transfere o valor informado entre as contas de origem e destino (Pix enviado e Pix recebido).
    try:
        origem = obter_conta(request.form.get("numero_origem", ""))
        destino = obter_conta(request.form.get("numero_destino", ""))
        origem.transferir(destino, ler_valor(request.form.get("valor", "")))
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Transferência realizada. Saldo atual da origem: R$ {origem.saldo:.2f}", "ok")
    return redirect(url_for("operacoes"))


@app.route("/operacoes/saldo", methods=["POST"])
def op_saldo():
    # Consulta o saldo e o valor disponível de uma conta.
    numero = request.form.get("numero_conta", "").strip()
    try:
        conta = obter_conta(numero)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("operacoes"))
    texto = (
        f"Saldo: R$ {conta.get_saldo():.2f}\n"
        f"Disponível para uso: R$ {conta.saldo_disponivel():.2f}"
    )
    return render_template(
        "operacoes.html",
        ativo="operacoes",
        resultado_saldo={"numero": conta.numero, "texto": texto},
    )


@app.route("/operacoes/extrato", methods=["POST"])
def op_extrato():
    # Leva para a tela de extrato da conta informada no formulário.
    numero = request.form.get("numero_conta", "").strip()
    try:
        conta = obter_conta(numero)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("operacoes"))
    return redirect(url_for("conta_extrato", numero=conta.numero))


@app.route("/operacoes/pix", methods=["POST"])
def op_chave_pix():
    # Cadastra uma chave Pix na conta corrente (chave repetida vira erro).
    try:
        conta = obter_conta_corrente(request.form.get("numero_conta", ""))
        conta.cadastrar_chave_pix(request.form.get("chave", "").strip())
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Chave Pix cadastrada. A conta tem {len(conta.chaves_pix)} chave(s).", "ok")
    return redirect(url_for("operacoes"))


@app.route("/operacoes/tarifa", methods=["POST"])
def op_tarifa():
    # Cobra a tarifa mensal da conta corrente (registra um PAGAMENTO no extrato).
    try:
        conta = obter_conta_corrente(request.form.get("numero_conta", ""))
        conta.cobrar_tarifa_mensal()
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Tarifa mensal cobrada. Saldo atual: R$ {conta.saldo:.2f}", "ok")
    return redirect(url_for("operacoes"))


@app.route("/operacoes/rendimento", methods=["POST"])
def op_rendimento():
    # Aplica 1 mês de rendimento na poupança (agora é manual: o banco não aplica mais ao iniciar).
    try:
        conta = obter_conta_poupanca(request.form.get("numero_conta", ""))
        conta.aplicar_rendimento()
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Rendimento aplicado. Saldo atual: R$ {conta.saldo:.2f}", "ok")
    return redirect(url_for("operacoes"))


@app.route("/operacoes/projecao", methods=["POST"])
def op_projecao():
    # Mostra quanto a poupança teria depois de N meses, sem alterar o saldo.
    try:
        conta = obter_conta_poupanca(request.form.get("numero_conta", ""))
        meses = ler_meses(request.form.get("meses", ""))
        projecao = conta.consultar_projecao_rendimento(meses)
    except BancoError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("operacoes"))
    texto = (
        f"Saldo atual: R$ {conta.saldo:.2f}\n"
        f"Saldo projetado em {meses} mês(es): R$ {projecao:.2f}"
    )
    return render_template(
        "operacoes.html",
        ativo="operacoes",
        resultado_saldo={"numero": conta.numero, "texto": texto, "titulo": "Projeção de rendimento"},
    )


@app.route("/operacoes/resgate", methods=["POST"])
def op_resgate():
    # Retira todo o dinheiro da poupança de uma vez.
    try:
        conta = obter_conta_poupanca(request.form.get("numero_conta", ""))
        saldo_antes = conta.saldo
        conta.resgate_total()
    except BancoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Resgate total realizado: R$ {saldo_antes:.2f}. Saldo atual: R$ {conta.saldo:.2f}", "ok")
    return redirect(url_for("operacoes"))


@app.route("/dashboard")
def dashboard():
    # Monta e apresenta os indicadores atuais do banco, com o resumo de cada agência.
    return render_template(
        "dashboard.html",
        ativo="dashboard",
        dados=banco.montar_dashboard(),
        agencias=banco.agencias,
    )


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
