"""Gera os diagramas UML do projeto em SVG, na mesma pasta deste arquivo.

Uso: python docs/diagramas/gerar_diagramas.py
"""

import math
from html import escape
from pathlib import Path

SAIDA = Path(__file__).parent

FONTE = "Segoe UI, Arial, Helvetica, sans-serif"
TINTA = "#1b2b30"
LH = 20  # altura de linha nos compartimentos


def cabecalho_svg(largura, altura, titulo):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}" font-family="{FONTE}" font-size="14" fill="{TINTA}">',
        f"<title>{escape(titulo)}</title>",
        "<defs>"
        '<marker id="seta" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" '
        'markerHeight="12" orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
        f'<path d="M1 1 L11 6 L1 11" fill="none" stroke="{TINTA}" stroke-width="1.4"/></marker>'
        '<marker id="heranca" viewBox="0 0 16 16" refX="15" refY="8" markerWidth="16" '
        'markerHeight="16" orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
        f'<path d="M1 1 L15 8 L1 15 Z" fill="#fff" stroke="{TINTA}" stroke-width="1.4"/></marker>'
        "</defs>",
        f'<rect width="{largura}" height="{altura}" fill="#fff"/>',
        f'<text x="24" y="34" font-size="20" font-weight="700">{escape(titulo)}</text>',
    ]


def texto(x, y, conteudo, **attrs):
    extra = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<text x="{x}" y="{y}" {extra}>{escape(conteudo)}</text>'


def linha(x1, y1, x2, y2, tracejada=False, marcador=None):
    estilo = ' stroke-dasharray="7 5"' if tracejada else ""
    fim = f' marker-end="url(#{marcador})"' if marcador else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{TINTA}" stroke-width="1.4"{estilo}{fim}/>'
    )


def rotulo_linha(x, y, conteudo):
    """Texto sobre uma linha, com fundo branco para não cruzar o traço."""
    largura = len(conteudo) * 7.2 + 10
    return (
        f'<rect x="{x - largura / 2:.1f}" y="{y - 13:.1f}" width="{largura:.1f}" height="18" '
        f'fill="#fff"/>' + texto(x, y, conteudo, text_anchor="middle", font_size="12.5")
    )


# ---------------------------------------------------------------- classes


def classe(x, y, w, nome, estereotipo=None, atributos=(), metodos=(), abstrata=False):
    """Desenha uma classe UML e retorna (elementos, altura)."""
    alt_cab = 52 if estereotipo else 36
    alt_attr = len(atributos) * LH + 16
    alt_met = len(metodos) * LH + 16
    altura = alt_cab + alt_attr + alt_met
    el = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{altura}" fill="#fff" stroke="{TINTA}" '
        f'stroke-width="1.4"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{alt_cab}" fill="#e3eff1" stroke="{TINTA}" '
        f'stroke-width="1.4"/>',
    ]
    cx = x + w / 2
    if estereotipo:
        el.append(texto(cx, y + 20, f"«{estereotipo}»", text_anchor="middle", font_size="12.5"))
        el.append(texto(cx, y + 41, nome, text_anchor="middle", font_weight="700"))
    else:
        el.append(texto(cx, y + 23, nome, text_anchor="middle", font_weight="700"))
    yy = y + alt_cab
    el.append(linha(x, yy + alt_attr, x + w, yy + alt_attr))
    for i, a in enumerate(atributos):
        el.append(texto(x + 10, yy + 22 + i * LH, a))
    yy += alt_attr
    for i, m in enumerate(metodos):
        el.append(texto(x + 10, yy + 22 + i * LH, m))
    return el, altura


