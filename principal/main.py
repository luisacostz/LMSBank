"""
Módulo: main.py
Autores: Luísa Costa, Sarah Beatriz e Murilo Santana
Descrição: Ponto de entrada da aplicação via console, gerenciando o menu interativo, entrada de dados e chamadas às operações do banco.
"""

# Importações de módulos internos
from banco import Banco
from cliente import Cliente
from conta import Conta, formatar_moeda
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from cpf import formatar_cpf, limpar_cpf, validar_cpf
from menu import menu
from relatorio import grafico_barras, grafico_linha, grafico_pizza, mensagem_meses

# Constantes
TIPOS_CONTA = {"1": "corrente", "2": "poupanca"}
NOMES_TIPO = {"corrente": "Corrente", "poupanca": "Poupança"}
LIMITE_LISTAGEM = 20


# Função para juntar as contas de todas as agências em uma lista só
def todas_contas(banco):
    return [conta for agencia in banco.agencias for conta in agencia.listar_contas()]


# Função para buscar uma agência pelo número
def obter_agencia(banco, numero):
    numero = str(numero).strip()
    for agencia in banco.agencias:
        if agencia.numero == numero:
            return agencia
    print("Agência não encontrada.")
    return None


# Função para exibir as agências disponíveis e ler a escolha do usuário
def escolher_agencia(banco):
    if not banco.agencias:
        print("O banco não tem agência cadastrada.")
        return None
    if len(banco.agencias) == 1:
        return banco.agencias[0]
    print("\nAgências disponíveis:")
    for agencia in banco.agencias:
        print(f"{agencia.numero} - {agencia.nome}")
    return obter_agencia(banco, input("Número da agência: "))


# Função para buscar um cliente pelo CPF
def obter_cliente(banco, cpf):
    cliente = banco.procurar_cliente(cpf)
    if cliente is None:
        print("Cliente não encontrado.")
        return None
    return cliente


# Função para buscar uma conta pelo número
def obter_conta(banco, numero):
    conta = banco.procurar_conta(numero)
    if conta is None:
        print("Conta não encontrada.")
        return None
    return conta


# Função para buscar uma conta e verificar se é conta corrente
def obter_conta_corrente(banco, numero):
    conta = obter_conta(banco, numero)
    if conta is None:
        return None
    if not isinstance(conta, ContaCorrente):
        print("Esta operação só existe para conta corrente.")
        return None
    return conta


# Função para buscar uma conta e verificar se é conta poupança
def obter_conta_poupanca(banco, numero):
    conta = obter_conta(banco, numero)
    if conta is None:
        return None
    if not isinstance(conta, ContaPoupanca):
        print("Esta operação só existe para conta poupança.")
        return None
    return conta


# Função para ler um valor monetário do teclado e converter para float
def ler_valor(rotulo):
    texto = input(rotulo).strip().replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        print("Valor inválido! Digite apenas números.")
        return None


# Função para ler um número inteiro do teclado
def ler_inteiro(rotulo):
    texto = input(rotulo).strip()
    try:
        return int(texto)
    except ValueError:
        print("Digite um número inteiro.")
        return None


# Função para exibir no console os dados de um cliente
def exibir_cliente(cliente):
    agencia = cliente.agencia.numero if cliente.agencia else "-"
    print(f"Nome: {cliente.nome}")
    print(f"CPF: {formatar_cpf(cliente.cpf)}")
    print(f"Email: {cliente.email}")
    print(f"Telefone: {cliente.telefone}")
    print(f"Agência: {agencia}")
    print(f"Contas: {len(cliente.contas)}")
    print(f"Saldo total: {formatar_moeda(cliente.saldo_total())}")


# Função para exibir no console o resumo de uma conta
def exibir_conta(conta):
    titular = conta.cliente.nome if conta.cliente else "-"
    agencia = conta.agencia.numero if conta.agencia else "-"
    tipo = NOMES_TIPO.get(conta.tipo(), conta.tipo())
    print(f"Conta {conta.numero} | {tipo} | Agência: {agencia} | Titular: {titular} | Saldo: {formatar_moeda(conta.get_saldo())}")


# Função para cadastrar um novo cliente em uma agência
def cadastrar_cliente(banco):
    agencia = escolher_agencia(banco)
    if agencia is None:
        return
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


