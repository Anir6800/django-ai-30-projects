from common import *

SAMPLE = '''
# A small program for practice. Can you find the mistake?
def is_even(number):
    if number % 2 = 0:
        return True
    return False


print(is_even(10))
'''


def code(o):
    o.replace(F, "from .models import Snippet\n", '''from .models import Snippet

MAX_CHARS = 10_000
MAX_LINES = 300
''')
    o.replace(F, '''    class Meta:
        model = Snippet
''', '''    use_required_attribute = False  # the editor hides the real text box

    class Meta:
        model = Snippet
''')
    o.replace(F, '''            raise forms.ValidationError("Please write at least 5 characters of code.")
''', '''            raise forms.ValidationError("Please write at least 5 characters of code.")
        if len(code) > MAX_CHARS or code.count("\\n") >= MAX_LINES:
            raise forms.ValidationError(
                f"Keep it under {MAX_CHARS} characters and {MAX_LINES} lines.")
        if "\\x00" in code:
            raise forms.ValidationError("This does not look like normal Python code.")
''')
    o.write(T + "_codemirror.html", '''
{% load static %}
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/codemirror@5.65.18/lib/codemirror.css">
<script src="https://cdn.jsdelivr.net/npm/codemirror@5.65.18/lib/codemirror.js"></script>
<script src="https://cdn.jsdelivr.net/npm/codemirror@5.65.18/mode/python/python.js"></script>
<script src="{% static 'codehelper/editor.js' %}"></script>
''')
    o.write(T + "snippet_form.html", '''
{% extends "codehelper/form.html" %}

{% block content %}
{{ block.super }}
<div class="row justify-content-center mt-3">
  <div class="col-lg-8">
    <label class="form-label" for="py-file">Or open a .py file from your computer</label>
    <input class="form-control" type="file" id="py-file" accept=".py">
  </div>
</div>
{% endblock %}

{% block scripts %}{% include "codehelper/_codemirror.html" %}{% endblock %}
''')
    o.write("codehelper/static/codehelper/editor.js", '''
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
''')
    o.append("codehelper/static/codehelper/style.css", '''
main .CodeMirror { height: auto; border: 1px solid #cbd5e1; border-radius: .5rem; }
form .CodeMirror-scroll { min-height: 10rem; }
''')
    for h in ("Add a snippet", "Edit snippet"):
        o.replace(V, f'''    context = {{"form": form, "heading": "{h}"}}
    return render(request, "codehelper/form.html", context)''', f'''    context = {{"form": form, "heading": "{h}"}}
    return render(request, "codehelper/snippet_form.html", context)''')
    o.replace(T + "snippet_detail.html", '''    <pre class="bg-light border rounded p-3">{{ snippet.code }}</pre>
''', '''    <textarea class="code-view" aria-label="Python code">{{ snippet.code }}</textarea>
    <div class="mt-3">
''')
    d = (o.root / T / "snippet_detail.html").read_text()
    o.replace(T + "snippet_detail.html", '''    {% endif %}
  </div>
''', '''    {% endif %}
    </div>
  </div>
''')
    o.append(T + "snippet_detail.html", '''
{% block scripts %}{% include "codehelper/_codemirror.html" %}{% endblock %}
''')
    o.write("samples/even_number.py", SAMPLE)


LESSON = dict(
    title="A real code editor in the browser",
    goal="Replace the plain text box with a coloured code editor, open .py files and limit the size.",
    outcomes=["Add the CodeMirror editor from a CDN", "Read a local file with JavaScript", "Set a safe size limit"],
    analogy="Writing code in a plain box is like writing maths on plain paper. An editor gives you squared paper: numbers for each line, colours and equal spaces.",
    concepts=[("CodeMirror", "A free JavaScript editor with colours and line numbers."),
              ("CDN", "A public server that delivers ready CSS and JavaScript files."),
              ("Size limit", "A rule that stops very large code from slowing down the server.")],
    code=[("codehelper/static/codehelper/editor.js", "const input", 12, "Start the editor", ["`fromTextArea` turns our form field into an editor.", "`save` copies the code back, so Django receives it.", "The file is read in the browser. It is not uploaded."]),
          (F, "def clean_code", 10, "Check the size on the server", ["Browser checks can be skipped, so the server checks again."]),
          ("codehelper/static/codehelper/editor.js", 'document.querySelectorAll(".code-view")', 3, "Show code on other pages", ["`readOnly: true` stops changes.", "The same colours are used everywhere."])],
    run=RUN, open=URL + "snippets/add/",
    build=["Create `_codemirror.html` with the CSS and script links.", "Write `editor.js`.", "Create `snippet_form.html` that extends `form.html`.", "Add the size limits to `clean_code`.", "Use the read-only editor on the detail page.", "Test with `samples/even_number.py`."],
    expected=["The code box has line numbers and colours", "Choosing `samples/even_number.py` fills the editor", "More than 300 lines shows an error"],
    mistakes=[("The box is still plain", "Check your internet connection and the CDN links."),
              ("`CodeMirror is not defined`", "Load `codemirror.js` before `editor.js`."),
              ("The Save button does nothing", "Set `use_required_attribute = False`, because the real box is hidden.")],
    task=["Add CodeMirror to the snippet form.", "Add a button that opens a .py file in the editor.", "Refuse code above 10000 characters or 300 lines.", "Show line numbers on the detail page."],
    done=["Python words have colours in the editor", "A very long program is refused with a clear message"],
    extra="Add a dark theme for the editor from the CodeMirror theme list.",
    quiz=[("Why do we check the size on the server too?", "A user can skip checks that run only in the browser."),
          ("What does editor.save() do?", "It copies the code from the editor into the hidden form field."),
          ("Does our app upload the .py file?", "No. JavaScript reads it in the browser and fills the editor.")])
code, LESSON = part(code, LESSON)