def diagrama_classes():
    W, H = 1180, 780
    el = cabecalho_svg(W, H, "Diagrama de Classes — TechFlow Task Manager")
    o = 40  # deslocamento vertical abaixo do título

    e, h_rotas = classe(
        30,
        30 + o,
        340,
        "rotas",
        "módulo",
        ["+ api: Blueprint"],
        [
            "+ criar_tarefa(): Response",
            "+ listar_tarefas(): Response",
            "+ consultar_tarefa(tarefa_id): Response",
            "+ editar_tarefa(tarefa_id): Response",
            "+ excluir_tarefa(tarefa_id): Response",
        ],
    )
    el += e
    e, h_val = classe(
        450,
        30 + o,
        390,
        "validacao",
        "módulo",
        ["+ LIMITES: dict"],
        [
            "+ validar_tarefa(dados, parcial): dict",
            "+ validar_texto(campo, valor): str",
            "+ validar_opcao(opcoes, valor, mensagem)",
            "+ validar_prazo(valor): date | None",
        ],
    )
    el += e
    e, h_exc = classe(920, 30 + o, 230, "Exception")
    el += e
    e, h_erro = classe(920, 160 + o, 230, "ErroValidacao")
    el += e
    e, h_repo = classe(
        30,
        330 + o,
        340,
        "TarefaRepositorio",
        None,
        ["+ conexao: sqlite3.Connection"],
        [
            "+ adicionar(tarefa): Tarefa",
            "+ buscar(tarefa_id): Tarefa | None",
            "+ listar(): list[Tarefa]",
            "+ atualizar(tarefa): Tarefa",
            "+ excluir(tarefa_id): bool",
        ],
    )
    el += e
    e, h_tarefa = classe(
        450,
        330 + o,
        390,
        "Tarefa",
        "dataclass",
        [
            "+ id: int | None",
            "+ titulo: str",
            "+ descricao: str",
            "+ responsavel: str",
            "+ status: Status",
            "+ prioridade: Prioridade",
            "+ prazo: date | None",
            "+ criada_em: str | None",
        ],
        ["+ de_linha(linha): Tarefa", "+ esta_atrasada(hoje): bool", "+ para_dict(): dict"],
    )
    el += e
    e, h_status = classe(
        920,
        300 + o,
        230,
        "Status",
        "enumeration",
        ["A_FAZER", "EM_PROGRESSO", "CONCLUIDO"],
        ["+ rotulo: str"],
    )
    el += e
    e, h_prio = classe(
        920,
        520 + o,
        230,
        "Prioridade",
        "enumeration",
        ["BAIXA", "MEDIA", "ALTA", "CRITICA"],
        ["+ rotulo: str", "+ peso: int"],
    )
    el += e

    # Relações
    el.append(linha(370, 100 + o, 450, 100 + o, True, "seta"))
    el.append(rotulo_linha(410, 92 + o, "«usa»"))
    el.append(linha(200, 30 + o + h_rotas, 200, 330 + o, True, "seta"))
    el.append(rotulo_linha(200, 290 + o, "«usa»"))
    el.append(linha(840, 190 + o, 920, 190 + o, True, "seta"))
    el.append(rotulo_linha(880, 182 + o, "«lança»"))
    el.append(linha(1035, 160 + o, 1035, 30 + o + h_exc, False, "heranca"))
    el.append(linha(370, 430 + o, 450, 430 + o, True, "seta"))
    el.append(rotulo_linha(410, 422 + o, "«usa»"))
    el.append(texto(438, 450 + o, "0..*", text_anchor="end", font_size="12.5"))
    el.append(linha(840, 400 + o, 920, 400 + o, False, "seta"))
    el.append(texto(848, 392 + o, "status", font_size="12.5"))
    el.append(texto(912, 418 + o, "1", text_anchor="end", font_size="12.5"))
    el.append(linha(840, 600 + o, 920, 600 + o, False, "seta"))
    el.append(texto(848, 592 + o, "prioridade", font_size="12.5"))
    el.append(texto(912, 618 + o, "1", text_anchor="end", font_size="12.5"))

    el.append("</svg>")
    (SAIDA / "diagrama-classes.svg").write_text("\n".join(el), encoding="utf-8")


# ---------------------------------------------------------- casos de uso


def ponto_elipse(cx, cy, rx, ry, tx, ty):
    """Ponto da borda da elipse na direção de (tx, ty)."""
    dx, dy = tx - cx, ty - cy
    t = 1 / math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)
    return cx + dx * t, cy + dy * t


