# CMS - MVP 01 - Customer Management
# Documentação da API REST - OpenAPI e Swagger UI

from flask import jsonify
from flask_swagger_ui import get_swaggerui_blueprint


# Referência aos schemas reutilizáveis

def referencia(nome):

    return {"$ref": f"#/components/schemas/{nome}"}


# Definição de um objeto JSON

def objeto(propriedades, obrigatorios=None):

    esquema = {
        "type": "object",
        "properties": propriedades
    }

    if obrigatorios:
        esquema["required"] = obrigatorios

    return esquema


# Definição de respostas HTTP

def resposta(descricao, esquema):

    return {
        "description": descricao,
        "content": {
            "application/json": {
                "schema": esquema
            }
        }
    }


# Tipos de dados reutilizáveis

texto = {"type": "string"}

inteiro = {"type": "integer"}

identificador = {
    "type": "integer",
    "minimum": 1
}


# Schema de segmento econômico

segmento = objeto({
    "id_segmento": identificador,
    "nome_segmento": texto
})


# Schema de endereço oficial

endereco = objeto({
    "cep": texto,
    "logradouro": texto,
    "numero": texto,
    "complemento": texto,
    "bairro": texto,
    "municipio": texto,
    "uf": texto,
    "origem": texto
})


# Schema de contato oficial

contato = objeto({
    "email": texto,
    "telefone": texto,
    "origem": texto
})

contato["nullable"] = True


# Schema de organização cliente

cliente = objeto({

    "id_cliente": identificador,
    "cnpj": texto,
    "razao_social": texto,
    "nome_fantasia": texto,
    "id_segmento": identificador,
    "uf": texto,
    "regiao": texto,

    "situacao": {
        "type": "string",
        "enum": ["ativo", "inativo"]
    },

    "situacao_aprovacao": {
        "type": "string",
        "enum": [
            "pendente", "aprovado", "reprovado"
        ]
    },

    "endereco_oficial": referencia("Endereco"),

    "contato_oficial": contato,

    "data_criacao": {
        "type": "string",
        "format": "date"
    },

    "data_atualizacao": {
        "type": "string",
        "format": "date"
    }
})


# Schema de cadastro de uma organização

cadastro = objeto({

    "cnpj": {
        "type": "string",
        "example": "12.345.678/0001-95"
    },

    "razao_social": {
        "type": "string",
        "example": "Empresa Teste Ltda"
    },

    "nome_fantasia": texto,

    "id_segmento": {
        "oneOf": [
            identificador,
            {"type": "string", "pattern": "^[0-9]+$"}
        ]
    },

    "cep": {
        "type": "string",
        "example": "40000-000"
    },

    "logradouro": {
        "type": "string",
        "example": "Rua de Teste"
    },

    "numero": {
        "type": "string",
        "example": "100"
    },

    "complemento": texto,

    "bairro": {
        "type": "string",
        "example": "Centro"
    },

    "municipio": {
        "type": "string",
        "example": "Salvador"
    },

    "uf": {
        "type": "string",
        "example": "BA"
    },

    "email": texto,
    "telefone": texto

}, [
    "cnpj", "razao_social", "id_segmento", "cep",
    "logradouro", "numero", "bairro", "municipio", "uf"
])

cadastro["additionalProperties"] = False


# Schema de atualização cadastral

atualizacao = objeto({

    "id_segmento": {
        "oneOf": [
            identificador,
            {"type": "string", "pattern": "^[0-9]+$"}
        ]
    }

}, ["id_segmento"])

atualizacao["additionalProperties"] = False


# Schema de indicadores

indicadores = objeto({
    "total_clientes": inteiro,
    "clientes_ativos": inteiro,
    "clientes_inativos": inteiro
})


# Schema de erros HTTP

erro = objeto(
    {"erro": texto},
    ["erro"]
)


# Parâmetro de identificação nas rotas

