# CMS - MVP 01 - Customer Management
# Serviços e regras de negócio

import re

from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError



from sqlalchemy import select, func

from banco import motor
from modelos import clientes, segmentos


# Formatação do CNPJ para apresentação

def formatar_cnpj(cnpj):

    return (
        f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}"
        f"/{cnpj[8:12]}-{cnpj[12:]}"
    )


# Serialização de uma organização cliente

def serializar_cliente(registro):

    contato = None

    if registro["email"] or registro["telefone"]:

        contato = {
            "email": registro["email"] or "",
            "telefone": registro["telefone"] or "",
            "origem": registro["origem_contato"]
        }

    return {
        "id_cliente": registro["id_cliente"],
        "cnpj": formatar_cnpj(registro["cnpj"]),
        "razao_social": registro["razao_social"],
        "nome_fantasia": registro["nome_fantasia"] or "",
        "id_segmento": registro["id_segmento"],
        "uf": registro["uf"],
        "regiao": registro["regiao"],
        "situacao": registro["situacao"],
        "situacao_aprovacao": registro["situacao_aprovacao"],

        "endereco_oficial": {
            "cep": registro["cep"],
            "logradouro": registro["logradouro"],
            "numero": registro["numero"],
            "complemento": registro["complemento"] or "",
            "bairro": registro["bairro"],
            "municipio": registro["municipio"],
            "uf": registro["uf"],
            "origem": registro["origem_endereco"]
        },

        "contato_oficial": contato,

        "data_criacao": registro["data_criacao"],
        "data_atualizacao": registro["data_atualizacao"]
    }


# Listagem de organizações clientes

def listar_clientes():

    with motor.connect() as conexao:

        registros = conexao.execute(
            select(clientes).order_by(clientes.c.id_cliente)
        ).mappings().all()

        return [
            serializar_cliente(registro)
            for registro in registros
        ]


# Consulta de cliente por identificador

def buscar_cliente_por_id(id_cliente):

    with motor.connect() as conexao:

        registro = conexao.execute(
            select(clientes).where(
                clientes.c.id_cliente == id_cliente
            )
        ).mappings().first()

        if registro is None:
            return None

        return serializar_cliente(registro)


# Listagem dos segmentos econômicos

def listar_segmentos():

    with motor.connect() as conexao:

        registros = conexao.execute(
            select(segmentos).order_by(segmentos.c.id_segmento)
        ).mappings().all()

        return [dict(registro) for registro in registros]


# Indicadores gerenciais

def obter_indicadores_clientes():

    with motor.connect() as conexao:

        registros = conexao.execute(
            select(
                clientes.c.situacao,
                func.count()
            ).group_by(clientes.c.situacao)
        ).all()

        quantidades = dict(registros)

        ativos = quantidades.get("ativo", 0)
        inativos = quantidades.get("inativo", 0)

        return {
            "total_clientes": ativos + inativos,
            "clientes_ativos": ativos,
            "clientes_inativos": inativos
        }
        
        
        # Exceções das regras de negócio

class ErroValidacao(ValueError):
    pass


class ErroConflito(ValueError):
    pass


class ErroNaoEncontrado(ValueError):
    pass


# Associação entre estados e regiões

regioes_por_uf = {
    "AC": "Norte",
    "AL": "Nordeste",
    "AP": "Norte",
    "AM": "Norte",
    "BA": "Nordeste",
    "CE": "Nordeste",
    "DF": "Centro-Oeste",
    "ES": "Sudeste",
    "GO": "Centro-Oeste",
    "MA": "Nordeste",
    "MT": "Centro-Oeste",
    "MS": "Centro-Oeste",
    "MG": "Sudeste",
    "PA": "Norte",
    "PB": "Nordeste",
    "PR": "Sul",
    "PE": "Nordeste",
    "PI": "Nordeste",
    "RJ": "Sudeste",
    "RN": "Nordeste",
    "RS": "Sul",
    "RO": "Norte",
    "RR": "Norte",
    "SC": "Sul",
    "SP": "Sudeste",
    "SE": "Nordeste",
    "TO": "Norte"
}


