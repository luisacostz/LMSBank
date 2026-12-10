# LMSBank
Sistema bancário em Python feito para a disciplina COMP0496 – Programação A, com interface de console e interface web (Flask). O projeto é orientado a objetos e trabalha com o arquivo `dados_bancarios.json` do Professor Kalil Brito, que na versão original tem 15 agências, 2.200 clientes, 2.927 contas e o histórico de transações de cada conta.

**Autores:** Luísa Costa, Murilo Santana e Sarah Beatriz.

## Modelo de classes

O modelo segue o diagrama de classes do professor. A hierarquia é **Banco → Agência → Cliente → Conta → Transação**: cada conta pertence a um cliente e cada cliente pertence a uma agência.

```mermaid
classDiagram
    direction TB
    class Banco {
        <<Singleton>>
        -agencias
        +get_instancia()$
        +iniciar(caminho)
        +encerrar(caminho)
    }
    class Agencia {
        -numero
        -nome
        -endereco
        -clientes
        +adicionar_cliente(cliente ou cpf)
        +get_clientes()
    }
    class Cliente {
        -nome
        -cpf
        -telefone
        -email
        -contas
        +atualizar_cadastro()
        +adicionar_conta(conta)
        +remover_conta(numero)
        +get_contas()
    }
    class Conta {
        <<abstract>>
        #numero
        #saldo
        #agencia
        +depositar(valor)
        +sacar(valor)* bool
        +transferir(destino, valor)
        +get_saldo()
    }
    class ContaCorrente {
        -limite_cheque_especial
        -tarifa_mensal
        -chaves_pix
        +sacar(valor) bool
        +cobrar_tarifa_mensal()
        +emitir_extrato()
        +cadastrar_chave_pix(chave) bool
    }
    class ContaPoupanca {
        -taxa_rendimento
        +sacar(valor) bool
        +aplicar_rendimento()
        +consultar_projecao_rendimento(meses) float
        +resgate_total() float
    }
    class Transacao {
        -tipo
        -valor
        -data
        -contraparte
    }
    Banco "1" o-- "0..*" Agencia
    Agencia "1" o-- "0..*" Cliente : associado a
    Cliente "1" o-- "0..*" Conta : pertence a
    Conta "1" *-- "0..*" Transacao
    Conta <|-- ContaCorrente
    Conta <|-- ContaPoupanca
```

| Classe | Papel |
|--------|-------|
| `Banco` | Guarda a lista de agências, lê e grava o JSON e faz as buscas e os cadastros. Escolhe o tipo da conta nova com um `if` em `criar_conta`. |
| `Agencia` | Guarda os seus clientes, lista as contas deles e calcula o montante total. |
| `Cliente` | Dados cadastrais e a lista de contas. Conta encerrada sai da lista ativa, mas fica guardada em `contas_encerradas`. |
| `Conta` (abstrata) | O que é comum a todas as contas: depositar, transferir, consultar saldo e registrar transações. |
| `ContaCorrente` | Saque usa saldo + cheque especial. Tem tarifa mensal, extrato e chaves Pix (chave repetida é recusada). |
| `ContaPoupanca` | Saque usa só o saldo. Rende 1 mês por vez pela `taxa_rendimento`, com projeção e resgate total. |
| `Transacao` | Um lançamento da conta. Toda operação que mexe no saldo registra uma: `DEPOSITO`, `SAQUE`, `RENDIMENTO`, `PAGAMENTO` (tarifa), `PIX_ENVIADO`/`PIX_RECEBIDO` e `TRANSFERENCIA_ENVIADA`/`TRANSFERENCIA_RECEBIDA`. |
| `Dashboard` | Guarda os números do relatório geral (contagens, saldo total, médio, maior e menor). |

Na transferência, o extrato fica como nos bancos brasileiros: quem envia vê uma linha só ("Pix enviado" ou "Transferência enviada", com o nome de quem recebeu) e quem recebe vê a entrada com o nome de quem enviou.

## Padrões de projeto

### Singleton (`Banco`)
Só existe um `Banco` no programa. `Banco.get_instancia()` cria o objeto na primeira chamada e devolve sempre o mesmo nas seguintes, então o console e o Flask trabalham com os mesmos dados em memória.

### Template Method (`Conta`)
`sacar()` é abstrato na `Conta`, como pede o diagrama, e cada subclasse escreve o seu: a corrente aceita até saldo + cheque especial e a poupança só até o saldo. `Conta.transferir()` é o método-modelo: ele confere o destino, chama o `sacar()` da subclasse, troca a transação de saque por uma de envio e credita o destino. Os passos são sempre os mesmos e só o saque muda de um tipo de conta para o outro.

