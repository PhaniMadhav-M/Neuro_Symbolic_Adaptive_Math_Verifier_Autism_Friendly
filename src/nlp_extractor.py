"""
Stage 1: NLP Step Extraction.

Uses spaCy tokenization, sentence segmentation, and regex-based
equation identification from natural-language solutions.
"""
import re
from typing import List, Optional

try:
    import spacy
    _nlp = spacy.load('en_core_web_sm')
except Exception:
    _nlp = None


class NLPStepExtractor:
    """
    Extracts individual reasoning steps, equations, numbers and
    operations from a free-text math solution.
    """

    # ── Regex patterns for equation / numeric expression extraction ──────────
    EQUATION_PATTERNS = [
        r'[a-zA-Z]\s*=\s*[\d\.\+\-\*\/\(\)]+',    # variable = expression
        r'\d+\s*[\+\-\*\/]\s*\d+\s*=\s*\d+',       # arithmetic equation
        r'\d+\s*\*\s*\d+',                           # multiplication
        r'\d+\s*\/\s*\d+',                           # division
        r'\d+\s*\+\s*\d+',                           # addition
        r'\d+\s*\-\s*\d+',                           # subtraction
        r'\$[\d,\.]+',                                # dollar amounts
        r'\d+\.\d+',                                  # decimals
    ]

    NUMBER_WORDS = {
        'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4',
        'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9',
        'ten': '10', 'eleven': '11', 'twelve': '12', 'twenty': '20',
        'thirty': '30', 'forty': '40', 'fifty': '50', 'hundred': '100',
        'thousand': '1000',
    }

    OPERATION_KEYWORDS = {
        'add': 'Addition', 'adding': 'Addition', 'plus': 'Addition',
        'sum': 'Addition', 'total': 'Addition', 'combined': 'Addition',
        'subtract': 'Subtraction', 'subtracting': 'Subtraction',
        'minus': 'Subtraction', 'difference': 'Subtraction',
        'less': 'Subtraction', 'fewer': 'Subtraction',
        'multiply': 'Multiplication', 'multiplying': 'Multiplication',
        'times': 'Multiplication', 'product': 'Multiplication',
        'divide': 'Division', 'dividing': 'Division',
        'split': 'Division', 'per': 'Division', 'each': 'Division',
        'equal': 'Assignment', 'equals': 'Assignment',
        'is': 'Assignment', 'are': 'Assignment',
    }

    def __init__(self):
        self.compiled_patterns = [
            re.compile(p, re.IGNORECASE) for p in self.EQUATION_PATTERNS
        ]

    # ── Public API ────────────────────────────────────────────────────────────

    def extract_steps(self, solution_text: str) -> List[str]:
        """Extract individual reasoning steps from a solution string."""
        if _nlp is not None:
            doc = _nlp(solution_text)
            sentences = [
                s.text.strip() for s in doc.sents
                if s.text.strip() and len(s.text.strip()) > 5
            ]
        else:
            # Fallback: split on newlines / periods
            sentences = [
                s.strip()
                for s in re.split(r'(?<=[.!?])\s+|\n', solution_text)
                if s.strip() and len(s.strip()) > 5
            ]

        steps: List[str] = []
        for sent in sentences:
            parts = re.split(r'(?:Step\s*\d+[:\.]|\n)', sent)
            steps.extend(p.strip() for p in parts if p.strip() and len(p.strip()) > 5)

        return steps if steps else sentences

    def extract_equation(self, step_text: str) -> Optional[str]:
        """Extract the first matching equation / numeric expression from a step."""
        for pattern in self.compiled_patterns:
            m = pattern.search(step_text)
            if m:
                return m.group(0).strip()
        return None

    def extract_numbers(self, step_text: str) -> List[float]:
        """Extract all numeric values (including word-form numbers) from a step."""
        text = step_text.lower()
        for word, num in self.NUMBER_WORDS.items():
            text = re.sub(r'\b' + word + r'\b', num, text)

        raw = re.findall(r'\$?([\d,]+(?:\.\d+)?)', text)
        result: List[float] = []
        for n in raw:
            try:
                result.append(float(n.replace(',', '')))
            except ValueError:
                continue
        return result

    def identify_operation(self, step_text: str) -> str:
        """Identify the primary mathematical operation mentioned in a step."""
        text_lower = step_text.lower()
        for keyword, operation in self.OPERATION_KEYWORDS.items():
            if keyword in text_lower:
                return operation
        if '+' in step_text:
            return 'Addition'
        if '-' in step_text:
            return 'Subtraction'
        if '*' in step_text or 'x' in step_text.lower():
            return 'Multiplication'
        if '/' in step_text:
            return 'Division'
        return 'Computation'
