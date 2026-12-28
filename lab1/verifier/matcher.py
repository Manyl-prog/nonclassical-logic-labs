"""Сопоставление деревьев: точное равенство и одношаговая подстановка."""

from __future__ import annotations

from .ast_nodes import Node, Not, Or, Var, substitute


def formulas_equal(left: Node, right: Node) -> bool:
    """Сравнить два АСД по структуре."""
    return left == right


def find_substitution(source: Node, target: Node) -> list[tuple[str, Node]]:
    """Найти все одношаговые подстановки, переводящие source в target.

    Подстановка атомарна: за один шаг заменяется ровно одна переменная,
    причём все её вхождения заменяются одной и той же формулой.
    Тождественная подстановка вида p := p отбрасывается: она не меняет формулу.
    """
    results: list[tuple[str, Node]] = []
    for variable in sorted(source.vars()):
        replacement = _extract_replacement(source, target, variable)
        if replacement is None:
            continue
        if isinstance(replacement, Var) and replacement.name == variable:
            continue
        if formulas_equal(substitute(source, variable, replacement), target):
            results.append((variable, replacement))
    return results


def _extract_replacement(source: Node, target: Node, variable: str) -> Node | None:
    """Восстановить формулу X, если target = source[X/variable]."""
    found: list[Node] = []

    def walk(src: Node, dst: Node) -> bool:
        if isinstance(src, Var) and src.name == variable:
            if found and found[0] != dst:
                return False
            if not found:
                found.append(dst)
            return True
        if type(src) is not type(dst):
            return False
        if isinstance(src, Var) and isinstance(dst, Var):
            return src.name == dst.name
        if isinstance(src, Not) and isinstance(dst, Not):
            return walk(src.arg, dst.arg)
        if isinstance(src, Or) and isinstance(dst, Or):
            return walk(src.left, dst.left) and walk(src.right, dst.right)
        return False

    if not walk(source, target):
        return None
    if not found:
        # Переменная в source не встречается: подстановка ничего не меняет.
        return None
    return found[0]