## Persistência

Os dados ficam em `dados_bancarios.json`, na raiz do projeto: uma lista de agências, com os clientes dentro de cada agência e as contas dentro de cada cliente. As chaves seguem o arquivo do professor (camelCase), e o programa acrescenta os campos `ativo`, `ativa` e `data_encerramento`:

```json
[
  {
    "numero": "0001",
    "nome": "Agência Centro",
    "endereco": "Avenida Brasil, 112",
    "clientes": [
      {
        "nome": "Fernanda Almeida Fernandes",
        "cpf": "100.000.016-86",
        "telefone": "(51) 99505-9666",
        "email": "fernanda.almeida.fernandes16@email.com",
        "ativo": true,
        "contas": [
          {
            "tipo": "ContaCorrente",
            "numero": "10020-3",
            "saldo": 21992.39,
            "agencia": "0001",
            "ativa": true,
            "data_encerramento": null,
            "limiteChequeEspecial": 2000.0,
            "tarifaMensal": 29.9,
            "chavesPix": ["fernanda.almeida.fernandes16@email.com", "100.000.016-86"],
            "transacoes": [{"tipo": "DEPOSITO", "valor": 23328.02, "data": "2026-09-23"}]
          },
          {
            "tipo": "ContaPoupanca",
            "numero": "10021-4",
            "saldo": 3112.85,
            "agencia": "0001",
            "ativa": true,
            "data_encerramento": null,
            "taxaRendimento": 0.006,
            "transacoes": []
          }
        ]
      }
    ]
  }
]
```

O JSON só é usado em dois momentos:
* **`Banco.iniciar()`** lê o arquivo e reconstrói tudo com `from_dict` (agência → cliente → conta → transação), ligando cada conta ao seu cliente e à sua agência.
* **`Banco.encerrar()`** monta a lista com o `to_dict` de cada agência e grava o arquivo. A gravação vai primeiro para um arquivo temporário, que depois substitui o original, para o JSON não ficar pela metade se der erro.

**Nada é apagado do JSON.** Remover uma conta ou um cliente marca `ativa`/`ativo` como `false` e guarda a data. A conta encerrada continua com o extrato para consulta e o número dela não é reaproveitado.

Em memória o CPF fica só com números; no JSON ele é gravado formatado (`000.000.000-00`), igual ao arquivo do professor. Como `encerrar()` **sobrescreve** o arquivo, guarde uma cópia do original antes de rodar.

No console, `encerrar()` roda ao sair do programa. No Flask, roda quando o servidor é encerrado (`atexit`), e por isso o servidor sobe com `use_reloader=False`: o reloader criaria um segundo processo com outro `Banco`.

## Funcionalidades

* **Agências:** listar, ver os dados, os clientes e o montante total.
* **Clientes:** cadastrar, listar, filtrar por agência, procurar por CPF e por nome, atualizar o cadastro e remover.
* **Contas:** cadastrar, listar, procurar por número, CPF e nome do titular, filtrar por agência e por saldo positivo, remover e listar as encerradas.
* **Operações:** saldo, depósito, saque, transferência e extrato.
* **Conta corrente:** cadastrar chave Pix e cobrar a tarifa mensal.
* **Conta poupança:** aplicar rendimento, projeção e resgate total.
* **Relatório do banco:** montante total, contas com saldo positivo, maior e menor saldo e dashboard.
* **Relatório do cliente:** gráfico de pizza do patrimônio, barras de entradas e saídas por mês, linha do saldo com reta de tendência (regressão linear) e em quantos meses a conta chega a um valor.
* **Regras de remoção:** conta só sai com saldo zero; cliente só sai se todas as contas estiverem zeradas (com confirmação, as contas são encerradas junto).
* **Padrão brasileiro:** valores mostrados como `R$ 1234,56` e digitados com vírgula ou ponto.

## Estrutura do projeto

Fluxo dos dados:

```
dados_bancarios.json
      │  ler_json()                          armazenamento.py
      ▼
Banco.iniciar() ─► Agencia.from_dict() ─► Cliente.from_dict() ─► ContaCorrente / ContaPoupanca.from_dict() ─► Transacao.from_dict()
      │
      ├── console:  principal/main.py + menu.py
      └── web:      web/app.py + templates/      (gráficos: relatorio.py, tendência: tendencia.py)
      │
      ▼
Banco.encerrar() ─► to_dict() de cada agência ─► gravar_json() ─► dados_bancarios.json
```

