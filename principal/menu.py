'''
Módulo: menu.py
Autores: Luísa Costa, Murilo Santana e Sarah Beatriz
Descrição: Exibe o menu de opções do programa.
'''


# Exibe o menu principal organizado por categorias (clientes, agências, contas, operações e relatórios)
def menu():
    print("\n--- CLIENTES ---")
    print("1 - Cadastrar Cliente")
    print("2 - Listar Clientes de uma Agencia")
    print("3 - Procurar Cliente por CPF")
    print("4 - Atualizar cadastro do Cliente")
    print("--- AGENCIAS ---")
    print("5 - Listar Agencias")
    print("6 - Ver dados de uma Agencia")
    print("--- CONTAS ---")
    print("7 - Cadastrar Conta")
    print("8 - Listar Contas de uma Agencia")
    print("9 - Procurar Conta por número")
    print("10 - Procurar Contas por CPF")
    print("11 - Remover Conta")
    print("--- OPERACOES ---")
    print("12 - Consultar Saldo")
    print("13 - Depositar")
    print("14 - Sacar")
    print("15 - Transferir")
    print("16 - Extrato (corrente)")
    print("17 - Cadastrar chave Pix (corrente)")
    print("18 - Cobrar tarifa mensal (corrente)")
    print("19 - Aplicar rendimento (poupança)")
    print("20 - Projeção de rendimento (poupança)")
    print("21 - Resgate total (poupança)")
    print("--- RELATORIOS ---")
    print("22 - Montante total do banco")
    print("23 - Contas com saldo positivo")
    print("24 - Conta com maior saldo")
    print("25 - Conta com menor saldo")
    print("26 - Dashboard do banco")
    print("0 - Sair")
