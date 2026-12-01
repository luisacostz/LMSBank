from principal.cpf import formatar_cpf, limpar_cpf, validar_cpf


# Testa um CPF válido com pontuação
def test_cpf_valido_com_pontuacao():
    assert validar_cpf("529.982.247-25") == True


# Testa um CPF válido sem pontuação
def test_cpf_valido_sem_pontuacao():
    assert validar_cpf("52998224725") == True


# Testa um CPF com dígitos errados
def test_cpf_invalido():
    assert validar_cpf("529.982.247-24") == False


# Testa um CPF curto
def test_cpf_curto():
    assert validar_cpf("123456") == False


# Testa CPF com letras
def test_cpf_com_letras():
    assert validar_cpf("5299822472A") == False


# Testa CPF com números iguais
def test_cpf_numeros_iguais():
    assert validar_cpf("11111111111") == False


# Testa a limpeza da pontuação
def test_limpar_cpf():
    assert limpar_cpf("529.982.247-25") == "52998224725"


# Testa a formatação de um CPF sem pontuação
def test_formatar_cpf_sem_pontuacao():
    assert formatar_cpf("52998224725") == "529.982.247-25"


# Testa se um CPF que já está formatado continua igual
def test_formatar_cpf_ja_formatado_continua_igual():
    assert formatar_cpf("100.000.016-86") == "100.000.016-86"


# Testa se os espaços nas pontas são ignorados na formatação
def test_formatar_cpf_com_espacos():
    assert formatar_cpf(" 529.982.247-25 ") == "529.982.247-25"


# Testa se um CPF sem 11 números não é formatado (devolve só os caracteres limpos)
def test_formatar_cpf_invalido_devolve_so_os_caracteres_limpos():
    assert formatar_cpf("123.456") == "123456"
    assert formatar_cpf("5299822472A") == "5299822472A"


# Testa se limpar o CPF formatado devolve o CPF original
def test_formatar_e_limpar_sao_inversos():
    assert limpar_cpf(formatar_cpf("52998224725")) == "52998224725"
