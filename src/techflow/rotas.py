"""Rotas da API de tarefas."""

from dataclasses import replace

from flask import Blueprint, jsonify, request

from techflow.database import obter_conexao
from techflow.models import Tarefa
from techflow.repositorio import TarefaRepositorio
from techflow.validacao import ErroValidacao, validar_tarefa

api = Blueprint("api", __name__, url_prefix="/api/tarefas")


def obter_repositorio():
    """Cria o repositório com a conexão da requisição atual."""
    return TarefaRepositorio(obter_conexao())


def resposta_nao_encontrada():
    """Resposta padrão para uma tarefa inexistente."""
    return jsonify(erro="Tarefa não encontrada."), 404


@api.errorhandler(ErroValidacao)
def tratar_erro_validacao(erro):
    """Devolve ao usuário a mensagem do erro de validação."""
    return jsonify(erro=str(erro)), 400


@api.post("")
def criar_tarefa():
    """Cria uma tarefa com os dados enviados em JSON."""
    # Com silent=True, um JSON malformado vira None e é recusado na validação.
    dados = validar_tarefa(request.get_json(silent=True))
    criada = obter_repositorio().adicionar(Tarefa(**dados))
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


@api.patch("/<int:tarefa_id>")
def editar_tarefa(tarefa_id):
    """Altera apenas os campos enviados, mantendo os demais."""
    repositorio = obter_repositorio()
    tarefa = repositorio.buscar(tarefa_id)
    if tarefa is None:
        return resposta_nao_encontrada()

    dados = validar_tarefa(request.get_json(silent=True), parcial=True)
    alterada = replace(tarefa, **dados)
    return jsonify(repositorio.atualizar(alterada).para_dict())


@api.delete("/<int:tarefa_id>")
def excluir_tarefa(tarefa_id):
    """Exclui uma tarefa."""
    if not obter_repositorio().excluir(tarefa_id):
        return resposta_nao_encontrada()
    return "", 204
