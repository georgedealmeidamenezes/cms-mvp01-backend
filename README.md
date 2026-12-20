# CMS — Contract Management Suite

## MVP 01 — Customer Management | Backend

Projeto acadêmico desenvolvido no curso de pós-graduação
em Desenvolvimento Full Stack da PUC-Rio.

## Objetivo

Disponibilizar uma API REST para o gerenciamento de
organizações clientes, contemplando cadastro, consulta,
atualização, exclusão, indicadores gerenciais e persistência
relacional de dados.

## Tecnologias utilizadas

- Python 3.14.4
- Flask 3.1.3
- SQLite
- SQLAlchemy Core 2.1.10
- Flask-CORS 6.0.5
- OpenAPI 3.0.3
- Flask-Swagger-UI 5.36.0
- Pytest 9.2.0

As dependências estão registradas no arquivo
`requirements.txt`.

## Arquitetura

O backend possui repositório independente do frontend
e disponibiliza serviços por meio de uma API REST.

### Estrutura do projeto

```text
cms-mvp01-backend/
├── app.py
├── banco.py
├── modelos.py
├── servicos.py
├── documentacao.py
├── testes/
│   ├── test_integridade.py
│   └── test_unidades.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Responsabilidades

- `app.py`: aplicação Flask, rotas REST, CORS e erros HTTP.
- `banco.py`: conexão, inicialização e persistência SQLite.
- `modelos.py`: definição das tabelas e restrições relacionais.
- `servicos.py`: operações CRUD, validações e regras de negócio.
- `documentacao.py`: especificação OpenAPI e Swagger UI.
- `testes/`: testes unitários e de integração automatizados.

## Instalação

### 1. Clonar o repositório

```bash
git clone https://github.com/georgedealmeidamenezes/cms-mvp01-backend.git

cd cms-mvp01-backend
```

### 2. Criar o ambiente virtual

```bash
python3 -m venv .venv
```

### 3. Ativar o ambiente virtual

Linux ou macOS:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

No Windows, caso o comando `python3` não esteja disponível,
utilize `python` ou `py` para criar o ambiente virtual.

### 4. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

## Execução

Com o ambiente virtual ativo, execute:

```bash
python app.py
```

A aplicação estará disponível em:

http://127.0.0.1:5000

O banco de dados SQLite (`cms.db`) será criado
automaticamente na primeira execução.

Os quatro segmentos econômicos serão inicialmente
cadastrados, sem inclusão automática de clientes fictícios.

O arquivo do banco de dados não é versionado no GitHub.

## Documentação Swagger/OpenAPI

A documentação interativa está disponível em:

http://127.0.0.1:5000/api/docs/

A especificação OpenAPI está disponível em:

http://127.0.0.1:5000/openapi.json

O Swagger UI permite consultar e executar as operações
da API diretamente pelo navegador.

## Endpoints REST

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/api/v1/clientes` | Listar clientes |
| POST | `/api/v1/clientes` | Cadastrar cliente |
| GET | `/api/v1/clientes/{id_cliente}` | Consultar cliente |
| PUT | `/api/v1/clientes/{id_cliente}` | Atualizar segmento |
| DELETE | `/api/v1/clientes/{id_cliente}` | Excluir cliente inativo |
| GET | `/api/v1/segmentos-clientes` | Listar segmentos |
| GET | `/api/v1/clientes/resumo` | Consultar indicadores |

A API disponibiliza sete operações de negócio distribuídas
em quatro caminhos distintos.

## Modelo de dados

O banco utiliza duas tabelas relacionais:

- `segmentos`: classificação econômica dos clientes.
- `clientes`: identificação, endereço oficial, contato
  oficial, situação cadastral e controle temporal.

O relacionamento entre segmentos e clientes é do tipo 1:N.

## Regras de negócio

- CNPJ obrigatório e único, com validação de formato numérico.
- Razão social obrigatória e única após normalização.
- Segmento econômico válido.
- Região derivada da unidade federativa.
- Endereço oficial obrigatório.
- Contato oficial opcional.
- Novos clientes possuem situação inativa e aprovação pendente.
- Atualização restrita ao segmento econômico.
- Exclusão permitida somente para clientes inativos.
- Identificadores sequenciais sem reutilização após
  exclusões confirmadas.
- Validações executadas no servidor.
- Integridade referencial e transações SQLite.

## Testes automatizados

Para executar a suíte completa:

```bash
python -m pytest -v
```

Ou em formato resumido:

```bash
python -m pytest -q
```

A suíte contém:

- 14 testes unitários.
- 28 testes de integração.
- 42 casos automatizados no total.

Os testes de integração utilizam bancos SQLite isolados
em memória, preservando a base de dados da aplicação.

## Integração com o frontend

Repositório frontend:

https://github.com/georgedealmeidamenezes/cms-mvp01-frontend

O backend possui configuração CORS para execução local
do frontend por meio do `index.html` ou Live Server
na porta 5500.

Para utilização integrada, mantenha a API Flask em execução
e siga as instruções do repositório frontend.

## Escopo acadêmico e limitações

Esta release contempla o gerenciamento básico de clientes.

Não contempla autenticação e autorização reais,
fluxo avançado de aprovação cadastral, integrações com
APIs externas ou implantação em produção.

A validação de CNPJ está restrita ao formato numérico.

O servidor Flask é destinado exclusivamente ao ambiente
de desenvolvimento e demonstração acadêmica.

## Status

Backend funcional, documentado, integrado ao frontend
e validado por testes unitários, testes de integração
automatizados e testes funcionais manuais.

A execução final da suíte automatizada em ambiente
isolado apresentou 42 testes aprovados.

## Autor

George de Almeida Menezes