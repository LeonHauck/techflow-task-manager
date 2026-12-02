// Quadro Kanban: exibe as tarefas e envia as alterações para a API.

const URL_API = "/api/tarefas";

const janela = document.querySelector("#janela");
const formulario = document.querySelector("#formulario");
const aviso = document.querySelector("#aviso");
const erroFormulario = document.querySelector("#erro-formulario");
const botaoExcluir = document.querySelector("#excluir");

// Nomes das prioridades, lidos das opções do formulário.
const rotulosPrioridade = Object.fromEntries(
  [...formulario.elements.prioridade.options].map((opcao) => [opcao.value, opcao.text])
);

// Id da tarefa aberta na janela, ou null quando é uma tarefa nova.
let idEmEdicao = null;

// Envia uma requisição para a API e devolve a resposta em JSON.
async function chamarApi(caminho = "", metodo = "GET", dados = null) {
  const opcoes = { method: metodo };
  if (dados) {
    opcoes.headers = { "Content-Type": "application/json" };
    opcoes.body = JSON.stringify(dados);
  }

  let resposta;
  try {
    resposta = await fetch(URL_API + caminho, opcoes);
  } catch {
    throw new Error("Sem conexão com o servidor. Verifique se o sistema está em execução.");
  }

  if (!resposta.ok) {
    const corpo = await resposta.json().catch(() => ({}));
    throw new Error(corpo.erro || "Não foi possível concluir a operação.");
  }
  return resposta.status === 204 ? null : resposta.json();
}

// Mostra a mensagem no elemento, ou o esconde se não houver mensagem.
function mostrarMensagem(elemento, mensagem) {
  elemento.textContent = mensagem;
  elemento.hidden = !mensagem;
}

// Cria um elemento. O textContent impede que o texto do usuário vire HTML.
function criarElemento(tag, classe, texto = "") {
  const elemento = document.createElement(tag);
  elemento.className = classe;
  elemento.textContent = texto;
  return elemento;
}

// Converte AAAA-MM-DD para DD/MM/AAAA sem usar fuso horário.
function formatarData(texto) {
  const [ano, mes, dia] = texto.split("-");
  return `${dia}/${mes}/${ano}`;
}

function criarCartao(tarefa) {
  const cartao = criarElemento("div", "cartao");
  // Permite abrir o cartão também pelo teclado.
  cartao.tabIndex = 0;
  cartao.setAttribute("role", "button");
  cartao.draggable = true;
  cartao.dataset.prioridade = tarefa.prioridade;

  cartao.append(criarElemento("h3", "", tarefa.titulo));
  if (tarefa.descricao) {
    cartao.append(criarElemento("p", "descricao", tarefa.descricao));
  }

  const rodape = criarElemento("div", "rodape");
  rodape.append(
    criarElemento("span", "prioridade", rotulosPrioridade[tarefa.prioridade]),
    criarElemento("span", "responsavel", tarefa.responsavel || "Sem responsável")
  );
  cartao.append(rodape);

  // Mudança de escopo: prazo e alerta de atraso.
  if (tarefa.prazo) {
    const prazo = criarElemento("p", "prazo", `Prazo: ${formatarData(tarefa.prazo)}`);
    if (tarefa.atrasada) {
      cartao.classList.add("atrasada");
      prazo.append(criarElemento("span", "selo-atraso", "Atrasada"));
    }
    cartao.append(prazo);
  }

  cartao.addEventListener("click", () => abrirJanela(tarefa));
  cartao.addEventListener("keydown", (evento) => {
    if (evento.key === "Enter" || evento.key === " ") {
      evento.preventDefault();
      abrirJanela(tarefa);
    }
  });
  cartao.addEventListener("dragstart", (evento) => {
    evento.dataTransfer.setData("text/plain", tarefa.id);
    cartao.classList.add("arrastando");
  });
  cartao.addEventListener("dragend", () => cartao.classList.remove("arrastando"));
  return cartao;
}

