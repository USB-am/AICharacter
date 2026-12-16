const chat = document.querySelector("#chat");
const form = document.querySelector("#message-form");
const input = document.querySelector("#message-input");
const submitButton = form.querySelector("button");
const status = document.querySelector("#connection-status");
let socket;
let streamingBubble = null;

function showError(message) {
  const bubble = document.createElement("div");
  bubble.className = "message message-error";
  bubble.textContent = message;
  chat.append(bubble);
  chat.scrollTop = chat.scrollHeight;
}

async function initializeChat() {
  try {
    const charactersResponse = await fetch("/api/v1/character");
    if (!charactersResponse.ok) {
      throw new Error("Не удалось загрузить персонажей.");
    }
    const characters = await charactersResponse.json();
    const character = characters[0];
    if (!character) {
      throw new Error("В базе данных пока нет персонажа.");
    }

    const conversationResponse = await fetch("/api/v1/chat/conversations", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({character_id: character.id}),
    });
    if (!conversationResponse.ok) {
      throw new Error("Не удалось создать чат.");
    }
    const conversation = await conversationResponse.json();
    document.querySelector(".header h1").textContent = character.name;

    const protocol = location.protocol === "https:" ? "wss:" : "ws:";
    socket = new WebSocket(`${protocol}//${location.host}/api/v1/ws/chat/${conversation.id}`);
    socket.addEventListener("open", () => {
      status.textContent = "На связи";
      input.disabled = false;
      submitButton.disabled = false;
      input.focus();
    });
    socket.addEventListener("message", (event) => {
      const message = JSON.parse(event.data);
      if (message.type === "assistant_token") {
        if (!streamingBubble) {
          streamingBubble = document.createElement("div");
          streamingBubble.className = "message message-character";
          chat.append(streamingBubble);
        }
        streamingBubble.textContent = message.payload.accumulated;
      } else if (message.type === "assistant_message_end") {
        streamingBubble = null;
        status.textContent = "На связи";
      } else if (message.type === "typing_start") {
        status.textContent = "Персонаж пишет...";
      } else if (message.type === "typing_end") {
        status.textContent = "На связи";
      } else if (message.type === "error") {
        streamingBubble = null;
        showError(message.payload.message);
      }
      chat.scrollTop = chat.scrollHeight;
    });
    socket.addEventListener("close", () => {
      status.textContent = "Соединение закрыто";
      input.disabled = true;
      submitButton.disabled = true;
    });
    socket.addEventListener("error", () => {
      status.textContent = "Ошибка соединения";
    });
  } catch (error) {
    status.textContent = "Не удалось подключиться";
    showError(error.message);
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const content = input.value.trim();
  if (!content) return;
  if (!socket || socket.readyState !== WebSocket.OPEN) {
    showError("Нет соединения с чатом. Обновите страницу и попробуйте снова.");
    return;
  }

  const bubble = document.createElement("div");
  bubble.className = "message message-user";
  bubble.textContent = content;
  chat.append(bubble);
  input.value = "";
  socket.send(JSON.stringify({
    type: "user_message",
    payload: {content},
    timestamp: new Date().toISOString(),
  }));
  chat.scrollTop = chat.scrollHeight;
});

initializeChat();
