import ast
import math
import operator
from datetime import datetime

from ddgs import DDGS
from langchain_core.tools import tool


@tool
def web_search(query: str) -> str:
    """Search the internet for current information, news, or facts.
    Use this when the question is about recent events or something you are not sure about."""
    try:
        results = DDGS().text(query, max_results=5)
    except Exception as e:
        return f"Search failed: {e}"

    if not results:
        return "No results found."

    lines = []
    for r in results:
        lines.append(f"- {r['title']}\n  {r['body']}\n  Source: {r['href']}")
    return "\n".join(lines)


# allowed operators for the calculator
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

FUNCTIONS = {
    "sqrt": math.sqrt,
    "log": math.log,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "abs": abs,
    "round": round,
}


def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_eval_node(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS:
        args = [_eval_node(a) for a in node.args]
        return FUNCTIONS[node.func.id](*args)
    if isinstance(node, ast.Name) and node.id in ("pi", "e"):
        return getattr(math, node.id)
    raise ValueError("Unsupported expression")


@tool
def calculator(expression: str) -> str:
    """Evaluate a math expression like '0.25 * 80000' or 'sqrt(144) + 2**3'.
    For percentages convert them first, e.g. 25% of 80000 -> '25 / 100 * 80000'."""
    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree.body)
    except ZeroDivisionError:
        return "Error: division by zero"
    except Exception as e:
        return f"Error: could not evaluate '{expression}' ({e})"

    # show 20000 instead of 20000.0
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return str(result)


@tool
def get_current_datetime() -> str:
    """Get the current date and time. Use this when the user asks about today's date,
    the time, or when you need to know what 'latest' or 'recent' means."""
    now = datetime.now()
    return now.strftime("%A, %d %B %Y, %I:%M %p")


ALL_TOOLS = [web_search, calculator, get_current_datetime]