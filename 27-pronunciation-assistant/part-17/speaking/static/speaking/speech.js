// Listen and Speak buttons. Typing always works, even when these do not.
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const form = document.getElementById("practice");
const listen = document.getElementById("listen");
const mic = document.getElementById("mic");
const message = document.getElementById("message");
let recorder = null;

function playPhrase() {
  const speech = new SpeechSynthesisUtterance(form.dataset.text);
  speech.lang = form.dataset.lang;
  speech.rate = 0.8; // a little slower than normal
  const short = form.dataset.lang.slice(0, 2);
  const hasVoice = speechSynthesis.getVoices().some((v) => v.lang.startsWith(short));
  message.textContent = hasVoice ? "" : "Your device may have no voice for this.";
  speechSynthesis.cancel(); // stop the old sound first
  speechSynthesis.speak(speech);
}

function startListening() {
  recorder = new Recognition();
  recorder.lang = form.dataset.lang;
  recorder.onresult = (event) => {
    document.getElementById("id_said").value = event.results[0][0].transcript;
    document.getElementById("id_by_voice").value = "true";
    message.textContent = "Done. Press Check.";
  };
  recorder.onerror = (event) => {
    message.textContent = event.error === "not-allowed"
      ? "The microphone is blocked. Allow it in the browser, or type the words."
      : "Speech did not work. Try again, or type the words.";
  };
  recorder.onend = () => { recorder = null; mic.textContent = "2. Speak"; };
  recorder.start();
  mic.textContent = "Stop";
  message.textContent = "Listening. Say the phrase now.";
}

if ("speechSynthesis" in window) {
  speechSynthesis.getVoices(); // some browsers load the voices only after the first call
  listen.addEventListener("click", playPhrase);
} else {
  listen.disabled = true;
}

if (Recognition) {
  mic.addEventListener("click", () => (recorder ? recorder.stop() : startListening()));
} else {
  mic.disabled = true;
  message.textContent = "This browser has no speech recognition. Please type the words.";
}
