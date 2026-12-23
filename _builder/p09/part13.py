from common import *


def code(o):
    o.write("codehelper/services/__init__.py", "")
    o.write("codehelper/services/checker.py", '''
"""Finds common mistakes in Python code. The code is only read. It is NEVER run or imported."""
import ast
import builtins
import warnings
from difflib import get_close_matches

COST = {"error": 40, "warning": 15, "tip": 5}

SYNTAX_HELP = {
    "expected ':'": "Add a colon (:) at the end of the line.",
    "was never closed": "Add the missing closing bracket.",
    "unterminated": "Add the missing quote mark at the end of the text.",
    "expected an indented block": "Add 4 spaces before the line inside the block.",
    "unexpected indent": "Remove the extra spaces at the start of the line.",
    "unindent does not match": "Use the same number of spaces for lines of one block.",
    "'=='": "Use == to compare. A single = saves a value.",
    "Missing parentheses": "Put round brackets after print.",
}


def check_code(code):
    """Returns (tree, problems). The tree is None when Python cannot read the code."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(code)
        problems = [item for check in CHECKS for item in check(tree)]
    except SyntaxError as error:
        return None, [explain_syntax(error)]
    except (ValueError, RecursionError, MemoryError):
        return None, [make_problem(1, "error", "Too complex",
                                   "This code has too many levels.", "Try less code.")]
    return tree, sorted(problems, key=lambda item: item["line"])[:50]


def health_score(problems):
    return max(0, 100 - sum(COST[item["level"]] for item in problems))


def make_problem(line, level, name, message, fix):
    return {"line": line, "level": level, "name": name, "message": message, "fix": fix}


def explain_syntax(error):
    fix = "Look at this line and the line above it."
    for part, advice in SYNTAX_HELP.items():
        if part in error.msg:
            fix = advice
    return make_problem(error.lineno or 1, "error", "Syntax error",
                        f"Python cannot read this line: {error.msg}.", fix)


def used_names(tree):
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def check_unused(tree):
    """Imports and variables that are created but never used."""
    used = used_names(tree)
    exported = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)}
    done = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                name = (alias.asname or alias.name).split(".")[0]
                if name not in used and name not in exported and name != "*":
                    yield make_problem(node.lineno, "warning", "Unused import",
                                       f"{name} is imported but never used.", "Remove this import.")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            shared = {name for n in ast.walk(node) if isinstance(n, (ast.Global, ast.Nonlocal))
                      for name in n.names}
            for item in ast.walk(node):
                if isinstance(item, ast.Assign) and isinstance(item.targets[0], ast.Name):
                    name = item.targets[0].id
                    if name not in used | shared | done and not name.startswith("_"):
                        done.add(name)
                        yield make_problem(item.lineno, "warning", "Unused variable",
                                           f"{name} gets a value but is never used.",
                                           "Use it or remove it.")


def check_unknown(tree):
    """Names that are used but never created. Usually a typing mistake."""
    known = set(dir(builtins)) | {"__file__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            known.add(node.id)
        elif isinstance(node, ast.arg):
            known.add(node.arg)
        elif isinstance(node, ast.alias):
            if node.name == "*":
                return  # we cannot know what a star import brings
            known.add((node.asname or node.name).split(".")[0])
        elif isinstance(node, ast.MatchMapping) and node.rest:
            known.add(node.rest)
        elif isinstance(getattr(node, "name", None), str):  # functions, classes, except ... as
            known.add(node.name)
    seen = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id not in known | seen and len(seen) < 10:
            seen.add(node.id)
            close = get_close_matches(node.id, known, n=1)
            fix = f"Did you mean {close[0]}?" if close else "Create it before you use it."
            yield make_problem(node.lineno, "error", "Unknown name",
                               f"{node.id} is used but never created.", fix)


def check_defaults(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for value in node.args.defaults + node.args.kw_defaults:
                if isinstance(value, (ast.List, ast.Dict, ast.Set)):
                    yield make_problem(node.lineno, "warning", "Shared default value",
                                       "This list or dictionary is shared by every call of the function.",
                                       "Use None as default and create the list inside the function.")


def check_excepts(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            yield make_problem(node.lineno, "warning", "Empty except",
                               "This hides every error, even typing mistakes.",
                               "Name the error, for example: except ZeroDivisionError:")


def check_compares(tree):
    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare):
            continue
        for sign, right in zip(node.ops, node.comparators):
            value = right.value if isinstance(right, ast.Constant) else ...
            if isinstance(sign, (ast.Eq, ast.NotEq)) and value is None:
                yield make_problem(node.lineno, "tip", "Compare with None",
                                   "Python programmers do not use == for None.", "Write: is None")
            elif isinstance(sign, ast.Is) and type(value) in (int, float, str):
                yield make_problem(node.lineno, "warning", "Wrong use of is",
                                   "is checks if two objects are the same, not if values are equal.",
                                   "Use == for numbers and text.")


def check_loops(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.While) and getattr(node.test, "value", None) is True:
            ways_out = (ast.Break, ast.Return, ast.Raise)
            if not any(isinstance(inner, ways_out) for inner in ast.walk(node)):
                yield make_problem(node.lineno, "warning", "Loop never ends",
                                   "Nothing inside this loop can stop it.",
                                   "Add a break, or put a condition after while.")


def check_builtins(tree):
    done = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            if node.id in ("dict", "id", "input", "list", "max", "min", "str", "sum", "type") and node.id not in done:
                done.add(node.id)
                yield make_problem(node.lineno, "tip", "Python name reused",
                                   f"{node.id} is already a Python function.",
                                   f"Choose another name, such as my_{node.id}.")


def check_after_return(tree):
    """Lines that can never run, because they are below a return or break."""
    for node in ast.walk(tree):
        for block in (getattr(node, "body", None), getattr(node, "orelse", None)):
            if not isinstance(block, list):
                continue
            for line, after in zip(block, block[1:]):
                if isinstance(line, (ast.Return, ast.Break, ast.Continue, ast.Raise)):
                    yield make_problem(after.lineno, "warning", "Code never runs",
                                       "The line above leaves this block first.",
                                       "Move this line up or remove it.")


CHECKS = [check_unused, check_unknown, check_defaults, check_excepts,
          check_compares, check_loops, check_builtins, check_after_return]
''')
    o.append(F, '''

class CheckForm(BootstrapMixin, forms.Form):
    snippet = forms.ModelChoiceField(queryset=Snippet.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["snippet"].queryset = Snippet.objects.visible_to(user)
''')
    o.replace(V, "import SignUpForm, SnippetForm\nfrom .models import Snippet\n" if "import SignUpForm, SnippetForm" in (o.root / V).read_text() else "import SnippetForm, SignUpForm\nfrom .models import Snippet\n", "import CheckForm, SignUpForm, SnippetForm\nfrom .models import Snippet\nfrom .services.checker import check_code, health_score\n")
    o.append(V, '''

@login_required
def check_snippet(request):
    form = CheckForm(request.POST or None, user=request.user, initial=request.GET)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        snippet = form.cleaned_data["snippet"]
        tree, problems = check_code(snippet.code)
        context["result"] = {"snippet": snippet, "code": snippet.code, "problems": problems,
                             "score": health_score(problems)}
    return render(request, "codehelper/check.html", context)
''')
    o.replace(U, "]\n", '''    path("check/", views.check_snippet, name="check_snippet"),
]
''')
    o.write(T + "check.html", page("Check", '''
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Check code</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "codehelper/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find mistakes</button>
    </form>
    <p class="mt-3">New code? <a href="{% url 'snippet_create' %}">Add a snippet</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      <h2 class="h4">Result for {{ result.snippet.title }}</h2>
      {% include "codehelper/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose a snippet. The result will appear here.</p>
    {% endif %}
  </div>
</div>''', scripts='{% include "codehelper/_codemirror.html" %}'))
    o.write(T + "_result.html", '''
<div class="card card-body mb-3">
  <div class="d-flex justify-content-between">
    <span class="fw-semibold">Code health</span>
    <span class="fs-4 fw-bold">{{ result.score }} / 100</span>
  </div>
  <div class="progress" role="progressbar" aria-label="Code health"
       aria-valuenow="{{ result.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ result.score }}%; background: var(--brand)"></div>
  </div>
</div>
<div class="mb-3">
  <textarea class="code-view" aria-label="Checked code"
            data-lines="{% for item in result.problems %}{{ item.line }} {% endfor %}">{{ result.code }}</textarea>
</div>
<div class="card card-body">
  <h3 class="h6">Mistakes and tips</h3>
  {% for item in result.problems %}
  <div class="border-top py-2">
    <span class="badge text-bg-{% if item.level == 'error' %}danger{% elif item.level == 'warning' %}warning{% else %}info{% endif %}">Line {{ item.line }}</span>
    <strong>{{ item.name }}:</strong> {{ item.message }}
    <div class="text-secondary">Fix: {{ item.fix }}</div>
  </div>
  {% empty %}
  <p class="mb-0">No common mistake was found. The app did not run the code, so test it yourself too.</p>
  {% endfor %}
</div>
''')
    o.replace("codehelper/static/codehelper/editor.js", '''  CodeMirror.fromTextArea(box, { ...options, readOnly: true });
''', '''  const view = CodeMirror.fromTextArea(box, { ...options, readOnly: true });
  const lines = (box.dataset.lines || "").trim().split(" ").filter(Boolean);
  lines.forEach((line) => view.addLineClass(Number(line) - 1, "background", "bad-line"));
''')
    o.replace("codehelper/static/codehelper/style.css", "form .CodeMirror-scroll {", ".bad-line { background: #fef3c7; }\nform .CodeMirror-scroll {")
    o.replace(T + "snippet_detail.html", '''    <div class="mt-3">
''', '''    <div class="mt-3">
    <a class="btn btn-brand btn-sm" href="{% url 'check_snippet' %}?snippet={{ snippet.pk }}">Check this code</a>
''')
    first_private_nav(o, "check_snippet", "Check")


