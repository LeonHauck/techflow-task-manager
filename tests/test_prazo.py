"""Testes da mudança de escopo: prazo e alerta de tarefas atrasadas."""

import sqlite3
from datetime import date

import pytest

from techflow import create_app
from techflow.models import Status, Tarefa
from techflow.validacao import ErroValidacao, validar_tarefa

HOJE = date(2026, 12, 1)
# Datas fixas, muito no passado e no futuro, para os testes da API não
# dependerem do dia em que são executados.
PASSADO = "2000-01-01"
FUTURO = "2999-12-31"


# --- Regra de atraso (unitários) ---


@pytest.mark.parametrize(
    ("prazo", "status", "atrasada"),
    [
        (None, Status.A_FAZER, False),  # sem prazo, nunca atrasa
        (date(2026, 12, 2), Status.A_FAZER, False),  # prazo no futuro
        (date(2026, 12, 1), Status.A_FAZER, False),  # vence hoje: ainda no prazo
        (date(2026, 11, 30), Status.A_FAZER, True),  # venceu ontem
        (date(2026, 11, 30), Status.EM_PROGRESSO, True),
        (date(2026, 11, 30), Status.CONCLUIDO, False),  # concluída não fica atrasada
    ],
)
def test_regra_de_atraso(prazo, status, atrasada):
    tarefa = Tarefa(titulo="Entregar lote", prazo=prazo, status=status)

    assert tarefa.esta_atrasada(hoje=HOJE) is atrasada


# --- Validação do prazo (unitários) ---


def test_converte_prazo_em_data():
    assert validar_tarefa({"titulo": "a", "prazo": "2026-12-15"})["prazo"] == date(2026, 12, 15)


@pytest.mark.parametrize("valor", ["", None])
def test_prazo_vazio_significa_sem_prazo(valor):
    assert validar_tarefa({"titulo": "a", "prazo": valor})["prazo"] is None


@pytest.mark.parametrize("valor", ["15/12/2026", "20261215", "2026-1-5", "amanhã", 20261215, []])
def test_recusa_prazo_fora_do_formato(valor):
    with pytest.raises(ErroValidacao, match="formato AAAA-MM-DD"):
        validar_tarefa({"titulo": "a", "prazo": valor})


@pytest.mark.parametrize("valor", ["2026-02-30", "2026-13-01", "2026-00-10"])
def test_recusa_data_que_nao_existe(valor):
    with pytest.raises(ErroValidacao, match="data que exista"):
        validar_tarefa({"titulo": "a", "prazo": valor})


# --- API (integração) ---


def test_cria_tarefa_com_prazo(criar):
    tarefa = criar(prazo=FUTURO)

    assert tarefa["prazo"] == FUTURO
    assert tarefa["atrasada"] is False


def test_tarefa_sem_prazo_nao_fica_atrasada(criar):
    tarefa = criar()

    assert tarefa["prazo"] is None
    assert tarefa["atrasada"] is False


def test_tarefa_com_prazo_vencido_fica_atrasada(criar):
    assert criar(prazo=PASSADO)["atrasada"] is True


def test_concluir_tarefa_remove_o_atraso(cliente, criar):
    tarefa = criar(prazo=PASSADO)

    resposta = cliente.patch(f"/api/tarefas/{tarefa['id']}", json={"status": "concluido"})

    assert resposta.get_json()["atrasada"] is False


def test_remove_o_prazo_na_edicao(cliente, criar):
    tarefa = criar(prazo=PASSADO)

    resposta = cliente.patch(f"/api/tarefas/{tarefa['id']}", json={"prazo": ""})

    assert resposta.get_json()["prazo"] is None
    assert resposta.get_json()["atrasada"] is False


def test_nao_grava_prazo_invalido(cliente):
    resposta = cliente.post("/api/tarefas", json={"titulo": "a", "prazo": "2026-02-30"})

    assert resposta.status_code == 400
    assert cliente.get("/api/tarefas").get_json() == []


def test_mesma_prioridade_ordena_pelo_prazo_mais_proximo(cliente, criar):
    criar(titulo="sem prazo")
    criar(titulo="distante", prazo=FUTURO)
    criar(titulo="vencida", prazo=PASSADO)
    criar(titulo="crítica sem prazo", prioridade="critica")

    titulos = [tarefa["titulo"] for tarefa in cliente.get("/api/tarefas").get_json()]

    # A prioridade continua mandando; o prazo desempata.
    assert titulos == ["crítica sem prazo", "vencida", "distante", "sem prazo"]


# --- Atualização de banco antigo ---


def test_banco_anterior_a_mudanca_recebe_a_coluna_prazo(tmp_path):
    caminho = tmp_path / "antigo.db"
    conexao = sqlite3.connect(caminho)
    # Estrutura da tabela antes da mudança de escopo, sem a coluna prazo.
    conexao.executescript(
        """
        CREATE TABLE tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT NOT NULL DEFAULT '',
            responsavel TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'a_fazer',
            prioridade TEXT NOT NULL DEFAULT 'media',
            criada_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        );
        INSERT INTO tarefas (titulo) VALUES ('Tarefa antiga');
        """
    )
    conexao.close()

    cliente = create_app({"TESTING": True, "DATABASE": str(caminho)}).test_client()
    tarefas = cliente.get("/api/tarefas").get_json()

    assert [tarefa["titulo"] for tarefa in tarefas] == ["Tarefa antiga"]
    assert tarefas[0]["prazo"] is None
    resposta = cliente.patch("/api/tarefas/1", json={"prazo": FUTURO})
    assert resposta.get_json()["prazo"] == FUTURO
