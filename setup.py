"""
setup.py — package installation for the Neuro-Symbolic Math Verifier.
"""
from setuptools import setup, find_packages

setup(
    name="neuro-symbolic-math-verifier",
    version="1.0.0",
    description=(
        "Autism-Friendly Step-by-Step Math Reasoning Verification "
        "using Neuro-Symbolic AI (SymPy + Z3)"
    ),
    author="Phani Madhav Mettipalem",
    author_email="23BCE20120@vitapstudent.ac.in",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "sympy>=1.12",
        "z3-solver>=4.12",
        "spacy>=3.7",
        "textstat>=0.7",
        "pandas>=2.0",
        "numpy>=1.24",
    ],
    extras_require={
        "app":   ["streamlit>=1.30", "plotly>=5.17"],
        "eval":  ["datasets>=2.14", "matplotlib>=3.7"],
        "dev":   ["pytest>=7.4"],
    },
    entry_points={
        "console_scripts": [
            "math-verifier=main:main",
        ]
    },
)