# Data atual em UTC

def obter_data_atual():

    return datetime.now(timezone.utc).date().isoformat()


# Tratamento de campos textuais

def obter_texto(dados, campo):

    valor = dados.get(campo)

    if valor is None:
        return ""

    if not isinstance(valor, str):
        raise ErroValidacao(f"Campo inválido: {campo}")

    return valor.strip()


# Normalização e validação do CNPJ numérico

def normalizar_cnpj(cnpj):

    if not re.fullmatch(
        r"[0-9]{14}|[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2}",
        cnpj
    ):
        raise ErroValidacao("CNPJ inválido.")

    cnpj = re.sub(r"[^0-9]", "", cnpj)

    if len(set(cnpj)) == 1:
        raise ErroValidacao("CNPJ inválido.")

    def calcular_digito(base, pesos):

        soma = sum(
            int(numero) * peso
            for numero, peso in zip(base, pesos)
        )

        resto = soma % 11

        return 0 if resto < 2 else 11 - resto

    primeiro = calcular_digito(
        cnpj[:12],
        [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    )

    segundo = calcular_digito(
        cnpj[:13],
        [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    )

    if primeiro != int(cnpj[12]) or segundo != int(cnpj[13]):
        raise ErroValidacao("CNPJ inválido.")

    return cnpj


# Validação de identificadores

def validar_identificador(valor):

    if type(valor) is int:
        identificador = valor

    elif isinstance(valor, str) and re.fullmatch(
        r"[0-9]+", valor.strip()
    ):
        identificador = int(valor.strip())

    else:
        raise ErroValidacao("Identificador inválido.")

    if identificador <= 0 or identificador > 9007199254740991:
        raise ErroValidacao("Identificador inválido.")

    return identificador


# Validação da existência de um segmento

def validar_segmento(conexao, id_segmento):

    segmento = conexao.execute(
        select(segmentos.c.id_segmento).where(
            segmentos.c.id_segmento == id_segmento
        )
    ).scalar()

    if segmento is None:
        raise ErroValidacao("Segmento inválido.")
        
        
        
        
        # Cadastro de uma organização cliente

def cadastrar_cliente(dados):

    if not isinstance(dados, dict):
        raise ErroValidacao("Dados de cadastro inválidos.")

    campos_permitidos = {
        "cnpj", "razao_social", "nome_fantasia",
        "id_segmento", "cep", "logradouro", "numero",
        "complemento", "bairro", "municipio", "uf",
        "email", "telefone"
    }

    for campo in dados:
        if campo not in campos_permitidos:
            raise ErroValidacao(
                f"Campo não permitido: {campo}"
            )

    campos_obrigatorios = [
        "cnpj", "razao_social", "cep", "logradouro",
        "numero", "bairro", "municipio", "uf"
    ]

    for campo in campos_obrigatorios:

        if not obter_texto(dados, campo):
            raise ErroValidacao(
                f"Campo obrigatório: {campo}"
            )

    cnpj = normalizar_cnpj(
        obter_texto(dados, "cnpj")
    )

    razao_social = " ".join(
        obter_texto(dados, "razao_social").split()
    )

    id_segmento = validar_identificador(
        dados.get("id_segmento")
    )

    uf = obter_texto(dados, "uf").upper()

    regiao = regioes_por_uf.get(uf)

    if regiao is None:
        raise ErroValidacao("UF inválida.")

    cep = obter_texto(dados, "cep")

    if not re.fullmatch(r"[0-9]{5}-?[0-9]{3}", cep):
        raise ErroValidacao("CEP inválido.")

    email = obter_texto(dados, "email")
    telefone = obter_texto(dados, "telefone")

    if email and not re.fullmatch(
        r"[^\s@]+@[^\s@]+\.[^\s@]+", email
    ):
        raise ErroValidacao("E-mail inválido.")

    data_atual = obter_data_atual()

    novo_cliente = {
        "cnpj": cnpj,
        "razao_social": razao_social,
        "razao_social_normalizada": razao_social.upper(),
        "nome_fantasia": obter_texto(
            dados, "nome_fantasia"
        ) or None,

        "id_segmento": id_segmento,
        "uf": uf,
        "regiao": regiao,

        "situacao": "inativo",
        "situacao_aprovacao": "pendente",

        "cep": cep,
        "logradouro": obter_texto(dados, "logradouro"),
        "numero": obter_texto(dados, "numero"),
        "complemento": obter_texto(
            dados, "complemento"
        ) or None,
        "bairro": obter_texto(dados, "bairro"),
        "municipio": obter_texto(dados, "municipio"),
        "origem_endereco": "manual",

        "email": email or None,
        "telefone": telefone or None,
        "origem_contato": (
            "manual" if email or telefone else None
        ),

        "data_criacao": data_atual,
        "data_atualizacao": data_atual
    }

    try:

        with motor.begin() as conexao:

            validar_segmento(conexao, id_segmento)

            resultado = conexao.execute(
                clientes.insert().values(novo_cliente)
            )

            id_cliente = resultado.inserted_primary_key[0]

            registro = conexao.execute(
                select(clientes).where(
                    clientes.c.id_cliente == id_cliente
                )
            ).mappings().one()

            return serializar_cliente(registro)

    except IntegrityError as erro:

        mensagem = str(erro.orig)

        if "clientes.cnpj" in mensagem:
            raise ErroConflito(
                "CNPJ já cadastrado."
            ) from erro

        if "clientes.razao_social_normalizada" in mensagem:
            raise ErroConflito(
                "Razão social já cadastrada."
            ) from erro

        raise
    
    
    
    # Atualização cadastral de uma organização

def atualizar_cliente(id_cliente, dados):

    id_cliente = validar_identificador(id_cliente)

    if not isinstance(dados, dict):
        raise ErroValidacao("Dados de atualização inválidos.")

    campos_permitidos = {"id_segmento"}

    for campo in dados:

        if campo not in campos_permitidos:
            raise ErroValidacao(
                f"Campo protegido contra alteração: {campo}"
            )

    id_segmento = validar_identificador(
        dados.get("id_segmento")
    )

    with motor.begin() as conexao:

        validar_segmento(conexao, id_segmento)

        conexao.execute(
            clientes.update().where(
                clientes.c.id_cliente == id_cliente,
                clientes.c.id_segmento != id_segmento
            ).values(
                id_segmento=id_segmento,
                data_atualizacao=obter_data_atual()
            )
        )

        registro = conexao.execute(
            select(clientes).where(
                clientes.c.id_cliente == id_cliente
            )
        ).mappings().first()

        if registro is None:
            raise ErroNaoEncontrado(
                "Organização não encontrada."
            )

        return serializar_cliente(registro)


# Exclusão controlada de uma organização

def excluir_cliente(id_cliente):

    id_cliente = validar_identificador(id_cliente)

    with motor.begin() as conexao:

        registro = conexao.execute(
            clientes.delete().where(
                clientes.c.id_cliente == id_cliente,
                clientes.c.situacao == "inativo"
            ).returning(*clientes.c)
        ).mappings().first()

        if registro is not None:

            return serializar_cliente(registro)

        existente = conexao.execute(
            select(clientes.c.id_cliente).where(
                clientes.c.id_cliente == id_cliente
            )
        ).scalar()

        if existente is None:
            raise ErroNaoEncontrado(
                "Organização não encontrada."
            )

        raise ErroConflito(
            "Somente organizações inativas "
            "podem ser excluídas."
        )