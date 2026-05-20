"""REPL (Read-Eval-Print Loop) for mini_calc."""

import sys
from .evaluator import Evaluator
from . import calc, LexError, ParseError, EvalError


def run_repl():
    ev = Evaluator()
    print("mini_calc REPL — type 'exit' or Ctrl-D to quit")
    while True:
        try:
            line = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if line in ("exit", "quit"):
            break
        if not line:
            continue

        try:
            result = calc(line, ev)
            # suppress output for assignments (mimic Python behavior)
            from .lexer import tokenize
            from .parser import parse
            from .ast_nodes import Assign
            toks = tokenize(line)
            ast = parse(toks)
            if not isinstance(ast, Assign):
                print(result)
        except (LexError, ParseError, EvalError) as e:
            print(f"Error: {e}", file=sys.stderr)


if __name__ == "__main__":
    run_repl()
