'''
Teste de unidade para o módulo "banco" do pacote "principal"
Autores: Luisa Costa, Murilo Santana e Sarah Beatriz
Descrição: Este módulo contém testes para a classe Banco: leitura e gravação do JSON
(lista de agências com clientes e contas dentro), busca em todas as agências,
cadastros e indicadores do dashboard.
'''

# Lê e escreve o arquivo JSON usado nos cenários de persistência.
import json
# Monta o caminho do arquivo de dados do professor.
import os

# Disponibiliza fixtures e verificações auxiliares do pytest.
import pytest

# Importa a classe principal que está sendo testada.
from banco import Banco
# Importa a entidade usada nos testes de cadastro de clientes.
from cliente import Cliente
# Importa o tipo concreto esperado para contas correntes.
from conta_corrente import ContaCorrente
# Importa o tipo concreto esperado para contas poupança.
from conta_poupanca import ContaPoupanca

# Dados de teste no mesmo formato do JSON do professor: lista de agências,
# com os clientes dentro de cada agência e as contas dentro de cada cliente.
DADOS = [
    {
        "numero": "0001",
        "nome": "Sede",
        "endereco": "Rua A",
        "clientes": [
            {
                "nome": "Alice",
                "cpf": "529.982.247-25",
                "telefone": "(79) 99999-0001",
                "email": "a@a.com",
                "contas": [
                    {
                        "tipo": "ContaCorrente",
                        "numero": "1",
                        "saldo": 100.0,
                        "agencia": "0001",
                        "limiteChequeEspecial": 500.0,
                        "tarifaMensal": 10.0,
                        "chavesPix": ["a@a.com"],
                        "transacoes": [{"tipo": "DEPOSITO", "valor": 100.0, "data": "2026-10-01"}],
                    },
                    {
                        "tipo": "ContaPoupanca",
                        "numero": "2",
                        "saldo": 200.0,
                        "agencia": "0001",
                        "taxaRendimento": 0.005,
                        "transacoes": [],
                    },
                ],
            }
        ],
    },
    {
        "numero": "0002",
        "nome": "Filial",
        "endereco": "Rua C",
        "clientes": [
            {
                "nome": "Bruno",
                "cpf": "111.444.777-35",
                "telefone": "(79) 99999-0002",
                "email": "b@b.com",
                "contas": [
                    {
                        "tipo": "ContaCorrente",
                        "numero": "3",
                        "saldo": 300.0,
                        "agencia": "0002",
                        "limiteChequeEspecial": 1000.0,
                        "tarifaMensal": 0.0,
                        "chavesPix": [],
                        "transacoes": [],
                    }
                ],
            }
        ],
    },
]


@pytest.fixture
def caminho(tmp_path):
    # Prepara um arquivo temporário de banco e o fornece ao teste que solicitou a fixture.
    arquivo = tmp_path / "dados.json"
    arquivo.write_text(json.dumps(DADOS), encoding="utf-8")
    return str(arquivo)


@pytest.fixture
def banco(caminho):
    # Fornece um banco já carregado com os dados de teste.
    banco = Banco()
    banco.iniciar(caminho)
    return banco


def test_get_instancia_devolve_sempre_o_mesmo_objeto():
    # Confirma que o acesso repetido ao singleton devolve o mesmo objeto.
    assert Banco.get_instancia() is Banco.get_instancia()


def test_iniciar_cria_objetos_e_liga_tudo(banco):
    # Verifica a reconstrução da hierarquia agência -> cliente -> conta a partir do JSON.
    assert [agencia.numero for agencia in banco.agencias] == ["0001", "0002"]
    assert len(banco.clientes) == 2
    assert len(banco.contas) == 3
    alice = banco.procurar_cliente("529.982.247-25")
    assert len(alice.contas) == 2
    assert all(conta.cliente is alice for conta in alice.contas)
    assert all(conta.agencia is banco.agencias[0] for conta in alice.contas)
    assert isinstance(banco.procurar_conta("1"), ContaCorrente)
    assert isinstance(banco.procurar_conta("2"), ContaPoupanca)
    assert banco.procurar_conta("3").agencia is banco.agencias[1]


