"""Testes unitários da validação de entradas."""

import pytest

from techflow.models import Prioridade, Status
from techflow.validacao import ErroValidacao, validar_tarefa


def test_aceita_dados_validos():
    dados = validar_tarefa(
        {"titulo": "Conferir carga", "status": "concluido", "prioridade": "alta"}
    )

    assert dados == {
        "titulo": "Conferir carga",
        "status": Status.CONCLUIDO,
        "prioridade": Prioridade.ALTA,
    }


def test_remove_espacos_nas_pontas():
    assert validar_tarefa({"titulo": "  Conferir carga  "})["titulo"] == "Conferir carga"


def test_ignora_campos_desconhecidos():
    assert validar_tarefa({"titulo": "Conferir carga", "id": 99}) == {"titulo": "Conferir carga"}


@pytest.mark.parametrize("dados", [None, [], "texto", 10])
def test_recusa_dados_que_nao_sao_objeto_json(dados):
    with pytest.raises(ErroValidacao, match="formato JSON"):
        validar_tarefa(dados)


@pytest.mark.parametrize("dados", [{}, {"titulo": ""}, {"titulo": "   "}])
def test_recusa_tarefa_sem_titulo(dados):
    with pytest.raises(ErroValidacao, match="Informe o título"):
        validar_tarefa(dados)


def test_recusa_titulo_que_nao_e_texto():
    with pytest.raises(ErroValidacao, match="Título deve ser um texto"):
        validar_tarefa({"titulo": 123})


@pytest.mark.parametrize(
    ("campo", "limite"), [("titulo", 100), ("descricao", 500), ("responsavel", 60)]
)
def test_respeita_limite_de_caracteres(campo, limite):
    base = {"titulo": "Conferir carga"}

    # Exatamente no limite é aceito; um caractere a mais é recusado.
    assert len(validar_tarefa({**base, campo: "a" * limite})[campo]) == limite
    with pytest.raises(ErroValidacao, match=f"até {limite} caracteres"):
        validar_tarefa({**base, campo: "a" * (limite + 1)})


@pytest.mark.parametrize("valor", ["cancelado", "", None, []])
def test_recusa_status_invalido(valor):
    with pytest.raises(ErroValidacao, match="Status inválido"):
        validar_tarefa({"titulo": "Conferir carga", "status": valor})


@pytest.mark.parametrize("valor", ["urgente", "", None, []])
def test_recusa_prioridade_invalida(valor):
    with pytest.raises(ErroValidacao, match="Prioridade inválida"):
        validar_tarefa({"titulo": "Conferir carga", "prioridade": valor})


def test_edicao_parcial_nao_exige_titulo():
    assert validar_tarefa({"status": "concluido"}, parcial=True) == {"status": Status.CONCLUIDO}


def test_edicao_parcial_recusa_titulo_vazio():
    with pytest.raises(ErroValidacao, match="Informe o título"):
        validar_tarefa({"titulo": ""}, parcial=True)
