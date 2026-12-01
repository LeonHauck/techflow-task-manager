"""Ponto de entrada: inicia o servidor de desenvolvimento."""

from techflow import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
