"""
Stage 4: Error Localization.

Identifies the *first* faulty step in a reasoning chain so that
targeted feedback can be given rather than a generic "wrong answer".
"""
from typing import List, Optional

from .models import VerificationResult


class ErrorLocalizer:
    """
    Scans a list of VerificationResult objects and returns the
    (0-based) index of the first invalid step, or None when the
    entire chain is correct.
    """

    def localize_error(
        self,
        results: List[VerificationResult],
    ) -> Optional[int]:
        """
        Return the index of the first step with ``is_valid == False``,
        or ``None`` if every step is valid.
        """
        for res in results:
            if not res.is_valid:
                return res.step_index
        return None

    def classify_errors(
        self,
        results: List[VerificationResult],
    ) -> dict:
        """
        Return a breakdown of error types found in the chain.

        Returns
        -------
        dict with keys 'algebraic', 'logical', 'arithmetic', 'total'
        """
        counts = {'algebraic': 0, 'logical': 0, 'arithmetic': 0, 'total': 0}
        for res in results:
            if not res.is_valid and res.error_type:
                key = res.error_type if res.error_type in counts else 'algebraic'
                counts[key] += 1
                counts['total'] += 1
        return counts
