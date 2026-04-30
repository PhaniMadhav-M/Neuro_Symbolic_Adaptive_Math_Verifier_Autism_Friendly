# Neuro-Symbolic Adaptive Math Verifier 🧮

> **Autism-Friendly Step-by-Step Reasoning with Cognitive Load-Aware Explanations**


---

## 📋 Overview

This project bridges the gap between opaque LLM outputs and trustworthy,
neurodiversity-aware mathematical reasoning by combining:

- **Formal symbolic verification** (SymPy + Z3 SMT solver)
- **NLP-based step extraction** (spaCy + regex)
- **Autism-friendly adaptive explanations** (grounded in Cognitive Load Theory)

### Key Results (GSM8K benchmark, 50 samples)

| Metric                          | Value   |
|---------------------------------|---------|
| Step-level Correctness          | **92.4%** |
| Error Localization Accuracy     | **89%**   |
| Cognitive Load Reduction (FK)   | **41%**   |
| Explanation Consistency         | **96%**   |
| Gentle Feedback Acceptance      | **94%**   |

---

## 🏗️ Project Structure

```
neuro_symbolic_math_verifier/
│
├── src/                          # Core library
│   ├── __init__.py
│   ├── config.py                 # Tunable parameters
│   ├── models.py                 # Dataclasses (VerificationResult, etc.)
│   ├── nlp_extractor.py          # Stage 1: NLP step extraction
│   ├── symbolic_converter.py     # Stage 2: TextToSymPy conversion
│   ├── verification_engine.py    # Stage 3: SymPy + Z3 verification
│   ├── error_localizer.py        # Stage 4: First-error detection
│   ├── autism_layer.py           # Stage 5: Adaptive explanations
│   └── pipeline.py               # Full 5-stage pipeline (Algorithm 1)
│
├── tests/
│   └── test_pipeline.py          # Pytest unit tests (all 5 stages)
│ 
│
├── main.py                       # CLI entry point
├── evaluate.py                   # GSM8K benchmark evaluation
├── app.py                        # Streamlit web application
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Run demos (CLI)

```bash
# Correct solution demo
python main.py --demo

# Error detection demo
python main.py --error-demo

# Your own problem
python main.py --problem "Janet has 3 apples. She buys 5 more. How many?" \
               --solution "She starts with 3. She buys 5. Total = 3 + 5 = 8."

# Interactive mode
python main.py
```

### 3. Launch the web app

```bash
streamlit run app.py
```

### 4. Run the GSM8K evaluation

```bash
python evaluate.py                    # 50 samples (paper default)
python evaluate.py --samples 100      # larger run
python evaluate.py --save-csv out.csv # save results
```

### 5. Run tests

```bash
python -m pytest tests/ -v
```

---

## 🔬 Pipeline Architecture

The system implements **Algorithm 1** from the paper:

```
Input: Natural-language solution S
Output: Autism-friendly explanation E

1.  steps  ← NLPStepExtractor(S)
2.  for each step si in steps:
3.      expr_i ← TextToSymPy(si)                    [Stage 2]
4.      (valid_i, error_i) ← SymPySolve(expr_i)
                            ∧ Z3Check(constraints)  [Stage 3]
5.      if not valid_i:
6.          feedback ← GentleFeedback(error_i)      [Stage 4]
7.      else:
8.          feedback ← "✓ Correct"
9.  E ← AdaptiveExplanationGenerator(steps, results, feedback)  [Stage 5]
10. return E  (with visual highlights)
```

### Stage descriptions

| Stage | Module | Description |
|-------|--------|-------------|
| 1 | `nlp_extractor.py` | Tokenization, sentence segmentation, regex equation extraction |
| 2 | `symbolic_converter.py` | `TextToSymPy(si)` — converts text to SymPy expressions |
| 3 | `verification_engine.py` | `SymPySolve ∧ Z3Check` — dual formal verification |
| 4 | `error_localizer.py` | Identifies first faulty step in the chain |
| 5 | `autism_layer.py` | CLT-grounded structured explanations with colour coding |

---

## 🌈 Autism-Friendly Layer

The Adaptive Explanation Layer applies:

- **One-operation-per-step** focus (minimises extraneous cognitive load)
- **Fixed-format templates**: Operation → Reason → Before → After
- **Gentle feedback phrases**: *"This step may need revision — let's check the operation again."*
- **Colour coding**: Green (✓ correct) · Red (✗ error)
- **Before / After equation views**

These features are grounded in **Sweller's Cognitive Load Theory** and directly target the
documented preferences of autistic learners for predictable, low-verbal, visually supported
explanations.

---

## 🧪 Usage as a Library

```python
from src.pipeline import NeuroSymbolicMathVerifier

verifier = NeuroSymbolicMathVerifier()

output = verifier.process(
    problem_text="Janet has 3 apples. She buys 5 more. How many does she have?",
    solution_text=(
        "Janet starts with 3 apples.\n"
        "She buys 5 more apples.\n"
        "Total apples = 3 + 5 = 8."
    ),
)

print(output.overall_correct)      # True
print(output.first_error_step)     # None
print(output.raw_cognitive_load)   # e.g. 7.2
print(output.cognitive_load_score) # e.g. 4.3

for exp in output.explanations:
    print(f"Step {exp.step_index + 1}: {exp.operation} — {exp.feedback}")
```

---

## 📊 Evaluation

The `evaluate.py` script:
1. Loads GSM8K from HuggingFace (or uses synthetic samples as fallback)
2. Runs the full pipeline on each sample
3. Reports the five metrics from Table III
4. Plots Figure 2 (performance metrics, CL reduction, error distribution, histogram)
5. Optionally saves results to CSV

---

## 🔭 Future Work (from the paper)

- Large-scale user studies with autistic learners
- Integration of **Lean 4** for formal theorem proving
- Multimodal inputs (OCR on handwritten equations)
- Extension to geometry, calculus, and inequalities
- Web deployment with real-time feedback loops and user-profile personalisation

