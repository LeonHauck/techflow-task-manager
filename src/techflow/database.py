"""Conexão com o banco de dados SQLite."""

import sqlite3
from pathlib import Path

from flask import current_app, g

CAMINHO_SCHEMA = Path(__file__).with_name("schema.sql")


def obter_conexao():
    """Retorna a conexão da requisição atual, abrindo uma se necessário."""
    if "conexao" not in g:
        g.conexao = sqlite3.connect(current_app.config["DATABASE"])
        # Permite acessar as colunas pelo nome, como em linha["titulo"].
        g.conexao.row_factory = sqlite3.Row
    return g.conexao


def fechar_conexao(_erro=None):
    """Fecha a conexão ao fim da requisição, se ela tiver sido aberta."""
    conexao = g.pop("conexao", None)
    if conexao is not None:
        conexao.close()


def criar_tabelas():
    """Cria as tabelas que ainda não existem e atualiza as antigas."""
    conexao = obter_conexao()
    conexao.executescript(CAMINHO_SCHEMA.read_text(encoding="utf-8"))

    # Mudança de escopo: bancos criados antes dela não têm a coluna prazo.
    # A coluna é adicionada sem apagar as tarefas que já existem.
    colunas = [coluna["name"] for coluna in conexao.execute("PRAGMA table_info(tarefas)")]
    if "prazo" not in colunas:
        conexao.execute("ALTER TABLE tarefas ADD COLUMN prazo TEXT")
        conexao.commit()


def iniciar_banco(app):
    """Prepara o banco de dados e o associa à aplicação."""
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(fechar_conexao)
    with app.app_context():
        criar_tabelas()
