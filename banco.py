# CMS - MVP 01 - Customer Management
# Configuração e inicialização do banco de dados

from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.dialects.sqlite import insert

from modelos import metadados, segmentos


# Localização física do banco de dados

diretorio_base = Path(__file__).resolve().parent

caminho_banco = diretorio_base / "cms.db"


# Mecanismo de conexão SQLAlchemy

motor = create_engine(
    f"sqlite:///{caminho_banco}"
)


# Ativação da integridade referencial

@event.listens_for(motor, "connect")
def ativar_chaves_estrangeiras(conexao, registro):

    cursor = conexao.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.close()


# Dados iniciais dos segmentos econômicos

segmentos_iniciais = [
    {"id_segmento": 1, "nome_segmento": "Tecnologia"},
    {"id_segmento": 2, "nome_segmento": "Comércio"},
    {"id_segmento": 3, "nome_segmento": "Serviços"},
    {"id_segmento": 4, "nome_segmento": "Indústria"}
]


# Inicialização do banco de dados

def inicializar_banco():

    metadados.create_all(motor)

    comando = insert(segmentos).on_conflict_do_nothing(
        index_elements=["id_segmento"]
    )

    with motor.begin() as conexao:

        conexao.execute(comando, segmentos_iniciais)


# Execução direta do módulo

if __name__ == "__main__":

    inicializar_banco()

    print("Banco de dados inicializado com sucesso.")