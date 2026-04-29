"""
Prompt Quality Evaluator Agent
Uses LangChain + OpenAI to score prompts across 5 quality criteria.
"""

import os
import json
import argparse
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List


# ── Output Schema ─────────────────────────────────────────────────────────────

class CriteriaScores(BaseModel):
    clarity: float = Field(description="Clarity score 0-10")
    speciality_details: float = Field(description="Speciality/Details score 0-10")
    context: float = Field(description="Context score 0-10")
    output_format_constraints: float = Field(description="Output format & Constraints score 0-10")
    persona_defined: float = Field(description="Persona defined score 0-10")


class EvaluationResult(BaseModel):
    criteria_scores: CriteriaScores
    final_score: float = Field(description="Average of all five criteria scores")
    explanation: str = Field(description="Short explanation of the overall quality")
    suggestions: List[str] = Field(description="2-3 suggestions to improve the prompt")


# ── System Prompt ──────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert prompt engineer and evaluator. Your job is to assess the quality of a given prompt based on five criteria, score it, and suggest improvements.

Evaluate the prompt on these five criteria (each scored 0–10):

1. **Clarity (0–10)**: Is the prompt easy to understand? Does it have a clear goal or question?
2. **Speciality/Details (0–10)**: Does it provide sufficient detail, specific requirements, or constraints?
3. **Context (0–10)**: Does it include background information, mention the target audience, or describe the use case?
4. **Output Format & Constraints (0–10)**: Does it specify the expected output format, tone, length, or style?
5. **Persona Defined (0–10)**: Does it assign a specific role or persona to the AI (e.g., "Act as a...")?

Scoring guide:
- 0–2: Completely missing or extremely poor
- 3–4: Minimal or vague presence
- 5–6: Somewhat present but could be stronger
- 7–8: Good, clear presence with minor gaps
- 9–10: Excellent, fully defined

Return ONLY a valid JSON object matching this exact schema — no extra text:

{{
  "criteria_scores": {{
    "clarity": <float 0-10>,
    "speciality_details": <float 0-10>,
    "context": <float 0-10>,
    "output_format_constraints": <float 0-10>,
    "persona_defined": <float 0-10>
  }},
  "final_score": <float: average of the five scores>,
  "explanation": "<2–3 sentence summary of the prompt's overall quality>",
  "suggestions": [
    "<suggestion 1>",
    "<suggestion 2>",
    "<suggestion 3>"
  ]
}}"""

USER_TEMPLATE = """Please evaluate this prompt:

\"\"\"
{user_prompt}
\"\"\""""


# ── Agent ──────────────────────────────────────────────────────────────────────

def build_agent():
    """Build and return the LangChain evaluation chain."""
    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0,
        openai_api_key=os.environ.get("OPENAI_API_KEY"),
    )

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", USER_TEMPLATE),
    ])

    parser = JsonOutputParser(pydantic_object=EvaluationResult)

    chain = prompt_template | llm | parser
    return chain


def evaluate_prompt(user_prompt: str, verbose: bool = True) -> dict:
    """
    Evaluate a prompt and return the structured result.

    Args:
        user_prompt: The prompt text to evaluate.
        verbose: If True, print a formatted report to stdout.

    Returns:
        dict with keys: criteria_scores, final_score, explanation, suggestions
    """
    chain = build_agent()
    result = chain.invoke({"user_prompt": user_prompt})

    # Recalculate final_score to guarantee accuracy
    scores = result["criteria_scores"]
    values = [
        scores["clarity"],
        scores["speciality_details"],
        scores["context"],
        scores["output_format_constraints"],
        scores["persona_defined"],
    ]
    result["final_score"] = round(sum(values) / len(values), 2)

    if verbose:
        _print_report(user_prompt, result)

    return result


def _print_report(user_prompt: str, result: dict) -> None:
    """Print a formatted evaluation report."""
    scores = result["criteria_scores"]
    bar_width = 20

    def bar(score):
        filled = int(round(score / 10 * bar_width))
        return "█" * filled + "░" * (bar_width - filled)

    def color(score):
        if score >= 8:
            return "\033[92m"   # green
        elif score >= 5:
            return "\033[93m"   # yellow
        else:
            return "\033[91m"   # red
    reset = "\033[0m"

    print("\n" + "═" * 60)
    print("  🔍  PROMPT QUALITY EVALUATION")
    print("═" * 60)
    print(f"\nPrompt: \"{user_prompt[:80]}{'...' if len(user_prompt) > 80 else ''}\"\n")
    print("─" * 60)
    print("  CRITERIA SCORES")
    print("─" * 60)

    criteria = [
        ("Clarity",                   scores["clarity"]),
        ("Speciality / Details",      scores["speciality_details"]),
        ("Context",                   scores["context"]),
        ("Output Format & Constraints", scores["output_format_constraints"]),
        ("Persona Defined",           scores["persona_defined"]),
    ]

    for name, score in criteria:
        c = color(score)
        print(f"  {name:<30} {c}{bar(score)} {score:4.1f}/10{reset}")

    print("─" * 60)
    final = result["final_score"]
    c = color(final)
    print(f"  {'FINAL SCORE':<30} {c}{bar(final)} {final:4.1f}/10{reset}")
    print("═" * 60)

    print(f"\n📋 EXPLANATION\n  {result['explanation']}\n")

    print("💡 SUGGESTIONS TO IMPROVE")
    for i, suggestion in enumerate(result["suggestions"], 1):
        print(f"  {i}. {suggestion}")
    print()


# ── CLI ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Evaluate prompt quality using a LangChain agent."
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        help="The prompt text to evaluate (wrap in quotes).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output raw JSON instead of the formatted report.",
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to a .txt file containing the prompt.",
    )
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r") as f:
            prompt_text = f.read().strip()
    elif args.prompt:
        prompt_text = args.prompt
    else:
        print("Enter the prompt to evaluate (press Enter twice when done):")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        prompt_text = "\n".join(lines)

    result = evaluate_prompt(prompt_text, verbose=not args.json)

    if args.json:
        print(json.dumps(result, indent=2))
