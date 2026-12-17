const API_URL = "http://127.0.0.1:5001";

// Perfis de exemplo para testar rápido. Os valores podem ser alterados à vontade depois.
const EXEMPLOS = {
  suspeito: {
    usuario: "joao_8842917", nome: "", bio: "", tem_foto: false, tem_link: false, privado: false,
    publicacoes: 3, seguidores: 12, seguindo: 980,
  },
  real: {
    usuario: "marina.costa", nome: "Marina Costa",
    bio: "Fotógrafa no Rio de Janeiro. Café, praia e boas histórias. Trabalhos pelo link abaixo",
    tem_foto: true, tem_link: true, privado: false, publicacoes: 240, seguidores: 610, seguindo: 420,
  },
};

const CAMPOS_TEXTO = ["usuario", "nome", "bio", "publicacoes", "seguidores", "seguindo"];
const CAMPOS_MARCAR = ["tem_foto", "tem_link", "privado"];

const form = document.getElementById("form-perfil");
const erro = document.getElementById("erro");

const mostraErro = (mensagem) => {
  erro.textContent = mensagem;
  erro.hidden = !mensagem;
};

const atualizaFoto = () => {
  const temFoto = document.getElementById("tem_foto").checked;
  document.getElementById("foto-texto").textContent = temFoto ? "com foto" : "sem foto";
};

const atualizaTamanhoBio = () => {
  document.getElementById("tamanho-bio").textContent = document.getElementById("bio").value.length;
};

const preencheExemplo = (exemplo) => {
  CAMPOS_TEXTO.forEach((campo) => { document.getElementById(campo).value = exemplo[campo]; });
  CAMPOS_MARCAR.forEach((campo) => { document.getElementById(campo).checked = exemplo[campo]; });
  atualizaFoto();
  atualizaTamanhoBio();
  mostraErro("");
};

const formataData = (iso) => new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });

// Traduz os erros de validação da API (422) para mensagens simples
const NOMES_CAMPOS = {
  usuario: "Nome de usuário", nome: "Nome", bio: "Bio", publicacoes: "Publicações",
  seguidores: "Seguidores", seguindo: "Seguindo",
};

const mensagemValidacao = (detalhes) => {
  const campos = detalhes.map((item) => NOMES_CAMPOS[item.loc[item.loc.length - 1]] || item.loc.join("."));
  return `Confira estes campos: ${[...new Set(campos)].join(", ")}.`;
};

const mostraResultado = (analise) => {
  const falso = analise.resultado === "falso";
  const porcentagem = Math.round(analise.confianca * 100);

  const selo = document.getElementById("selo");
  selo.textContent = falso ? "Provável perfil falso" : "Parece um perfil real";
  selo.className = `selo ${analise.resultado}`;

  const barra = document.getElementById("barra");
  barra.className = `barra-preenchida ${analise.resultado}`;
  barra.style.width = `${porcentagem}%`;

  document.getElementById("confianca").textContent = `${porcentagem}%`;
  const cartao = document.getElementById("resultado");
  cartao.hidden = false;
  cartao.scrollIntoView({ behavior: "smooth", block: "nearest" });
};

const carregaHistorico = async () => {
  try {
    const resposta = await fetch(`${API_URL}/analises`);
    const dados = await resposta.json();
    const corpo = document.getElementById("historico");
    corpo.innerHTML = "";

    dados.analises.forEach((analise) => {
      const linha = corpo.insertRow();
      linha.insertCell().textContent = `${analise.perfil_hash.slice(0, 10)}…`;
      linha.cells[0].className = "hash";
      linha.cells[0].title = analise.perfil_hash;
      linha.insertCell().textContent = analise.seguidores.toLocaleString("pt-BR");

      const tag = document.createElement("span");
      tag.className = `tag ${analise.resultado}`;
      tag.textContent = analise.resultado;
      linha.insertCell().appendChild(tag);

      linha.insertCell().textContent = formataData(analise.data_insercao);

      const botao = document.createElement("button");
      botao.className = "remover";
      botao.textContent = "×";
      botao.title = "Remover do histórico";
      botao.setAttribute("aria-label", "Remover do histórico");
      botao.onclick = () => removeAnalise(analise.id);
      linha.insertCell().appendChild(botao);
    });

    document.getElementById("historico-vazio").hidden = dados.analises.length > 0;
  } catch {
    mostraErro("Não consegui falar com a API. Ela está rodando em http://127.0.0.1:5001?");
  }
};

const removeAnalise = async (id) => {
  if (!confirm("Remover esta análise do histórico?")) return;
  try {
    await fetch(`${API_URL}/analise?id=${id}`, { method: "DELETE" });
    carregaHistorico();
  } catch {
    mostraErro("Não consegui remover a análise.");
  }
};

const analisaPerfil = async (evento) => {
  evento.preventDefault();
  mostraErro("");

  if (!document.getElementById("usuario").value.trim()) {
    mostraErro("Preencha o nome de usuário.");
    return;
  }

  const dados = new FormData();
  CAMPOS_TEXTO.forEach((campo) => dados.append(campo, document.getElementById(campo).value.trim()));
  CAMPOS_MARCAR.forEach((campo) => dados.append(campo, document.getElementById(campo).checked));

  const botao = form.querySelector(".botao-principal");
  botao.disabled = true;
  try {
    const resposta = await fetch(`${API_URL}/analise`, { method: "POST", body: dados });
    const corpo = await resposta.json();

    if (resposta.status === 422) {
      mostraErro(mensagemValidacao(corpo));
    } else if (!resposta.ok) {
      mostraErro(corpo.mensagem || "Algo deu errado na análise.");
    } else {
      mostraResultado(corpo);
      carregaHistorico();
    }
  } catch {
    mostraErro("Não consegui falar com a API. Ela está rodando em http://127.0.0.1:5001?");
  } finally {
    botao.disabled = false;
  }
};

form.addEventListener("submit", analisaPerfil);
document.getElementById("tem_foto").addEventListener("change", atualizaFoto);
document.getElementById("bio").addEventListener("input", atualizaTamanhoBio);
document.getElementById("exemplo-suspeito").addEventListener("click", () => preencheExemplo(EXEMPLOS.suspeito));
document.getElementById("exemplo-real").addEventListener("click", () => preencheExemplo(EXEMPLOS.real));

carregaHistorico();
