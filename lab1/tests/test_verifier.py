import unittest

from verifier.axioms import AXIOMS, axiom_trees_expanded
from verifier.engine import ProofSession
from verifier.parser import parse_formula


class AxiomTests(unittest.TestCase):
    def test_axioms_match_manual_expansion(self):
        expanded = axiom_trees_expanded()
        for name, _source, tree in AXIOMS:
            self.assertEqual(tree, expanded[name], msg=name)


class VerifierTests(unittest.TestCase):
    def setUp(self):
        self.session = ProofSession()

    def test_axiom_is_accepted(self):
        result = self.session.verify_text("¬p ∨ p")
        self.assertTrue(result.ok)
        self.assertIn("аксиомой A7", result.message)

    def test_beta_from_axiom(self):
        result = self.session.verify_text("(¬r ∨ r) ⊃ ((¬r ∨ r) ∨ q)")
        self.assertTrue(result.ok)
        self.assertIn("правилу бета", result.message)
        self.assertIn("вместо переменной p", result.message)

    def test_modus_ponens(self):
        self.assertTrue(self.session.verify_text("(¬r ∨ r) ⊃ ((¬r ∨ r) ∨ q)").ok)
        self.assertTrue(self.session.verify_text("¬r ∨ r").ok)
        result = self.session.verify_text("(¬r ∨ r) ∨ q")
        self.assertTrue(result.ok)
        self.assertIn("modus ponens", result.message)

    def test_unknown_formula_is_rejected(self):
        result = self.session.verify_text("p")
        self.assertFalse(result.ok)

    def test_canonical_equality_of_implication_and_definition(self):
        left = parse_formula("p ⊃ p")
        right = parse_formula("¬p ∨ p")
        self.assertEqual(left, right)


if __name__ == "__main__":
    unittest.main()