# Função para listar os clientes de uma agência
def listar_clientes(banco):
    agencia = escolher_agencia(banco)
    if agencia is None:
        return
    clientes = agencia.get_clientes()
    if not clientes:
        print("\nNenhum cliente cadastrado nesta agência.")
        return
    print(f"\n--- CLIENTES DA AGENCIA {agencia.numero} ---")
    for cliente in clientes:
        print(f"{cliente.nome} | CPF: {formatar_cpf(cliente.cpf)} | Contas: {len(cliente.contas)} | Saldo total: {formatar_moeda(cliente.saldo_total())}")


# Função para consultar os dados de um cliente pelo CPF
def procurar_cliente(banco):
    cpf = limpar_cpf(input("CPF do cliente: "))
    cliente = obter_cliente(banco, cpf)
    if cliente is None:
        return
    print("\nDados:")
    exibir_cliente(cliente)


# Função para atualizar nome, telefone e email de um cliente
def atualizar_cadastro(banco):
    cpf = limpar_cpf(input("CPF do cliente: "))
    cliente = obter_cliente(banco, cpf)
    if cliente is None:
        return
    print("\nDeixe em branco para manter o valor atual.")
    nome = input(f"Nome [{cliente.nome}]: ").strip() or cliente.nome
    telefone = input(f"Telefone [{cliente.telefone}]: ").strip() or cliente.telefone
    email = input(f"Email [{cliente.email}]: ").strip() or cliente.email
    cliente.atualizar_cadastro(nome, telefone, email)
    print("Cadastro atualizado com sucesso!")


# Função para listar todas as agências cadastradas
def listar_agencias(banco):
    if not banco.agencias:
        print("\nNenhuma agência cadastrada.")
        return
    print("\n--- AGENCIAS ---")
    for agencia in banco.agencias:
        print(f"{agencia.numero} | {agencia.nome} | {agencia.endereco} | Clientes: {len(agencia.get_clientes())} | Contas: {len(agencia.listar_contas())}")


# Função para exibir os dados e o montante total de uma agência
def ver_agencia(banco):
    agencia = escolher_agencia(banco)
    if agencia is None:
        return
    print("\nDados:")
    print(f"Numero: {agencia.numero}")
    print(f"Nome: {agencia.nome}")
    print(f"Endereco: {agencia.endereco}")
    print(f"Clientes: {len(agencia.get_clientes())}")
    print(f"Contas: {len(agencia.listar_contas())}")
    print(f"Montante total: {formatar_moeda(agencia.montante_total())}")


# Função para cadastrar uma nova conta corrente ou poupança
def cadastrar_conta(banco):
    agencia = escolher_agencia(banco)
    if agencia is None:
        return
    numero = input("Numero da conta: ").strip()
    if numero == "":
        print("Número da conta inválido.")
        return
    if banco.procurar_conta(numero) is not None:
        print("Este numero de conta ja esta no sistema!")
        return
    cpf = limpar_cpf(input("CPF do titular: "))
    cliente = obter_cliente(banco, cpf)
    if cliente is None:
        return
    if cliente not in agencia.get_clientes():
        print(f"Este cliente não pertence à agência {agencia.numero}.")
        return
    print("\nTipos de conta disponíveis:")
    print("1 - Corrente")
    print("2 - Poupança")
    tipo = TIPOS_CONTA.get(input("Escolha o tipo da conta (1/2): ").strip())
    if tipo is None:
        print("Tipo de conta inválido.")
        return
    conta = banco.criar_conta(tipo, numero, cliente=cliente, agencia=agencia)
    if not banco.cadastrar_conta(conta, agencia):
        print("Conta não cadastrada: esse número já foi usado.")
        return
    print(f"Conta {NOMES_TIPO[tipo]} cadastrada com sucesso!")


# Função para listar as contas de uma agência
def listar_contas(banco):
    agencia = escolher_agencia(banco)
    if agencia is None:
        return
    contas = agencia.listar_contas()
    if not contas:
        print("\nNenhuma conta cadastrada nesta agência.")
        return
    print(f"\n--- CONTAS DA AGENCIA {agencia.numero} ---")
    for conta in contas:
        exibir_conta(conta)


