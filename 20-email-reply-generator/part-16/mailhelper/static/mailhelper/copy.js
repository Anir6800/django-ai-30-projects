const button = document.getElementById("copy-button");

button.addEventListener("click", async () => {
  try {
    const reply = document.getElementById("reply-text").textContent;
    await navigator.clipboard.writeText(reply);
    button.textContent = "Copied";
  } catch {
    button.textContent = "Select the text and press Ctrl+C";
  }
});
