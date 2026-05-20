"""Unit tests for mini_calc.parser (Verification layer)."""

import pytest
from mini_calc.lexer import tokenize
from mini_calc.parser import parse, ParseError
from mini_calc.ast_nodes import Assign, BinOp, Number, UnaryMinus, Variable


def ast(source: str):
    return parse(tokenize(source))


# ── literals ──────────────────────────────────────────────────────────────────

def test_parse_integer_literal():
    assert ast("42") == Number(42.0)


def test_parse_float_literal():
    assert ast("3.14") == Number(3.14)


# ── binary operators ──────────────────────────────────────────────────────────

def test_parse_addition():
    assert ast("1+2") == BinOp('+', Number(1.0), Number(2.0))


def test_parse_subtraction():
    assert ast("5-3") == BinOp('-', Number(5.0), Number(3.0))


def test_parse_multiplication():
    assert ast("2*3") == BinOp('*', Number(2.0), Number(3.0))


def test_parse_division():
    assert ast("8/4") == BinOp('/', Number(8.0), Number(4.0))


# ── operator precedence ───────────────────────────────────────────────────────

def test_mul_binds_tighter_than_add():
    # 2 + 3 * 4  →  BinOp('+', 2, BinOp('*', 3, 4))
    node = ast("2+3*4")
    assert isinstance(node, BinOp) and node.op == '+'
    assert node.left == Number(2.0)
    assert node.right == BinOp('*', Number(3.0), Number(4.0))


def test_div_binds_tighter_than_sub():
    node = ast("10-6/2")
    assert isinstance(node, BinOp) and node.op == '-'
    assert node.right == BinOp('/', Number(6.0), Number(2.0))


# ── associativity ─────────────────────────────────────────────────────────────

def test_addition_is_left_associative():
    # 1 + 2 + 3  →  BinOp('+', BinOp('+', 1, 2), 3)
    node = ast("1+2+3")
    assert isinstance(node, BinOp) and node.op == '+'
    assert node.left == BinOp('+', Number(1.0), Number(2.0))
    assert node.right == Number(3.0)


# ── parentheses ───────────────────────────────────────────────────────────────

def test_parentheses_override_precedence():
    # (2+3)*4  →  BinOp('*', BinOp('+', 2, 3), 4)
    node = ast("(2+3)*4")
    assert isinstance(node, BinOp) and node.op == '*'
    assert node.left == BinOp('+', Number(2.0), Number(3.0))


def test_nested_parentheses():
    node = ast("((1+2))")
    assert node == BinOp('+', Number(1.0), Number(2.0))


# ── unary minus ───────────────────────────────────────────────────────────────

def test_unary_minus_on_literal():
    assert ast("-5") == UnaryMinus(Number(5.0))


def test_unary_minus_in_expression():
    node = ast("3 + -2")
    assert node == BinOp('+', Number(3.0), UnaryMinus(Number(2.0)))


def test_double_unary_minus():
    assert ast("--1") == UnaryMinus(UnaryMinus(Number(1.0)))


# ── variables ─────────────────────────────────────────────────────────────────

def test_parse_variable():
    assert ast("x") == Variable("x")


def test_parse_variable_in_expression():
    assert ast("x+1") == BinOp('+', Variable("x"), Number(1.0))


# ── assignment ────────────────────────────────────────────────────────────────

def test_parse_assignment():
    assert ast("x = 3") == Assign("x", Number(3.0))


def test_parse_assignment_with_expression():
    assert ast("y = 2+3") == Assign("y", BinOp('+', Number(2.0), Number(3.0)))


# ── error cases ───────────────────────────────────────────────────────────────

def test_unmatched_left_paren_raises():
    with pytest.raises(ParseError):
        ast("(1+2")


def test_unmatched_right_paren_raises():
    with pytest.raises(ParseError):
        ast("1+2)")


def test_missing_operand_raises():
    with pytest.raises(ParseError):
        ast("1+")


def test_empty_parens_raises():
    with pytest.raises(ParseError):
        ast("()")
