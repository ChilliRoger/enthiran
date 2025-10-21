# backend/hinting.py
import re

def to_hint_mode(text: str, max_lines=20) -> str:
    """
    Convert a model-generated answer to a hint-style answer:
    - If it looks like code, remove full code and provide high-level steps and small pseudocode snippets.
    - If it's prose, shorten and convert into numbered steps.
    """
    # Very simple heuristics:
    # If there are multiple lines and many common code tokens, treat as code-like.
    code_tokens = ['def ', 'class ', '{', '}', ';', 'import ', '#include', 'printf', 'System.out', 'console.log']
    is_code_like = any(tok in text for tok in code_tokens) or text.count('\n') > 3

    if is_code_like:
        # Extract keywords and produce step-by-step hint
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()][:max_lines]
        # Create hint steps from structure
        steps = []
        steps.append("I can't provide the full solution directly. Here are step-by-step hints to implement it:")
        steps.append("")
        steps.append("1) Understand inputs and outputs — what are the function parameters and expected result?")
        steps.append("2) Break the task into smaller subtasks / helper functions.")
        steps.append("3) For each subtask, think of the algorithm (e.g., sorting, searching, recursion, loops).")
        steps.append("4) Sketch a small pseudocode for each helper (2-6 lines).")
        steps.append("5) Combine helpers and test with small inputs.")
        steps.append("")
        steps.append("Example pseudocode (very small):")
        steps.append("- function main(input):")
        steps.append("    - parse input")
        steps.append("    - result = helper(input)")
        steps.append("    - print(result)")
        steps.append("")
        steps.append("If you want, paste your attempted code and I can point out exactly what to fix (and why).")
        return '\n'.join(steps)

    # If not code-like, convert to short numbered explanation
    # Split into sentences and keep 4 main ones
    sentences = re.split(r'(?<=[.!?]) +', text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]
    if not sentences:
        return "I couldn't generate a helpful hint. Try rephrasing your question or ask for a high-level approach."
    steps = ["Here's a concise, step-by-step hint:"] 
    for i, s in enumerate(sentences[:4], start=1):
        steps.append(f"{i}. {s}")
    steps.append("\nIf you'd like more detail on any step, ask for it.")
    return '\n'.join(steps)