parametro_id = {
    "name": "id_cliente",
    "in": "path",
    "required": True,
    "schema": identificador
}


# Construção das operações documentadas

def operacao(
    resumo,
    grupo,
    codigo,
    esquema,
    entrada=None,
    usa_id=False,
    erros=None
):

    resultado = {

        "summary": resumo,

        "tags": [grupo],

        "responses": {
            str(codigo): resposta(
                "Operação realizada com sucesso.",
                esquema
            )
        }
    }

    if usa_id:
        resultado["parameters"] = [parametro_id]

    if entrada:

        resultado["requestBody"] = {
            "required": True,
            "content": {
                "application/json": {
                    "schema": referencia(entrada)
                }
            }
        }

    respostas_erro = erros or {}

    respostas_erro = respostas_erro | {
        500: "Erro interno do servidor."
    }

    for status, descricao in respostas_erro.items():

        resultado["responses"][str(status)] = resposta(
            descricao,
            referencia("Erro")
        )

    return resultado


# Especificação OpenAPI

especificacao = {

    "openapi": "3.0.3",

    "info": {
        "title": "CMS - Contract Management Suite",
        "version": "1.0.0",
        "description": (
            "MVP 01 - Customer Management. "
            "Projeto acadêmico Full Stack PUC-Rio."
        )
    },

    "servers": [
        {"url": "/"}
    ],

    "paths": {

        "/api/v1/clientes": {

            "get": operacao(
                "Listar organizações clientes",
                "Clientes",
                200,
                {
                    "type": "array",
                    "items": referencia("Cliente")
                }
            ),

            "post": operacao(
                "Cadastrar organização cliente",
                "Clientes",
                201,
                referencia("Cliente"),
                entrada="Cadastro",
                erros={
                    400: "Dados de cadastro inválidos.",
                    409: "CNPJ ou razão social duplicados."
                }
            )
        },

        "/api/v1/clientes/{id_cliente}": {

            "get": operacao(
                "Consultar organização por ID",
                "Clientes",
                200,
                referencia("Cliente"),
                usa_id=True,
                erros={
                    400: "Identificador inválido.",
                    404: "Organização não encontrada."
                }
            ),

            "put": operacao(
                "Atualizar segmento da organização",
                "Clientes",
                200,
                referencia("Cliente"),
                entrada="Atualizacao",
                usa_id=True,
                erros={
                    400: "Dados inválidos ou protegidos.",
                    404: "Organização não encontrada."
                }
            ),

            "delete": operacao(
                "Excluir organização inativa",
                "Clientes",
                200,
                referencia("Cliente"),
                usa_id=True,
                erros={
                    400: "Identificador inválido.",
                    404: "Organização não encontrada.",
                    409: "Organização ativa não pode ser excluída."
                }
            )
        },

        "/api/v1/segmentos-clientes": {

            "get": operacao(
                "Listar segmentos econômicos",
                "Segmentos",
                200,
                {
                    "type": "array",
                    "items": referencia("Segmento")
                }
            )
        },

        "/api/v1/clientes/resumo": {

            "get": operacao(
                "Consultar indicadores gerenciais",
                "Indicadores",
                200,
                referencia("Indicadores")
            )
        }
    },

    "components": {

        "schemas": {

            "Cliente": cliente,
            "Endereco": endereco,
            "Segmento": segmento,
            "Cadastro": cadastro,
            "Atualizacao": atualizacao,
            "Indicadores": indicadores,
            "Erro": erro
        }
    }
}


# Registro da documentação na aplicação Flask

def registrar_documentacao(app):

    @app.get("/openapi.json")
    def obter_openapi():

        return jsonify(especificacao)

    swagger = get_swaggerui_blueprint(

        "/api/docs",

        "/openapi.json",

        config={
            "app_name": "CMS - MVP 01",
            "validatorUrl": None
        }
    )

    app.register_blueprint(swagger)