def test_iniciar_nao_aplica_rendimento_da_poupanca(banco):
    # Confirma que o rendimento agora é manual: iniciar não altera o saldo da poupança.
    assert banco.procurar_conta("2").saldo == 200.0
    assert banco.procurar_conta("2").transacoes == []


def test_iniciar_sem_arquivo_comeca_vazio(tmp_path):
    # Confirma que um arquivo ausente resulta em um banco sem agências.
    banco = Banco()
    banco.iniciar(str(tmp_path / "nao_existe.json"))
    assert banco.agencias == []
    assert banco.clientes == []
    assert banco.contas == []


def test_iniciar_de_novo_nao_duplica_dados(banco, caminho):
    # Confirma que reler o arquivo substitui os dados em memória em vez de acumular.
    banco.iniciar(caminho)
    assert len(banco.agencias) == 2
    assert len(banco.contas) == 3


def test_encerrar_grava_e_iniciar_le_de_volta(banco, tmp_path):
    # Confirma que o estado gravado pode ser carregado novamente sem perder dados.
    banco.procurar_conta("1").depositar(50.0)
    saida = str(tmp_path / "saida.json")
    banco.encerrar(saida)
    outro = Banco()
    outro.iniciar(saida)
    assert outro.procurar_conta("1").get_saldo() == pytest.approx(150.0)
    assert len(outro.procurar_conta("1").transacoes) == 2
    assert outro.procurar_conta("2").tipo() == "poupanca"
    assert outro.agencias[1].nome == "Filial"


def test_encerrar_so_grava_no_json(banco, caminho):
    # Confirma que as alterações em memória só chegam ao arquivo ao encerrar.
    banco.procurar_conta("1").depositar(50.0)
    conteudo = json.load(open(caminho, encoding="utf-8"))
    assert conteudo[0]["clientes"][0]["contas"][0]["saldo"] == 100.0


def test_encerrar_mantem_o_formato_do_json_do_professor(banco, tmp_path):
    # Confirma que gravar sem mexer em nada devolve exatamente o mesmo conteúdo (chaves em camelCase, CPF formatado).
    saida = str(tmp_path / "saida.json")
    banco.encerrar(saida)
    gravado = json.load(open(saida, encoding="utf-8"))
    # Tira os campos novos do histórico antes de comparar
    for agencia in gravado:
        for cliente in agencia["clientes"]:
            cliente.pop("ativo")
            for conta in cliente["contas"]:
                conta.pop("ativa")
                conta.pop("data_encerramento")
    assert gravado == DADOS


def test_procurar_agencia(banco):
    # Verifica a busca de agência por número, com e sem espaços, e o caso inexistente.
    assert banco.procurar_agencia("0002").nome == "Filial"
    assert banco.procurar_agencia(" 0001 ").nome == "Sede"
    assert banco.procurar_agencia("9999") is None


def test_procurar_cliente_em_todas_as_agencias(banco):
    # Verifica que a busca por CPF encontra clientes de qualquer agência, formatado ou não.
    assert banco.procurar_cliente("529.982.247-25").nome == "Alice"
    assert banco.procurar_cliente("11144477735").nome == "Bruno"
    assert banco.procurar_cliente("00000000000") is None


def test_procurar_conta_em_todas_as_agencias(banco):
    # Verifica que a busca por número encontra contas de qualquer agência.
    assert banco.procurar_conta("1").numero == "1"
    assert banco.procurar_conta(" 3 ").cliente.nome == "Bruno"
    assert banco.procurar_conta("999") is None


def test_cadastrar_cliente_na_agencia_escolhida(banco):
    # Verifica que o cliente novo entra na agência escolhida e passa a ser encontrado pelo banco.
    carla = Cliente(nome="Carla", cpf="390.533.447-05")
    filial = banco.procurar_agencia("0002")
    banco.cadastrar_cliente(carla, filial)
    assert carla in filial.get_clientes()
    assert carla not in banco.agencias[0].get_clientes()
    assert banco.procurar_cliente("390.533.447-05") is carla
    assert len(banco.clientes) == 3


