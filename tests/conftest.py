"""Recursos compartilhados pelos testes."""

import pytest

from techflow import create_app


@pytest.fixture
def cliente(tmp_path):
    """Cliente HTTP ligado a um banco temporário, novo a cada teste."""
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "teste.db")})
    return app.test_client()


@pytest.fixture
def criar(cliente):
    """Função que cria uma tarefa pela API e retorna seus dados."""

    def _criar(**dados):
        resposta = cliente.post("/api/tarefas", json={"titulo": "Conferir carga", **dados})
        assert resposta.status_code == 201
        return resposta.get_json()

    return _criar
