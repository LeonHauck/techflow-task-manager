# Diagramas UML

Os diagramas descrevem o sistema antes e durante a implementação. Eles ajudam a combinar com o cliente o que será entregue (casos de uso) e a organizar o código em partes com responsabilidades claras (classes).

## Diagrama de Casos de Uso

![Diagrama de Casos de Uso](diagrama-casos-de-uso.svg)

| Elemento | Descrição |
|---|---|
| **Colaborador** | Membro da equipe de logística que registra e atualiza as próprias tarefas |
| **Gestor** | Herda tudo o que o Colaborador faz e, além disso, prioriza tarefas críticas e acompanha os atrasos e o progresso da equipe |
| **«include» Validar dados** | Cadastrar, editar, definir prazo, mover e priorizar sempre passam pela validação das entradas |
| **Definir prazo da tarefa** | Incluído na mudança de escopo, junto com o acompanhamento de atrasos |

Como o sistema não tem autenticação (item fora do escopo), os papéis de Colaborador e Gestor indicam como cada pessoa usa o sistema, e não permissões de acesso.

## Diagrama de Classes

![Diagrama de Classes](diagrama-classes.svg)

| Classe ou módulo | Responsabilidade |
|---|---|
| `rotas` | Recebe as requisições HTTP da API e devolve as respostas em JSON |
| `validacao` | Confere os dados enviados e lança `ErroValidacao` quando algo está errado |
| `TarefaRepositorio` | Concentra os comandos SQL de gravação e consulta |
| `Tarefa` | Representa uma tarefa da equipe. Na mudança de escopo, ganhou o atributo `prazo` e o método `esta_atrasada()` |
| `Status` e `Prioridade` | Listas fechadas dos valores aceitos |

O caminho de uma requisição é **rotas → validacao → TarefaRepositorio → banco de dados**. Como cada parte tem uma única responsabilidade, ela pode ser testada e alterada sem afetar as demais.

## Como atualizar

Os diagramas são gerados por código, assim como o sistema. Depois de alterar o arquivo `gerar_diagramas.py`, execute:

```powershell
.\.venv\Scripts\python.exe docs\diagramas\gerar_diagramas.py
```

As versões em PNG, usadas no documento teórico, são exportadas a partir dos arquivos SVG.
