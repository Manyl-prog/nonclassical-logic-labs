"""Формулы и секвенции варианта 3."""

FORMULAS = {
    "F1": "p ∨ ¬p",
    "F2": "(p → q) → (¬q → ¬p)",
    "F3": "¬(p ∨ ¬p)",
    "F4": "(p ∧ q) ∨ (¬p ∧ r)",
    "F5": "((p → q) ∧ (p → ¬q)) → ¬p",
}

ENTAILMENTS = {
    "R1": {
        "premises": ["p ∨ q", "p → r", "q → s", "(r ∨ s) → t", "t → u"],
        "conclusion": "u",
    },
    "R2": {
        "premises": ["p → q", "q → (r ∨ s)", "r → t", "s → t", "t → u"],
        "conclusion": "¬p ∨ u",
    },
    "R3": {
        "premises": ["p ∨ q", "p → s", "r → s", "s → t", "t → u"],
        "conclusion": "u ∧ ((p → q) ∨ (q → p))",
    },
    "R4": {
        "premises": ["p ∨ q", "p → r", "q → s", "r → t", "s → t"],
        "conclusion": "p → q",
    },
}
