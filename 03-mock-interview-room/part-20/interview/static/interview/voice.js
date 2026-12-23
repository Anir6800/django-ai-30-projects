// Browser speech recognition. Typing always works, even when this does not.
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const button = document.getElementById("mic");
const message = document.getElementById("mic-status");
const box = document.getElementById("id_text");
let recorder = null;

function addWords(event) {
  for (let i = event.resultIndex; i < event.results.length; i++) {
    if (!event.results[i].isFinal) continue;
    box.value = (box.value + " " + event.results[i][0].transcript).trim();
    document.getElementById("id_by_voice").value = "true";
  }
}

function startListening() {
  recorder = new Recognition();
  recorder.lang = button.dataset.lang;
  recorder.continuous = true;
  recorder.onresult = addWords;
  recorder.onerror = (event) => {
    message.textContent = event.error === "not-allowed"
      ? "The microphone is blocked. Allow it in the browser, or type your answer."
      : "Speech did not work. Please type your answer.";
  };
  recorder.onend = () => { recorder = null; button.textContent = "Speak"; };
  recorder.start();
  button.textContent = "Stop";
  message.textContent = "Listening. Your words appear in the box.";
}

if (Recognition) {
  button.addEventListener("click", () => {
    if (recorder) {
      recorder.stop();
      message.textContent = "Stopped. Check the text before you save.";
    } else {
      startListening();
    }
  });
} else {
  button.disabled = true;
  message.textContent = "This browser has no speech recognition. Please type your answer.";
}
