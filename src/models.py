"""
Data models for the Neuro-Symbolic Adaptive Math Verifier.
Defines all dataclasses used across the pipeline.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Any


@dataclass
class VerificationResult:
    """Result of verifying a single reasoning step."""
    step_index: int
    step_text: str
    extracted_equation: Optional[str]
    symbolic_expr: Optional[Any]
    is_valid: bool
    error_type: Optional[str]       # 'algebraic', 'logical', 'arithmetic', None
    error_message: Optional[str]
    solution: Optional[Any]
    flesch_kincaid_grade: float = 0.0


@dataclass
class AdaptiveExplanation:
    """Autism-friendly structured explanation for a step."""
    step_index: int
    operation: str
    reason: str
    before_state: str
    after_state: str
    feedback: str
    is_correct: bool
    color_code: str    # For visual highlighting


@dataclass
class PipelineOutput:
    """Complete output of the neuro-symbolic pipeline."""
    problem_text: str
    solution_text: str
    extracted_steps: List[str]
    verification_results: List[VerificationResult]
    explanations: List[AdaptiveExplanation]
    first_error_step: Optional[int]
    overall_correct: bool
    cognitive_load_score: float     # Adapted Flesch-Kincaid grade (lower = better)
    raw_cognitive_load: float       # Original solution FK grade
