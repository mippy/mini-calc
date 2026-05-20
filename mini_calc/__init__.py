"""mini_calc — a small arithmetic expression interpreter with variables."""

from .lexer import tokenize, LexError
from .parser import parse, ParseError
from .evaluator import Evaluator, EvalError

__all__ = ["tokenize", "parse", "Evaluator", "LexError", "ParseError", "EvalError", "calc"]


def calc(source: str, evaluator: Evaluator | None = None) -> float:
    """Evaluate *source* and return the result.

    Optionally pass a shared *evaluator* to persist variables across calls.
    """
    ev = evaluator or Evaluator()
    tokens = tokenize(source)
    ast = parse(tokens)
    return ev.eval(ast)
