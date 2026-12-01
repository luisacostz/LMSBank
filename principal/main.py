"""
Módulo: main.py
Descrição: Ponto de entrada da aplicação via console, gerenciando o menu interativo, entrada de dados e chamadas às operações do banco.
"""

from banco import Banco
from cliente import Cliente
from conta_corrente import ContaCorrente
from conta_factory import ContaFactory
from conta_poupanca import ContaPoupanca
from cpf import formatar_cpf, limpar_cpf, validar_cpf
from excecoes import BancoError, OperacaoInvalidaError, ValorInvalidoError
from menu import menu
# Importa as constantes das transações para saber quais movimentos são entrada (+) e saída (-)
from transacao import DEPOSITO, PIX_RECEBIDO, RENDIMENTO

# Mapeia as opções numéricas do console para os tipos internos de conta e seus nomes de exibição
TIPOS_CONTA = {"1": "corrente", "2": "poupanca"}
NOMES_TIPO = {"corrente": "Corrente", "poupanca": "Poupança"}
# Transações que aumentam o saldo (aparecem com + no extrato)
ENTRADAS = (DEPOSITO, RENDIMENTO, PIX_RECEBIDO)
# Quantas contas aparecem nas listagens muito grandes (o resto vira só uma contagem)
LIMITE_LISTAGEM = 20


# Junta as contas de todas as agências em uma lista só
def todas_contas(banco):
    return [conta for agencia in banco.agencias for conta in agencia.listar_contas()]


# Busca uma agência pelo número ou lança erro caso não exista
def obter_agencia(banco, numero):
    numero = str(numero).strip()
    for agencia in banco.agencias:
        if agencia.numero == numero:
            return agencia
    raise OperacaoInvalidaError("Agência não encontrada.")


# Mostra as agências e pede o número de uma. Se o banco tiver só uma, usa ela direto
def escolher_agencia(banco):
    if not banco.agencias:
        raise OperacaoInvalidaError("O banco não tem agência cadastrada.")
    if len(banco.agencias) == 1:
        return banco.agencias[0]
    print("\nAgências disponíveis:")
    for agencia in banco.agencias:
        print(f"{agencia.numero} - {agencia.nome}")
    return obter_agencia(banco, input("Número da agência: "))


# Busca um cliente pelo CPF ou lança erro caso não exista
def obter_cliente(banco, cpf):
    cliente = banco.procurar_cliente(cpf)
    if cliente is None:
        raise OperacaoInvalidaError("Cliente não encontrado.")
    return cliente


# Busca uma conta pelo número ou lança erro caso não exista
def obter_conta(banco, numero):
    conta = banco.procurar_conta(numero)
    if conta is None:
        raise OperacaoInvalidaError("Conta não encontrada.")
    return conta


# Busca uma conta pelo número e confere se é corrente (extrato, Pix e tarifa só existem nela)
def obter_conta_corrente(banco, numero):
    conta = obter_conta(banco, numero)
    if not isinstance(conta, ContaCorrente):
        raise OperacaoInvalidaError("Esta operação só existe para conta corrente.")
    return conta


# Busca uma conta pelo número e confere se é poupança (rendimento, projeção e resgate só existem nela)
def obter_conta_poupanca(banco, numero):
    conta = obter_conta(banco, numero)
    if not isinstance(conta, ContaPoupanca):
        raise OperacaoInvalidaError("Esta operação só existe para conta poupança.")
    return conta


# Lê um valor monetário do teclado e converte para float
def ler_valor(rotulo):
    texto = input(rotulo).strip().replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        raise ValorInvalidoError("Valor inválido! Digite apenas números.")


# Lê um número inteiro do teclado (usado na quantidade de meses da projeção)
def ler_inteiro(rotulo):
    texto = input(rotulo).strip()
    try:
        return int(texto)
    except ValueError:
        raise ValorInvalidoError("Digite um número inteiro.")


# Exibe no console os dados completos de um cliente
def exibir_cliente(cliente):
    agencia = cliente.agencia.numero if cliente.agencia else "-"
    print(f"Nome: {cliente.nome}")
    print(f"CPF: {formatar_cpf(cliente.cpf)}")
    print(f"Email: {cliente.email}")
    print(f"Telefone: {cliente.telefone}")
    print(f"Agência: {agencia}")
    print(f"Contas: {len(cliente.contas)}")
    print(f"Saldo total: R$ {cliente.saldo_total():.2f}")


# Exibe no console o resumo de uma conta
def exibir_conta(conta):
    titular = conta.cliente.nome if conta.cliente else "-"
    agencia = conta.agencia.numero if conta.agencia else "-"
    tipo = NOMES_TIPO.get(conta.tipo(), conta.tipo())
    print(f"Conta {conta.numero} | {tipo} | Agência: {agencia} | Titular: {titular} | Saldo: R$ {conta.get_saldo():.2f}")


