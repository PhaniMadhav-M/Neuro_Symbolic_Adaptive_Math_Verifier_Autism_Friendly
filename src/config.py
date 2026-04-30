"""
Configuration for the Neuro-Symbolic Adaptive Math Verifier.
All tunable parameters in one place.
"""

CONFIG = {
    # Evaluation
    'gsm8k_samples': 50,
    'random_seed': 42,

    # Feedback messages
    'gentle_feedback_correct': '✓ Correct! Great work on this step.',
    'gentle_feedback_incorrect': "This step may need revision — let's check the operation again.",

    # Color codes for visual highlighting
    'color_correct': '#2ECC71',      # Green
    'color_incorrect': '#E74C3C',    # Red
    'color_neutral': '#3498DB',      # Blue

    # Cognitive load thresholds (Flesch-Kincaid Grade Level)
    'fk_easy_threshold': 6.0,
    'fk_hard_threshold': 10.0,
}
