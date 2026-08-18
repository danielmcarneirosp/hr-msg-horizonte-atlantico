const chatWindow = document.getElementById("chat-window");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const sendButton = document.getElementById("send-button");
const typingIndicator = document.getElementById("typing-indicator");

const history = [];

const GREETING =
  "Olá! Eu sou o HR MSG, assistente virtual de RH da Horizonte Atlântico. " +
  "Antes de começarmos, poderia me informar seu nome completo?";

function addMessage(role, text) {
  const bubble = document.createElement("div");
  bubble.className = `message ${role}`;
  bubble.textContent = text;
  chatWindow.appendChild(bubble);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return bubble;
}

function setLoading(loading) {
  sendButton.disabled = loading;
  chatInput.disabled = loading;
  typingIndicator.classList.toggle("hidden", !loading);
  if (loading) {
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }
}

async function sendMessage(message) {
  addMessage("user", message);
  history.push({ role: "user", content: message });
  setLoading(true);

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: history.slice(0, -1) }),
    });

    if (!response.ok) {
      throw new Error(`Erro ${response.status}`);
    }

    const data = await response.json();
    const reply = data.reply || "Desculpe, não consegui gerar uma resposta agora.";
    addMessage("bot", reply);
    history.push({ role: "assistant", content: reply });
  } catch (err) {
    addMessage("error", "Não foi possível falar com o servidor. Tente novamente em instantes.");
    console.error(err);
  } finally {
    setLoading(false);
    chatInput.focus();
  }
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;
  chatInput.value = "";
  sendMessage(message);
});

window.addEventListener("DOMContentLoaded", () => {
  addMessage("bot", GREETING);
  chatInput.focus();
});
