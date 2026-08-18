# HR MSG — Assistente Virtual de RH (Horizonte Atlântico)

Chatbot web de Recursos Humanos da **Horizonte Atlântico S.A.**, construído com um agente
[LangChain](https://www.langchain.com/) sobre a API da **Anthropic (Claude)**. O assistente
responde dúvidas de RH com base no **Manual de RH da empresa** (PDF oficial) e em uma
**tabela mock de funcionários**, seguindo regras rígidas de identificação e de não invenção
de dados pessoais.

**Repositório:** https://github.com/danielmcarneirosp/hr-msg-horizonte-atlantico

![Tela do chat HR MSG](docs/screenshot-chat.png)

## O que o projeto faz

- Simula o atendimento de um assistente de RH corporativo via chat web.
- Identifica o funcionário pelo nome/sobrenome informado na conversa e, quando encontrado
  na tabela mock, usa seus dados reais (saldo de férias, salário, banco de horas, regime de
  trabalho, cargo, departamento, data de admissão) para responder.
- Quando o funcionário **não é encontrado**, o assistente não inventa dados pessoais — responde
  apenas com as políticas gerais do Manual de RH.
- Responde **sempre em português** e **apenas sobre assuntos de RH**.
- Usa o conteúdo do `Manual_RH_Horizonte_Atlantico.pdf` como base de conhecimento (extraído em
  tempo de execução e injetado no prompt do agente).

## Tecnologias usadas

| Camada | Tecnologia |
|---|---|
| Agente / IA | [LangChain](https://python.langchain.com/) (`create_agent`, tool calling) |
| Modelo de linguagem | [Anthropic Claude](https://www.anthropic.com/) (`langchain-anthropic`) — compatível também com OpenAI (`langchain-openai`) |
| Backend | Python 3 + [Flask](https://flask.palletsprojects.com/) |
| Leitura do manual em PDF | [pypdf](https://pypdf.readthedocs.io/) |
| Configuração / segredos | [python-dotenv](https://pypi.org/project/python-dotenv/) (arquivo `.env`) |
| Frontend | HTML5, CSS3 e JavaScript puro (sem frameworks) |
| Ambiente Python | `venv` (`.venv/`) |

## Como funciona (arquitetura)

1. Ao iniciar, `app.py` extrai o texto completo do `Manual_RH_Horizonte_Atlantico.pdf` com
   `pypdf` e injeta esse conteúdo no **system prompt** do agente como base de conhecimento.
2. `data/funcionarios.json` contém a tabela mock de funcionários (Nome, Data de Nascimento,
   Cargo, Departamento, Saldo de Férias, Regime, Salário, Data de Admissão, Banco de Horas).
3. O agente LangChain (`create_agent`) tem uma **tool** (`buscar_funcionario`) que consulta essa
   tabela por nome/sobrenome sempre que precisa de dados individuais do colaborador.
4. O frontend (`index.html` + `script.js`) mantém o histórico da conversa no navegador e envia
   cada mensagem para o endpoint `POST /api/chat`, que roda o agente e devolve a resposta.

## Estrutura do projeto

```
challenge-one/
├── app.py                          # Backend Flask + agente LangChain
├── index.html                      # Interface do chat
├── style.css                       # Estilos do chat
├── script.js                       # Lógica do frontend (envio/exibição de mensagens)
├── data/
│   └── funcionarios.json           # Tabela mock de funcionários
├── docs/
│   └── screenshot-chat.png         # Screenshot usada neste README
├── Manual_RH_Horizonte_Atlantico.pdf  # Base de conhecimento (políticas de RH)
├── requirements.txt                # Dependências Python
├── .env.example                    # Modelo de variáveis de ambiente
└── .venv/                          # Ambiente virtual Python (não versionado)
```

## Passo a passo — como rodar o projeto

### 1. Pré-requisitos

- Python 3.11+
- Uma chave de API válida com créditos: [Anthropic](https://console.anthropic.com) (recomendado)
  ou [OpenAI](https://platform.openai.com)

### 2. Criar e ativar o ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

Copie o modelo e preencha sua chave de API:

```bash
cp .env.example .env
```

Edite o `.env`:

```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-sua-chave-aqui
ANTHROPIC_MODEL=claude-sonnet-5
PORT=5000
```

> ⚠️ **Importante:** créditos de API da Anthropic (`console.anthropic.com`) são separados de uma
> assinatura Claude Pro (`claude.ai`). É preciso ter saldo de créditos de API especificamente.

### 5. Rodar o servidor

```bash
python app.py
```

O terminal deve mostrar algo como `Running on http://0.0.0.0:5000`.

### 6. Abrir o chat

Acesse **http://localhost:5000** no navegador para acessar localmente.

Acesse **https://hr-msg-horizonte-atlantico.onrender.com/** no navegador para acessar no cloud.


### 7. Testar a conversa

1. O HR MSG pergunta seu **nome completo** logo na primeira mensagem.
2. Informe um nome da tabela mock (ex.: *Carlos Eduardo Ferreira Santos*, *Mariana Costa
   Oliveira*) para ver respostas com dados reais, ou um nome qualquer para ver o assistente
   recorrer apenas às políticas gerais do manual.
3. Pergunte algo como: *"Posso tirar férias?"*, *"Quantos dias de férias eu tenho?"*,
   *"Como funciona o banco de horas?"*, *"Quais benefícios de saúde a empresa oferece?"*.

O rodapé do chat lista os principais temas que podem ser perguntados: férias, banco de horas,
benefícios, salário, jornada/home office e admissão/desligamento.

## Funcionários disponíveis na tabela mock

`data/funcionarios.json` traz 10 colaboradores fictícios (ex.: Ana Beatriz Souza Lima, Carlos
Eduardo Ferreira Santos, Mariana Costa Oliveira, João Pedro Almeida Rocha, entre outros) — use
qualquer nome ou sobrenome deles na conversa para testar a busca individual.
