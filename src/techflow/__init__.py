"""Pacote principal do TechFlow Task Manager."""

from flask import Flask


def create_app():
    """Cria e configura a aplicação Flask."""
    app = Flask(__name__)

    @app.get("/")
    def inicio():
        # Página provisória, usada para confirmar que a aplicação está no ar.
        return "TechFlow Task Manager em execução"

    return app
