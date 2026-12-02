# LMSBank

Sistema bancário desenvolvido em Python para fins acadêmicos, com interface de console e interface web (Flask). Na Etapa 5 o projeto deixou de usar dicionários e passou a ser orientado a objetos, com padrões de projeto. Nesta versão o banco trabalha com o arquivo `dados_bancarios.json` do professor: 15 agências, 2.200 clientes, 2.927 contas e o histórico de transações de cada conta.

**Autores:** Luísa Costa, Murilo Santana e Sarah Beatriz.

## Modelo de classes

O diagrama completo está em `docs/modelo_classes.puml` (PlantUML).

| Classe | Papel |
|--------|-------|
| `Banco` | Singleton. Guarda a lista de agências e controla a leitura e a gravação do JSON. Os clientes e as contas são consultados pelas agências. |
| `Agencia` | Agência do banco (o JSON tem 15). Guarda os seus clientes, lista as contas (calculadas a partir dos clientes) e calcula o montante total. |
| `Cliente` | Nome, CPF (validado na criação), telefone e e-mail. Um cliente tem várias contas e pode atualizar o cadastro e remover contas. |
| `Conta` (abstrata) | Regras comuns: depositar, sacar, transferir e consultar saldo. Cada operação registra uma `Transacao` sozinha. |
| `ContaCorrente` | Tem cheque especial (`limite_cheque_especial`), `tarifa_mensal` e `chaves_pix`. Cobra a tarifa, emite o extrato e cadastra chaves Pix. |
| `ContaPoupanca` | Rende pela `taxa_rendimento`. O rendimento é manual (1 mês por vez), com projeção e resgate total. |
| `Transacao` | Um lançamento da conta: `tipo`, `valor` e `data`. |
| `ContaFactory` | Fábrica que cria a conta certa a partir do tipo. |
| `Dashboard` | Guarda os números do painel (contagens, saldo total, médio, maior e menor). |
| `BancoError` e filhas | Exceções do banco: `ValorInvalidoError`, `SaldoInsuficienteError`, `OperacaoInvalidaError`, `TipoContaInvalidoError` e `CpfInvalidoError`. |

A hierarquia é **Banco → Agência → Cliente → Conta → Transação**. Cada conta pertence a **um** cliente e cada cliente pertence a **uma** agência. O professor confirmou no Discord que vale a estrutura do JSON (15 agências), por isso o `Banco` guarda uma lista de agências.

## Padrões de projeto

### Singleton (`Banco`)
Só existe um `Banco` no programa. `Banco.get_instancia()` cria o objeto na primeira chamada e devolve sempre o mesmo nas seguintes. Assim, o console e o Flask trabalham com os mesmos dados em memória, sem passar listas de um lado para o outro.

### Factory Method (`ContaFactory`)
Quem precisa de uma conta chama `ContaFactory.criar("corrente" | "poupanca", ...)` ou `ContaFactory.from_dict(...)` e não precisa conhecer as classes concretas. A fábrica também entende os nomes do JSON (`"ContaCorrente"` e `"ContaPoupanca"`). Para criar um novo tipo de conta, basta incluí-lo no dicionário `_TIPOS` da fábrica. Tipo desconhecido lança `TipoContaInvalidoError`.

### Template Method (`Conta`)
`Conta.sacar()` define os passos (validar o valor, conferir o saldo disponível e debitar) e chama `saldo_disponivel()`, que cada subclasse implementa. A corrente soma o cheque especial e a poupança usa só o saldo.

## Persistência