```
LMSBank/
├── principal/
│   ├── banco.py               # Banco (Singleton)
│   ├── agencia.py, cliente.py # entidades, com to_dict e from_dict
│   ├── conta.py               # Conta (abstrata) e formatar_moeda
│   ├── conta_corrente.py
│   ├── conta_poupanca.py
│   ├── transacao.py
│   ├── dashboard.py           # números do relatório geral
│   ├── relatorio.py           # gráficos Plotly (pizza, barras e linha)
│   ├── tendencia.py           # regressão linear e meses até o valor-alvo
│   ├── armazenamento.py       # leitura e gravação do JSON
│   ├── cpf.py                 # limpar, validar e formatar CPF
│   ├── main.py, menu.py       # console
├── web/
│   ├── app.py                 # rotas Flask
│   ├── templates/             # páginas HTML (Jinja2)
│   ├── static/css/style.css
│   └── requirements.txt
├── testes/                    # testes automatizados (pytest)
├── conftest.py                # caminhos das pastas e fixtures dos testes
└── dados_bancarios.json       # dados do professor
```

## Web

A interface web (Flask + HTML + CSS) usa o mesmo `Banco` do console e tem todas as operações dele. As listas são paginadas (50 por página) e os valores aparecem no padrão brasileiro pelo filtro `moeda` dos templates.

| Página | Rota | O que mostra |
|--------|------|--------------|
| Agências | `/agencias` | Lista das agências |
| Agência | `/agencias/<numero>` | Dados, montante e clientes da agência |
| Clientes | `/clientes` | Lista com busca por CPF, nome e filtro por agência |
| Cadastrar cliente | `/clientes/novo` | Formulário com escolha da agência |
| Atualizar cadastro | `/clientes/<cpf>/atualizar` | Altera nome, telefone e e-mail |
| Remover cliente | `/clientes/<cpf>/remover` | Confirmação, com a lista de contas que serão encerradas |
| Contas | `/contas` | Lista com busca por número, CPF, nome, agência e saldo positivo |
| Cadastrar conta | `/contas/novo` | Formulário com escolha da agência e do tipo |
| Extrato | `/contas/<numero>/extrato` | Dados da conta e transações com o saldo após cada uma |
| Contas encerradas | `/contas/encerradas` | Contas removidas, com data e extrato |
| Operações | `/operacoes` | Depósito, saque, transferência, saldo, extrato, Pix, tarifa, rendimento, projeção e resgate |
| Relatório do banco | `/dashboard` | Números gerais, maior e menor saldo e resumo por agência |
| Relatório do cliente | `/relatorio-cliente` | Gráficos do cliente e da conta escolhida, tendência e meses até o valor-alvo |

### Telas

**Agências**
![Agências](docs/prints/agencias.png)

**Dados de uma agência**
![Agência](docs/prints/agencia.png)

**Clientes**
![Clientes](docs/prints/clientes.png)

**Cadastrar cliente**
![Cadastrar cliente](docs/prints/cliente-novo.png)

**Atualizar cadastro**
![Atualizar cadastro](docs/prints/cliente-atualizar.png)

**Remover cliente**
![Remover cliente](docs/prints/cliente-remover.png)

**Contas**
![Contas](docs/prints/contas.png)

**Cadastrar conta**
![Cadastrar conta](docs/prints/conta-nova.png)

**Extrato**
![Extrato](docs/prints/extrato.png)

**Contas encerradas**
![Contas encerradas](docs/prints/contas-encerradas.png)

**Operações**
![Operações](docs/prints/operacoes.png)

**Relatório do banco**
![Relatório do banco](docs/prints/dashboard.png)

**Relatório do cliente**
![Relatório do cliente](docs/prints/relatorio-cliente.png)

**Relatório do cliente: gráficos da conta e tendência**
![Gráficos da conta](docs/prints/relatorio-conta.png)

## Como rodar

Instale as bibliotecas (na raiz do projeto). O console também precisa delas, porque os gráficos usam Plotly, pandas e statsmodels:
```
pip install -r web/requirements.txt
```

**Console** (na raiz do projeto):
```
python principal/main.py
```

**Web:**
```
cd web
python app.py
```
Depois abra http://127.0.0.1:5000. Os gráficos carregam o Plotly pela internet. Para os dados serem salvos, encerre o servidor com Ctrl+C.

