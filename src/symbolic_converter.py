"""
Stage 2: Symbolic Conversion (TextToSymPy).

Transforms natural-language equation text into SymPy symbolic
expressions so they can be formally verified.

Implements:  expr_i = TextToSymPy(s_i)
"""
import re
from typing import Optional, Any

from sympy import symbols, Eq, sympify, SympifyError
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
)


class SymbolicConverter:
    """
    Converts equation text to SymPy expressions.
    Handles: variable equations, arithmetic statements, and
    chained equalities (e.g.  'Total = 3 + 5 = 8').
    """

    TRANSFORMATIONS = (
        standard_transformations
        + (implicit_multiplication_application,)
    )

    def __init__(self):
        self.local_dict = {
            'x': symbols('x'), 'y': symbols('y'),
            'z': symbols('z'), 'n': symbols('n'),
            'a': symbols('a'), 'b': symbols('b'),
        }

    # ── Public API ────────────────────────────────────────────────────────────

    def text_to_sympy(self, equation_text: str) -> Optional[Any]:
        """
        Convert *equation_text* to a SymPy object.

        Returns a SymPy ``Eq`` if an '=' is present, a SymPy expression
        for pure arithmetic, or ``None`` if conversion fails.
        """
        if not equation_text:
            return None
        cleaned = self._clean_equation(equation_text)
        if not cleaned:
            return None
        return self._parse_equation(cleaned) if '=' in cleaned else self._parse_expression(cleaned)

    def evaluate_expression(self, expr_text: str) -> Optional[float]:
        """Safely evaluate a purely numeric expression string → float."""
        try:
            safe = re.sub(r'[^0-9\+\-\*\/\.\(\)\s]', '', expr_text)
            if safe.strip():
                return float(sympify(safe))
        except Exception:
            pass
        return None

    # ── Private helpers ───────────────────────────────────────────────────────

    def _clean_equation(self, text: str) -> str:
        text = re.sub(r'\$([\d,]+)', lambda m: m.group(1).replace(',', ''), text)
        text = re.sub(r'(\d),(\d)', r'\1\2', text)
        text = ' '.join(text.split())
        return text.rstrip('.,').strip()

    def _parse_equation(self, text: str) -> Optional[Any]:
        parts = text.split('=')
        if len(parts) >= 2:
            lhs_text = parts[0].strip()
            rhs_text = parts[-1].strip()
            try:
                lhs = parse_expr(lhs_text, local_dict=self.local_dict,
                                 transformations=self.TRANSFORMATIONS)
                rhs = parse_expr(rhs_text, local_dict=self.local_dict,
                                 transformations=self.TRANSFORMATIONS)
                return Eq(lhs, rhs)
            except (SympifyError, SyntaxError, TypeError):
                return None
        return None

    def _parse_expression(self, text: str) -> Optional[Any]:
        try:
            safe = re.sub(r'[^0-9\+\-\*\/\.\(\)\s]', '', text)
            if safe.strip():
                return parse_expr(safe, transformations=self.TRANSFORMATIONS)
        except (SympifyError, SyntaxError, TypeError, ZeroDivisionError):
            pass
        return None
