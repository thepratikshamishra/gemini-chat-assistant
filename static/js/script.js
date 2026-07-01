const chatWindow = document.getElementById("chatWindow");
const composerForm = document.getElementById("composerForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const errorMsg = document.getElementById("errorMsg");
const resetBtn = document.getElementById("resetBtn");

function escapeHTML(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function scrollToBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function clearEmptyState() {
  const empty = chatWindow.querySelector(".empty-state");
  if (empty) empty.remove();
}

function appendBubble(role, text) {
  clearEmptyState();
  const div = document.createElement("div");
  div.className = `bubble ${role === "user" ? "user" : "assistant"}`;
  div.innerHTML = `
    <div class="bubble-role">${role === "user" ? "You" : "Gemini"}</div>
    <div class="bubble-text">${escapeHTML(text)}</div>
  `;
  chatWindow.appendChild(div);
  scrollToBottom();
  return div;
}

function appendSources(bubbleEl, sources) {
  if (!sources || sources.length === 0) return;
  const sourcesDiv = document.createElement("div");
  sourcesDiv.className = "sources";
  sourcesDiv.innerHTML =
    "Sources: " +
    sources
      .map((s) => `<a href="${s.uri}" target="_blank" rel="noopener">${escapeHTML(s.title)}</a>`)
      .join(" · ");
  bubbleEl.appendChild(sourcesDiv);
}

function appendTyping() {
  clearEmptyState();
  const div = document.createElement("div");
  div.className = "typing";
  div.id = "typingIndicator";
  div.textContent = "Gemini is thinking...";
  chatWindow.appendChild(div);
  scrollToBottom();
}

function removeTyping() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
}

async function sendMessage(message) {
  errorMsg.textContent = "";
  appendBubble("user", message);
  appendTyping();
  sendBtn.disabled = true;

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await res.json();
    removeTyping();

    if (!res.ok) {
      errorMsg.textContent = data.error || "Something went wrong.";
      return;
    }

    const bubble = appendBubble("assistant", data.answer);
    appendSources(bubble, data.sources);
  } catch (err) {
    removeTyping();
    errorMsg.textContent = "Network error — could not reach the server.";
  } finally {
    sendBtn.disabled = false;
  }
}

composerForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = messageInput.value.trim();
  if (!text) {
    errorMsg.textContent = "Please enter a message.";
    return;
  }
  messageInput.value = "";
  messageInput.style.height = "auto";
  sendMessage(text);
});

messageInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    composerForm.requestSubmit();
  }
});

messageInput.addEventListener("input", () => {
  messageInput.style.height = "auto";
  messageInput.style.height = `${Math.min(messageInput.scrollHeight, 140)}px`;
});

resetBtn.addEventListener("click", async () => {
  await fetch("/reset", { method: "POST" });
  chatWindow.innerHTML = `
    <div class="empty-state">
      <p>Ask me anything — including things that need up-to-date info, like:</p>
      <ul>
        <li>"What's the current price of Bitcoin?"</li>
        <li>"What's the weather in Mumbai right now?"</li>
        <li>"Who won the latest cricket match?"</li>
      </ul>
    </div>
  `;
  errorMsg.textContent = "";
});

scrollToBottom();
