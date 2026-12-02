# TechFlow Task Manager

[![CI](https://github.com/LeonHauck/techflow-task-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/LeonHauck/techflow-task-manager/actions/workflows/ci.yml)

Sistema web de gerenciamento de tarefas baseado em metodologias ágeis, desenvolvido pela empresa fictícia **TechFlow Solutions** para uma startup de logística.

> Projeto acadêmico da disciplina de Engenharia de Software, do curso de Análise e Desenvolvimento de Sistemas da UniFECAF.

## Objetivo

O cliente precisa acompanhar o fluxo de trabalho da equipe, priorizar tarefas críticas e monitorar o desempenho da operação. O objetivo do projeto é entregar um sistema simples que centralize essas tarefas em um quadro visual, aplicando na prática o planejamento ágil, o versionamento, os testes automatizados e a gestão de mudanças.

## Funcionalidades

- Quadro Kanban com as colunas **A Fazer**, **Em Progresso** e **Concluído**
- Cadastro, consulta, edição e exclusão de tarefas (CRUD)
- Mudança de status arrastando o cartão entre as colunas
- Prioridade (Baixa, Média, Alta e Crítica) indicada pela cor do cartão, com as críticas no topo
- Prazo opcional, com alerta visual para tarefas atrasadas
- Resumo com total por status, tarefas atrasadas e percentual concluído
- Validação dos dados, com mensagens de erro claras

![Quadro do TechFlow Task Manager](docs/prints/06-sistema-em-execucao.png)

## Escopo inicial

### Incluído

- Cadastro, consulta, edição e exclusão de tarefas (CRUD)
- Organização das tarefas por status: A Fazer, Em Progresso e Concluído
- Classificação por prioridade: Baixa, Média, Alta e Crítica
- Indicação do responsável por cada tarefa
- Resumo com a quantidade de tarefas em cada status
- Validação dos dados informados pelo usuário

### Fora do escopo

- Autenticação e perfis de acesso
- Notificações por e-mail ou mensagem
- Aplicativo para celular
- Integração com outros sistemas do cliente

## Mudança de escopo: prazo e alerta de atraso

### O que mudou

Durante o desenvolvimento, depois de ver o quadro funcionando, o cliente pediu uma funcionalidade nova:

- Cada tarefa passa a ter um **prazo** (data limite), opcional
- Tarefas com prazo vencido e ainda não concluídas recebem um **alerta visual de atraso**
- O resumo do quadro passa a mostrar a **quantidade de tarefas atrasadas**

### Justificativa

Em uma empresa de logística, o atraso de uma tarefa costuma significar o atraso de uma entrega ao cliente final. O escopo inicial permitia priorizar tarefas, mas não mostrava quais estavam fora do prazo, e isso é essencial para o acompanhamento do desempenho da equipe. Por isso, o pedido foi aceito e priorizado à frente da finalização da documentação.

### Como a mudança foi gerenciada

| Ação | Onde |
|---|---|
| Registro do pedido em dois novos cards | Kanban: issues #14 (funcionalidade) e #15 (testes) |
| Repriorização: os novos cards passam à frente dos cards de documentação final | Kanban |
| Análise do impacto em modelo, banco de dados, validação, API, interface, testes e diagrama de classes | Este README |
| Adaptação do banco já existente, sem perda das tarefas cadastradas | Código |
| Testes automatizados da nova regra, executados no pipeline | `tests/` e GitHub Actions |

Os itens fora do escopo continuam os mesmos.

## Metodologia

O projeto adota o **Kanban**, com entregas pequenas e incrementais. As tarefas são acompanhadas no [quadro do projeto](https://github.com/users/LeonHauck/projects/2), na aba **Projects** do GitHub, em três colunas:

| Coluna | Significado |
|---|---|
| **A Fazer** (To Do) | Tarefa planejada, ainda não iniciada |
| **Em Progresso** (In Progress) | Tarefa em desenvolvimento |
| **Concluído** (Done) | Tarefa finalizada e enviada ao repositório |

Cada tarefa do quadro é uma issue do repositório e é movida conforme o andamento do trabalho. Para manter o foco, o limite é de uma tarefa em progresso por vez. Os commits citam a issue correspondente (por exemplo, `closes #4`), o que liga cada alteração do código à sua tarefa e fecha o card automaticamente ao final.

Os commits seguem o padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/):

| Tipo | Uso |
|---|---|
| `feat` | Nova funcionalidade |
| `fix` | Correção de erro |
| `docs` | Documentação |
| `test` | Testes automatizados |
| `ci` | Integração contínua |
| `chore` | Configuração e estrutura do projeto |

## Tecnologias

- **Python** e **Flask**: aplicação web e API
- **HTML, CSS e JavaScript**: interface do quadro, sem bibliotecas externas
- **SQLite**: banco de dados
- **Pytest**: testes automatizados
- **Ruff**: verificação da qualidade do código
- **GitHub Actions**: integração contínua

## Como executar

Pré-requisitos: **Python 3.13** (versão usada no desenvolvimento e no pipeline) e **Git**.

Os comandos abaixo são para o PowerShell, no Windows.

```powershell
# 1. Baixar o projeto
git clone https://github.com/LeonHauck/techflow-task-manager.git
cd techflow-task-manager

# 2. Criar o ambiente virtual e instalar as dependências
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# 3. Iniciar o sistema
.\.venv\Scripts\python.exe src\run.py
```

Depois, acesse **http://127.0.0.1:5000** no navegador. Para encerrar, use **Ctrl+C** no terminal.

O banco de dados é criado automaticamente em `instance/techflow.db` na primeira execução.

No Linux ou no macOS, troque `.\.venv\Scripts\python.exe` por `.venv/bin/python` e as barras invertidas por barras normais.

## Testes e qualidade

```powershell
# Testes automatizados
.\.venv\Scripts\python.exe -m pytest -v

# Verificação da qualidade e da formatação do código
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

| Arquivo | O que testa |
|---|---|
| `tests/test_models.py` | Valores padrão, pesos e nomes de status e prioridade |
| `tests/test_validacao.py` | Regras de validação das entradas (testes unitários) |
| `tests/test_api.py` | Rotas, repositório e banco de dados funcionando juntos (testes de integração) |
| `tests/test_prazo.py` | Mudança de escopo: regra de atraso, validação do prazo e atualização de bancos antigos |

Cada teste usa um banco de dados temporário, sem afetar os dados reais.

O pipeline em [`.github/workflows/ci.yml`](.github/workflows/ci.yml) executa essas verificações a cada push na `main` e a cada pull request, em dois jobs: **Qualidade do código** e **Testes automatizados**. O resultado aparece na aba [Actions](https://github.com/LeonHauck/techflow-task-manager/actions) e no selo no topo deste README.

## API

A interface usa uma API REST, que também pode ser chamada diretamente:

| Operação | Método | Endereço |
|---|---|---|
| Criar tarefa | `POST` | `/api/tarefas` |
| Listar tarefas | `GET` | `/api/tarefas` |
| Consultar tarefa | `GET` | `/api/tarefas/<id>` |
| Editar tarefa (somente os campos enviados) | `PATCH` | `/api/tarefas/<id>` |
| Excluir tarefa | `DELETE` | `/api/tarefas/<id>` |

Exemplo de corpo para criar uma tarefa:

```json
{
  "titulo": "Conferir carga do caminhão 12",
  "descricao": "Validar as notas fiscais antes da saída",
  "responsavel": "Ana",
  "status": "a_fazer",
  "prioridade": "critica",
  "prazo": "2026-12-15"
}
```

Somente o `titulo` é obrigatório. Os valores aceitos são:
- **`status`:** `a_fazer`, `em_progresso` ou `concluido`
- **`prioridade`:** `baixa`, `media`, `alta` ou `critica`
- **`prazo`:** data no formato `AAAA-MM-DD`, ou vazio para tarefa sem prazo

Dados inválidos retornam o status **400** com a mensagem do erro. Uma tarefa inexistente retorna **404**.

## Estrutura do projeto

```text
techflow-task-manager/
├── .github/workflows/ci.yml   # Pipeline de integração contínua
├── docs/
│   ├── diagramas/             # Diagramas UML de casos de uso e de classes
│   └── prints/                # Registros do Kanban, dos testes e do pipeline
├── src/
│   ├── run.py                 # Inicia o servidor
│   └── techflow/
│       ├── __init__.py        # Cria e configura a aplicação
│       ├── models.py          # Tarefa, Status e Prioridade
│       ├── validacao.py       # Regras de validação das entradas
│       ├── repositorio.py     # Acesso ao banco de dados
│       ├── rotas.py           # Rotas da API
│       ├── database.py        # Conexão e atualização do banco
│       ├── schema.sql         # Estrutura da tabela de tarefas
│       ├── templates/         # Página do quadro (HTML)
│       └── static/            # Estilos (CSS) e comportamento (JavaScript)
├── tests/                     # Testes automatizados
├── pyproject.toml             # Configuração do Pytest e do Ruff
├── requirements.txt           # Dependências do sistema
└── requirements-dev.txt       # Dependências de desenvolvimento
```

## Documentação

- Documento teórico em [PDF](docs/documento-teorico.pdf) e em [DOCX](docs/documento-teorico.docx): metodologia, modelagem, mudança de escopo, testes e prints comentados
- [Diagramas UML](docs/diagramas/README.md): casos de uso e classes, com a explicação de cada elemento
- [Prints do projeto](docs/prints/): Kanban em cada fase, testes e pipeline aprovado

## Autor

**Leon Hauck**, estudante de Análise e Desenvolvimento de Sistemas na UniFECAF.