def test_cadastrar_cliente_duplicado_falha_mesmo_em_outra_agencia(banco):
    # Confirma que o banco rejeita um CPF já cadastrado em qualquer agência.
    assert banco.cadastrar_cliente(Cliente(nome="Outra", cpf="52998224725"), banco.agencias[1]) == False


def test_cadastrar_cliente_sem_agencia_falha():
    # Confirma que o cadastro exige uma agência escolhida.
    banco = Banco()
    assert banco.cadastrar_cliente(Cliente(nome="Carla", cpf="39053344705"), None) == False


def test_cadastrar_conta_liga_cliente_e_agencia(banco):
    # Verifica o cadastro da conta e seus vínculos com o cliente e a agência.
    alice = banco.procurar_cliente("52998224725")
    sede = banco.procurar_agencia("0001")
    conta = banco.criar_conta("corrente", "10", cliente=alice, agencia=sede)
    banco.cadastrar_conta(conta, sede)
    assert banco.procurar_conta("10") is conta
    assert conta in alice.contas
    assert conta in sede.listar_contas()
    assert conta.agencia is sede
    assert len(banco.contas) == 4


def test_cadastrar_conta_duplicada_falha_mesmo_em_outra_agencia(banco):
    # Confirma que o banco rejeita números de conta já utilizados em qualquer agência.
    bruno = banco.procurar_cliente("11144477735")
    filial = banco.procurar_agencia("0002")
    assert banco.cadastrar_conta(banco.criar_conta("poupanca", "1", cliente=bruno), filial) == False


def test_cadastrar_conta_de_titular_de_outra_agencia_falha(banco):
    # Confirma que a conta só pode ser aberta na agência em que o titular está cadastrado.
    alice = banco.procurar_cliente("52998224725")
    filial = banco.procurar_agencia("0002")
    assert banco.cadastrar_conta(banco.criar_conta("corrente", "10", cliente=alice), filial) == False


def test_cadastrar_conta_sem_titular_ou_sem_agencia_falha(banco):
    # Confirma que a conta exige titular e agência.
    assert banco.cadastrar_conta(banco.criar_conta("corrente", "10"), banco.agencias[0]) == False
    alice = banco.procurar_cliente("52998224725")
    assert banco.cadastrar_conta(banco.criar_conta("corrente", "10", cliente=alice), None) == False


def test_remover_conta_do_cliente_tira_ela_do_banco(banco):
    # Confirma que a conta removida do cliente some da agência e das buscas do banco.
    alice = banco.procurar_cliente("52998224725")
    # Zera a conta antes, porque conta com saldo não pode ser removida
    banco.procurar_conta("2").saldo = 0.0
    alice.remover_conta("2")
    assert banco.procurar_conta("2") is None
    assert len(banco.contas) == 2
    assert len(banco.agencias[0].listar_contas()) == 1


def test_situacao_remocao_com_saldo_sem_contas_e_zeradas(banco):
    # Confirma os 3 casos da remoção de cliente: com saldo, sem contas e com todas as contas zeradas.
    alice = banco.procurar_cliente("52998224725")
    assert banco.situacao_remocao(alice) == "contas_com_saldo"
    for conta in alice.get_contas():
        conta.saldo = 0.0
    assert banco.situacao_remocao(alice) == "contas_zeradas"
    sem_contas = Cliente("Carla Dias", "390.533.447-05", "c@c.com", "(79) 99999-0003")
    banco.cadastrar_cliente(sem_contas, banco.agencias[0])
    assert banco.situacao_remocao(sem_contas) == "sem_contas"


def test_conta_zerada_removida_aparece_nas_contas_encerradas(banco):
    # Confirma que a conta zerada sai das ativas e entra na lista de encerradas do banco.
    alice = banco.procurar_cliente("52998224725")
    banco.procurar_conta("2").saldo = 0.0
    alice.remover_conta("2")
    assert [conta.numero for conta in banco.contas_encerradas()] == ["2"]
    assert banco.contas_encerradas()[0].ativa == False


