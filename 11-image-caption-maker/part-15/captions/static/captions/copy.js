// Copies the caption and hashtags, so the user can paste them in another app.
const copyButton = document.getElementById("copy-button");

if (copyButton) {
  copyButton.addEventListener("click", async () => {
    const text = document.getElementById("post-text").innerText;
    try {
      await navigator.clipboard.writeText(text);
      copyButton.textContent = "Copied";
    } catch (error) {
      copyButton.textContent = "Please select and copy the text yourself";
    }
  });
}
