import unittest

from verifier.ast_nodes import Not, Or, Var
from verifier.parser import ParseError, parse_formula


class ParserTests(unittest.TestCase):
    def test_extra_parentheses_are_ignored(self):
        tree = parse_formula("(((a) ∨ b)) ∨ (f ∨ ((p ∨ (q))))")
        expected = Or(Or(Var("a"), Var("b")), Or(Var("f"), Or(Var("p"), Var("q"))))
        self.assertEqual(tree, expected)

    def test_implication_is_expanded(self):
        tree = parse_formula("p ⊃ q")
        self.assertEqual(tree, Or(Not(Var("p")), Var("q")))

    def test_implication_is_right_associative(self):
        tree = parse_formula("p ⊃ q ⊃ r")
        expected = Or(Not(Var("p")), Or(Not(Var("q")), Var("r")))
        self.assertEqual(tree, expected)

    def test_unbalanced_parenthesis(self):
        with self.assertRaises(ParseError):
            parse_formula("p ∨ (p ∨ p))")

    def test_multichar_variable(self):
        with self.assertRaises(ParseError):
            parse_formula("mn ∨ (p ∨ p)")

    def test_missing_operator(self):
        with self.assertRaises(ParseError):
            parse_formula("q ∨ (p p)")

    def test_starts_with_operator(self):
        with self.assertRaises(ParseError):
            parse_formula("∨ a ∨ b")

    def test_ends_with_operator(self):
        with self.assertRaises(ParseError):
            parse_formula("a ∨ b ∨")


if __name__ == "__main__":
    unittest.main()
