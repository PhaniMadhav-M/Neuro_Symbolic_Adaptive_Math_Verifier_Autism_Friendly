"""
Stage 5: Autism-Friendly Adaptive Explanation Layer.

Grounded in Sweller's Cognitive Load Theory, this layer:
  • Enforces one-operation-per-step presentation
  • Uses fixed-format templates
  • Provides gentle, non-judgmental feedback phrases
  • Colour-codes correct / incorrect steps
  • Shows before / after equation views
  • Measures cognitive load via Flesch-Kincaid Grade Level
"""
from typing import List, Optional

try:
    import textstat
    _TEXTSTAT_AVAILABLE = True
except ImportError:
    _TEXTSTAT_AVAILABLE = False

from .config import CONFIG
from .models import AdaptiveExplanation, VerificationResult


class AutismFriendlyLayer:
    """
    Generates structured, low-cognitive-load explanations for each
    reasoning step.
    """

    # Operation → human-readable reason template
    REASON_TEMPLATES = {
        'Addition':       'Add {a} and {b} to find {result}',
        'Subtraction':    'Subtract {b} from {a} to find {result}',
        'Multiplication': 'Multiply {a} by {b} to find {result}',
        'Division':       'Divide {a} by {b} to find {result}',
        'Assignment':     'Set the value to {result}',
        'Computation':    'Compute the expression to get {result}',
    }

    def __init__(self):
        self.correct_feedback   = CONFIG['gentle_feedback_correct']
        self.incorrect_feedback = CONFIG['gentle_feedback_incorrect']
        self.color_correct      = CONFIG['color_correct']
        self.color_incorrect    = CONFIG['color_incorrect']
        self.color_neutral      = CONFIG['color_neutral']

    # ── Public API ────────────────────────────────────────────────────────────

    def generate_explanation(
        self,
        step_text: str,
        step_idx: int,
        operation: str,
        numbers: List[float],
        verification: VerificationResult,
        prev_result: Optional[float] = None,
    ) -> AdaptiveExplanation:
        """Build an AdaptiveExplanation for one step."""
        reason      = self._build_reason(operation, numbers, verification)
        before      = self._format_before(step_text, prev_result, numbers)
        after       = self._format_after(verification, numbers)
        feedback    = self.correct_feedback if verification.is_valid else self.incorrect_feedback
        color       = self.color_correct if verification.is_valid else self.color_incorrect

        return AdaptiveExplanation(
            step_index=step_idx,
            operation=operation,
            reason=reason,
            before_state=before,
            after_state=after,
            feedback=feedback,
            is_correct=verification.is_valid,
            color_code=color,
        )

    def compute_cognitive_load(self, text: str) -> float:
        """Return Flesch-Kincaid Grade Level (lower = easier to read)."""
        if not text.strip():
            return 0.0
        if _TEXTSTAT_AVAILABLE:
            try:
                return textstat.flesch_kincaid_grade(text)
            except Exception:
                pass
        # Rough fallback: average word length proxy
        words = text.split()
        if not words:
            return 0.0
        avg_len = sum(len(w) for w in words) / len(words)
        return round(avg_len * 0.9, 1)

    def render_html_explanation(self, explanation: AdaptiveExplanation) -> str:
        """Return a colour-coded HTML block for one step explanation."""
        border = explanation.color_code
        icon   = '✓' if explanation.is_correct else '✗'
        return (
            f"<div style='border-left:4px solid {border};padding:10px;"
            f"margin:8px 0;background:#f9f9f9;border-radius:4px;'>"
            f"<b style='color:{border};'>Step {explanation.step_index + 1} {icon}</b><br>"
            f"<b>Operation:</b> {explanation.operation}<br>"
            f"<b>Reason:</b> {explanation.reason}<br>"
            f"<b>Before:</b> <span style='color:#888'>{explanation.before_state}</span><br>"
            f"<b>After:</b> <span style='color:#2c3e50'>{explanation.after_state}</span><br>"
            f"<i style='color:{border};'>{explanation.feedback}</i>"
            f"</div>"
        )

    def render_full_html(self, explanations: List[AdaptiveExplanation], title: str = '') -> str:
        """Wrap all step explanations in a styled HTML container."""
        parts = ['<div style="font-family:Arial,sans-serif;max-width:720px;">']
        if title:
            parts.append(f'<h3 style="color:#2c3e50;">📚 {title}</h3>')
        for exp in explanations:
            parts.append(self.render_html_explanation(exp))
        parts.append('</div>')
        return ''.join(parts)

    # ── Private helpers ───────────────────────────────────────────────────────

    def _build_reason(
        self,
        operation: str,
        numbers: List[float],
        verification: VerificationResult,
    ) -> str:
        template = self.REASON_TEMPLATES.get(operation, self.REASON_TEMPLATES['Computation'])
        result = (
            self._fmt(verification.solution) if verification.solution is not None
            else (self._fmt(numbers[-1]) if numbers else '?')
        )
        if len(numbers) >= 2:
            return template.format(a=self._fmt(numbers[0]), b=self._fmt(numbers[1]), result=result)
        return template.format(a='?', b='?', result=result)

    def _format_before(
        self, step_text: str, prev_result: Optional[float], numbers: List[float]
    ) -> str:
        if prev_result is not None:
            return f'Current value: {self._fmt(prev_result)}'
        if numbers:
            return f'Starting with: {self._fmt(numbers[0])}'
        return 'Starting the calculation'

    def _format_after(
        self, verification: VerificationResult, numbers: List[float]
    ) -> str:
        if verification.solution is not None:
            return f'Result: {self._fmt(verification.solution)}'
        if numbers:
            return f'Result: {self._fmt(numbers[-1])}'
        return 'See above result'

    @staticmethod
    def _fmt(n) -> str:
        try:
            f = float(n)
            return str(int(f)) if f == int(f) else f'{f:.2f}'
        except (TypeError, ValueError):
            return str(n)