def test_remover_cliente_com_saldo_e_recusado(banco):
    # Confirma que cliente com conta com saldo não é removido e mantém as contas.
    assert banco.remover_cliente("52998224725") == False
    assert banco.procurar_cliente("52998224725") is not None
    assert banco.procurar_conta("1") is not None


def test_remover_cliente_sem_contas_e_removido(banco):
    # Confirma que cliente sem contas é removido e some das buscas.
    sem_contas = Cliente("Carla Dias", "390.533.447-05", "c@c.com", "(79) 99999-0003")
    banco.cadastrar_cliente(sem_contas, banco.agencias[0])
    assert banco.remover_cliente("39053344705") == True
    assert banco.procurar_cliente("39053344705") is None


def test_remover_cliente_com_contas_zeradas_encerra_as_contas(banco):
    # Confirma que as contas zeradas somem das ativas e ficam em contas encerradas.
    alice = banco.procurar_cliente("52998224725")
    for conta in alice.get_contas():
        conta.saldo = 0.0
    assert banco.remover_cliente("52998224725") == True
    assert banco.procurar_cliente("52998224725") is None
    assert banco.procurar_conta("1") is None
    assert sorted(conta.numero for conta in banco.contas_encerradas()) == ["1", "2"]


def test_remover_cliente_inexistente_devolve_false(banco):
    # Confirma que CPF que não existe não remove ninguém.
    assert banco.remover_cliente("00000000000") == False


def test_montar_dashboard_soma_todas_as_agencias(banco):
    # Confirma que os indicadores consideram todas as agências, clientes e contas.
    dashboard = banco.montar_dashboard()
    assert dashboard.num_agencias == 2
    assert dashboard.num_clientes == 2
    assert dashboard.num_contas == 3
    assert dashboard.saldo_total == pytest.approx(600.0)
    assert dashboard.saldo_medio == pytest.approx(200.0)
    assert dashboard.maior_saldo == 300.0
    assert dashboard.maior_saldo_conta == "3"
    assert dashboard.menor_saldo == 100.0
    assert dashboard.menor_saldo_conta == "1"


def test_montar_dashboard_de_banco_vazio():
    # Confirma que um banco sem agências devolve um dashboard zerado.
    dashboard = Banco().montar_dashboard()
    assert dashboard.num_agencias == 0
    assert dashboard.num_clientes == 0
    assert dashboard.num_contas == 0
    assert dashboard.saldo_total == 0.0


def test_banco_carrega_o_json_real_do_professor(copia_dados_reais):
    # Confirma os totais do dados_bancarios.json: 15 agências, 2.200 clientes e 2.927 contas.
    banco = Banco()
    banco.iniciar(copia_dados_reais)
    assert len(banco.agencias) == 15
    assert len(banco.clientes) == 2200
    assert len(banco.contas) == 2927
    assert banco.montar_dashboard().num_agencias == 15
    assert banco.procurar_cliente("100.000.016-86").nome == "Fernanda Almeida Fernandes"
    assert banco.procurar_conta("10021-4").tipo() == "poupanca"


def test_banco_regrava_o_json_real_sem_mudar_nada(copia_dados_reais, tmp_path):
    # Confirma que ler e gravar o arquivo do professor devolve exatamente o mesmo conteúdo.
    original = json.load(open(copia_dados_reais, encoding="utf-8"))
    banco = Banco()
    banco.iniciar(copia_dados_reais)
    saida = str(tmp_path / "saida.json")
    banco.encerrar(saida)
    gravado = json.load(open(saida, encoding="utf-8"))
    # Tira os campos novos do histórico antes de comparar com o arquivo original
    for agencia in gravado:
        for cliente in agencia["clientes"]:
            cliente.pop("ativo")
            for conta in cliente["contas"]:
                conta.pop("ativa")
                conta.pop("data_encerramento")
    assert gravado == original
