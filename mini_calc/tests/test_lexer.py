"""Unit tests for mini_calc.lexer (Verification layer)."""

import pytest
from mini_calc.lexer import tokenize, Token, TokenType, LexError


# ── helper ────────────────────────────────────────────────────────────────────

def types(source: str):
    """Return just the TokenType list for *source* (excluding EOF)."""
    return [t.type for t in tokenize(source) if t.type != TokenType.EOF]


def values(source: str):
    """Return (type, value) pairs for all non-EOF tokens."""
    return [(t.type, t.value) for t in tokenize(source) if t.type != TokenType.EOF]


# ── basic token recognition ───────────────────────────────────────────────────

def test_empty_source_produces_only_eof():
    toks = tokenize("")
    assert len(toks) == 1
    assert toks[0].type == TokenType.EOF


def test_single_integer():
    assert values("42") == [(TokenType.NUMBER, 42.0)]


def test_single_float():
    assert values("3.14") == [(TokenType.NUMBER, 3.14)]


def test_all_operators():
    assert types("+-*/") == [
        TokenType.PLUS, TokenType.MINUS, TokenType.TIMES, TokenType.DIVIDE
    ]


def test_parentheses():
    assert types("()") == [TokenType.LPAREN, TokenType.RPAREN]


def test_assignment_operator():
    assert types("=") == [TokenType.ASSIGN]


def test_identifier():
    assert values("abc") == [(TokenType.NAME, "abc")]


def test_identifier_with_underscore():
    assert values("my_var") == [(TokenType.NAME, "my_var")]


def test_identifier_with_digits():
    assert values("x1") == [(TokenType.NAME, "x1")]


# ── whitespace handling ───────────────────────────────────────────────────────

def test_whitespace_is_ignored():
    assert types("  1  +  2  ") == [TokenType.NUMBER, TokenType.PLUS, TokenType.NUMBER]


def test_newline_is_ignored():
    assert types("1\n+\n2") == [TokenType.NUMBER, TokenType.PLUS, TokenType.NUMBER]


# ── compound expressions ──────────────────────────────────────────────────────

def test_simple_addition():
    toks = [t for t in tokenize("1+2") if t.type != TokenType.EOF]
    assert [(t.type, t.value) for t in toks] == [
        (TokenType.NUMBER, 1.0),
        (TokenType.PLUS, None),
        (TokenType.NUMBER, 2.0),
    ]


def test_assignment_expression():
    assert types("x = 5") == [TokenType.NAME, TokenType.ASSIGN, TokenType.NUMBER]


# ── position tracking ─────────────────────────────────────────────────────────

def test_position_of_first_token():
    toks = tokenize("  42")
    assert toks[0].pos == 2


def test_eof_position():
    toks = tokenize("12")
    assert toks[-1].pos == 2   # one past end


# ── error cases ───────────────────────────────────────────────────────────────

def test_unknown_character_raises_lex_error():
    with pytest.raises(LexError):
        tokenize("@")


def test_malformed_float_raises_lex_error():
    with pytest.raises(LexError):
        tokenize("1.2.3")
