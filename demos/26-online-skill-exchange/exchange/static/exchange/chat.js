// Asks the server every 4 seconds: are there new messages?
const chat = document.getElementById("chat");
let last = Number(chat.dataset.last);

function addBubble(message) {
  const bubble = document.createElement("div");
  bubble.className = message.mine ? "bubble mine" : "bubble";
  const name = document.createElement("small");
  name.textContent = `${message.author}, just now`;
  const text = document.createElement("div");
  text.className = "chat-text";
  text.textContent = message.text; // textContent never runs HTML from a message
  bubble.append(name, text);
  chat.append(bubble);
}

async function checkMessages() {
  const response = await fetch(`${chat.dataset.url}?after=${last}`);
  if (!response.ok) return;
  const data = await response.json();
  for (const message of data.messages) {
    if (message.id <= last) continue;
    addBubble(message);
    last = message.id;
    chat.scrollTop = chat.scrollHeight;
  }
  if (data.status !== chat.dataset.status) location.reload();
}

chat.scrollTop = chat.scrollHeight;
setInterval(() => checkMessages().catch(() => {}), 4000);
