# TechFlow Task Manager

[![CI](https://github.com/LeonHauck/techflow-task-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/LeonHauck/techflow-task-manager/actions/workflows/ci.yml)

Sistema web de gerenciamento de tarefas baseado em metodologias ágeis, desenvolvido pela empresa fictícia **TechFlow Solutions** para uma startup de logística.

> Projeto acadêmico da disciplina de Engenharia de Software, do curso de Análise e Desenvolvimento de Sistemas da UniFECAF.

## Objetivo

O cliente precisa acompanhar o fluxo de trabalho da equipe, priorizar tarefas críticas e monitorar o desempenho da operação. O objetivo do projeto é entregar um sistema simples que centralize essas tarefas em um quadro visual, aplicando na prática o planejamento ágil, o versionamento, os testes automatizados e a gestão de mudanças.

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

O projeto adota o **Kanban**, com entregas pequenas e incrementais. As tarefas são acompanhadas na aba **Projects** do GitHub, em três colunas:

| Coluna | Significado |
|---|---|
| **A Fazer** (To Do) | Tarefa planejada, ainda não iniciada |
| **Em Progresso** (In Progress) | Tarefa em desenvolvimento |
| **Concluído** (Done) | Tarefa finalizada e enviada ao repositório |

Cada tarefa do quadro é movida conforme o andamento do trabalho. Para manter o foco, o limite é de uma tarefa em progresso por vez.

Os commits seguem o padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/):

| Tipo | Uso |
|---|---|
| `feat` | Nova funcionalidade |
| `fix` | Correção de erro |
| `docs` | Documentação |
| `test` | Testes automatizados |
| `ci` | Integração contínua |
| `chore` | Configuração e estrutura do projeto |

## Tecnologias previstas

- **Python** e **Flask**: aplicação web
- **SQLite**: banco de dados
- **Pytest**: testes automatizados
- **Ruff**: verificação da qualidade do código
- **GitHub Actions**: integração contínua

## Autor

**Leon Hauck**, estudante de Análise e Desenvolvimento de Sistemas na UniFECAF.
