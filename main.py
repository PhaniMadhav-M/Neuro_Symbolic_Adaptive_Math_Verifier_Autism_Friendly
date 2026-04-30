#!/usr/bin/env python3
"""
main.py — CLI entry point for the Neuro-Symbolic Adaptive Math Verifier.

Usage
-----
    python main.py                        # interactive prompt
    python main.py --problem "..." --solution "..."
    python main.py --demo                 # run built-in examples
    python main.py --error-demo           # run error-detection demo
"""
import argparse
import sys

from src.pipeline import NeuroSymbolicMathVerifier


# ── Built-in demo problems ────────────────────────────────────────────────────

DEMO_CORRECT = {
    "problem": (
        "Janet has 3 apples. She buys 5 more apples. "
        "How many apples does she have in total?"
    ),
    "solution": (
        "Janet starts with 3 apples.\n"
        "She buys 5 more apples.\n"
        "Total apples = 3 + 5 = 8.\n"
        "Janet has 8 apples in total."
    ),
}

DEMO_ERROR = {
    "problem": (
        "Tom has $15. He buys 3 books that cost $4 each. "
        "How much money does he have left?"
    ),
    "solution": (
        "Each book costs $4. Tom buys 3 books.\n"
        "Total cost = 4 * 3 = 14.\n"          # intentional error: 4*3=12, not 14
        "Money left = 15 - 14 = 1."
    ),
}

DEMO_COMPLEX = {
    "problem": (
        "A store sells apples for $2 each. Tom buys 6 apples. "
        "He pays with a $20 bill. How much change does he receive?"
    ),
    "solution": (
        "Each apple costs $2.\n"
        "Tom buys 6 apples.\n"
        "Total cost = 2 * 6 = 12.\n"
        "Change = 20 - 12 = 8.\n"
        "Tom receives $8 in change."
    ),
}


# ── Display helpers ───────────────────────────────────────────────────────────

def print_separator(char: str = "─", width: int = 60) -> None:
    print(char * width)


def print_output(output, show_html: bool = False) -> None:
    print_separator("═")
    print("  NEURO-SYMBOLIC MATH VERIFIER — RESULTS")
    print_separator("═")

    print(f"\n📋 Problem:\n   {output.problem_text}\n")
    print(f"📝 Solution:\n   {output.solution_text.replace(chr(10), chr(10) + '   ')}\n")

    print_separator()
    print("🔍 STEP-BY-STEP VERIFICATION")
    print_separator()

    for res in output.verification_results:
        status = "✓ VALID" if res.is_valid else f"✗ ERROR ({res.error_type})"
        print(f"\n  Step {res.step_index + 1}: {res.step_text}")
        print(f"    Equation : {res.extracted_equation or 'N/A'}")
        print(f"    Status   : {status}")
        if res.error_message:
            print(f"    Detail   : {res.error_message}")

    print_separator()
    print("📊 SUMMARY")
    print_separator()
    print(f"  Overall Correct    : {'✓ Yes' if output.overall_correct else '✗ No'}")
    print(f"  First Error Step   : {output.first_error_step if output.first_error_step is not None else 'None (all correct)'}")
    print(f"  Raw FK Grade       : {output.raw_cognitive_load:.2f}  (original solution)")
    print(f"  Adapted FK Grade   : {output.cognitive_load_score:.2f}  (autism-friendly)")

    print_separator()
    print("🌈 AUTISM-FRIENDLY EXPLANATIONS")
    print_separator()

    for exp in output.explanations:
        icon = "✓" if exp.is_correct else "✗"
        print(f"\n  ┌─ Step {exp.step_index + 1} {icon} ({'Correct' if exp.is_correct else 'Needs Revision'})")
        print(f"  │  Operation : {exp.operation}")
        print(f"  │  Reason    : {exp.reason}")
        print(f"  │  Before    : {exp.before_state}")
        print(f"  │  After     : {exp.after_state}")
        print(f"  └  Feedback  : {exp.feedback}")

    if show_html:
        print_separator()
        print("📄 HTML OUTPUT (copy to browser)")
        print_separator()
        from src.autism_layer import AutismFriendlyLayer
        layer = AutismFriendlyLayer()
        print(layer.render_full_html(output.explanations, "Step-by-Step Explanation"))

    print_separator("═")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Neuro-Symbolic Adaptive Math Verifier"
    )
    parser.add_argument("--problem",  type=str, help="Problem text")
    parser.add_argument("--solution", type=str, help="Solution text to verify")
    parser.add_argument("--demo",        action="store_true", help="Run correct-solution demo")
    parser.add_argument("--error-demo",  action="store_true", help="Run error-detection demo")
    parser.add_argument("--complex-demo",action="store_true", help="Run complex problem demo")
    parser.add_argument("--html",        action="store_true", help="Also print HTML output")
    args = parser.parse_args()

    verifier = NeuroSymbolicMathVerifier()

    if args.demo:
        print("\n🧪 Running CORRECT SOLUTION demo…")
        output = verifier.process(DEMO_CORRECT["problem"], DEMO_CORRECT["solution"])
        print_output(output, show_html=args.html)

    elif args.error_demo:
        print("\n⚠️  Running ERROR DETECTION demo…")
        output = verifier.process(DEMO_ERROR["problem"], DEMO_ERROR["solution"])
        print_output(output, show_html=args.html)

    elif args.complex_demo:
        print("\n🔬 Running COMPLEX PROBLEM demo…")
        output = verifier.process(DEMO_COMPLEX["problem"], DEMO_COMPLEX["solution"])
        print_output(output, show_html=args.html)

    elif args.problem and args.solution:
        output = verifier.process(args.problem, args.solution)
        print_output(output, show_html=args.html)

    else:
        # Interactive mode
        print("\n╔══════════════════════════════════════════════════════════╗")
        print("║   Neuro-Symbolic Adaptive Math Verifier (Interactive)   ║")
        print("╚══════════════════════════════════════════════════════════╝\n")
        print("Enter your problem and solution. Type 'quit' to exit.\n")

        while True:
            problem = input("📋 Problem (or 'demo' / 'quit'): ").strip()
            if problem.lower() == 'quit':
                sys.exit(0)
            if problem.lower() == 'demo':
                output = verifier.process(DEMO_CORRECT["problem"], DEMO_CORRECT["solution"])
                print_output(output)
                continue
            if not problem:
                continue

            print("📝 Solution (end with blank line):")
            lines = []
            while True:
                line = input()
                if line == '':
                    break
                lines.append(line)
            solution = '\n'.join(lines)

            if solution.strip():
                output = verifier.process(problem, solution)
                print_output(output)


if __name__ == "__main__":
    main()
