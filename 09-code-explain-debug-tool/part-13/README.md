# Part 13: Main logic: find mistakes with ast

**Project:** Code Explanation and Debug Tool | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Read Python code as a tree and find common mistakes without ever running it.

After this part you can:

- Turn code into a syntax tree
- Write checks that walk through the tree
- Explain why running unknown code is dangerous

## The idea in simple words

A teacher reads your exam paper and marks the mistakes with line numbers. The teacher does not follow the instructions written in the paper. Our app also only reads.

- **ast.parse:** Changes code text into a tree of parts, such as functions, loops and names.
- **Static analysis:** Finding problems by reading code, not by running it.
- **Code health:** Starts at 100. An error costs 40, a warning 15 and a tip 5.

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

Open http://127.0.0.1:8000/check/ in your browser.

## Build it yourself, step by step

1. Write `services/checker.py` with `check_code`.
2. Add one small function for each mistake.
3. Create `CheckForm` and the `check_snippet` view.
4. Create `check.html` and `_result.html`.
5. Mark the problem lines in the editor.
6. Test with all 8 sample snippets.

## Files in this part

| File | Status |
|---|---|
| `codehelper/forms.py` | changed |
| `codehelper/services/__init__.py` | new |
| `codehelper/services/checker.py` | new |
| `codehelper/static/codehelper/editor.js` | changed |
| `codehelper/static/codehelper/style.css` | changed |
| `codehelper/templates/codehelper/_result.html` | new |
| `codehelper/templates/codehelper/base.html` | changed |
| `codehelper/templates/codehelper/check.html` | new |
| `codehelper/templates/codehelper/snippet_detail.html` | changed |
| `codehelper/urls.py` | changed |
| `codehelper/views.py` | changed |

## Code explained

### Read the code, never run it

`codehelper/services/checker.py`

```python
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
```

- `ast.parse` only builds a tree. We never use `exec` or `eval`.
- When Python cannot read the code, `SyntaxError` gives us the line.

### One check: loops that never end

`codehelper/services/checker.py`

```python
def check_loops(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.While) and getattr(node.test, "value", None) is True:
            ways_out = (ast.Break, ast.Return, ast.Raise)
            if not any(isinstance(inner, ways_out) for inner in ast.walk(node)):
                yield make_problem(node.lineno, "warning", "Loop never ends",
                                   "Nothing inside this loop can stop it.",
                                   "Add a break, or put a condition after while.")
```

- `ast.walk` visits every part of the tree.
- We look for a way out: break, return or raise.

### One number for the page

`codehelper/services/checker.py`

```python
def health_score(problems):
    return max(0, 100 - sum(COST[item["level"]] for item in problems))
```

- Every problem has a cost.
- `max(0, ...)` stops the score from going below zero.

## Expected output

- `Biggest number` shows a tip for `max` and a line that never runs
- The missing colon is found with its line number
- `Average of marks` has a health of 100

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `exec` or `eval` in your code | Remove it. A visitor could delete files or steal data. |
| The page crashes on wrong code | Catch `SyntaxError` around `ast.parse`. |
| A normal name is called unknown | Add function inputs, imports and Python's own names to the known list. |

## Quick quiz

1. Why do we never run the user's code?

   <details><summary>Answer</summary>It could delete files, read secrets or never stop.</details>

2. What does ast.parse return?

   <details><summary>Answer</summary>A tree of the code's parts.</details>

3. Can static analysis find every bug?

   <details><summary>Answer</summary>No. It cannot know what result the programmer wanted.</details>

---

Next: [Part 14](../part-14/README.md)
