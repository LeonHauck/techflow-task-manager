"""Testes de integração: rotas, repositório e banco de dados juntos."""

import pytest


def test_pagina_inicial_exibe_o_quadro(cliente):
    resposta = cliente.get("/")

    assert resposta.status_code == 200
    for texto in ("TechFlow Task Manager", "A Fazer", "Em Progresso", "Concluído"):
        assert texto in resposta.text


# --- Criação (Create) ---


def test_cria_tarefa_com_valores_padrao(criar):
    tarefa = criar(titulo="Conferir carga")

    assert tarefa["id"] == 1
    assert tarefa["titulo"] == "Conferir carga"
    assert tarefa["status"] == "a_fazer"
    assert tarefa["prioridade"] == "media"
    assert tarefa["criada_em"]


def test_nao_grava_tarefa_invalida(cliente):
    resposta = cliente.post("/api/tarefas", json={"titulo": ""})

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Informe o título da tarefa."}
    assert cliente.get("/api/tarefas").get_json() == []


def test_recusa_json_malformado(cliente):
    resposta = cliente.post("/api/tarefas", data="{erro", content_type="application/json")

    assert resposta.status_code == 400


def test_texto_com_sql_e_gravado_como_texto_comum(cliente, criar):
    titulo = "x'); DROP TABLE tarefas; --"
    criar(titulo=titulo)

    assert cliente.get("/api/tarefas").get_json()[0]["titulo"] == titulo


# --- Consulta (Read) ---


def test_lista_comeca_vazia(cliente):
    assert cliente.get("/api/tarefas").get_json() == []


def test_lista_ordena_da_maior_para_a_menor_prioridade(cliente, criar):
    for prioridade in ("baixa", "critica", "media", "alta"):
        criar(prioridade=prioridade)

    tarefas = cliente.get("/api/tarefas").get_json()

    assert [tarefa["prioridade"] for tarefa in tarefas] == ["critica", "alta", "media", "baixa"]


def test_consulta_tarefa_pelo_id(cliente, criar):
    tarefa = criar()

    assert cliente.get(f"/api/tarefas/{tarefa['id']}").get_json() == tarefa


# --- Edição (Update) ---


def test_edita_somente_os_campos_enviados(cliente, criar):
    tarefa = criar(descricao="Validar notas", prioridade="alta")
    outra = criar()

    resposta = cliente.patch(f"/api/tarefas/{tarefa['id']}", json={"status": "em_progresso"})

    assert resposta.status_code == 200
    assert resposta.get_json() == {**tarefa, "status": "em_progresso"}
    assert cliente.get(f"/api/tarefas/{outra['id']}").get_json() == outra


def test_edicao_invalida_mantem_a_tarefa(cliente, criar):
    tarefa = criar()

    resposta = cliente.patch(f"/api/tarefas/{tarefa['id']}", json={"titulo": ""})

    assert resposta.status_code == 400
    assert cliente.get(f"/api/tarefas/{tarefa['id']}").get_json() == tarefa


# --- Exclusão (Delete) ---


def test_exclui_somente_a_tarefa_escolhida(cliente, criar):
    tarefa, outra = criar(), criar()

    resposta = cliente.delete(f"/api/tarefas/{tarefa['id']}")

    assert resposta.status_code == 204
    assert cliente.get("/api/tarefas").get_json() == [outra]


# --- Tarefa inexistente ---


@pytest.mark.parametrize("metodo", ["GET", "PATCH", "DELETE"])
def test_tarefa_inexistente_retorna_404(cliente, metodo):
    resposta = cliente.open("/api/tarefas/999", method=metodo, json={})

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Tarefa não encontrada."}
