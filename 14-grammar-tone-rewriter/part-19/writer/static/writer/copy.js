const button = document.getElementById("copy-button");

button.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(document.getElementById("new-text").textContent);
    button.textContent = "Copied";
  } catch {
    button.textContent = "Select the text and press Ctrl+C";
  }
});
