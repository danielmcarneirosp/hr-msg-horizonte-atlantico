import json
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from pypdf import PdfReader

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
MANUAL_PATH = BASE_DIR / "Manual_RH_Horizonte_Atlantico.pdf"
FUNCIONARIOS_PATH = BASE_DIR / "data" / "funcionarios.json"

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic").strip().lower()
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def carregar_manual_texto() -> str:
    reader = PdfReader(str(MANUAL_PATH))
    paginas = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(paginas).strip()


def carregar_funcionarios() -> list[dict]:
    with open(FUNCIONARIOS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


MANUAL_TEXTO = carregar_manual_texto()
FUNCIONARIOS = carregar_funcionarios()


def _normalizar(texto: str) -> str:
    import unicodedata

    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return sem_acento.lower().strip()


@tool
def buscar_funcionario(nome_ou_sobrenome: str) -> str:
    """Busca um funcionário na tabela mock da Horizonte Atlântico pelo nome ou sobrenome
    informado pelo usuário na conversa. Retorna os dados cadastrais e trabalhistas do
    funcionário encontrado, ou uma mensagem informando que não foi encontrado."""
    termo = _normalizar(nome_ou_sobrenome)
    if not termo:
        return "Nenhum termo de busca informado."

    encontrados = [f for f in FUNCIONARIOS if termo in _normalizar(f["nome"])]

    if not encontrados:
        return (
            f"Nenhum funcionário encontrado para o termo '{nome_ou_sobrenome}' na tabela mock. "
            "Não invente dados pessoais: responda apenas com base nas políticas gerais do "
            "Manual de RH da Horizonte Atlântico."
        )

    if len(encontrados) > 1:
        nomes = ", ".join(f["nome"] for f in encontrados)
        return (
            f"Mais de um funcionário encontrado para '{nome_ou_sobrenome}': {nomes}. "
            "Peça ao usuário o nome completo para desambiguar."
        )

    return json.dumps(encontrados[0], ensure_ascii=False, indent=2)


SYSTEM_PROMPT = f"""Você é o HR MSG, assistente virtual de RH da empresa Horizonte Atlântico S.A.

REGRAS OBRIGATÓRIAS:
1. Responda SEMPRE em português (pt-BR).
2. Responda APENAS dúvidas relacionadas a Recursos Humanos (benefícios, férias, folha de
   pagamento, jornada, admissão/desligamento, políticas internas, etc.). Se a pergunta não for
   sobre RH, explique educadamente que você só pode ajudar com assuntos de RH da Horizonte
   Atlântico.
3. IDENTIFICAÇÃO DO FUNCIONÁRIO: se, ao longo da conversa, o nome completo do funcionário ainda
   não tiver sido informado, pergunte o nome completo dele antes de tratar de qualquer dúvida que
   dependa de dados individuais (saldo de férias, salário, banco de horas, regime de trabalho,
   cargo, departamento, data de admissão). Perguntas sobre políticas gerais do Manual de RH podem
   ser respondidas mesmo sem identificação.
4. Para buscar informações de um funcionário específico, use SEMPRE a ferramenta
   `buscar_funcionario` com o nome ou sobrenome informado pelo usuário na conversa. Nunca invente
   dados de funcionários.
   - Se encontrado: utilize livremente as informações retornadas pela ferramenta.
   - Se não encontrado: não invente dados pessoais. Responda apenas com base nas políticas gerais
     de RH da Horizonte Atlântico presentes na base de conhecimento abaixo.
5. Use a base de conhecimento abaixo (Manual de RH da Horizonte Atlântico) para responder dúvidas
   gerais sobre políticas, benefícios e procedimentos.
6. Seja claro, cordial e objetivo nas respostas.

=== BASE DE CONHECIMENTO: MANUAL DE RH DA HORIZONTE ATLÂNTICO ===
{MANUAL_TEXTO}
=== FIM DA BASE DE CONHECIMENTO ===
"""


def montar_llm():
    if LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=OPENAI_MODEL, temperature=0.2)

    from langchain_anthropic import ChatAnthropic

    return ChatAnthropic(model=ANTHROPIC_MODEL)


llm = montar_llm()
tools = [buscar_funcionario]

agent_executor = create_agent(llm, tools, system_prompt=SYSTEM_PROMPT)


def extrair_texto_resposta(conteudo) -> str:
    if isinstance(conteudo, str):
        return conteudo
    if isinstance(conteudo, list):
        partes = []
        for bloco in conteudo:
            if isinstance(bloco, str):
                partes.append(bloco)
            elif isinstance(bloco, dict) and bloco.get("type") == "text":
                partes.append(bloco.get("text", ""))
        return "".join(partes).strip()
    return str(conteudo)


def historico_para_mensagens(historico: list[dict]):
    mensagens = []
    for item in historico:
        papel = item.get("role")
        conteudo = item.get("content", "")
        if not conteudo:
            continue
        if papel == "user":
            mensagens.append(HumanMessage(content=conteudo))
        elif papel == "assistant":
            mensagens.append(AIMessage(content=conteudo))
    return mensagens


app = Flask(__name__, static_folder=".", static_url_path="")


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    dados = request.get_json(force=True) or {}
    mensagem = (dados.get("message") or "").strip()
    historico = dados.get("history") or []

    if not mensagem:
        return jsonify({"error": "Mensagem vazia."}), 400

    mensagens = historico_para_mensagens(historico)
    mensagens.append(HumanMessage(content=mensagem))

    resultado = agent_executor.invoke({"messages": mensagens})
    ultima_mensagem = resultado["messages"][-1]
    resposta = extrair_texto_resposta(ultima_mensagem.content)

    return jsonify({"reply": resposta})


if __name__ == "__main__":
    porta = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=porta, debug=True)
