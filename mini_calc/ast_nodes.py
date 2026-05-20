"""AST node definitions for mini_calc."""

from dataclasses import dataclass
from typing import Union


@dataclass
class Number:
    value: float


@dataclass
class Variable:
    name: str


@dataclass
class BinOp:
    op: str   # '+', '-', '*', '/'
    left: "Expr"
    right: "Expr"


@dataclass
class UnaryMinus:
    operand: "Expr"


@dataclass
class Assign:
    name: str
    expr: "Expr"


Expr = Union[Number, Variable, BinOp, UnaryMinus, Assign]
