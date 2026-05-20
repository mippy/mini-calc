"""Lexer for mini_calc: tokenizes arithmetic expressions with variables."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import List


class TokenType(Enum):
    NUMBER = auto()
    PLUS = auto()
    MINUS = auto()
    TIMES = auto()
    DIVIDE = auto()
    LPAREN = auto()
    RPAREN = auto()
    NAME = auto()
    ASSIGN = auto()
    EOF = auto()


@dataclass
class Token:
    type: TokenType
    value: object  # float for NUMBER, str for NAME, None otherwise
    pos: int       # character position in source

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, pos={self.pos})"


class LexError(Exception):
    pass


_SINGLE = {
    '+': TokenType.PLUS,
    '-': TokenType.MINUS,
    '*': TokenType.TIMES,
    '/': TokenType.DIVIDE,
    '(': TokenType.LPAREN,
    ')': TokenType.RPAREN,
    '=': TokenType.ASSIGN,
}


def tokenize(source: str) -> List[Token]:
    """Return a list of Tokens from *source*, ending with EOF."""
    tokens: List[Token] = []
    i = 0
    n = len(source)

    while i < n:
        c = source[i]

        if c.isspace():
            i += 1
            continue

        if c in _SINGLE:
            tokens.append(Token(_SINGLE[c], None, i))
            i += 1
            continue

        # Numbers (integer or floating-point)
        if c.isdigit() or (c == '.' and i + 1 < n and source[i + 1].isdigit()):
            start = i
            while i < n and (source[i].isdigit() or source[i] == '.'):
                i += 1
            raw = source[start:i]
            if raw.count('.') > 1:
                raise LexError(f"Malformed number '{raw}' at pos {start}")
            tokens.append(Token(TokenType.NUMBER, float(raw), start))
            continue

        # Identifiers / variable names
        if c.isalpha() or c == '_':
            start = i
            while i < n and (source[i].isalnum() or source[i] == '_'):
                i += 1
            tokens.append(Token(TokenType.NAME, source[start:i], start))
            continue

        raise LexError(f"Unexpected character '{c}' at pos {i}")

    tokens.append(Token(TokenType.EOF, None, n))
    return tokens
