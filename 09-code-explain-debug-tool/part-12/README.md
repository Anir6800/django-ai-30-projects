# Part 12: A real code editor in the browser

**Project:** Code Explanation and Debug Tool | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Replace the plain text box with a coloured code editor, open .py files and limit the size.

After this part you can:

- Add the CodeMirror editor from a CDN
- Read a local file with JavaScript
- Set a safe size limit

## The idea in simple words

Writing code in a plain box is like writing maths on plain paper. An editor gives you squared paper: numbers for each line, colours and equal spaces.

- **CodeMirror:** A free JavaScript editor with colours and line numbers.
- **CDN:** A public server that delivers ready CSS and JavaScript files.
- **Size limit:** A rule that stops very large code from slowing down the server.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/snippets/add/ in your browser.

## Build it yourself, step by step

1. Create `_codemirror.html` with the CSS and script links.
2. Write `editor.js`.
3. Create `snippet_form.html` that extends `form.html`.
4. Add the size limits to `clean_code`.
5. Use the read-only editor on the detail page.
6. Test with `samples/even_number.py`.

## Files in this part

| File | Status |
|---|---|
| `codehelper/forms.py` | changed |
| `codehelper/static/codehelper/editor.js` | new |
| `codehelper/static/codehelper/style.css` | changed |
| `codehelper/templates/codehelper/_codemirror.html` | new |
| `codehelper/templates/codehelper/snippet_detail.html` | changed |
| `codehelper/templates/codehelper/snippet_form.html` | new |
| `codehelper/views.py` | changed |
| `samples/even_number.py` | new |

## Code explained

### Start the editor

`codehelper/static/codehelper/editor.js`

```text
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
```

- `fromTextArea` turns our form field into an editor.
- `save` copies the code back, so Django receives it.
- The file is read in the browser. It is not uploaded.

### Check the size on the server

`codehelper/forms.py`

```python
def clean_code(self):
    code = self.cleaned_data["code"].replace("\r\n", "\n")
    if len(code) < 5:
        raise forms.ValidationError("Please write at least 5 characters of code.")
    if len(code) > MAX_CHARS or code.count("\n") >= MAX_LINES:
        raise forms.ValidationError(
            f"Keep it under {MAX_CHARS} characters and {MAX_LINES} lines.")
    if "\x00" in code:
        raise forms.ValidationError("This does not look like normal Python code.")
    return code
```

- Browser checks can be skipped, so the server checks again.

### Show code on other pages

`codehelper/static/codehelper/editor.js`

```text
document.querySelectorAll(".code-view").forEach((box) => {
  CodeMirror.fromTextArea(box, { ...options, readOnly: true });
});
```

- `readOnly: true` stops changes.
- The same colours are used everywhere.

## Expected output

- The code box has line numbers and colours
- Choosing `samples/even_number.py` fills the editor
- More than 300 lines shows an error

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The box is still plain | Check your internet connection and the CDN links. |
| `CodeMirror is not defined` | Load `codemirror.js` before `editor.js`. |
| The Save button does nothing | Set `use_required_attribute = False`, because the real box is hidden. |

## Quick quiz

1. Why do we check the size on the server too?

   <details><summary>Answer</summary>A user can skip checks that run only in the browser.</details>

2. What does editor.save() do?

   <details><summary>Answer</summary>It copies the code from the editor into the hidden form field.</details>

3. Does our app upload the .py file?

   <details><summary>Answer</summary>No. JavaScript reads it in the browser and fills the editor.</details>

---

Next: [Part 13](../part-13/README.md)
