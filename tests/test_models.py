"""Testes unitários dos modelos."""

from techflow.models import Prioridade, Status, Tarefa


def test_tarefa_nova_comeca_a_fazer_com_prioridade_media():
    tarefa = Tarefa(titulo="Conferir carga")

    assert tarefa.status is Status.A_FAZER
    assert tarefa.prioridade is Prioridade.MEDIA


def test_prioridades_tem_peso_crescente():
    pesos = [
        Prioridade.BAIXA.peso,
        Prioridade.MEDIA.peso,
        Prioridade.ALTA.peso,
        Prioridade.CRITICA.peso,
    ]

    assert pesos == [0, 1, 2, 3]


def test_todo_status_e_prioridade_tem_rotulo():
    assert [status.rotulo for status in Status] == ["A Fazer", "Em Progresso", "Concluído"]
    assert [item.rotulo for item in Prioridade] == ["Baixa", "Média", "Alta", "Crítica"]


def test_para_dict_usa_os_valores_da_api():
    dados = Tarefa(titulo="Conferir carga", prioridade=Prioridade.CRITICA).para_dict()

    assert dados["titulo"] == "Conferir carga"
    assert dados["status"] == "a_fazer"
    assert dados["prioridade"] == "critica"
