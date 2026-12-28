"""Интерпретатор классической логики, K3 и L3."""

from .parser import ParseError, parse_formula
from .semantics import SYSTEMS, evaluate

__all__ = ["ParseError", "SYSTEMS", "evaluate", "parse_formula"]
