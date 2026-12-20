# CMS - MVP 01 - Customer Management
# API REST Flask

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from banco import inicializar_banco
from documentacao import registrar_documentacao



from servicos import (
    listar_clientes,
    buscar_cliente_por_id,
    cadastrar_cliente,
    atualizar_cliente,
    excluir_cliente,
    listar_segmentos,
    obter_indicadores_clientes,
    validar_identificador,
    ErroValidacao,
    ErroConflito,
    ErroNaoEncontrado
)


# Inicialização da aplicação Flask

app = Flask(__name__)
registrar_documentacao(app)

# Comunicação entre Front-end e Back-end

CORS(
    app,
    resources={
        r"/api/v1/.*": {
            "origins": [
                "null",
                "http://127.0.0.1:5500",
                "http://localhost:5500"
            ],
            "methods": [
                "GET", "POST", "PUT", "DELETE", "OPTIONS"
            ],
            "allow_headers": ["Content-Type"]
        }
    }
)


# Tratamento de erros de validação

@app.errorhandler(ErroValidacao)
def tratar_erro_validacao(erro):

    return jsonify({"erro": str(erro)}), 400


# Tratamento de conflitos cadastrais

@app.errorhandler(ErroConflito)
def tratar_erro_conflito(erro):

    return jsonify({"erro": str(erro)}), 409


# Tratamento de registros inexistentes

@app.errorhandler(ErroNaoEncontrado)
def tratar_erro_nao_encontrado(erro):

    return jsonify({"erro": str(erro)}), 404


# Tratamento dos demais erros HTTP

@app.errorhandler(HTTPException)
def tratar_erro_http(erro):

    resposta = erro.get_response()

    resposta.data = app.json.dumps({
        "erro": erro.description
    })

    resposta.content_type = "application/json"

    return resposta


# Listagem de organizações

@app.get("/api/v1/clientes")
def rota_listar_clientes():

    return jsonify(listar_clientes()), 200


# Cadastro de uma organização

@app.post("/api/v1/clientes")
def rota_cadastrar_cliente():

    dados = request.get_json(silent=True)

    cliente = cadastrar_cliente(dados)

    return jsonify(cliente), 201


# Consulta de organização por identificador

@app.get("/api/v1/clientes/<int:id_cliente>")
def rota_buscar_cliente(id_cliente):

    validar_identificador(id_cliente)

    cliente = buscar_cliente_por_id(id_cliente)

    if cliente is None:
        raise ErroNaoEncontrado(
            "Organização não encontrada."
        )

    return jsonify(cliente), 200


# Atualização de uma organização

@app.put("/api/v1/clientes/<int:id_cliente>")
def rota_atualizar_cliente(id_cliente):

    dados = request.get_json(silent=True)

    cliente = atualizar_cliente(id_cliente, dados)

    return jsonify(cliente), 200


# Exclusão de uma organização

@app.delete("/api/v1/clientes/<int:id_cliente>")
def rota_excluir_cliente(id_cliente):

    cliente = excluir_cliente(id_cliente)

    return jsonify(cliente), 200


# Listagem dos segmentos econômicos

@app.get("/api/v1/segmentos-clientes")
def rota_listar_segmentos():

    return jsonify(listar_segmentos()), 200


# Indicadores gerenciais

@app.get("/api/v1/clientes/resumo")
def rota_resumo_clientes():

    return jsonify(obter_indicadores_clientes()), 200


# Execução direta da aplicação

if __name__ == "__main__":

    inicializar_banco()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
    
    
    