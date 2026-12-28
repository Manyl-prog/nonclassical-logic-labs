"""Парсер формул лабораторной работы №2."""

from __future__ import annotations

from dataclasses import dataclass

from .ast_nodes import And, Imp, Node, Not, Or, Var


class ParseError(ValueError):
    """Строка не является правильно построенной формулой."""


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    pos: int


def tokenize(text: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "(":
            tokens.append(Token("LPAREN", ch, i))
            i += 1
            continue
        if ch == ")":
            tokens.append(Token("RPAREN", ch, i))
            i += 1
            continue
        if ch in {"¬", "!", "~"}:
            tokens.append(Token("NOT", ch, i))
            i += 1
            continue
        if ch in {"∧", "&"} or text.startswith("/\\", i):
            value = "/\\" if text.startswith("/\\", i) else ch
            tokens.append(Token("AND", value, i))
            i += len(value)
            continue
        if ch in {"∨", "|"} or text.startswith("\\/", i):
            value = "\\/" if text.startswith("\\/", i) else ch
            tokens.append(Token("OR", value, i))
            i += len(value)
            continue
        if text.startswith("->", i) or text.startswith("=>", i):
            tokens.append(Token("IMP", text[i : i + 2], i))
            i += 2
            continue
        if ch in {"→", "⊃"}:
            tokens.append(Token("IMP", ch, i))
            i += 1
            continue
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            if i + 1 < n and (("a" <= text[i + 1] <= "z") or ("A" <= text[i + 1] <= "Z")):
                raise ParseError(
                    "Ошибка в формуле: переменная может состоять только из одного символа."
                )
            tokens.append(Token("VAR", ch, i))
            i += 1
            continue
        raise ParseError(f"Ошибка в формуле: недопустимый символ {ch!r}.")
    tokens.append(Token("EOF", "", n))
    return tokens


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.i = 0

    def peek(self) -> Token:
        return self.tokens[self.i]

    def eat(self, kind: str | None = None) -> Token:
        tok = self.peek()
        if kind is not None and tok.kind != kind:
            raise ParseError("Ошибка в формуле: неожиданный фрагмент при разборе.")
        self.i += 1
        return tok

    def parse(self) -> Node:
        if self.peek().kind == "EOF":
            raise ParseError("Ошибка в формуле: пустая строка не является п.п.ф.")
        node = self.parse_implication()
        if self.peek().kind != "EOF":
            if self.peek().kind == "VAR":
                raise ParseError(
                    "Ошибка в формуле: между двумя переменными должен стоять знак операции."
                )
            raise ParseError("Ошибка в формуле: лишний фрагмент после корректного префикса.")
        return node

    def parse_implication(self) -> Node:
        left = self.parse_disjunction()
        if self.peek().kind == "IMP":
            self.eat("IMP")
            right = self.parse_implication()  # правоассоциативность
            return Imp(left, right)
        return left

    def parse_disjunction(self) -> Node:
        node = self.parse_conjunction()
        while self.peek().kind == "OR":
            self.eat("OR")
            node = Or(node, self.parse_conjunction())
        return node

    def parse_conjunction(self) -> Node:
        node = self.parse_unary()
        while self.peek().kind == "AND":
            self.eat("AND")
            node = And(node, self.parse_unary())
        return node

    def parse_unary(self) -> Node:
        if self.peek().kind == "NOT":
            self.eat("NOT")
            return Not(self.parse_unary())
        return self.parse_primary()

    def parse_primary(self) -> Node:
        tok = self.peek()
        if tok.kind == "VAR":
            self.eat("VAR")
            return Var(tok.value)
        if tok.kind == "LPAREN":
            self.eat("LPAREN")
            node = self.parse_implication()
            if self.peek().kind != "RPAREN":
                raise ParseError("Ошибка в формуле: не хватает закрывающей скобки.")
            self.eat("RPAREN")
            return node
        if tok.kind in {"IMP", "OR", "AND"}:
            raise ParseError("Ошибка в формуле: формула не может начинаться со знака операции.")
        raise ParseError("Ошибка в формуле: ожидалась переменная или открывающая скобка.")


def parse_formula(text: str) -> Node:
    return Parser(tokenize(text)).parse()
