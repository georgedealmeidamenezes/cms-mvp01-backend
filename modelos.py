# CMS - MVP 01 - Customer Management
# Modelagem relacional do banco de dados

from sqlalchemy import (
    MetaData,
    Table,
    Column,
    Integer,
    Text,
    ForeignKey,
    CheckConstraint
)


# Catálogo de estruturas do banco de dados

metadados = MetaData()


# Tabela de segmentos econômicos

segmentos = Table(
    "segmentos",
    metadados,

    Column("id_segmento", Integer, primary_key=True),
    Column("nome_segmento", Text, nullable=False, unique=True)
)


# Tabela de organizações clientes

clientes = Table(
    "clientes",
    metadados,

    # Identificação cadastral

    Column("id_cliente", Integer, primary_key=True),

    Column(
        "id_segmento",
        Integer,
        ForeignKey("segmentos.id_segmento"),
        nullable=False
    ),

    Column("cnpj", Text, nullable=False, unique=True),

    Column("razao_social", Text, nullable=False),

    Column(
        "razao_social_normalizada",
        Text,
        nullable=False,
        unique=True
    ),

    Column("nome_fantasia", Text),

    # Classificação geográfica

    Column("uf", Text, nullable=False),
    Column("regiao", Text, nullable=False),

    # Situação cadastral e aprovação

    Column(
        "situacao",
        Text,
        nullable=False,
        server_default="inativo"
    ),

    Column(
        "situacao_aprovacao",
        Text,
        nullable=False,
        server_default="pendente"
    ),

    # Endereço oficial

    Column("cep", Text, nullable=False),
    Column("logradouro", Text, nullable=False),
    Column("numero", Text, nullable=False),
    Column("complemento", Text),
    Column("bairro", Text, nullable=False),
    Column("municipio", Text, nullable=False),
    Column("origem_endereco", Text, nullable=False),

    # Contato oficial

    Column("email", Text),
    Column("telefone", Text),
    Column("origem_contato", Text),

    # Controle temporal

    Column("data_criacao", Text, nullable=False),
    Column("data_atualizacao", Text, nullable=False),

    # Restrições de integridade

    CheckConstraint(
        "length(cnpj) = 14 AND cnpj NOT GLOB '*[^0-9]*'",
        name="ck_clientes_cnpj"
    ),

    CheckConstraint(
        "situacao IN ('ativo', 'inativo')",
        name="ck_clientes_situacao"
    ),

    CheckConstraint(
        "situacao_aprovacao IN "
        "('pendente', 'aprovado', 'reprovado')",
        name="ck_clientes_aprovacao"
    ),

    CheckConstraint(
        "situacao != 'ativo' OR "
        "situacao_aprovacao = 'aprovado'",
        name="ck_clientes_ativacao"
    ),

    sqlite_autoincrement=True
)