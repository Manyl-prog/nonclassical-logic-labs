"""Синтаксический анализатор формул варианта 3.

Грамматика (импликация правоассоциативна, дизъюнкция левоассоциативна):

    formula     := implication
    implication := disjunction (IMPL disjunction)*     # фактически правоассоц.
    disjunction := unary (OR unary)*
    unary       := NOT unary | primary
    primary     := VARIABLE | '(' formula ')'

Переменная — ровно один латинский символ.
"""

from __future__ import annotations

from dataclasses import dataclass

from .ast_nodes import Node, Not, Or, Var, implication


class ParseError(ValueError):
    """Строка не является правильно построенной формулой."""


NOT_TOKENS = {"¬", "!", "~"}
OR_TOKENS = {"∨", "|"}
IMPL_TOKENS = {"⊃", "→", "->", "=>"}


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
        if ch in NOT_TOKENS:
            tokens.append(Token("NOT", ch, i))
            i += 1
            continue
        if ch in OR_TOKENS:
            tokens.append(Token("OR", ch, i))
            i += 1
            continue
        if text.startswith("->", i) or text.startswith("=>", i):
            tokens.append(Token("IMPL", text[i : i + 2], i))
            i += 2
            continue
        if ch in {"⊃", "→"}:
            tokens.append(Token("IMPL", ch, i))
            i += 1
            continue
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            # Переменная состоит ровно из одного символа.
            # Если сразу идёт ещё одна буква, это уже ошибка уровня парсера,
            # но удобнее поймать её здесь и дать понятное сообщение.
            if i + 1 < n and (("a" <= text[i + 1] <= "z") or ("A" <= text[i + 1] <= "Z")):
                raise ParseError(
                    f"Ошибка в формуле: переменная может состоять только из одного "
                    f"символа (позиция {i + 1})."
                )
            tokens.append(Token("VAR", ch, i))
            i += 1
            continue
        raise ParseError(
            f"Ошибка в формуле: недопустимый символ {ch!r} (позиция {i + 1})."
        )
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
            raise ParseError(self._unexpected(tok, kind))
        self.i += 1
        return tok

    def _unexpected(self, tok: Token, expected: str | None = None) -> str:
        if tok.kind == "EOF":
            where = "конец строки"
        else:
            where = f"{tok.value!r} (позиция {tok.pos + 1})"
        if expected:
            return f"Ошибка в формуле: ожидалось {expected}, получено {where}."
        return f"Ошибка в формуле: неожиданный фрагмент {where}."

    def parse(self) -> Node:
        if self.peek().kind == "EOF":
            raise ParseError("Ошибка в формуле: пустая строка не является п.п.ф.")
        node = self.parse_implication()
        if self.peek().kind != "EOF":
            tok = self.peek()
            if tok.kind == "VAR":
                raise ParseError(
                    "Ошибка в формуле: между двумя переменными должен стоять знак операции."
                )
            raise ParseError(self._unexpected(tok))
        return node

    def parse_implication(self) -> Node:
        # Собираем цепочку A ⊃ B ⊃ C и сворачиваем справа налево:
        # A ⊃ (B ⊃ C).
        parts = [self.parse_disjunction()]
        while self.peek().kind == "IMPL":
            self.eat("IMPL")
            if self.peek().kind in {"EOF", "RPAREN", "IMPL", "OR"}:
                raise ParseError(
                    "Ошибка в формуле: формула не может заканчиваться знаком операции."
                )
            parts.append(self.parse_disjunction())
        node = parts[-1]
        for left in reversed(parts[:-1]):
            node = implication(left, node)
        return node

    def parse_disjunction(self) -> Node:
        node = self.parse_unary()
        while self.peek().kind == "OR":
            self.eat("OR")
            if self.peek().kind in {"EOF", "RPAREN", "IMPL", "OR"}:
                raise ParseError(
                    "Ошибка в формуле: формула не может заканчиваться знаком операции."
                )
            right = self.parse_unary()
            node = Or(node, right)
        return node

    def parse_unary(self) -> Node:
        if self.peek().kind == "NOT":
            self.eat("NOT")
            if self.peek().kind in {"EOF", "RPAREN", "IMPL", "OR"}:
                raise ParseError(
                    "Ошибка в формуле: после отрицания должна стоять формула."
                )
            return Not(self.parse_unary())
        return self.parse_primary()

    def parse_primary(self) -> Node:
        tok = self.peek()
        if tok.kind == "VAR":
            self.eat("VAR")
            return Var(tok.value)
        if tok.kind == "LPAREN":
            self.eat("LPAREN")
            if self.peek().kind == "RPAREN":
                raise ParseError("Ошибка в формуле: пустые скобки недопустимы.")
            node = self.parse_implication()
            if self.peek().kind != "RPAREN":
                raise ParseError(
                    "Ошибка в формуле: не хватает закрывающей скобки."
                )
            self.eat("RPAREN")
            return node
        if tok.kind in {"IMPL", "OR"}:
            raise ParseError(
                "Ошибка в формуле: формула не может начинаться со знака операции."
            )
        if tok.kind == "RPAREN":
            raise ParseError("Ошибка в формуле: лишняя закрывающая скобка.")
        if tok.kind == "EOF":
            raise ParseError("Ошибка в формуле: неожиданный конец формулы.")
        raise ParseError(self._unexpected(tok))


def parse_formula(text: str) -> Node:
    """Разобрать строку и вернуть АСД либо выбросить ParseError."""
    if text is None:
        raise ParseError("Ошибка в формуле: пустая строка не является п.п.ф.")
    tokens = tokenize(text)
    return Parser(tokens).parse()