# Exibe uma linha do extrato: data, tipo e valor (+ entrada, - saída)
def exibir_transacao(transacao):
    sinal = "+" if transacao.tipo in ENTRADAS else "-"
    data = transacao.data.strftime("%d/%m/%Y")
    print(f"{data} | {transacao.tipo:<12} | {sinal} R$ {transacao.valor:.2f}")


# Escolhe a agência, solicita os dados, valida o CPF e cadastra um novo cliente nela
def cadastrar_cliente(banco):
    agencia = escolher_agencia(banco)
    cpf = limpar_cpf(input("CPF do cliente: "))
    if not validar_cpf(cpf):
        print("CPF inválido! Precisa ter 11 números e os 2 últimos dígitos (verificadores) corretos.")
        return
    if banco.procurar_cliente(cpf) is not None:
        print("Este CPF já está cadastrado no sistema!")
        return
    nome = input("Nome do cliente: ")
    email = input("Email: ")
    telefone = input("Telefone: ")
    cliente = Cliente(nome=nome, cpf=cpf, email=email, telefone=telefone)
    banco.cadastrar_cliente(cliente, agencia)
    print(f"Cliente cadastrado com sucesso na agência {agencia.numero}!")


# Lista os clientes de uma agência escolhida
def listar_clientes(banco):
    agencia = escolher_agencia(banco)
    clientes = agencia.get_clientes()
    if not clientes:
        print("\nNenhum cliente cadastrado nesta agência.")
        return
    print(f"\n--- CLIENTES DA AGENCIA {agencia.numero} ---")
    for cliente in clientes:
        print(f"{cliente.nome} | CPF: {formatar_cpf(cliente.cpf)} | Contas: {len(cliente.contas)} | Saldo total: R$ {cliente.saldo_total():.2f}")


# Consulta e exibe os dados de um cliente a partir do CPF
def procurar_cliente(banco):
    cpf = limpar_cpf(input("CPF do cliente: "))
    cliente = obter_cliente(banco, cpf)
    print("\nDados:")
    exibir_cliente(cliente)


# Atualiza nome, telefone e email de um cliente. Se o campo ficar em branco, mantém o valor atual
def atualizar_cadastro(banco):
    cpf = limpar_cpf(input("CPF do cliente: "))
    cliente = obter_cliente(banco, cpf)
    print("\nDeixe em branco para manter o valor atual.")
    nome = input(f"Nome [{cliente.nome}]: ").strip() or cliente.nome
    telefone = input(f"Telefone [{cliente.telefone}]: ").strip() or cliente.telefone
    email = input(f"Email [{cliente.email}]: ").strip() or cliente.email
    cliente.atualizar_cadastro(nome, telefone, email)
    print("Cadastro atualizado com sucesso!")


# Lista todas as agências com a quantidade de clientes e de contas de cada uma
def listar_agencias(banco):
    if not banco.agencias:
        print("\nNenhuma agência cadastrada.")
        return
    print("\n--- AGENCIAS ---")
    for agencia in banco.agencias:
        print(f"{agencia.numero} | {agencia.nome} | {agencia.endereco} | Clientes: {len(agencia.get_clientes())} | Contas: {len(agencia.listar_contas())}")


# Exibe os dados e o montante total de uma agência escolhida
def ver_agencia(banco):
    agencia = escolher_agencia(banco)
    print("\nDados:")
    print(f"Numero: {agencia.numero}")
    print(f"Nome: {agencia.nome}")
    print(f"Endereco: {agencia.endereco}")
    print(f"Clientes: {len(agencia.get_clientes())}")
    print(f"Contas: {len(agencia.listar_contas())}")
    print(f"Montante total: R$ {agencia.montante_total():.2f}")


# Escolhe a agência e cria uma nova conta (Corrente ou Poupança) para um cliente que pertença a ela
def cadastrar_conta(banco):
    agencia = escolher_agencia(banco)
    numero = input("Numero da conta: ").strip()
    if numero == "":
        print("Número da conta inválido.")
        return
    if banco.procurar_conta(numero) is not None:
        print("Este numero de conta ja esta no sistema!")
        return
    cpf = limpar_cpf(input("CPF do titular: "))
    cliente = obter_cliente(banco, cpf)
    # A conta só pode ser aberta na agência em que o cliente está cadastrado
    if cliente not in agencia.get_clientes():
        raise OperacaoInvalidaError(f"Este cliente não pertence à agência {agencia.numero}.")
    print("\nTipos de conta disponíveis:")
    print("1 - Corrente")
    print("2 - Poupança")
    tipo = TIPOS_CONTA.get(input("Escolha o tipo da conta (1/2): ").strip())
    if tipo is None:
        print("Tipo de conta inválido.")
        return
    conta = ContaFactory.criar(tipo, numero, cliente=cliente, agencia=agencia)
    banco.cadastrar_conta(conta, agencia)
    print(f"Conta {NOMES_TIPO[tipo]} cadastrada com sucesso!")


