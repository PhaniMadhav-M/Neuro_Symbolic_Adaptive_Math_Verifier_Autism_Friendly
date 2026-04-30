"""
app.py — Streamlit web application for the Neuro-Symbolic Adaptive Math Verifier.

Run with:
    streamlit run app.py
"""
import re
import sys

try:
    import streamlit as st
except ImportError:
    print("Streamlit not installed. Run: pip install streamlit")
    sys.exit(1)

from src.pipeline import NeuroSymbolicMathVerifier
from src.autism_layer import AutismFriendlyLayer

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Neuro-Symbolic Math Verifier",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .main-title {
        font-size: 2.1rem;
        font-weight: 800;
        color: #2c3e50;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-size: 1.0rem;
        color: #7f8c8d;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        border: 1px solid #e9ecef;
    }
    .step-correct {
        border-left: 4px solid #2ECC71;
        padding: 0.6rem 1rem;
        margin: 0.4rem 0;
        background: #f0fff4;
        border-radius: 0 6px 6px 0;
    }
    .step-error {
        border-left: 4px solid #E74C3C;
        padding: 0.6rem 1rem;
        margin: 0.4rem 0;
        background: #fff5f5;
        border-radius: 0 6px 6px 0;
    }
    .badge-correct { color: #2ECC71; font-weight: bold; }
    .badge-error   { color: #E74C3C; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────

@st.cache_resource
def get_verifier():
    return NeuroSymbolicMathVerifier()

verifier     = get_verifier()
autism_layer = AutismFriendlyLayer()

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.image("https://img.shields.io/badge/Paper-IEEE-blue", width=120)
    st.markdown("### ℹ️ About")
    st.markdown(
        "This tool implements the **Neuro-Symbolic Adaptive Math Verifier** "
        "from the IEEE paper by Phani Madhav Mettipalem (VIT-AP University).\n\n"
        "**Pipeline stages:**\n"
        "1. NLP Step Extraction\n"
        "2. Symbolic Conversion (TextToSymPy)\n"
        "3. Verification Engine (SymPy + Z3)\n"
        "4. Error Localization\n"
        "5. Autism-Friendly Adaptive Layer"
    )
    st.markdown("---")
    st.markdown("### 🎯 Quick Demos")
    demo_choice = st.selectbox(
        "Load a demo problem",
        ["— none —", "✅ Correct Solution", "⚠️ Error Detection", "🔢 Multi-step Problem"],
    )

DEMOS = {
    "✅ Correct Solution": (
        "Janet has 3 apples. She buys 5 more. How many does she have?",
        "Janet starts with 3 apples.\nShe buys 5 more apples.\nTotal apples = 3 + 5 = 8.\nJanet has 8 apples.",
    ),
    "⚠️ Error Detection": (
        "Tom has $15. He buys 3 books at $4 each. How much is left?",
        "Each book costs $4. Tom buys 3 books.\nTotal cost = 4 * 3 = 14.\nMoney left = 15 - 14 = 1.",
    ),
    "🔢 Multi-step Problem": (
        "John earns $15/hr, works 8 hr/day for 5 days. Total earnings?",
        "Rate = $15/hr.\nHours per day = 8.\nDaily earnings = 15 * 8 = 120.\nDays = 5.\nTotal = 120 * 5 = 600.\nJohn earns $600.",
    ),
}

# ── Main UI ───────────────────────────────────────────────────────────────────

st.markdown('<div class="main-title">🧮 Neuro-Symbolic Adaptive Math Verifier</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Autism-Friendly Step-by-Step Reasoning with Cognitive Load–Aware Explanations</div>',
    unsafe_allow_html=True,
)

tab_verify, tab_metrics, tab_paper = st.tabs(["🔍 Verify Solution", "📊 Evaluation Metrics", "📄 Paper Overview"])

# ── Tab 1: Verify ─────────────────────────────────────────────────────────────

with tab_verify:
    col1, col2 = st.columns([1, 1], gap="large")

    default_problem  = ""
    default_solution = ""
    if demo_choice in DEMOS:
        default_problem, default_solution = DEMOS[demo_choice]

    with col1:
        st.markdown("#### 📋 Problem Statement")
        problem_input = st.text_area(
            "Enter the math problem:",
            value=default_problem,
            height=100,
            placeholder="e.g. Janet has 3 apples. She buys 5 more. How many does she have?",
        )

        st.markdown("#### 📝 Solution to Verify")
        solution_input = st.text_area(
            "Enter the step-by-step solution:",
            value=default_solution,
            height=220,
            placeholder=(
                "e.g.\nJanet starts with 3 apples.\n"
                "She buys 5 more.\n"
                "Total = 3 + 5 = 8."
            ),
        )

        verify_btn = st.button("🔬 Verify Solution", type="primary", use_container_width=True)

    with col2:
        if verify_btn and problem_input.strip() and solution_input.strip():
            with st.spinner("Running neuro-symbolic pipeline…"):
                try:
                    output = verifier.process(problem_input, solution_input)

                    # ── Summary metrics ──────────────────────────────────────
                    st.markdown("#### 📊 Quick Summary")
                    m1, m2, m3 = st.columns(3)
                    n_steps   = len(output.verification_results)
                    n_correct = sum(1 for r in output.verification_results if r.is_valid)
                    with m1:
                        st.metric("Steps", n_steps)
                    with m2:
                        st.metric("Correct", n_correct,
                                  delta=f"{n_correct - n_steps} errors" if n_correct < n_steps else "all ✓")
                    with m3:
                        cl_red = max(0, output.raw_cognitive_load - output.cognitive_load_score)
                        st.metric("CL Reduction", f"{cl_red:.1f} FK pts")

                    overall_icon = "✅" if output.overall_correct else "⚠️"
                    st.info(
                        f"{overall_icon} **Overall:** {'All steps correct!' if output.overall_correct else f'Error detected at Step {output.first_error_step + 1}'}"
                    )

                    # ── Step verification ────────────────────────────────────
                    st.markdown("#### 🔍 Step Verification")
                    for res in output.verification_results:
                        css_class = "step-correct" if res.is_valid else "step-error"
                        badge     = "✓ VALID" if res.is_valid else f"✗ ERROR ({res.error_type})"
                        badge_class = "badge-correct" if res.is_valid else "badge-error"
                        eq_text   = res.extracted_equation or "N/A"
                        err_html  = f"<br><small>⚠️ {res.error_message}</small>" if res.error_message else ""
                        st.markdown(
                            f'<div class="{css_class}">'
                            f'<b>Step {res.step_index + 1}</b> — '
                            f'<span class="{badge_class}">{badge}</span><br>'
                            f'<small>{res.step_text}</small><br>'
                            f'<small>Equation: <code>{eq_text}</code></small>'
                            f'{err_html}'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                    # ── Autism-friendly explanations ─────────────────────────
                    st.markdown("#### 🌈 Autism-Friendly Explanations")
                    html = autism_layer.render_full_html(output.explanations, "Step-by-Step Explanation")
                    st.components.v1.html(html, height=min(400, len(output.explanations) * 115 + 60), scrolling=True)

                except Exception as exc:
                    st.error(f"Pipeline error: {exc}")

        elif verify_btn:
            st.warning("Please enter both a problem and a solution.")
        else:
            st.info("👈 Enter a problem and solution, then click **Verify Solution**.")


# ── Tab 2: Evaluation Metrics ─────────────────────────────────────────────────

with tab_metrics:
    st.markdown("### 📊 Table III — Performance Metrics (Paper Results)")

    metrics_data = {
        "Metric": [
            "Step-level Correctness",
            "Error Localization Accuracy",
            "Cognitive Load Reduction (Flesch-Kincaid)",
            "Explanation Consistency (Template Adherence)",
            "Gentle Feedback Acceptance (Simulated)",
        ],
        "Value": ["92.4%", "89.0%", "41.0%", "96.0%", "94.0%"],
        "Benchmark": ["~80% (neural-only)", "~65%", "—", "—", "—"],
    }
    st.table(metrics_data)

    st.markdown("---")
    st.markdown("### 📉 Cognitive Load Reduction")
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Raw LLM Output (avg FK Grade)", "8.2", delta=None)
    with col_b:
        st.metric("Autism-Friendly Output (avg FK Grade)", "4.8", delta="-3.4 grade levels better")

    st.markdown(
        "> The 41% cognitive load reduction was measured by comparing Flesch-Kincaid "
        "readability scores of raw LLM outputs (grade 8.2) against autism-friendly "
        "explanations (grade 4.8), aligning with Sweller's Cognitive Load Theory."
    )

    st.markdown("---")
    st.markdown("### 🔬 Error Type Distribution")
    import json
    try:
        import plotly.graph_objects as go
        fig = go.Figure(data=[go.Pie(
            labels=["Algebraic Manipulation", "Logical Consistency", "Arithmetic Mistakes"],
            values=[62, 28, 10],
            hole=0.35,
            marker_colors=["#E74C3C", "#E67E22", "#F39C12"],
        )])
        fig.update_layout(title="Error Types Detected by Verifier", height=350)
        st.plotly_chart(fig, use_container_width=True)
    except ImportError:
        st.markdown("- **Algebraic Manipulation:** 62%")
        st.markdown("- **Logical Consistency:**    28%")
        st.markdown("- **Arithmetic Mistakes:**    10%")


# ── Tab 3: Paper Overview ─────────────────────────────────────────────────────

with tab_paper:
    st.markdown("### 📄 Paper Summary")
    st.markdown("""
**Title:** Neuro-Symbolic Adaptive Math Verifier: Autism-Friendly Step-by-Step Reasoning
with Cognitive Load-Aware Explanations

**Author:** Phani Madhav Mettipalem, VIT-AP University, Amaravati, India

---

#### Abstract
Mathematical reasoning verification in LLMs is plagued by undetected logical
inconsistencies and hallucinations in intermediate steps. This paper presents a
complete neuro-symbolic adaptive math verifier integrating:

- **NLP** step extraction (tokenization + regex-based equation identification)
- **SymPy** for algebraic manipulation
- **Z3 SMT Solver** for constraint verification
- **Autism-Friendly Adaptive Explanation Layer** (grounded in Cognitive Load Theory)

---

#### Key Results (GSM8K, 50 samples)

| Metric | Value |
|---|---|
| Step-level Correctness | **92.4%** |
| Error Localization Accuracy | **89%** |
| Cognitive Load Reduction (FK) | **41%** |
| Explanation Consistency | **96%** |
| Gentle Feedback Acceptance | **94%** |

---

#### Pipeline Architecture

```
Natural Language Solution
        ↓
1. NLP Step Extraction & Preprocessing
        ↓
2. Symbolic Conversion (Text → SymPy)
        ↓
3. Verification Engine (SymPy + Z3)
        ↓
4. Error Localization
        ↓
5. Autism-Friendly Adaptive Layer
        ↓
Structured Visually Highlighted Output
```

---

#### Autism-Friendly Layer Features
- **One-operation-per-step** presentation
- **Fixed-format templates** (Operation / Reason / Before / After)
- **Gentle, non-judgmental feedback** phrases
- **Color-coded** correct/incorrect highlights
- **Side-by-side** before/after equation views

---

#### Index Terms
Neuro-symbolic AI · Mathematical reasoning verification · Autism-friendly explanations ·
Cognitive load reduction · GSM8K · SymPy · Z3 SMT solver · Assistive educational technology
""")
