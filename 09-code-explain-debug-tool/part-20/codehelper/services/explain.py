"""Explains code line by line in simple words. It reads the tree and never runs the code."""
import ast

MAX_STEPS = 25


def explain(tree):
    """Returns a list such as ["Line 1: brings in the module math.", ...]."""
    steps = []
    for node in ast.walk(tree):
        text = describe(node)
        if text:
            steps.append((node.lineno, text))
    steps.sort()
    lines = [f"Line {line}: {text}" for line, text in steps[:MAX_STEPS]]
    if len(steps) > MAX_STEPS:
        lines.append(f"... and {len(steps) - MAX_STEPS} more steps.")
    return lines


def show(node):
    """Turns a part of the tree back into short code text."""
    text = ast.unparse(node).replace("\n", " ")
    return text if len(text) <= 50 else text[:47] + "..."


def describe(node):
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return "brings in " + ", ".join(alias.name for alias in node.names) + "."
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        inputs = ", ".join(arg.arg for arg in node.args.args) or "no inputs"
        return f"creates the function {node.name} with {inputs}."
    if isinstance(node, ast.ClassDef):
        return f"creates the class {node.name}."
    if isinstance(node, ast.For):
        return f"repeats the block once for every {show(node.target)} in {show(node.iter)}."
    if isinstance(node, ast.While):
        return f"repeats the block while this is true: {show(node.test)}."
    if isinstance(node, ast.If):
        return f"checks if this is true: {show(node.test)}."
    if isinstance(node, ast.Try):
        return "tries the block and catches errors."
    if isinstance(node, ast.With):
        return f"opens {show(node.items[0].context_expr)} and closes it at the end."
    if isinstance(node, ast.Return):
        return f"gives back {show(node.value)}." if node.value else "leaves the function."
    if isinstance(node, ast.Assign):
        return f"saves {show(node.value)} in {show(node.targets[0])}."
    if isinstance(node, ast.AugAssign):
        return f"changes the value: {show(node)}."
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
        if show(node.value.func) == "print":
            return f"prints {', '.join(show(arg) for arg in node.value.args) or 'an empty line'}."
        return f"runs {show(node.value)}."
