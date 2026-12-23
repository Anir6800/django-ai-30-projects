// The chat box in the corner. The browser talks only to our own server, never directly to Gemini.
const panel = document.getElementById("chat-panel");
const openButton = document.getElementById("chat-button");
const chatForm = document.getElementById("chat-form"); // missing when there is no login or no key

function showPanel(open) {
  panel.hidden = !open;
  openButton.setAttribute("aria-expanded", open);
  if (open && chatForm && !panel.dataset.loaded) loadHistory();
}
openButton.addEventListener("click", () => showPanel(panel.hidden));
document.getElementById("chat-close").addEventListener("click", () => showPanel(false));

function addBubble(text, kind) {
  // textContent shows everything as plain text, so an answer can never run as code.
  const list = document.getElementById("chat-messages");
  const bubble = document.createElement("div");
  bubble.className = "bubble " + kind;
  bubble.textContent = text;
  list.append(bubble);
  list.scrollTop = list.scrollHeight;
  return bubble;
}

function showLeft(left) {
  if (left !== undefined) document.getElementById("chat-left").textContent = left + " messages left today.";
}

async function call(url, options) {
  try {
    const response = await fetch(url, options);
    return await response.json();
  } catch {
    return { error: "No connection. Please try again." };
  }
}

async function loadHistory() {
  const data = await call(panel.dataset.history);
  if (data.error) return addBubble(data.error, "problem");
  panel.dataset.loaded = "yes";
  data.messages.forEach((message) => {
    addBubble(message.question, "me");
    addBubble(message.answer, "ai");
  });
  showLeft(data.left);
}

async function sendQuestion(event) {
  event.preventDefault();
  const body = new FormData(chatForm);
  const button = chatForm.querySelector("[type=submit]");
  addBubble(body.get("question"), "me");
  const waiting = addBubble("Thinking...", "ai waiting");
  chatForm.elements.question.value = "";
  button.disabled = true;
  const data = await call(panel.dataset.send, { method: "POST", body: body });
  waiting.remove();
  addBubble(data.answer || data.error, data.answer ? "ai" : "problem");
  if (!data.answer) chatForm.elements.question.value = body.get("question"); // easy to try again
  showLeft(data.left);
  button.disabled = false;
}

async function clearChat() {
  const data = await call(panel.dataset.clear, { method: "POST", body: new FormData(chatForm) });
  if (data.error) return addBubble(data.error, "problem");
  document.getElementById("chat-messages").replaceChildren();
}

if (chatForm) {
  chatForm.addEventListener("submit", sendQuestion);
  document.getElementById("chat-clear").addEventListener("click", clearChat);
  document.querySelectorAll("#chat-ideas button").forEach((idea) => {
    idea.addEventListener("click", () => {
      chatForm.elements.question.value = idea.textContent.trim();
      chatForm.elements.question.focus();
    });
  });
}
