"""Верификатор одного шага доказательства."""

from __future__ import annotations

from dataclasses import dataclass, field

from .ast_nodes import Node, as_implication
from .axioms import AXIOMS, axiom_by_formula
from .matcher import find_substitution, formulas_equal
from .parser import ParseError, parse_formula


@dataclass
class KnownFormula:
    formula: Node
    origin: str  # "axiom" или "derived"
    label: str


@dataclass
class VerifyResult:
    ok: bool
    message: str
    formula: Node | None = None
    added: bool = False


@dataclass
class ProofSession:
    """Состояние одного сеанса: аксиомы + уже выведенные формулы."""

    derived: list[Node] = field(default_factory=list)

    def known_formulas(self) -> list[KnownFormula]:
        items = [
            KnownFormula(formula=tree, origin="axiom", label=name)
            for name, _source, tree in AXIOMS
        ]
        for index, formula in enumerate(self.derived, start=1):
            items.append(
                KnownFormula(formula=formula, origin="derived", label=f"F{index}")
            )
        return items

    def already_known(self, formula: Node) -> KnownFormula | None:
        for item in self.known_formulas():
            if formulas_equal(item.formula, formula):
                return item
        return None

    def verify_text(self, text: str) -> VerifyResult:
        try:
            formula = parse_formula(text)
        except ParseError as exc:
            return VerifyResult(ok=False, message=str(exc))
        return self.verify_formula(formula)

    def verify_formula(self, formula: Node) -> VerifyResult:
        known = self.already_known(formula)
        axiom = axiom_by_formula(formula)
        if axiom is not None:
            name, source, _tree = axiom
            if known and known.origin == "derived":
                return VerifyResult(
                    ok=True,
                    message=(
                        f"Формула {formula.pretty()} уже есть в списке выведенных. "
                        f"Это аксиома {name}: {source}."
                    ),
                    formula=formula,
                    added=False,
                )
            self._add(formula)
            return VerifyResult(
                ok=True,
                message=(
                    f"Формула {formula.pretty()} является аксиомой {name} "
                    f"({source})."
                ),
                formula=formula,
                added=True,
            )

        beta = self._find_beta(formula)
        if beta is not None:
            source, variable, replacement, label = beta
            self._add(formula)
            return VerifyResult(
                ok=True,
                message=(
                    f"Формула {formula.pretty()} выводима из формулы "
                    f"{source.pretty()} по правилу бета с подстановкой формулы "
                    f"{replacement.pretty()} вместо переменной {variable} "
                    f"(источник: {label})."
                ),
                formula=formula,
                added=True,
            )

        mp = self._find_mp(formula)
        if mp is not None:
            antecedent, implication = mp
            self._add(formula)
            return VerifyResult(
                ok=True,
                message=(
                    f"Формула {formula.pretty()} выводима из формул "
                    f"{implication.pretty()} и {antecedent.pretty()} "
                    f"по правилу modus ponens."
                ),
                formula=formula,
                added=True,
            )

        if known and known.origin == "derived":
            return VerifyResult(
                ok=True,
                message=(
                    f"Формула {formula.pretty()} уже была выведена ранее "
                    f"и доступна для следующих шагов."
                ),
                formula=formula,
                added=False,
            )

        return VerifyResult(
            ok=False,
            message=(
                f"Формула {formula.pretty()} синтаксически корректна, "
                f"но на этом шаге не выводится из аксиом и ранее полученных "
                f"формул ни правилом β, ни правилом modus ponens."
            ),
            formula=formula,
            added=False,
        )

    def _add(self, formula: Node) -> None:
        if not any(formulas_equal(formula, item) for item in self.derived):
            self.derived.append(formula)

    def _find_beta(
        self, target: Node
    ) -> tuple[Node, str, Node, str] | None:
        # Сначала пробуем аксиомы, затем ранее выведенные формулы.
        for item in self.known_formulas():
            matches = find_substitution(item.formula, target)
            if matches:
                variable, replacement = matches[0]
                return item.formula, variable, replacement, item.label
        return None

    def _find_mp(self, target: Node) -> tuple[Node, Node] | None:
        known = self.known_formulas()
        known_set = {item.formula for item in known}
        for item in known:
            implication = as_implication(item.formula)
            if implication is None:
                continue
            antecedent, consequent = implication
            if formulas_equal(consequent, target) and antecedent in known_set:
                return antecedent, item.formula
        # Тот же поиск, но импликация могла быть получена как ¬A ∨ B,
        # где A само ещё не сравнивалось через множество из-за особенностей
        # равенства. Повторим линейно для надёжности.
        for item in known:
            implication = as_implication(item.formula)
            if implication is None:
                continue
            antecedent, consequent = implication
            if not formulas_equal(consequent, target):
                continue
            for other in known:
                if formulas_equal(other.formula, antecedent):
                    return other.formula, item.formula
        return None

    def snapshot(self) -> str:
        lines = ["Аксиомы варианта 3:"]
        for name, source, tree in AXIOMS:
            lines.append(f"  {name}: {source}    [канонически: {tree.pretty()}]")
        lines.append("Выведенные формулы текущего сеанса:")
        if not self.derived:
            lines.append("  (пока пусто)")
        else:
            for index, formula in enumerate(self.derived, start=1):
                lines.append(f"  F{index}: {formula.pretty()}")
        return "\n".join(lines)
