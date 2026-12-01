"""Pacote principal do TechFlow Task Manager."""

from pathlib import Path

from flask import Flask

from techflow.database import iniciar_banco
from techflow.rotas import api

# Raiz do repositório, dois níveis acima deste pacote (src/techflow).
RAIZ_PROJETO = Path(__file__).resolve().parents[2]


def create_app(config=None):
    """Cria e configura a aplicação Flask.

    O parâmetro config permite trocar configurações, como usar um banco
    de dados separado durante os testes.
    """
    app = Flask(__name__)
    app.config["DATABASE"] = str(RAIZ_PROJETO / "instance" / "techflow.db")
    if config:
        app.config.update(config)

    iniciar_banco(app)
    app.register_blueprint(api)
    # Mantém os acentos legíveis nas respostas em JSON.
    app.json.ensure_ascii = False

    @app.get("/")
    def inicio():
        # Página provisória, usada para confirmar que a aplicação está no ar.
        return "TechFlow Task Manager em execução"

    return app
