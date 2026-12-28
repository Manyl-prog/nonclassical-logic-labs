import unittest

from interpreter.parser import parse_formula
from interpreter.semantics import SYSTEMS, check_entailment, evaluate, analyze_formula


class SemanticsTests(unittest.TestCase):
    def test_control_example_from_assignment(self):
        formula = parse_formula("p → q")
        assignment = {"p": 1, "q": 1}  # 1/2
        self.assertEqual(evaluate(formula, assignment, SYSTEMS["k3"]), 1)
        self.assertEqual(evaluate(formula, assignment, SYSTEMS["l3"]), 2)

    def test_excluded_middle_holds_only_classically(self):
        formula = parse_formula("p ∨ ¬p")
        self.assertTrue(analyze_formula(formula, SYSTEMS["classical"]).valid)
        self.assertFalse(analyze_formula(formula, SYSTEMS["k3"]).valid)
        self.assertFalse(analyze_formula(formula, SYSTEMS["l3"]).valid)
        self.assertTrue(analyze_formula(formula, SYSTEMS["k3"]).satisfiable)

    def test_identity_implication_distinguishes_k3_and_l3(self):
        formula = parse_formula("p → p")
        self.assertTrue(analyze_formula(formula, SYSTEMS["classical"]).valid)
        self.assertFalse(analyze_formula(formula, SYSTEMS["k3"]).valid)
        self.assertTrue(analyze_formula(formula, SYSTEMS["l3"]).valid)

    def test_k3_contradiction_unsatisfiable_but_not_identically_false(self):
        formula = parse_formula("p ∧ ¬p")
        report = analyze_formula(formula, SYSTEMS["k3"])
        self.assertTrue(report.unsatisfiable)
        self.assertFalse(report.identically_false)

    def test_classical_modus_ponens_entailment(self):
        premises = [parse_formula("p"), parse_formula("p → q")]
        conclusion = parse_formula("q")
        report = check_entailment(premises, conclusion, SYSTEMS["classical"])
        self.assertTrue(report.holds)

    def test_unsatisfiable_premises_entail_vacuously(self):
        premises = [parse_formula("p ∧ ¬p")]
        conclusion = parse_formula("q")
        report = check_entailment(premises, conclusion, SYSTEMS["classical"])
        self.assertTrue(report.holds)
        self.assertFalse(report.premises_jointly_satisfiable)


if __name__ == "__main__":
    unittest.main()
