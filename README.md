# ETL Selic

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![API](https://img.shields.io/badge/API-Banco_Central_(SGS)-1B5E20)
![ETL](https://img.shields.io/badge/Pipeline-ETL-blue)

Pipeline ETL em Python que extrai a série histórica da taxa Selic da API de dados abertos do Banco Central do Brasil (série 11 do SGS), trata e padroniza os dados com pandas e grava o resultado em CSV.

## Sumário

- [Objetivo](#objetivo)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Fonte de dados](#fonte-de-dados)
- [Etapas do pipeline](#etapas-do-pipeline)
- [Como executar](#como-executar)
- [Entradas e saídas](#entradas-e-saídas)
- [Limitações](#limitações)
- [Melhorias futuras](#melhorias-futuras)
- [Autor e licença](#autor-e-licença)

## Objetivo

Automatizar a coleta e a preparação de uma série temporal econômica pública, separando as responsabilidades de extração, transformação e carga em módulos independentes e registrando cada etapa em log. O projeto serve como base para análises posteriores da taxa Selic.

## Arquitetura

```mermaid
flowchart LR
    A["API do Banco Central<br/>SGS - série 11"] -->|"requests (JSON)"| B["extract.py"]
    B -->|"cópia bruta"| R[("data/raw/<br/>selic_raw.json")]
    B -->|DataFrame| C["transform.py"]
    C -->|DataFrame tratado| D["load.py"]
    D --> P[("data/processed/<br/>selic_processed.csv")]
    M["main.py"] -.->|orquestra| B
    M -.-> C
    M -.-> D
    L["logger.py"] -.->|logs de cada etapa| M
```

## Tecnologias

| Finalidade | Tecnologia |
|---|---|
| Linguagem | Python |
| Requisições HTTP | `requests` |
| Transformação e escrita | `pandas` |
| Observabilidade | `logging` (biblioteca padrão) |

## Estrutura do repositório

```text
etl_selic/
├── src/
│   ├── main.py          # Orquestra o pipeline (extract -> transform -> load)
│   ├── extract.py       # Consulta a API e salva a resposta bruta
│   ├── transform.py     # Tipagem, limpeza e ordenação
│   ├── load.py          # Grava o CSV final
│   └── logger.py        # Configuração padronizada de logs
├── data/                # Criada na execução; ignorada pelo Git
│   ├── raw/
│   │   └── selic_raw.json
│   └── processed/
│       └── selic_processed.csv
├── requirements.txt
└── README.md
```

## Fonte de dados

- **Origem:** API de dados abertos do Banco Central do Brasil, Sistema Gerenciador de Séries Temporais (SGS), série **11** (Selic).
- **Endpoint:** `https://api.bcb.gov.br/dados/serie/bcdata.sgs.11/dados?formato=json&dataInicial=07/02/2016&dataFinal=07/02/2026`
- **Período:** de 07/02/2016 a 07/02/2026, definido em `src/extract.py`.
- **Formato da resposta:** lista de objetos JSON com os campos `data` (texto `dd/mm/aaaa`) e `valor` (texto).

## Etapas do pipeline

| Etapa | Módulo | O que faz |
|---|---|---|
| Extract | `src/extract.py` | Faz a requisição `GET`, interrompe com erro se o status HTTP não for 200, salva a resposta em `data/raw/selic_raw.json` e devolve um `DataFrame` |
| Transform | `src/transform.py` | Converte `data` para `datetime` (dia primeiro), converte `valor` para numérico (valores inválidos viram nulos), remove linhas sem valor, ordena por data e reinicia o índice |
| Load | `src/load.py` | Grava o `DataFrame` em `data/processed/selic_processed.csv`, sem a coluna de índice |

Os diretórios `data/raw` e `data/processed` são criados automaticamente se não existirem. Cada etapa registra mensagens de log com data e hora.

## Como executar

### Pré-requisitos

- Python 3 e `pip`.
- Acesso à internet para consultar a API do Banco Central.

### Instalação

```bash
git clone https://github.com/ntanfumu/etl_selic.git
cd etl_selic

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Execução

Execute a partir da raiz do repositório, pois os caminhos de saída são relativos a ela:

```bash
python src/main.py
```

Exemplo do formato do log gerado:

```text
AAAA-MM-DD HH:MM:SS,mmm | INFO | Iniciando pipeline ETL - SELIC
AAAA-MM-DD HH:MM:SS,mmm | INFO | Dados RAW salvos em: data/raw/selic_raw.json
AAAA-MM-DD HH:MM:SS,mmm | INFO | Extração concluída com sucesso
AAAA-MM-DD HH:MM:SS,mmm | INFO | Transformação concluída
AAAA-MM-DD HH:MM:SS,mmm | INFO | Dados salvos em: data/processed/selic_processed.csv
AAAA-MM-DD HH:MM:SS,mmm | INFO | Pipeline finalizado com sucesso
```

## Entradas e saídas

| Arquivo | Tipo | Descrição |
|---|---|---|
| `data/raw/selic_raw.json` | Saída intermediária | Resposta da API sem alterações |
| `data/processed/selic_processed.csv` | Saída final | Colunas `data` (formato `AAAA-MM-DD`) e `valor` (numérico), ordenadas da data mais antiga para a mais recente |

Os arquivos de dados não são versionados (`.gitignore`); são gerados a cada execução.

## Limitações

- O período consultado está fixo no código (URL em `src/extract.py`).
- A requisição não define tempo limite (`timeout`) nem tentativas de repetição.
- Falhas de extração levantam uma exceção genérica, sem diferenciar tipos de erro.
- Cada execução sobrescreve os arquivos de saída anteriores.
- O projeto ainda não possui testes automatizados.

## Melhorias futuras

- Tornar o período e a série parametrizáveis (argumentos de linha de comando ou variáveis de ambiente).
- Adicionar `timeout`, repetição com espera crescente e tratamento de erros específicos na extração.
- Criar testes automatizados para as funções de transformação.
- Validar o esquema dos dados (colunas, tipos e intervalos) antes da carga.
- Carregar o resultado em um banco de dados ou Data Warehouse e executar o pipeline de forma agendada.

## Autor e licença

**Manuel Ntanfumu** — [github.com/ntanfumu](https://github.com/ntanfumu)

Licença: ainda não definida.
