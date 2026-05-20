"""Unit + integration tests for mini_calc.evaluator (Verification & Validation)."""

import math
import pytest
from mini_calc import calc, EvalError
from mini_calc.evaluator import Evaluator


# ── basic arithmetic (Verification) ──────────────────────────────────────────

def test_integer_addition():
    assert calc("1 + 2") == 3.0


def test_integer_subtraction():
    assert calc("10 - 3") == 7.0


def test_integer_multiplication():
    assert calc("4 * 5") == 20.0


def test_integer_division():
    assert calc("9 / 3") == 3.0


def test_float_arithmetic():
    assert math.isclose(calc("0.1 + 0.2"), 0.3, rel_tol=1e-9)


# ── operator precedence (Validation: does it match math conventions?) ─────────

def test_precedence_mul_over_add():
    # Standard math: 2 + 3 * 4 = 14, not 20
    assert calc("2 + 3 * 4") == 14.0


def test_precedence_div_over_sub():
    assert calc("10 - 6 / 2") == 7.0


def test_precedence_with_parentheses():
    assert calc("(2 + 3) * 4") == 20.0


def test_chained_operations():
    assert calc("1 + 2 + 3 + 4") == 10.0


# ── unary minus ───────────────────────────────────────────────────────────────

def test_unary_minus():
    assert calc("-5") == -5.0


def test_unary_minus_in_expression():
    assert calc("3 + -2") == 1.0


def test_double_unary_minus():
    assert calc("--4") == 4.0


def test_unary_minus_with_parens():
    assert calc("-(2 + 3)") == -5.0


# ── variables (Verification) ──────────────────────────────────────────────────

def test_variable_assignment_and_recall():
    ev = Evaluator()
    calc("x = 10", ev)
    assert calc("x", ev) == 10.0


def test_variable_used_in_expression():
    ev = Evaluator()
    calc("a = 3", ev)
    calc("b = 4", ev)
    result = calc("a * a + b * b", ev)
    assert result == 25.0  # Pythagorean triple: 3²+4²=25


def test_variable_reassignment():
    ev = Evaluator()
    calc("n = 1", ev)
    calc("n = 2", ev)
    assert calc("n", ev) == 2.0


def test_variable_refers_to_itself():
    ev = Evaluator()
    calc("x = 5", ev)
    calc("x = x + 1", ev)
    assert calc("x", ev) == 6.0


def test_env_isolation_between_evaluators():
    ev1 = Evaluator()
    ev2 = Evaluator()
    calc("x = 99", ev1)
    with pytest.raises(EvalError):
        calc("x", ev2)


# ── error handling ────────────────────────────────────────────────────────────

def test_division_by_zero_raises():
    with pytest.raises(EvalError, match="Division by zero"):
        calc("1 / 0")


def test_division_by_zero_expression():
    with pytest.raises(EvalError, match="Division by zero"):
        calc("5 / (3 - 3)")


def test_undefined_variable_raises():
    with pytest.raises(EvalError, match="Undefined variable"):
        calc("z")


# ── property-based tests (Validation: algebraic laws) ────────────────────────

@pytest.mark.parametrize("a,b", [(1, 2), (0, 5), (-3, 7), (1.5, 2.5)])
def test_commutativity_of_addition(a, b):
    ev1, ev2 = Evaluator(), Evaluator()
    calc(f"a = {a}", ev1); calc(f"b = {b}", ev1)
    calc(f"a = {a}", ev2); calc(f"b = {b}", ev2)
    assert math.isclose(calc("a + b", ev1), calc("b + a", ev2))


@pytest.mark.parametrize("a,b,c", [(1, 2, 3), (0, 0, 0), (1.5, 2.5, 3.5)])
def test_associativity_of_addition(a, b, c):
    ev1, ev2 = Evaluator(), Evaluator()
    for ev in (ev1, ev2):
        calc(f"a = {a}", ev); calc(f"b = {b}", ev); calc(f"c = {c}", ev)
    assert math.isclose(calc("(a + b) + c", ev1), calc("a + (b + c)", ev2))


@pytest.mark.parametrize("a,b", [(2, 3), (4, 5), (-1, 7)])
def test_distributive_law(a, b):
    ev = Evaluator()
    calc(f"a = {a}", ev); calc(f"b = {b}", ev); calc(f"c = 3", ev)
    lhs = calc("c * (a + b)", ev)
    rhs = calc("c * a + c * b", ev)
    assert math.isclose(lhs, rhs)