LESSON = dict(
    title="Main logic: find mistakes with ast",
    goal="Read Python code as a tree and find common mistakes without ever running it.",
    outcomes=["Turn code into a syntax tree", "Write checks that walk through the tree", "Explain why running unknown code is dangerous"],
    analogy="A teacher reads your exam paper and marks the mistakes with line numbers. The teacher does not follow the instructions written in the paper. Our app also only reads.",
    concepts=[("ast.parse", "Changes code text into a tree of parts, such as functions, loops and names."),
              ("Static analysis", "Finding problems by reading code, not by running it."),
              ("Code health", "Starts at 100. An error costs 40, a warning 15 and a tip 5.")],
    code=[("codehelper/services/checker.py", "def check_code", 13, "Read the code, never run it", ["`ast.parse` only builds a tree. We never use `exec` or `eval`.", "When Python cannot read the code, `SyntaxError` gives us the line."]),
          ("codehelper/services/checker.py", "def check_loops", 8, "One check: loops that never end", ["`ast.walk` visits every part of the tree.", "We look for a way out: break, return or raise."]),
          ("codehelper/services/checker.py", "def health_score", 2, "One number for the page", ["Every problem has a cost.", "`max(0, ...)` stops the score from going below zero."])],
    run=RUN, open=URL + "check/",
    build=["Write `services/checker.py` with `check_code`.", "Add one small function for each mistake.", "Create `CheckForm` and the `check_snippet` view.", "Create `check.html` and `_result.html`.", "Mark the problem lines in the editor.", "Test with all 8 sample snippets."],
    expected=["`Biggest number` shows a tip for `max` and a line that never runs", "The missing colon is found with its line number", "`Average of marks` has a health of 100"],
    mistakes=[("`exec` or `eval` in your code", "Remove it. A visitor could delete files or steal data."),
              ("The page crashes on wrong code", "Catch `SyntaxError` around `ast.parse`."),
              ("A normal name is called unknown", "Add function inputs, imports and Python's own names to the known list.")],
    task=["Parse the code with ast and show syntax errors with the line.", "Find unused imports and unknown names.", "Find loops that never end and empty except blocks.", "Show a fix for every problem."],
    done=["Broken code never crashes the page", "Nothing in the project runs the user's code"],
    extra="Add a check for functions with more than 5 inputs.",
    quiz=[("Why do we never run the user's code?", "It could delete files, read secrets or never stop."),
          ("What does ast.parse return?", "A tree of the code's parts."),
          ("Can static analysis find every bug?", "No. It cannot know what result the programmer wanted.")])
code, LESSON = part(code, LESSON)
