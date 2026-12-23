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
