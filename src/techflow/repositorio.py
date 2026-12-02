"""Acesso às tarefas gravadas no banco de dados."""

from datetime import date

from techflow.models import Tarefa


class TarefaRepositorio:
    """Concentra os comandos SQL, para que as rotas não dependam do banco."""

    def __init__(self, conexao):
        self.conexao = conexao

    def adicionar(self, tarefa):
        """Grava uma nova tarefa e a retorna com o id gerado."""
        # Os "?" impedem que o texto do usuário seja executado como SQL.
        cursor = self.conexao.execute(
            """
            INSERT INTO tarefas (titulo, descricao, responsavel, status, prioridade, prazo)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                tarefa.titulo,
                tarefa.descricao,
                tarefa.responsavel,
                tarefa.status.value,
                tarefa.prioridade.value,
                self._prazo_para_banco(tarefa),
            ),
        )
        self.conexao.commit()
        return self.buscar(cursor.lastrowid)

    def buscar(self, tarefa_id):
        """Retorna a tarefa com o id informado, ou None se ela não existir."""
        linha = self.conexao.execute("SELECT * FROM tarefas WHERE id = ?", (tarefa_id,)).fetchone()
        return Tarefa.de_linha(linha) if linha else None

    def listar(self):
        """Retorna todas as tarefas, da maior para a menor prioridade.

        Entre tarefas de mesma prioridade, vem primeiro o prazo mais próximo;
        as tarefas sem prazo ficam por último.
        """
        linhas = self.conexao.execute("SELECT * FROM tarefas ORDER BY id").fetchall()
        tarefas = [Tarefa.de_linha(linha) for linha in linhas]
        return sorted(
            tarefas,
            key=lambda tarefa: (-tarefa.prioridade.peso, tarefa.prazo or date.max),
        )

    def atualizar(self, tarefa):
        """Grava as alterações de uma tarefa existente."""
        self.conexao.execute(
            """
            UPDATE tarefas
            SET titulo = ?, descricao = ?, responsavel = ?, status = ?, prioridade = ?,
                prazo = ?
            WHERE id = ?
            """,
            (
                tarefa.titulo,
                tarefa.descricao,
                tarefa.responsavel,
                tarefa.status.value,
                tarefa.prioridade.value,
                self._prazo_para_banco(tarefa),
                tarefa.id,
            ),
        )
        self.conexao.commit()
        return self.buscar(tarefa.id)

    def excluir(self, tarefa_id):
        """Exclui a tarefa e informa se ela existia."""
        cursor = self.conexao.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))
        self.conexao.commit()
        return cursor.rowcount > 0

    @staticmethod
    def _prazo_para_banco(tarefa):
        """Converte o prazo para texto no formato AAAA-MM-DD, aceito pelo SQLite."""
        return tarefa.prazo.isoformat() if tarefa.prazo else None
