"""Tree-walk evaluator for mini_calc AST nodes."""

from typing import Dict
from .ast_nodes import Assign, BinOp, Expr, Number, UnaryMinus, Variable


class EvalError(Exception):
    pass


class Evaluator:
    def __init__(self):
        self.env: Dict[str, float] = {}

    def eval(self, node: Expr) -> float:
        match node:
            case Number(value=v):
                return v

            case Variable(name=name):
                if name not in self.env:
                    raise EvalError(f"Undefined variable '{name}'")
                return self.env[name]

            case UnaryMinus(operand=op):
                return -self.eval(op)

            case BinOp(op='+', left=l, right=r):
                return self.eval(l) + self.eval(r)

            case BinOp(op='-', left=l, right=r):
                return self.eval(l) - self.eval(r)

            case BinOp(op='*', left=l, right=r):
                return self.eval(l) * self.eval(r)

            case BinOp(op='/', left=l, right=r):
                divisor = self.eval(r)
                if divisor == 0:
                    raise EvalError("Division by zero")
                return self.eval(l) / divisor

            case Assign(name=name, expr=expr):
                value = self.eval(expr)
                self.env[name] = value
                return value

            case _:
                raise EvalError(f"Unknown AST node: {node!r}")
