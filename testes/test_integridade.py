# CMS - MVP 01 - Customer Management
# Suíte de testes de integridade cadastral

import pytest

from sqlalchemy import create_engine, event

from app import app
from modelos import metadados, segmentos, clientes
from banco import segmentos_iniciais, ativar_chaves_estrangeiras

import servicos


# Preparação do ambiente isolado de teste

@pytest.fixture
def ambiente(monkeypatch):

    motor_teste = create_engine("sqlite://")

    event.listen(
        motor_teste,
        "connect",
        ativar_chaves_estrangeiras
    )

    metadados.create_all(motor_teste)

    with motor_teste.begin() as conexao:

        conexao.execute(
            segmentos.insert(),
            segmentos_iniciais
        )

    monkeypatch.setattr(
        servicos,
        "motor",
        motor_teste
    )

    yield app.test_client(), motor_teste

    motor_teste.dispose()


# Dados válidos para os cenários de teste

@pytest.fixture
def dados_validos():

    return {
        "cnpj": "12.345.678/0001-95",
        "razao_social": "Empresa Teste Ltda",
        "id_segmento": 1,
        "uf": "BA",
        "cep": "40000-000",
        "logradouro": "Rua de Teste",
        "numero": "100",
        "bairro": "Centro",
        "municipio": "Salvador"
    }


# Organização previamente cadastrada

@pytest.fixture
def cliente_cadastrado(ambiente, dados_validos):

    http, _ = ambiente

    resposta = http.post(
        "/api/v1/clientes",
        json=dados_validos
    )

    assert resposta.status_code == 201

    return resposta.json


# Testes de entradas inválidas

@pytest.mark.parametrize(
    "alteracoes",
    [
        {"cnpj": "123"},
        {"razao_social": ""},
        {"logradouro": None},
        {"cep": "123"},
        {"uf": "XX"},
        {"id_segmento": 999},
        {"email": "email-invalido"},
        {"id_segmento": True},
        {"situacao": "ativo"},
        {"situacao_aprovacao": "aprovado"},
        {"regiao": "Sul"},
        {"id_cliente": 999}
    ]
)
def test_cadastro_invalido(
    ambiente,
    dados_validos,
    alteracoes
):

    http, _ = ambiente

    resposta = http.post(
        "/api/v1/clientes",
        json=dados_validos | alteracoes
    )

    assert resposta.status_code == 400
    assert "erro" in resposta.json

    assert http.get(
        "/api/v1/clientes"
    ).json == []


# Testes de duplicidade cadastral

@pytest.mark.parametrize(
    "alteracoes",
    [
        {
            "razao_social": "Outra empresa"
        },
        {
            "cnpj": "12.345.678/0002-76",
            "razao_social": " empresa   teste ltda "
        }
    ]
)
def test_duplicidade(
    ambiente,
    dados_validos,
    cliente_cadastrado,
    alteracoes
):

    http, _ = ambiente

    resposta = http.post(
        "/api/v1/clientes",
        json=dados_validos | alteracoes
    )

    assert resposta.status_code == 409
    assert "erro" in resposta.json

    registros = http.get(
        "/api/v1/clientes"
    ).json

    assert registros == [cliente_cadastrado]


# Testes de alterações proibidas

@pytest.mark.parametrize(
    "alteracoes",
    [
        {"cnpj": "12.345.678/0002-76"},
        {"razao_social": "Outra empresa"},
        {"uf": "SP"},
        {"endereco_oficial": {}},
        {"situacao": "ativo"},
        {"id_segmento": 999}
    ]
)
def test_atualizacao_invalida(
    ambiente,
    cliente_cadastrado,
    alteracoes
):

    http, _ = ambiente

    id_cliente = cliente_cadastrado["id_cliente"]

    caminho = f"/api/v1/clientes/{id_cliente}"

    resposta = http.put(
        caminho,
        json=alteracoes
    )

    assert resposta.status_code == 400
    assert "erro" in resposta.json

    assert http.get(caminho).json == cliente_cadastrado


# Teste de exclusão de cliente ativo

def test_exclusao_cliente_ativo(
    ambiente,
    cliente_cadastrado
):

    http, motor = ambiente

    id_cliente = cliente_cadastrado["id_cliente"]

    with motor.begin() as conexao:

        conexao.execute(
            clientes.update().where(
                clientes.c.id_cliente == id_cliente
            ).values(
                situacao="ativo",
                situacao_aprovacao="aprovado"
            )
        )

    caminho = f"/api/v1/clientes/{id_cliente}"

    resposta = http.delete(caminho)

    assert resposta.status_code == 409
    assert "erro" in resposta.json

    registro = http.get(caminho)

    assert registro.status_code == 200
    assert registro.json["situacao"] == "ativo"


# Testes de recursos inexistentes

@pytest.mark.parametrize(
    "metodo",
    ["GET", "PUT", "DELETE"]
)
def test_recurso_inexistente(ambiente, metodo):

    http, _ = ambiente

    argumentos = {}

    if metodo == "PUT":
        argumentos["json"] = {"id_segmento": 1}

    resposta = http.open(
        "/api/v1/clientes/999",
        method=metodo,
        **argumentos
    )

    assert resposta.status_code == 404
    assert "erro" in resposta.json


# Teste de JSON malformado

def test_json_invalido(ambiente):

    http, _ = ambiente

    resposta = http.post(
        "/api/v1/clientes",
        data="{",
        content_type="application/json"
    )

    assert resposta.status_code == 400
    assert "erro" in resposta.json


# Testes de preflight CORS

@pytest.mark.parametrize(
    "metodo,caminho",
    [
        ("POST", "/api/v1/clientes"),
        ("PUT", "/api/v1/clientes/1"),
        ("DELETE", "/api/v1/clientes/1")
    ]
)
def test_cors_preflight(
    ambiente,
    metodo,
    caminho
):

    http, _ = ambiente

    resposta = http.options(
        caminho,
        headers={
            "Origin": "null",
            "Access-Control-Request-Method": metodo,
            "Access-Control-Request-Headers": "Content-Type"
        }
    )

    assert resposta.status_code == 200

    assert resposta.headers.get(
        "Access-Control-Allow-Origin"
    ) == "null"

    assert metodo in resposta.headers.get(
        "Access-Control-Allow-Methods", ""
    )

    assert "content-type" in resposta.headers.get(
        "Access-Control-Allow-Headers", ""
    ).lower()