**Testes** (na raiz, a pasta que contém `conftest.py`):
```
pip install pytest
python -m pytest
```
Os testes que usam o JSON do professor trabalham numa cópia temporária, então o `dados_bancarios.json` não é alterado. A maior parte dos testes foi escrita com o auxílio do Gemini (Google).

## Créditos e referências

### CPF (`principal/cpf.py`)
O CPF não é mais validado ao criar um `Cliente`: os clientes do JSON do professor são carregados como estão. O `cpf.py` hoje serve para limpar e formatar o CPF e para conferir os dígitos verificadores só quando um cliente novo é cadastrado. O cálculo (pesos de 10 a 2 no 1º dígito e de 11 a 2 no 2º, resto da divisão por 11 menor que 2 vira 0, e recusa de CPFs com todos os dígitos iguais) foi escrito por nós com base nestas fontes:
* DIO – *#16 Como criar um validador de CPF com Python* (usa o mesmo CPF de exemplo dos nossos testes, 529.982.247-25): https://www.dio.me/articles/16-como-criar-um-validador-de-cpf-com-python-8ea27e2db9d0
* Gist de Estevan Ulian – mesmo laço `soma += dígito * (10 - i)` e a recusa de dígitos repetidos (em PHP): https://gist.github.com/estevan-ulian/863c69f7e89750a5942906932b125491
* Gist de Guilherme Sehn – regra `resto < 2 ? 0 : 11 - resto` e o CPF de teste 111.444.777-35 (em PHP): https://gist.github.com/guisehn/3276015
* Repositório *validador-cpf-python* (João Pedro D'Angelo), versão simples com `for` em Python: https://github.com/Dangelo-JP/validador-cpf-python

### Padrões de projeto
* Singleton em Python com atributo de classe e `@staticmethod` (mesma forma do `get_instancia`): https://gist.github.com/drgarcia1986/9493731
* Refactoring Guru – Singleton: https://refactoring.guru/pt-br/design-patterns/singleton
* Refactoring Guru – Template Method, exemplo em Python: https://refactoring.guru/design-patterns/template-method/python/example
* Coddy – Padrão Template Method em Python: https://coddy.tech/learn/pt/python/object_oriented_programming/template_method_pattern

### Gráficos e regressão (`principal/relatorio.py`, `principal/tendencia.py`)
* Notebook da Etapa 6 do professor (`ProgramacaoA_Etapa_6_PA.ipynb`): gráficos Plotly e regressão com statsmodels.
* Plotly – exportar o gráfico como HTML para um template Jinja (`to_html(full_html=False)`): https://plotly.com/python/interactive-html-export
* statsmodels – Ordinary Least Squares (`sm.OLS(...).fit()` e `params`): https://www.statsmodels.org/v0.15.0/examples/notebooks/generated/ols.html
* DataRobot – *Ordinary Least Squares Regression in Python* (regressão simples com `sm.add_constant`): https://www.datarobot.com/blog/ordinary-least-squares-in-python

### Flask (`web/app.py`)
Rotas, `render_template`, `request`, `redirect`/`url_for`, arquivos estáticos e mensagens `flash`:
* Documentação oficial do Flask – Quickstart: https://flask.palletsprojects.com/en/stable/quickstart/
* Siddhartha Roy (DEV Community) – *A complete beginner friendly Python Flask tutorial*: https://dev.to/sid86dev/a-complete-beginner-friendly-python-flask-tutorial-learn-from-basic-template-rendering-to-deploying-in-web-servers-5ack
* Projeto de apoio indicado pelo professor: https://github.com/AnotherOne07/sistema-bancario-progA

### HTML e CSS (`web/templates/`, `web/static/css/style.css`)
* MDN Web Docs – Aprender HTML: https://developer.mozilla.org/pt-BR/docs/Learn/HTML
* web.dev – Aprenda HTML: https://web.dev/learn/html/welcome?hl=pt-BR
* MDN Web Docs – Primeiros passos com CSS: https://developer.mozilla.org/pt-BR/docs/Learn/CSS/First_steps
* web.dev – Aprenda CSS: https://web.dev/learn/css?hl=pt-br

### Testes
A maior parte dos testes em `testes/` foi escrita com o auxílio do Gemini (Google).
-BR

### CSS (`web/static/css/style.css`)
* MDN Web Docs – Primeiros passos com CSS: https://developer.mozilla.org/pt-BR/docs/Learn/CSS/First_steps
* web.dev – Aprenda CSS: https://web.dev/learn/css?hl=pt-br