// Redesenha as colunas e o resumo com as tarefas recebidas.
function desenharQuadro(tarefas) {
  document.querySelectorAll(".coluna").forEach((coluna) => {
    const status = coluna.dataset.status;
    const daColuna = tarefas.filter((tarefa) => tarefa.status === status);
    const cartoes = daColuna.map(criarCartao);

    coluna.querySelector(".cartoes").replaceChildren(
      ...(cartoes.length ? cartoes : [criarElemento("p", "vazio", "Nenhuma tarefa aqui.")])
    );
    document.querySelector(`[data-total="${status}"]`).textContent = daColuna.length;
  });

  const concluidas = tarefas.filter((tarefa) => tarefa.status === "concluido").length;
  const percentual = tarefas.length ? Math.round((concluidas / tarefas.length) * 100) : 0;
  const atrasadas = tarefas.filter((tarefa) => tarefa.atrasada).length;
  document.querySelector("#atrasadas").textContent = atrasadas;
  document.querySelector(".indicador.atrasadas").classList.toggle("ativo", atrasadas > 0);
  document.querySelector("#total").textContent = tarefas.length;
  document.querySelector("#percentual").textContent = `${percentual}%`;
}

async function carregarTarefas() {
  try {
    desenharQuadro(await chamarApi());
    mostrarMensagem(aviso, "");
  } catch (erro) {
    mostrarMensagem(aviso, erro.message);
  }
}

// Abre a janela vazia (nova tarefa) ou preenchida (edição).
function abrirJanela(tarefa = null) {
  idEmEdicao = tarefa ? tarefa.id : null;
  formulario.reset();
  formulario.elements.prioridade.value = "media";
  if (tarefa) {
    [...formulario.elements].forEach((campo) => {
      if (campo.name) campo.value = tarefa[campo.name] ?? "";
    });
  }

  document.querySelector("#titulo-janela").textContent = tarefa ? "Editar tarefa" : "Nova tarefa";
  botaoExcluir.hidden = !tarefa;
  mostrarMensagem(erroFormulario, "");
  janela.showModal();
}

// Executa uma ação da janela: se der certo, fecha; senão, mostra o erro.
async function executarNaJanela(acao) {
  try {
    await acao();
    janela.close();
    await carregarTarefas();
  } catch (erro) {
    mostrarMensagem(erroFormulario, erro.message);
  }
}

document.querySelector("#nova-tarefa").addEventListener("click", () => abrirJanela());
document.querySelector("#cancelar").addEventListener("click", () => janela.close());

formulario.addEventListener("submit", (evento) => {
  evento.preventDefault();
  const dados = Object.fromEntries(new FormData(formulario));
  executarNaJanela(() =>
    idEmEdicao ? chamarApi(`/${idEmEdicao}`, "PATCH", dados) : chamarApi("", "POST", dados)
  );
});

botaoExcluir.addEventListener("click", () => {
  if (confirm("Excluir esta tarefa? Essa ação não pode ser desfeita.")) {
    executarNaJanela(() => chamarApi(`/${idEmEdicao}`, "DELETE"));
  }
});

// Arrastar e soltar: mover o cartão para outra coluna muda o status.
document.querySelectorAll(".coluna").forEach((coluna) => {
  coluna.addEventListener("dragover", (evento) => {
    evento.preventDefault();
    coluna.classList.add("recebendo");
  });
  coluna.addEventListener("dragleave", (evento) => {
    if (!coluna.contains(evento.relatedTarget)) coluna.classList.remove("recebendo");
  });
  coluna.addEventListener("drop", async (evento) => {
    evento.preventDefault();
    coluna.classList.remove("recebendo");
    const id = evento.dataTransfer.getData("text/plain");
    try {
      await chamarApi(`/${id}`, "PATCH", { status: coluna.dataset.status });
      await carregarTarefas();
    } catch (erro) {
      mostrarMensagem(aviso, erro.message);
    }
  });
});

carregarTarefas();
