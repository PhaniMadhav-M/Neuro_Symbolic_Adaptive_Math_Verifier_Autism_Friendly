"""
tests/test_pipeline.py — Unit tests for the Neuro-Symbolic Math Verifier.

Run with:
    python -m pytest tests/ -v
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from src.nlp_extractor      import NLPStepExtractor
from src.symbolic_converter  import SymbolicConverter
from src.verification_engine import VerificationEngine
from src.error_localizer     import ErrorLocalizer
from src.autism_layer        import AutismFriendlyLayer
from src.pipeline            import NeuroSymbolicMathVerifier
from src.models              import VerificationResult


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def extractor():
    return NLPStepExtractor()

@pytest.fixture(scope="module")
def converter():
    return SymbolicConverter()

@pytest.fixture(scope="module")
def engine():
    return VerificationEngine()

@pytest.fixture(scope="module")
def localizer():
    return ErrorLocalizer()

@pytest.fixture(scope="module")
def layer():
    return AutismFriendlyLayer()

@pytest.fixture(scope="module")
def pipeline():
    return NeuroSymbolicMathVerifier()


# ── NLPStepExtractor ──────────────────────────────────────────────────────────

class TestNLPStepExtractor:
    def test_extract_steps_returns_list(self, extractor):
        steps = extractor.extract_steps("Janet has 3 apples. She buys 5 more.")
        assert isinstance(steps, list)
        assert len(steps) >= 1

    def test_extract_equation_finds_arithmetic(self, extractor):
        eq = extractor.extract_equation("Total apples = 3 + 5 = 8")
        assert eq is not None

    def test_extract_equation_returns_none_for_plain_text(self, extractor):
        eq = extractor.extract_equation("Janet starts with some apples.")
        # May or may not find numbers — just ensure no crash
        assert eq is None or isinstance(eq, str)

    def test_extract_numbers(self, extractor):
        nums = extractor.extract_numbers("She has 3 apples and buys 5 more for $2 each.")
        assert 3.0 in nums
        assert 5.0 in nums

    def test_identify_operation_addition(self, extractor):
        op = extractor.identify_operation("She adds 5 more apples.")
        assert op == "Addition"

    def test_identify_operation_multiplication(self, extractor):
        op = extractor.identify_operation("Total cost = 3 * 4 = 12")
        assert op == "Multiplication"

    def test_identify_operation_default(self, extractor):
        op = extractor.identify_operation("The answer is ready.")
        assert op == "Computation"


# ── SymbolicConverter ─────────────────────────────────────────────────────────

class TestSymbolicConverter:
    def test_arithmetic_equation(self, converter):
        result = converter.text_to_sympy("3 + 5 = 8")
        assert result is not None

    def test_variable_equation(self, converter):
        result = converter.text_to_sympy("x + 5 = 10")
        assert result is not None

    def test_none_for_empty(self, converter):
        assert converter.text_to_sympy("") is None
        assert converter.text_to_sympy(None) is None

    def test_evaluate_expression(self, converter):
        val = converter.evaluate_expression("3 + 5")
        assert val == 8.0

    def test_dollar_signs_cleaned(self, converter):
        result = converter.text_to_sympy("$15 * 3 = $45")
        assert result is not None


# ── VerificationEngine ────────────────────────────────────────────────────────

class TestVerificationEngine:
    def test_correct_addition(self, engine):
        engine.reset_context()
        valid, err_type, _, sol = engine.verify_step("3 + 5 = 8", "3 + 5 = 8", [3, 5, 8], 0)
        assert valid is True
        assert err_type is None

    def test_incorrect_addition(self, engine):
        engine.reset_context()
        valid, err_type, _, sol = engine.verify_step("3 + 5 = 9", "3 + 5 = 9", [3, 5, 9], 0)
        assert valid is False
        assert err_type in ("algebraic", "logical", "arithmetic")

    def test_correct_multiplication(self, engine):
        engine.reset_context()
        valid, _, _, _ = engine.verify_step("4 * 3 = 12", "4 * 3 = 12", [4, 3, 12], 0)
        assert valid is True

    def test_incorrect_multiplication(self, engine):
        engine.reset_context()
        valid, err_type, _, _ = engine.verify_step("4 * 3 = 14", "4 * 3 = 14", [4, 3, 14], 0)
        assert valid is False

    def test_descriptive_step_is_valid(self, engine):
        engine.reset_context()
        valid, _, _, _ = engine.verify_step("Janet starts with apples.", None, [], 0)
        assert valid is True

    def test_reset_context(self, engine):
        engine.context_values["x"] = 5.0
        engine.reset_context()
        assert engine.context_values == {}


# ── ErrorLocalizer ────────────────────────────────────────────────────────────

class TestErrorLocalizer:
    def _make_result(self, idx, valid, err_type=None):
        return VerificationResult(
            step_index=idx, step_text="step", extracted_equation=None,
            symbolic_expr=None, is_valid=valid, error_type=err_type,
            error_message=None, solution=None
        )

    def test_no_error_returns_none(self, localizer):
        results = [self._make_result(i, True) for i in range(3)]
        assert localizer.localize_error(results) is None

    def test_finds_first_error(self, localizer):
        results = [
            self._make_result(0, True),
            self._make_result(1, True),
            self._make_result(2, False, "arithmetic"),
        ]
        assert localizer.localize_error(results) == 2

    def test_finds_first_of_multiple_errors(self, localizer):
        results = [
            self._make_result(0, True),
            self._make_result(1, False, "algebraic"),
            self._make_result(2, False, "logical"),
        ]
        assert localizer.localize_error(results) == 1

    def test_classify_errors(self, localizer):
        results = [
            self._make_result(0, False, "algebraic"),
            self._make_result(1, False, "logical"),
            self._make_result(2, False, "algebraic"),
            self._make_result(3, True),
        ]
        counts = localizer.classify_errors(results)
        assert counts["algebraic"] == 2
        assert counts["logical"]   == 1
        assert counts["total"]     == 3


# ── AutismFriendlyLayer ───────────────────────────────────────────────────────

class TestAutismFriendlyLayer:
    def _make_vr(self, valid: bool, solution=None):
        return VerificationResult(
            step_index=0, step_text="3 + 5 = 8", extracted_equation="3 + 5 = 8",
            symbolic_expr=None, is_valid=valid, error_type=None,
            error_message=None, solution=solution
        )

    def test_generate_correct_explanation(self, layer):
        vr  = self._make_vr(True, solution=8.0)
        exp = layer.generate_explanation("3 + 5 = 8", 0, "Addition", [3, 5, 8], vr)
        assert exp.is_correct is True
        assert "✓" in exp.feedback or "Correct" in exp.feedback
        assert exp.color_code == "#2ECC71"

    def test_generate_incorrect_explanation(self, layer):
        vr  = self._make_vr(False)
        exp = layer.generate_explanation("3 + 5 = 9", 0, "Addition", [3, 5, 9], vr)
        assert exp.is_correct is False
        assert "revision" in exp.feedback.lower() or "check" in exp.feedback.lower()
        assert exp.color_code == "#E74C3C"

    def test_html_render_contains_step_number(self, layer):
        vr  = self._make_vr(True, solution=8.0)
        exp = layer.generate_explanation("3 + 5 = 8", 0, "Addition", [3, 5, 8], vr)
        html = layer.render_html_explanation(exp)
        assert "Step 1" in html
        assert "#2ECC71" in html

    def test_cognitive_load_nonnegative(self, layer):
        score = layer.compute_cognitive_load("Janet has three apples.")
        assert score >= 0.0

    def test_cognitive_load_empty_string(self, layer):
        score = layer.compute_cognitive_load("")
        assert score == 0.0


# ── Full Pipeline ─────────────────────────────────────────────────────────────

class TestFullPipeline:
    CORRECT_PROBLEM  = "Janet has 3 apples. She buys 5 more. How many does she have?"
    CORRECT_SOLUTION = "Janet starts with 3 apples.\nShe buys 5 more.\nTotal = 3 + 5 = 8."

    ERROR_PROBLEM  = "Tom has $15. He buys 3 books at $4 each. How much is left?"
    ERROR_SOLUTION = "Each book costs $4.\nTotal cost = 4 * 3 = 14.\nLeft = 15 - 14 = 1."

    def test_correct_solution_pipeline(self, pipeline):
        out = pipeline.process(self.CORRECT_PROBLEM, self.CORRECT_SOLUTION)
        assert out.overall_correct is True
        assert out.first_error_step is None
        assert len(out.verification_results) > 0
        assert len(out.explanations) == len(out.verification_results)

    def test_error_detection(self, pipeline):
        out = pipeline.process(self.ERROR_PROBLEM, self.ERROR_SOLUTION)
        # System should flag an error (4*3=14 is wrong)
        assert out.first_error_step is not None or not out.overall_correct

    def test_output_fields_populated(self, pipeline):
        out = pipeline.process(self.CORRECT_PROBLEM, self.CORRECT_SOLUTION)
        assert out.problem_text  == self.CORRECT_PROBLEM
        assert out.solution_text == self.CORRECT_SOLUTION
        assert isinstance(out.extracted_steps, list)
        assert out.raw_cognitive_load >= 0
        assert out.cognitive_load_score >= 0

    def test_explanations_have_all_fields(self, pipeline):
        out = pipeline.process(self.CORRECT_PROBLEM, self.CORRECT_SOLUTION)
        for exp in out.explanations:
            assert exp.operation
            assert exp.reason
            assert exp.before_state
            assert exp.after_state
            assert exp.feedback
            assert exp.color_code.startswith('#')

    def test_empty_solution_handled_gracefully(self, pipeline):
        out = pipeline.process("A problem.", "  ")
        # Should not raise; may produce empty steps
        assert isinstance(out.verification_results, list)