# Função para buscar e exibir uma conta pelo número
def procurar_conta(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    exibir_conta(conta)


# Função para listar todas as contas de um cliente pelo CPF
def procurar_contas_por_cpf(banco):
    cpf = limpar_cpf(input("CPF do titular: "))
    cliente = obter_cliente(banco, cpf)
    if cliente is None:
        return
    contas = cliente.get_contas()
    if not contas:
        print("\nNenhuma conta encontrada para este CPF.")
        return
    for conta in contas:
        exibir_conta(conta)


# Função para remover uma conta após confirmação do usuário
def remover_conta(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    if conta.cliente is None:
        print("Esta conta não tem titular.")
        return
    exibir_conta(conta)
    # A conta precisa estar zerada para ser removida
    if conta.saldo > 0 and round(conta.saldo, 2) != 0:
        print("Saque ou resgate o saldo antes.")
        return
    if round(conta.saldo, 2) < 0:
        print("Deposite para zerar a conta antes.")
        return
    if input("Confirma a remoção da conta? (s/n): ").strip().lower() != "s":
        print("Remoção cancelada.")
        return
    conta.cliente.remover_conta(conta.numero)
    print("Conta removida com sucesso!")


# Função para remover um cliente (e as contas zeradas dele) após confirmação do usuário
def remover_cliente(banco):
    cliente = obter_cliente(banco, limpar_cpf(input("CPF do cliente: ")))
    if cliente is None:
        return
    exibir_cliente(cliente)
    situacao = banco.situacao_remocao(cliente)
    # Conta com saldo (positivo ou negativo) impede a remoção do cliente
    if situacao == "contas_com_saldo":
        print("Não é possível remover o cliente. Contas com saldo:")
        for conta in cliente.get_contas():
            if round(conta.saldo, 2) != 0:
                exibir_conta(conta)
        print("Saque, resgate ou deposite para zerar as contas antes.")
        return
    if situacao == "contas_zeradas":
        print("As contas zeradas do cliente também serão encerradas.")
    if input("Confirma a remoção do cliente? (s/n): ").strip().lower() != "s":
        print("Remoção cancelada.")
        return
    banco.remover_cliente(cliente.cpf)
    print("Cliente removido com sucesso! O histórico dele continua guardado.")


# Função para listar as contas encerradas (inclusive as de clientes removidos)
def listar_contas_encerradas(banco):
    contas = banco.contas_encerradas()
    if not contas:
        print("\nNenhuma conta encerrada.")
        return
    print(f"\n--- CONTAS ENCERRADAS ({len(contas)}) ---")
    for conta in contas[:LIMITE_LISTAGEM]:
        titular = conta.cliente.nome if conta.cliente else "-"
        print(f"Conta {conta.numero} | Titular: {titular} | Encerrada em: {conta.data_encerramento} | Saldo final: {formatar_moeda(conta.saldo)}")
    if len(contas) > LIMITE_LISTAGEM:
        print(f"... e mais {len(contas) - LIMITE_LISTAGEM} conta(s).")


# Função para procurar clientes pelo nome (ou parte dele)
def procurar_clientes_por_nome(banco):
    nome = input("Nome (ou parte dele): ").strip().lower()
    achados = [cliente for cliente in banco.clientes if nome and nome in cliente.nome.lower()]
    if not achados:
        print("Nenhum cliente encontrado.")
        return
    for cliente in achados[:LIMITE_LISTAGEM]:
        agencia = cliente.agencia.numero if cliente.agencia else "-"
        print(f"{cliente.nome} | CPF: {formatar_cpf(cliente.cpf)} | Agência: {agencia} | Contas: {len(cliente.contas)}")
    if len(achados) > LIMITE_LISTAGEM:
        print(f"... e mais {len(achados) - LIMITE_LISTAGEM} cliente(s) (total: {len(achados)}).")


# Função para mostrar o relatório de um cliente: pizza e, escolhendo uma conta, extrato, barras, linha e tendência
def relatorio_cliente(banco):
    cliente = obter_cliente(banco, limpar_cpf(input("CPF do cliente: ")))
    if cliente is None:
        return
    exibir_cliente(cliente)
    for conta in cliente.get_contas():
        exibir_conta(conta)
    for conta in cliente.contas_encerradas:
        print(f"(Encerrada em {conta.data_encerramento}) ", end="")
        exibir_conta(conta)
    # No console quem chama a função do gráfico faz o fig.show()
    grafico_pizza(cliente).show()
    numero = input("Numero da conta para ver extrato e gráficos (Enter para sair): ").strip()
    if not numero:
        return
    conta = None
    for candidata in cliente.get_contas() + cliente.contas_encerradas:
        if candidata.numero == numero:
            conta = candidata
    if conta is None:
        print("Essa conta não pertence ao cliente.")
        return
    mostrar_extrato(conta)
    grafico_barras(conta).show()
    grafico_linha(conta).show()
    if input("Ver em quantos meses a conta chega a um valor? (s/n): ").strip().lower() != "s":
        return
    alvo = ler_valor("Valor-alvo: ")
    if alvo is not None:
        print(mensagem_meses(conta, alvo))


# Função para consultar o saldo atual e o disponível de uma conta
def consultar_saldo(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    print(f"\nSaldo: {formatar_moeda(conta.get_saldo())}")
    print(f"Disponível para uso: {formatar_moeda(conta.saldo_disponivel())}")


# Função para realizar um depósito em uma conta
def depositar(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    valor = ler_valor("Valor do deposito: ")
    if valor is None:
        return
    if not Conta.valor_valido(valor):
        print("Valor inválido! Digite um valor maior que zero.")
        return
    conta.depositar(valor)
    print(f"Depósito realizado. Saldo atual: {formatar_moeda(conta.saldo)}")


# Função para realizar um saque em uma conta
def sacar(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    valor = ler_valor("Valor do saque: ")
    if valor is None:
        return
    if conta.sacar(valor):
        print(f"Saque realizado. Saldo atual: {formatar_moeda(conta.saldo)}")
    else:
        print("Saque não realizado: valor inválido ou saldo insuficiente.")


# Função para realizar uma transferência entre duas contas
def transferir(banco):
    origem = obter_conta(banco, input("Numero da conta de origem: ").strip())
    if origem is None:
        return
    destino = obter_conta(banco, input("Numero da conta destino: ").strip())
    if destino is None:
        return
    valor = ler_valor("Valor da transferencia: ")
    if valor is None:
        return
    if origem.transferir(destino, valor):
        print(f"Transferência realizada. Saldo atual da origem: {formatar_moeda(origem.saldo)}")
    else:
        print("Transferência não realizada: confira as contas, o valor e o saldo.")


# Função para mostrar o extrato de uma conta (a corrente tem o dela; a poupança usa o mesmo formato)
def mostrar_extrato(conta):
    if hasattr(conta, "emitir_extrato"):
        conta.emitir_extrato()
        return
    print(f"\n--- EXTRATO DA CONTA {conta.numero} ---")
    if not conta.transacoes:
        print("Nenhuma transação registrada.")
    for transacao, saldo_depois in zip(conta.transacoes, conta.saldos_apos_transacoes()):
        data = transacao.data.strftime("%d/%m/%Y")
        sinal = "+" if transacao.e_entrada() else "-"
        print(f"{data} | {transacao.descricao()} | {sinal} {formatar_moeda(transacao.valor)} | Saldo: {formatar_moeda(saldo_depois)}")
    print(f"Saldo atual: {formatar_moeda(conta.saldo)}")


# Função para exibir o extrato de uma conta pelo número
def extrato(banco):
    conta = obter_conta(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    mostrar_extrato(conta)


# Função para cadastrar uma chave Pix em uma conta corrente
def cadastrar_chave_pix(banco):
    conta = obter_conta_corrente(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    if conta.cadastrar_chave_pix(input("Chave Pix: ")):
        print("Chave Pix cadastrada com sucesso!")
    else:
        print("Chave Pix não cadastrada: está vazia ou já existe nesta conta.")


# Função para cobrar a tarifa mensal de uma conta corrente
def cobrar_tarifa(banco):
    conta = obter_conta_corrente(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    if conta.tarifa_mensal <= 0:
        print("Esta conta é isenta de tarifa mensal.")
        return
    if conta.tarifa_mensal > conta.saldo_disponivel():
        print("Saldo insuficiente para cobrar a tarifa.")
        return
    conta.cobrar_tarifa_mensal()
    print(f"Tarifa de {formatar_moeda(conta.tarifa_mensal)} cobrada. Saldo atual: {formatar_moeda(conta.saldo)}")


# Função para aplicar 1 mês de rendimento em uma conta poupança
def aplicar_rendimento(banco):
    conta = obter_conta_poupanca(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    saldo_antes = conta.saldo
    conta.aplicar_rendimento()
    ganho = conta.saldo - saldo_antes
    if ganho <= 0:
        print("Não há saldo para render.")
        return
    print(f"Rendimento de {formatar_moeda(ganho)} aplicado. Saldo atual: {formatar_moeda(conta.saldo)}")


# Função para calcular a projeção de rendimento de uma conta poupança
def projecao_rendimento(banco):
    conta = obter_conta_poupanca(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    meses = ler_inteiro("Quantidade de meses: ")
    if meses is None:
        return
    if meses < 1:
        print("A quantidade de meses deve ser maior que zero.")
        return
    ganho = conta.consultar_projecao_rendimento(meses)
    print(f"Rendimento projetado em {meses} mês(es): {formatar_moeda(ganho)}")
    print(f"Saldo projetado: {formatar_moeda(conta.saldo + ganho)}")


# Função para realizar o resgate total de uma conta poupança
def resgate_total(banco):
    conta = obter_conta_poupanca(banco, input("Numero da conta: ").strip())
    if conta is None:
        return
    valor = conta.resgate_total()
    if valor == 0:
        print("Não há saldo para resgatar.")
        return
    print(f"Resgate de {formatar_moeda(valor)} realizado. Saldo atual: {formatar_moeda(conta.saldo)}")


# Função para exibir o montante financeiro total do banco
def montante_total(banco):
    total = sum(agencia.montante_total() for agencia in banco.agencias)
    print("\n--- RELATORIO DO BANCO ---")
    print(f"\nO montante total do banco é: {formatar_moeda(total)}\n")


# Função para listar as contas com saldo positivo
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


# Função para exibir a conta com maior saldo no banco
def conta_maior_saldo(banco):
    conta = max(todas_contas(banco), key=lambda c: c.saldo, default=None)
    if conta is None:
        print("\nNenhuma conta cadastrada.\n")
        return
    print(f"\nMaior saldo: conta {conta.numero} com {formatar_moeda(conta.saldo)}\n")


# Função para exibir a conta com menor saldo no banco
def conta_menor_saldo(banco):
    conta = min(todas_contas(banco), key=lambda c: c.saldo, default=None)
    if conta is None:
        print("\nNenhuma conta cadastrada.\n")
        return
    print(f"\nMenor saldo: conta {conta.numero} com {formatar_moeda(conta.saldo)}\n")


# Função para exibir o painel geral (Dashboard) do banco
def mostrar_dashboard(banco):
    dados = banco.montar_dashboard()
    maior_conta = dados.maior_saldo_conta or "-"
    menor_conta = dados.menor_saldo_conta or "-"
    print("\n===== DASHBOARD LMS BANK =====")
    print(f"Número de clientes: {dados.num_clientes}")
    print(f"Número de agências: {dados.num_agencias}")
    print(f"Número de contas:   {dados.num_contas}")
    print(f"Saldo total:        {formatar_moeda(dados.saldo_total)}")
    print(f"Saldo médio:        {formatar_moeda(dados.saldo_medio)}")
    print(f"Maior saldo:        {formatar_moeda(dados.maior_saldo)} (conta {maior_conta})")
    print(f"Menor saldo:        {formatar_moeda(dados.menor_saldo)} (conta {menor_conta})")
    print("==============================\n")

# Dicionário que mapeia as opções do menu para as funções correspondentes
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
    "27": remover_cliente,
    "28": listar_contas_encerradas,
    "29": relatorio_cliente,
    "30": procurar_clientes_por_nome,
}


# Função principal que controla o fluxo do programa, exibindo o menu e chamando as funções correspondentes às opções escolhidas pelo usuário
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
            acao(banco)
    finally:
        banco.encerrar()


if __name__ == "__main__":
    main()
