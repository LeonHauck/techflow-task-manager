"""Validação dos dados informados pelo usuário."""

import re
from datetime import date

from techflow.models import Prioridade, Status

# Quantidade máxima de caracteres de cada campo de texto.
LIMITES = {"titulo": 100, "descricao": 500, "responsavel": 60}

# Nome de cada campo nas mensagens de erro.
NOMES = {"titulo": "Título", "descricao": "Descrição", "responsavel": "Responsável"}


class ErroValidacao(Exception):
    """Indica que os dados enviados são inválidos."""


def validar_texto(campo, valor):
    """Valida um campo de texto e o retorna sem espaços nas pontas."""
    if not isinstance(valor, str):
        raise ErroValidacao(f"{NOMES[campo]} deve ser um texto.")

    texto = valor.strip()
    if campo == "titulo" and not texto:
        raise ErroValidacao("Informe o título da tarefa.")
    if len(texto) > LIMITES[campo]:
        raise ErroValidacao(f"{NOMES[campo]} deve ter até {LIMITES[campo]} caracteres.")
    return texto


def validar_opcao(opcoes, valor, mensagem):
    """Converte o valor recebido em uma das opções permitidas."""
    try:
        return opcoes(valor)
    except ValueError as erro:
        raise ErroValidacao(mensagem) from erro


def validar_prazo(valor):
    """Converte o prazo (AAAA-MM-DD) em data. Vazio ou None remove o prazo."""
    if valor is None or valor == "":
        return None
    if not isinstance(valor, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
        raise ErroValidacao("Prazo inválido. Use o formato AAAA-MM-DD.")
    try:
        return date.fromisoformat(valor)
    except ValueError as erro:
        # Formato certo, mas data inexistente, como 2026-02-30.
        raise ErroValidacao("Prazo inválido. Informe uma data que exista.") from erro


def validar_tarefa(dados, parcial=False):
    """Valida os dados de uma tarefa e retorna apenas os campos conhecidos.

    Na edição (parcial=True), o título só é exigido se for enviado, pois os
    campos ausentes mantêm o valor atual.
    """
    if not isinstance(dados, dict):
        raise ErroValidacao("Envie os dados da tarefa em formato JSON.")
    if not parcial and "titulo" not in dados:
        raise ErroValidacao("Informe o título da tarefa.")

    validos = {campo: validar_texto(campo, dados[campo]) for campo in LIMITES if campo in dados}
    if "status" in dados:
        validos["status"] = validar_opcao(Status, dados["status"], "Status inválido.")
    if "prioridade" in dados:
        validos["prioridade"] = validar_opcao(
            Prioridade, dados["prioridade"], "Prioridade inválida."
        )
    if "prazo" in dados:
        validos["prazo"] = validar_prazo(dados["prazo"])
    return validos