Os dados ficam em `dados_bancarios.json` (na raiz do projeto): uma **lista de agências**, com os clientes dentro de cada agência e as contas dentro de cada cliente. As chaves ficam em camelCase, como no arquivo do professor:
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
                "contas": [
                    {
                        "tipo": "ContaCorrente",
                        "numero": "10020-3",
                        "saldo": 21992.39,
                        "agencia": "0001",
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
                        "taxaRendimento": 0.006,
                        "transacoes": []
                    }
                ]
            }
        ]
    }
]
```
O JSON só é tocado em dois momentos:
* **`Banco.iniciar()`** lê o arquivo e reconstrói tudo com `from_dict` (`Agencia` → `Cliente` → conta pela `ContaFactory`), ligando cada conta ao seu cliente e à sua agência. Ele **não** aplica rendimento.
* **`Banco.encerrar()`** monta a lista com o `to_dict` de cada agência (que leva os clientes, as contas e as transações junto) e grava o arquivo.

Em memória o CPF fica só com números. No JSON ele é gravado formatado (`000.000.000-00`), igual ao arquivo do professor. `Banco.encerrar()` **sobrescreve** o arquivo, então guarde uma cópia do original antes de rodar.

No console, `encerrar()` roda ao sair do programa. No Flask, roda no encerramento do servidor, por meio do `atexit`. Por isso o servidor é iniciado com `use_reloader=False`: o reloader criaria um segundo processo com outro `Banco`.

## Transações

Toda operação que mexe no saldo registra uma `Transacao` (tipo, valor e data) na conta:

| Operação | Tipo registrado |
|----------|-----------------|
| Depósito | `DEPOSITO` |
| Saque e resgate total | `SAQUE` |
| Rendimento da poupança | `RENDIMENTO` |
| Transferência (conta de origem) | `PIX_ENVIADO` |
| Transferência (conta de destino) | `PIX_RECEBIDO` |
| Tarifa mensal da corrente | `PAGAMENTO` |

O extrato mostra essas transações. A lista vem do próprio JSON (`transacoes`), então o histórico do professor aparece na tela e continua crescendo conforme as operações.

## Rendimento da poupança

O rendimento é manual: `aplicar_rendimento()` rende **1 mês** a cada chamada, com a `taxa_rendimento` da conta, e registra uma transação `RENDIMENTO`. `consultar_projecao_rendimento(meses)` mostra quanto a conta teria depois de N meses sem alterar o saldo, e `resgate_total()` retira todo o saldo de uma vez. O banco não aplica mais rendimento sozinho ao iniciar.

## Funcionalidades

* **Clientes:** cadastrar (escolhendo a agência), listar, procurar por CPF, filtrar por agência e atualizar o cadastro (nome, telefone e e-mail).
* **Agências:** ver os dados, os clientes e o montante total de cada uma.
* **Contas:** cadastrar (com um único titular, na agência do titular), listar, procurar por número, procurar por CPF e remover.
* **Operações:** consultar saldo, depositar, sacar, transferir e emitir extrato.
* **Conta corrente:** cadastrar chave Pix (chave repetida é recusada) e cobrar a tarifa mensal.
* **Conta poupança:** aplicar rendimento, consultar a projeção e fazer o resgate total.
* **Relatórios:** montante total, contas com saldo positivo, conta com maior e menor saldo e dashboard.

Erros de regra de negócio são exceções (`BancoError`). O console imprime a mensagem e o Flask a mostra com `flash`.

## Validação de CPF

Todo CPF é limpo (aceita pontos, traço e espaços) e validado ao criar o `Cliente`: precisa ter 11 números, não pode ter todos os dígitos iguais e os 2 dígitos verificadores precisam estar corretos. Em memória o CPF é guardado somente com números e, na gravação do JSON, é formatado por `formatar_cpf`.

CPFs válidos para testar: `529.982.247-25`, `111.444.777-35` e `390.533.447-05`.

## Tipos de conta
| Tipo | Regra |
|------|-------|
| Corrente | Cheque especial (`limiteChequeEspecial` do JSON), tarifa mensal (`tarifaMensal`) e chaves Pix (`chavesPix`). O cheque especial pode ser usado em saques e transferências. |
| Poupança | Rende pela `taxaRendimento` do JSON (0,5%, 0,55% ou 0,6% ao mês nos dados do professor), aplicada manualmente. |

## Estrutura do projeto
* `principal/banco.py`: classe `Banco` (Singleton), com a lista de agências.
* `principal/agencia.py`, `principal/cliente.py`: entidades, com `to_dict` e `from_dict` aninhados.
* `principal/conta.py`, `principal/conta_corrente.py`, `principal/conta_poupanca.py`: hierarquia de contas.
* `principal/transacao.py`: classe `Transacao`.
* `principal/conta_factory.py`: fábrica de contas.
* `principal/dashboard.py`: números do painel.
* `principal/excecoes.py`: exceções do banco.
* `principal/armazenamento.py`: leitura e gravação do `dados_bancarios.json`.
* `principal/cpf.py`: limpeza, validação e formatação de CPF.
* `principal/main.py` e `principal/menu.py`: interface de console.
* `testes/`: testes automatizados, uma pasta separada do código.
* `conftest.py` (na raiz): configura o caminho das pastas, zera o `Banco` entre os testes e fornece uma cópia do JSON do professor para os testes que gravam arquivo.
* `docs/modelo_classes.puml`: diagrama de classes.
* `dados_bancarios.json`: dados do professor (15 agências, 2.200 clientes e 2.927 contas).

## Web
O banco tem uma interface web (Flask + HTML + CSS) que usa o mesmo `Banco`:
* `web/app.py`: rotas Flask. O `Banco` é carregado uma vez, quando o servidor sobe.
* `web/templates/`: páginas HTML (Jinja2). `base.html` é o layout comum e `_paginacao.html` traz os botões das listas paginadas.
* `web/static/css/style.css`: estilo visual.

Com 2.200 clientes e 2.927 contas, as listas são **paginadas (50 por página)** e podem ser filtradas por agência.

| Página | Rota | O que mostra |
|--------|------|--------------|
| Clientes | `/clientes` | Lista paginada, busca por CPF e filtro `?agencia=0001` |
| Cadastrar cliente | `/clientes/novo` | Formulário com escolha da agência |
| Atualizar cadastro | `/clientes/<cpf>/atualizar` | Altera nome, telefone e e-mail |
| Contas | `/contas` | Lista paginada; `?saldo=positivo` filtra contas com saldo > 0 e `?agencia=0001` filtra por agência |
| Cadastrar conta | `/contas/novo` | Formulário com escolha da agência |
| Extrato | `/contas/<numero>/extrato` | Dados da conta e transações (mais recentes primeiro) |
| Remover conta | `/contas/<numero>/remover` (POST) | Remove a conta do cliente |
| Operações | `/operacoes` | Depositar, sacar, transferir, saldo, extrato, chave Pix, tarifa, rendimento, projeção e resgate total |
| Relatório | `/dashboard` | Nº de clientes, agências e contas, saldo total, médio, maior e menor saldo e o resumo de cada agência |

## Como rodar

Console (na raiz do projeto):
```
python principal/main.py
```

Web:
```
cd web
pip install -r requirements.txt
python app.py
```
Depois abrir http://127.0.0.1:5000. Para os dados serem salvos, encerre o servidor com Ctrl+C.

## Como rodar os testes

Na raiz do projeto (a pasta que contém `conftest.py`):
```
pip install pytest
python -m pytest
```
Os testes que usam o JSON do professor trabalham numa cópia temporária, então o `dados_bancarios.json` original não é alterado.

## Créditos e referências

### Validação de CPF (`principal/cpf.py`)
O algoritmo dos dígitos verificadores (pesos de 10 a 2 no 1º dígito e de 11 a 2 no 2º, resto da divisão por 11 menor que 2 vira 0, e recusa de CPFs com todos os dígitos iguais) segue o método explicado nestas fontes. O código foi escrito por nós, com base nessa lógica:
* DIO – *Como criar um validador de CPF com Python*: https://www.dio.me/articles/16-como-criar-um-validador-de-cpf-com-python-8ea27e2db9d0
* Valor Final – *Dígito verificador do CPF: como calcular e validar*: https://valorfinal.com.br/guia/digito-verificador-do-cpf
* TabNews – *Como funciona um gerador de CPF (apenas o conceito)*: https://www.tabnews.com.br/cacatua/como-funciona-um-gerador-de-cpf-apenas-o-conceito

### Padrões de projeto
* Refactoring Guru – Singleton: https://refactoring.guru/pt-br/design-patterns/singleton
* Refactoring Guru – Factory Method: https://refactoring.guru/pt-br/design-patterns/factory-method
* Refactoring Guru – Template Method: https://refactoring.guru/pt-br/design-patterns/template-method

### Flask (`web/app.py`)
Rotas, `render_template`, `request`, `redirect`/`url_for`, arquivos estáticos e mensagens `flash`:
* Documentação oficial do Flask – Quickstart: https://flask.palletsprojects.com/en/stable/quickstart/
* Siddhartha Roy (DEV Community) – *A complete beginner friendly Python Flask tutorial*: https://dev.to/sid86dev/a-complete-beginner-friendly-python-flask-tutorial-learn-from-basic-template-rendering-to-deploying-in-web-servers-5ack
* Projeto de apoio indicado pelo professor: https://github.com/AnotherOne07/sistema-bancario-progA

### HTML (`web/templates/`)
* MDN Web Docs – Aprender HTML: https://developer.mozilla.org/pt-BR/docs/Learn/HTML
* web.dev – Aprenda HTML: https://web.dev/learn/html/welcome?hl=pt-BR

### CSS (`web/static/css/style.css`)
* MDN Web Docs – Primeiros passos com CSS: https://developer.mozilla.org/pt-BR/docs/Learn/CSS/First_steps
* web.dev – Aprenda CSS: https://web.dev/learn/css?hl=pt-br