def ator(x, y, nome):
    """Boneco UML com os pés em y."""
    return [
        f'<g fill="none" stroke="{TINTA}" stroke-width="1.6">'
        f'<circle cx="{x}" cy="{y - 62}" r="11"/>'
        f'<line x1="{x}" y1="{y - 51}" x2="{x}" y2="{y - 22}"/>'
        f'<line x1="{x - 18}" y1="{y - 42}" x2="{x + 18}" y2="{y - 42}"/>'
        f'<line x1="{x}" y1="{y - 22}" x2="{x - 15}" y2="{y}"/>'
        f'<line x1="{x}" y1="{y - 22}" x2="{x + 15}" y2="{y}"/></g>',
        texto(x, y + 22, nome, text_anchor="middle", font_weight="600"),
    ]


def diagrama_casos_de_uso():
    W, H = 1040, 820
    el = cabecalho_svg(W, H, "Diagrama de Casos de Uso — TechFlow Task Manager")

    # Fronteira do sistema
    el.append(
        f'<rect x="250" y="60" width="760" height="730" rx="6" fill="#f6fafb" '
        f'stroke="{TINTA}" stroke-width="1.4"/>'
    )
    el.append(texto(630, 88, "TechFlow Task Manager", text_anchor="middle", font_weight="700"))

    casos = {
        "cadastrar": (470, 140, "Cadastrar tarefa"),
        "consultar": (470, 220, "Consultar quadro de tarefas"),
        "editar": (470, 300, "Editar tarefa"),
        "prazo": (470, 380, "Definir prazo da tarefa"),
        "mover": (470, 460, "Mover tarefa entre colunas"),
        "excluir": (470, 540, "Excluir tarefa"),
        "priorizar": (470, 645, "Priorizar tarefas críticas"),
        "indicadores": (470, 725, "Acompanhar atrasos e progresso"),
        "validar": (870, 390, "Validar dados"),
    }
    RX, RY = 135, 30
    atores = {"colab": (110, 382, "Colaborador"), "gestor": (110, 727, "Gestor")}

    # Associações ator — caso de uso (a partir do ombro do boneco)
    ligacoes = {
        "colab": ["cadastrar", "consultar", "editar", "prazo", "mover", "excluir"],
        "gestor": ["priorizar", "indicadores"],
    }
    for a, lista in ligacoes.items():
        ax, ay, _ = atores[a]
        ox, oy = ax + 24, ay - 42
        for c in lista:
            cx, cy, _ = casos[c]
            # Liga no ponto mais à esquerda da elipse, para as linhas não cruzarem.
            el.append(linha(ox, oy, cx - RX, cy))

    # Generalização: Gestor é um Colaborador com responsabilidades extras
    gx, gy, _ = atores["gestor"]
    el.append(linha(gx, gy - 74, gx, atores["colab"][1] + 50, False, "heranca"))

    # Inclusões
    vx, vy, _ = casos["validar"]
    for c in ("cadastrar", "editar", "prazo", "mover", "priorizar"):
        cx, cy, _ = casos[c]
        # Sai do ponto mais à direita da elipse, onde não há outros elementos.
        x1, y1 = cx + RX, cy
        x2, y2 = ponto_elipse(vx, vy, 110, RY, x1, y1)
        el.append(linha(x1, y1, x2, y2, True, "seta"))
        el.append(rotulo_linha(x1 + (x2 - x1) * 0.42, y1 + (y2 - y1) * 0.42 - 4, "«include»"))

    for c, (cx, cy, nome) in casos.items():
        rx = 110 if c == "validar" else RX
        el.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{RY}" fill="#e3eff1" '
            f'stroke="{TINTA}" stroke-width="1.4"/>'
        )
        el.append(texto(cx, cy + 5, nome, text_anchor="middle"))

    for x, y, nome in atores.values():
        el += ator(x, y, nome)

    el.append("</svg>")
    (SAIDA / "diagrama-casos-de-uso.svg").write_text("\n".join(el), encoding="utf-8")


if __name__ == "__main__":
    diagrama_classes()
    diagrama_casos_de_uso()
    print(f"Diagramas gerados em {SAIDA}")