# Lista as contas de uma agência escolhida
def listar_contas(banco):
    agencia = escolher_agencia(banco)
    contas = agencia.listar_contas()
    if not contas:
        print("\nNenhuma conta cadastrada nesta agência.")
        return
    print(f"\n--- CONTAS DA AGENCIA {agencia.numero} ---")
    for conta in contas:
        exibir_conta(conta)


# Busca e exibe uma conta específica pelo número
def procurar_conta(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    exibir_conta(conta)


# Lista todas as contas pertencentes a um determinado CPF
def procurar_contas_por_cpf(banco):
    cpf = limpar_cpf(input("CPF do titular: "))
    cliente = obter_cliente(banco, cpf)
    contas = cliente.get_contas()
    if not contas:
        print("\nNenhuma conta encontrada para este CPF.")
        return
    for conta in contas:
        exibir_conta(conta)


# Remove uma conta do titular, depois de pedir confirmação
def remover_conta(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    if conta.cliente is None:
        raise OperacaoInvalidaError("Esta conta não tem titular.")
    exibir_conta(conta)
    if input("Confirma a remoção da conta? (s/n): ").strip().lower() != "s":
        print("Remoção cancelada.")
        return
    conta.cliente.remover_conta(conta.numero)
    print("Conta removida com sucesso!")


# Exibe o saldo atual e o saldo disponível (considerando o limite) de uma conta
def consultar_saldo(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    print(f"\nSaldo: R$ {conta.get_saldo():.2f}")
    print(f"Disponível para uso: R$ {conta.saldo_disponivel():.2f}")


# Realiza um depósito na conta informada
def depositar(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    conta.depositar(ler_valor("Valor do deposito: "))
    print(f"Depósito realizado. Saldo atual: R$ {conta.saldo:.2f}")


# Realiza um saque na conta informada
def sacar(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    conta.sacar(ler_valor("Valor do saque: "))
    print(f"Saque realizado. Saldo atual: R$ {conta.saldo:.2f}")


# Realiza uma transferência entre duas contas
def transferir(banco):
    origem = obter_conta(banco, input("Numero da conta de origem: ").strip())
    destino = obter_conta(banco, input("Numero da conta destino: ").strip())
    origem.transferir(destino, ler_valor("Valor da transferencia: "))
    print(f"Transferência realizada. Saldo atual da origem: R$ {origem.saldo:.2f}")


# Exibe o extrato (lista de transações) de uma conta corrente
def extrato(banco):
    conta = obter_conta_corrente(banco, input("Numero da conta: ").strip())
    transacoes = conta.emitir_extrato()
    print(f"\n--- EXTRATO DA CONTA {conta.numero} ---")
    if not transacoes:
        print("Nenhuma transação registrada.")
    for transacao in transacoes:
        exibir_transacao(transacao)
    print(f"Saldo atual: R$ {conta.saldo:.2f}")


# Cadastra uma chave Pix em uma conta corrente
def cadastrar_chave_pix(banco):
    conta = obter_conta_corrente(banco, input("Numero da conta: ").strip())
    conta.cadastrar_chave_pix(input("Chave Pix: "))
    print("Chave Pix cadastrada com sucesso!")


# Cobra a tarifa mensal de uma conta corrente
def cobrar_tarifa(banco):
    conta = obter_conta_corrente(banco, input("Numero da conta: ").strip())
    valor = conta.cobrar_tarifa_mensal()
    if valor == 0:
        print("Esta conta é isenta de tarifa mensal.")
        return
    print(f"Tarifa de R$ {valor:.2f} cobrada. Saldo atual: R$ {conta.saldo:.2f}")


# Aplica 1 mês de rendimento em uma conta poupança (o rendimento agora é manual)
def aplicar_rendimento(banco):
    conta = obter_conta_poupanca(banco, input("Numero da conta: ").strip())
    ganho = conta.aplicar_rendimento()
    if ganho == 0:
        print("Não há saldo para render.")
        return
    print(f"Rendimento de R$ {ganho:.2f} aplicado. Saldo atual: R$ {conta.saldo:.2f}")


# Mostra quanto uma poupança renderia em N meses, sem alterar o saldo
def projecao_rendimento(banco):
    conta = obter_conta_poupanca(banco, input("Numero da conta: ").strip())
    meses = ler_inteiro("Quantidade de meses: ")
    ganho = conta.consultar_projecao_rendimento(meses)
    print(f"Rendimento projetado em {meses} mês(es): R$ {ganho:.2f}")
    print(f"Saldo projetado: R$ {conta.saldo + ganho:.2f}")


# Saca todo o saldo de uma conta poupança
def resgate_total(banco):
    conta = obter_conta_poupanca(banco, input("Numero da conta: ").strip())
    valor = conta.resgate_total()
    print(f"Resgate de R$ {valor:.2f} realizado. Saldo atual: R$ {conta.saldo:.2f}")


# Exibe o montante financeiro total do banco (soma de todas as agências)
def montante_total(banco):
    total = sum(agencia.montante_total() for agencia in banco.agencias)
    print("\n--- RELATORIO DO BANCO ---")
    print(f"\nO montante total do banco é: R$ {total:.2f}\n")


# Filtra e exibe as contas com saldo positivo (mostra só as primeiras e o total)
def contas_saldo_positivo(banco):
    positivas = list(filter(lambda conta: conta.saldo > 0, todas_contas(banco)))
    print("\n--- CONTAS COM SALDO POSITIVO ---")
    if not positivas:
        print("Nenhuma conta com saldo positivo.")
    for conta in positivas[:LIMITE_LISTAGEM]:
        exibir_conta(conta)
    if len(positivas) > LIMITE_LISTAGEM:
        print(f"... e mais {len(positivas) - LIMITE_LISTAGEM} contas (total: {len(positivas)}).")
    print()


# Exibe a conta com o maior saldo do banco
def conta_maior_saldo(banco):
    conta = max(todas_contas(banco), key=lambda c: c.saldo, default=None)
    if conta is None:
        print("\nNenhuma conta cadastrada.\n")
        return
    print(f"\nMaior saldo: conta {conta.numero} com R$ {conta.saldo:.2f}\n")


# Exibe a conta com o menor saldo do banco
def conta_menor_saldo(banco):
    conta = min(todas_contas(banco), key=lambda c: c.saldo, default=None)
    if conta is None:
        print("\nNenhuma conta cadastrada.\n")
        return
    print(f"\nMenor saldo: conta {conta.numero} com R$ {conta.saldo:.2f}\n")


# Exibe o painel geral (Dashboard) com os indicadores consolidados do banco
def mostrar_dashboard(banco):
    dados = banco.montar_dashboard()
    maior_conta = dados.maior_saldo_conta or "-"
    menor_conta = dados.menor_saldo_conta or "-"
    print("\n===== DASHBOARD LMS BANK =====")
    print(f"Número de clientes: {dados.num_clientes}")
    print(f"Número de agências: {dados.num_agencias}")
    print(f"Número de contas:   {dados.num_contas}")
    print(f"Saldo total:        R$ {dados.saldo_total:.2f}")
    print(f"Saldo médio:        R$ {dados.saldo_medio:.2f}")
    print(f"Maior saldo:        R$ {dados.maior_saldo:.2f} (conta {maior_conta})")
    print(f"Menor saldo:        R$ {dados.menor_saldo:.2f} (conta {menor_conta})")
    print("==============================\n")


# Dicionário que associa cada opção do menu à sua respectiva função
ACOES = {
    "1": cadastrar_cliente,
    "2": listar_clientes,
    "3": procurar_cliente,
    "4": atualizar_cadastro,
    "5": listar_agencias,
    "6": ver_agencia,
    "7": cadastrar_conta,
    "8": listar_contas,
    "9": procurar_conta,
    "10": procurar_contas_por_cpf,
    "11": remover_conta,
    "12": consultar_saldo,
    "13": depositar,
    "14": sacar,
    "15": transferir,
    "16": extrato,
    "17": cadastrar_chave_pix,
    "18": cobrar_tarifa,
    "19": aplicar_rendimento,
    "20": projecao_rendimento,
    "21": resgate_total,
    "22": montante_total,
    "23": contas_saldo_positivo,
    "24": conta_maior_saldo,
    "25": conta_menor_saldo,
    "26": mostrar_dashboard,
}


# Função principal que controla o ciclo de vida do banco e o loop do menu
def main():
    banco = Banco.get_instancia()
    banco.iniciar()
    try:
        while True:
            menu()
            opcao = input("Escolha uma opcao: ").strip()
            if opcao == "0":
                print("\nObrigado. Volte sempre! | LMS Bank.")
                break
            acao = ACOES.get(opcao)
            if acao is None:
                print("\nOpção inválida! Tente novamente.")
                continue
            try:
                acao(banco)
            except BancoError as erro:
                print(f"\n{erro}")
    finally:
        banco.encerrar()


# Executa a aplicação apenas quando o arquivo é rodado diretamente
if __name__ == "__main__":
    main()
