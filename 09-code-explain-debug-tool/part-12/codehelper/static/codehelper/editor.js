const options = { mode: "python", lineNumbers: true, indentUnit: 4 };

// The form: replace the plain text box with a code editor.
const input = document.getElementById("id_code");
if (input) {
  const editor = CodeMirror.fromTextArea(input, options);
  editor.on("change", () => editor.save());  // copy the code back to the form

  document.getElementById("py-file").addEventListener("change", async (event) => {
    const file = event.target.files[0];
    if (file && file.size <= 40000) editor.setValue(await file.text());
    else alert("Please choose a .py file under 40 KB.");
  });
}

// Other pages: show code that cannot be changed.
document.querySelectorAll(".code-view").forEach((box) => {
  CodeMirror.fromTextArea(box, { ...options, readOnly: true });
});
