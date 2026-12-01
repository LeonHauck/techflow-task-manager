"""Modelos do domínio: a tarefa e seus valores possíveis."""

from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    """Etapas do fluxo de trabalho, na ordem das colunas do quadro."""

    A_FAZER = "a_fazer"
    EM_PROGRESSO = "em_progresso"
    CONCLUIDO = "concluido"

    @property
    def rotulo(self):
        """Nome exibido para o usuário."""
        return {
            Status.A_FAZER: "A Fazer",
            Status.EM_PROGRESSO: "Em Progresso",
            Status.CONCLUIDO: "Concluído",
        }[self]


class Prioridade(Enum):
    """Níveis de prioridade, do menor para o maior."""

    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"

    @property
    def rotulo(self):
        """Nome exibido para o usuário."""
        return {
            Prioridade.BAIXA: "Baixa",
            Prioridade.MEDIA: "Média",
            Prioridade.ALTA: "Alta",
            Prioridade.CRITICA: "Crítica",
        }[self]

    @property
    def peso(self):
        """Posição na ordem de prioridade: quanto maior, mais urgente."""
        return list(Prioridade).index(self)


@dataclass
class Tarefa:
    """Representa uma tarefa da equipe."""

    titulo: str
    descricao: str = ""
    responsavel: str = ""
    status: Status = Status.A_FAZER
    prioridade: Prioridade = Prioridade.MEDIA
    # Preenchidos pelo banco de dados quando a tarefa é salva.
    id: int | None = None
    criada_em: str | None = None

    @classmethod
    def de_linha(cls, linha):
        """Monta uma tarefa a partir de uma linha do banco de dados."""
        return cls(
            id=linha["id"],
            titulo=linha["titulo"],
            descricao=linha["descricao"],
            responsavel=linha["responsavel"],
            status=Status(linha["status"]),
            prioridade=Prioridade(linha["prioridade"]),
            criada_em=linha["criada_em"],
        )

    def para_dict(self):
        """Converte a tarefa para o formato usado nas respostas da API."""
        return {
            "id": self.id,
            "titulo": self.titulo,
            "descricao": self.descricao,
            "responsavel": self.responsavel,
            "status": self.status.value,
            "prioridade": self.prioridade.value,
            "criada_em": self.criada_em,
        }
