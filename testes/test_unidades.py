# CMS - MVP 01 - Customer Management
# Testes unitários de validação e formatação

import pytest

from servicos import (
    normalizar_cnpj,
    formatar_cnpj,
    validar_identificador,
    ErroValidacao
)


# Normalização de CNPJs válidos

@pytest.mark.parametrize(
    "cnpj",
    [
        "12.345.678/0001-95",
        "12345678000195"
    ]
)
def test_normalizar_cnpj(cnpj):

    assert normalizar_cnpj(cnpj) == "12345678000195"


# Rejeição de CNPJs inválidos

@pytest.mark.parametrize(
    "cnpj",
    [
        "123",
        "00000000000000",
        "12345678000199"
    ]
)
def test_cnpj_invalido(cnpj):

    with pytest.raises(ErroValidacao):
        normalizar_cnpj(cnpj)


# Formatação de CNPJ

def test_formatar_cnpj():

    assert formatar_cnpj(
        "12345678000195"
    ) == "12.345.678/0001-95"


# Identificadores válidos

@pytest.mark.parametrize(
    "valor",
    [1, "1"]
)
def test_identificador_valido(valor):

    assert validar_identificador(valor) == 1


# Identificadores inválidos

@pytest.mark.parametrize(
    "valor",
    [
        0,
        -1,
        True,
        1.5,
        "abc",
        9007199254740992
    ]
)
def test_identificador_invalido(valor):

    with pytest.raises(ErroValidacao):
        validar_identificador(valor)