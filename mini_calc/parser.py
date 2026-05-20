"""Recursive-descent parser for mini_calc.

Grammar (EBNF):
    statement ::= NAME '=' expr | expr
    expr      ::= term  ( ('+' | '-') term  )*
    term      ::= factor ( ('*' | '/') factor )*
    factor    ::= '-' factor | '(' expr ')' | NUMBER | NAME
"""

from typing import List
from .lexer import Token, TokenType
from .ast_nodes import Assign, BinOp, Expr, Number, UnaryMinus, Variable


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens: List[Token]):
        self._tokens = tokens
        self._pos = 0

    # ── helpers ──────────────────────────────────────────────────────────────

    def _peek(self) -> Token:
        return self._tokens[self._pos]

    def _advance(self) -> Token:
        tok = self._tokens[self._pos]
        if tok.type != TokenType.EOF:
            self._pos += 1
        return tok

    def _expect(self, ttype: TokenType) -> Token:
        tok = self._peek()
        if tok.type != ttype:
            raise ParseError(
                f"Expected {ttype.name}, got {tok.type.name} at pos {tok.pos}"
            )
        return self._advance()

    def _match(self, *ttypes: TokenType) -> bool:
        return self._peek().type in ttypes

    # ── grammar rules ─────────────────────────────────────────────────────────

    def parse_statement(self) -> Expr:
        """Parse one statement; raises ParseError on syntax errors."""
        # Look-ahead: NAME '=' → assignment
        if (
            self._peek().type == TokenType.NAME
            and self._pos + 1 < len(self._tokens)
            and self._tokens[self._pos + 1].type == TokenType.ASSIGN
        ):
            name_tok = self._advance()
            self._advance()  # consume '='
            value = self._parse_expr()
            return Assign(name_tok.value, value)

        node = self._parse_expr()
        if self._peek().type != TokenType.EOF:
            tok = self._peek()
            raise ParseError(f"Unexpected token {tok.type.name} at pos {tok.pos}")
        return node

    def _parse_expr(self) -> Expr:
        node = self._parse_term()
        while self._match(TokenType.PLUS, TokenType.MINUS):
            op_tok = self._advance()
            right = self._parse_term()
            node = BinOp(op_tok.value or ('+' if op_tok.type == TokenType.PLUS else '-'),
                         node, right)
        return node

    def _parse_term(self) -> Expr:
        node = self._parse_factor()
        while self._match(TokenType.TIMES, TokenType.DIVIDE):
            op_tok = self._advance()
            right = self._parse_factor()
            node = BinOp(op_tok.value or ('*' if op_tok.type == TokenType.TIMES else '/'),
                         node, right)
        return node

    def _parse_factor(self) -> Expr:
        tok = self._peek()

        if tok.type == TokenType.MINUS:
            self._advance()
            operand = self._parse_factor()
            return UnaryMinus(operand)

        if tok.type == TokenType.LPAREN:
            self._advance()
            node = self._parse_expr()
            self._expect(TokenType.RPAREN)
            return node

        if tok.type == TokenType.NUMBER:
            self._advance()
            return Number(tok.value)

        if tok.type == TokenType.NAME:
            self._advance()
            return Variable(tok.value)

        raise ParseError(
            f"Unexpected token {tok.type.name} at pos {tok.pos}"
        )


def parse(tokens: List[Token]) -> Expr:
    """Convenience function: parse *tokens* into an AST node."""
    # fix op strings from None (single-char tokens store None as value)
    _fix_ops(tokens)
    return Parser(tokens).parse_statement()


def _fix_ops(tokens: List[Token]) -> None:
    _MAP = {
        TokenType.PLUS: '+',
        TokenType.MINUS: '-',
        TokenType.TIMES: '*',
        TokenType.DIVIDE: '/',
    }
    for tok in tokens:
        if tok.type in _MAP and tok.value is None:
            tok.value = _MAP[tok.type]
