"""
Complete Neuro-Symbolic Adaptive Math Verifier Pipeline.

Implements Algorithm 1 from the paper:

    Require: Natural-language solution S
    Ensure:  Autism-friendly explanation E

    1.  steps  ← NLPStepExtractor(S)
    2.  for each step:
    3.      expr   ← TextToSymPy(step)
    4.      valid, error ← SymbolicVerify(expr)
    5.      if not valid → GentleFeedback(error)
    6.      else         → "✓ Correct"
    7.  E ← AdaptiveExplanationGenerator(steps, results, feedback)
    8.  return E  (with visual highlights)
"""

from .nlp_extractor     import NLPStepExtractor
from .symbolic_converter import SymbolicConverter
from .verification_engine import VerificationEngine
from .error_localizer   import ErrorLocalizer
from .autism_layer      import AutismFriendlyLayer
from .models import (
    AdaptiveExplanation,
    PipelineOutput,
    VerificationResult,
)


class NeuroSymbolicMathVerifier:
    """
    End-to-end neuro-symbolic pipeline.

    Usage
    -----
    >>> verifier = NeuroSymbolicMathVerifier()
    >>> output = verifier.process(problem_text, solution_text)
    >>> print(output.overall_correct)
    """

    def __init__(self):
        self.extractor   = NLPStepExtractor()
        self.converter   = SymbolicConverter()
        self.verifier    = VerificationEngine()
        self.localizer   = ErrorLocalizer()
        self.autism_layer = AutismFriendlyLayer()

    # ── Public API ────────────────────────────────────────────────────────────

    def process(self, problem_text: str, solution_text: str) -> PipelineOutput:
        """
        Run the full 5-stage pipeline on a problem + solution pair.

        Parameters
        ----------
        problem_text  : The question / problem statement.
        solution_text : The natural-language solution to verify.

        Returns
        -------
        PipelineOutput with verification results, autism-friendly
        explanations, error location, and cognitive load scores.
        """
        # ── Stage 1: NLP Step Extraction ──────────────────────────────────────
        steps = self.extractor.extract_steps(solution_text)

        # ── Stages 2–4: Verify each step ──────────────────────────────────────
        self.verifier.reset_context()
        verification_results: list[VerificationResult] = []
        prev_result = None

        for idx, step in enumerate(steps):
            equation    = self.extractor.extract_equation(step)
            numbers     = self.extractor.extract_numbers(step)
            symbolic    = self.converter.text_to_sympy(equation) if equation else None
            fk_grade    = self.autism_layer.compute_cognitive_load(step)

            is_valid, err_type, err_msg, solution = self.verifier.verify_step(
                step, equation, numbers, idx
            )

            result = VerificationResult(
                step_index=idx,
                step_text=step,
                extracted_equation=equation,
                symbolic_expr=symbolic,
                is_valid=is_valid,
                error_type=err_type,
                error_message=err_msg,
                solution=solution,
                flesch_kincaid_grade=fk_grade,
            )
            verification_results.append(result)

            if solution is not None:
                prev_result = solution

        # ── Stage 4: Error Localisation ────────────────────────────────────────
        first_error    = self.localizer.localize_error(verification_results)
        overall_correct = first_error is None

        # ── Stage 5: Autism-Friendly Adaptive Layer ────────────────────────────
        explanations: list[AdaptiveExplanation] = []
        running_result = None

        for idx, (step, vr) in enumerate(zip(steps, verification_results)):
            operation = self.extractor.identify_operation(step)
            numbers   = self.extractor.extract_numbers(step)

            exp = self.autism_layer.generate_explanation(
                step_text=step,
                step_idx=idx,
                operation=operation,
                numbers=numbers,
                verification=vr,
                prev_result=running_result,
            )
            explanations.append(exp)

            if vr.solution is not None:
                try:
                    running_result = float(vr.solution)
                except (TypeError, ValueError):
                    pass

        # ── Cognitive Load Measurement ─────────────────────────────────────────
        raw_fk     = self.autism_layer.compute_cognitive_load(solution_text)
        adapted_fk = self.autism_layer.compute_cognitive_load(
            ' '.join(
                f'{e.operation} {e.reason} {e.before_state} {e.after_state}'
                for e in explanations
            )
        )

        return PipelineOutput(
            problem_text=problem_text,
            solution_text=solution_text,
            extracted_steps=steps,
            verification_results=verification_results,
            explanations=explanations,
            first_error_step=first_error,
            overall_correct=overall_correct,
            cognitive_load_score=adapted_fk,
            raw_cognitive_load=raw_fk,
        )
