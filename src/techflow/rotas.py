"""Rotas da API de tarefas."""

from flask import Blueprint, jsonify, request

from techflow.database import obter_conexao
from techflow.models import Prioridade, Status, Tarefa
from techflow.repositorio import TarefaRepositorio

api = Blueprint("api", __name__, url_prefix="/api/tarefas")


def obter_repositorio():
    """Cria o repositório com a conexão da requisição atual."""
    return TarefaRepositorio(obter_conexao())


def resposta_nao_encontrada():
    """Resposta padrão para uma tarefa inexistente."""
    return jsonify(erro="Tarefa não encontrada."), 404


@api.post("")
def criar_tarefa():
    """Cria uma tarefa com os dados enviados em JSON."""
    dados = request.get_json()
    tarefa = Tarefa(
        titulo=dados["titulo"],
        descricao=dados.get("descricao", ""),
        responsavel=dados.get("responsavel", ""),
        status=Status(dados.get("status", Status.A_FAZER.value)),
        prioridade=Prioridade(dados.get("prioridade", Prioridade.MEDIA.value)),
    )
    criada = obter_repositorio().adicionar(tarefa)
    return jsonify(criada.para_dict()), 201


@api.get("")
def listar_tarefas():
    """Lista todas as tarefas."""
    return jsonify([tarefa.para_dict() for tarefa in obter_repositorio().listar()])


@api.get("/<int:tarefa_id>")
def consultar_tarefa(tarefa_id):
    """Consulta uma tarefa pelo id."""
    tarefa = obter_repositorio().buscar(tarefa_id)
    if tarefa is None:
        return resposta_nao_encontrada()
    return jsonify(tarefa.para_dict())
