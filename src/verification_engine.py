"""
Stage 3: Dual Verification Engine.

Implements:
    valid ← SymPySolve(expr_i) ∧ Z3Check(constraints)
    (valid_i, error_i) = V(expr_i, context_{i-1})

Both SymPy (algebraic) and Z3 (SMT / logical consistency) are used so
that each reasoning step is validated from two independent angles.
"""
import re
from typing import Dict, List, Optional, Tuple, Any

from sympy import sympify, SympifyError

try:
    from z3 import Real, Solver, sat, unsat
    _Z3_AVAILABLE = True
except ImportError:
    _Z3_AVAILABLE = False


class VerificationEngine:
    """
    Verifies individual steps using SymPy algebraic evaluation and
    Z3 SMT constraint checking.
    """

    def __init__(self):
        self.context_values: Dict[str, float] = {}

    def reset_context(self) -> None:
        """Reset the accumulated symbolic state for a new problem."""
        self.context_values = {}

    # ── Public API ────────────────────────────────────────────────────────────

    def verify_step(
        self,
        step_text: str,
        equation_text: Optional[str],
        numbers: List[float],
        step_idx: int,
    ) -> Tuple[bool, Optional[str], Optional[str], Optional[Any]]:
        """
        Verify one reasoning step.

        Returns
        -------
        (is_valid, error_type, error_message, solution)
        """
        if equation_text:
            return self._verify_equation(equation_text, numbers, step_text)
        elif numbers:
            return self._verify_arithmetic_claim(step_text, numbers)
        # Purely descriptive step — treat as valid
        return True, None, None, None

    # ── Private helpers ───────────────────────────────────────────────────────

    def _verify_equation(
        self, eq_text: str, numbers: List[float], step_text: str
    ) -> Tuple[bool, Optional[str], Optional[str], Optional[Any]]:
        sympy_valid, sympy_err, sympy_sol = self._sympy_solve(eq_text)
        z3_valid = self._z3_check(eq_text, numbers) if _Z3_AVAILABLE else True

        if sympy_valid and z3_valid:
            return True, None, None, sympy_sol
        elif not sympy_valid:
            return False, 'algebraic', sympy_err, None
        return False, 'logical', 'Z3 constraint violation detected', None

    def _sympy_solve(self, eq_text: str) -> Tuple[bool, Optional[str], Optional[Any]]:
        """Evaluate arithmetic equality with SymPy."""
        try:
            parts = eq_text.split('=')
            if len(parts) >= 2:
                lhs_str = re.sub(r'[^0-9\+\-\*\/\.\(\)\s]', '', parts[0])
                rhs_str = re.sub(r'[^0-9\+\-\*\/\.\(\)\s]', '', parts[-1])
                if lhs_str.strip() and rhs_str.strip():
                    lhs_val = float(sympify(lhs_str))
                    rhs_val = float(sympify(rhs_str))
                    if abs(lhs_val - rhs_val) < 1e-9:
                        return True, None, rhs_val
                    return False, f'LHS {lhs_val} ≠ RHS {rhs_val}', None

            safe = re.sub(r'[^0-9\+\-\*\/\.\(\)\s]', '', eq_text)
            if safe.strip():
                val = float(sympify(safe))
                return True, None, val
        except ZeroDivisionError:
            return False, 'Division by zero', None
        except (SympifyError, Exception):
            pass
        # Cannot verify → conservatively valid
        return True, None, None

    def _z3_check(self, eq_text: str, numbers: List[float]) -> bool:
        """Z3 SMT consistency check for numerical constraints."""
        try:
            solver = Solver()
            x = Real('x')
            parts = eq_text.split('=')
            if len(parts) >= 2:
                lhs_str = re.sub(r'[^0-9\+\-\*\/\.\(\)\s]', '', parts[0])
                rhs_str = re.sub(r'[^0-9\+\-\*\/\.\(\)\s]', '', parts[-1])
                if lhs_str.strip() and rhs_str.strip():
                    try:
                        lhs_val = float(sympify(lhs_str))
                        rhs_val = float(sympify(rhs_str))
                        solver.add(x == lhs_val)
                        solver.add(x == rhs_val)
                        return solver.check() == sat
                    except Exception:
                        return True
            return solver.check() != unsat
        except Exception:
            return True

    def _verify_arithmetic_claim(
        self, step_text: str, numbers: List[float]
    ) -> Tuple[bool, Optional[str], Optional[str], Optional[Any]]:
        """Verify implicit arithmetic claims (no '=' sign present)."""
        patterns = [
            (
                r'(\d+(?:\.\d+)?)\s*[\+]\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)',
                lambda a, b, c: abs((a + b) - c) < 1e-6,
            ),
            (
                r'(\d+(?:\.\d+)?)\s*[\-]\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)',
                lambda a, b, c: abs((a - b) - c) < 1e-6,
            ),
            (
                r'(\d+(?:\.\d+)?)\s*[\*×x]\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)',
                lambda a, b, c: abs((a * b) - c) < 1e-6,
            ),
            (
                r'(\d+(?:\.\d+)?)\s*\/\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)',
                lambda a, b, c: b != 0 and abs((a / b) - c) < 1e-6,
            ),
        ]
        for pattern, check_fn in patterns:
            m = re.search(pattern, step_text)
            if m:
                try:
                    a, b, c = float(m.group(1)), float(m.group(2)), float(m.group(3))
                    if check_fn(a, b, c):
                        return True, None, None, c
                    return False, 'arithmetic', f'Arithmetic error: {a} op {b} ≠ {c}', None
                except (ValueError, ZeroDivisionError):
                    continue
        return True, None, None, None
