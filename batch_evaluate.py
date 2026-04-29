"""
batch_evaluate.py
Run the evaluator against a set of sample prompts and save results to JSON.
"""

import json
import os
from agent import evaluate_prompt

SAMPLE_PROMPTS = [
    {
        "id": 1,
        "label": "Vague / Minimal",
        "prompt": "Write something about dogs."
    },
    {
        "id": 2,
        "label": "Basic question",
        "prompt": "Explain machine learning."
    },
    {
        "id": 3,
        "label": "Moderate clarity, no persona",
        "prompt": (
            "Write a blog post about the benefits of remote work. "
            "It should be around 500 words and suitable for a general audience."
        )
    },
    {
        "id": 4,
        "label": "Good context, missing persona & format",
        "prompt": (
            "I'm building a SaaS product for small businesses. "
            "Help me write an email to potential customers explaining our pricing tiers: "
            "Free ($0), Starter ($29/month), and Pro ($99/month). "
            "The audience is non-technical founders."
        )
    },
    {
        "id": 5,
        "label": "Strong on most criteria",
        "prompt": (
            "Act as a senior Python developer. "
            "Review the following Python function for performance issues and PEP 8 compliance. "
            "Provide feedback as a numbered list. "
            "For each issue, include: the line number, the problem, and a corrected code snippet. "
            "Assume the reader is an intermediate developer."
        )
    },
    {
        "id": 6,
        "label": "Near-perfect prompt",
        "prompt": (
            "You are an experienced UX writer with 10 years of experience at top tech companies. "
            "I am redesigning the onboarding flow for a B2B project management tool aimed at "
            "teams of 5–50 people in the tech industry. "
            "Write 5 microcopy variants for the empty-state screen that appears when a user "
            "creates their first project board. "
            "Each variant should be under 20 words, use an encouraging tone, and include a "
            "clear call-to-action. Format the output as a numbered list with a brief rationale "
            "after each variant."
        )
    },
    {
        "id": 7,
        "label": "Technical but missing context",
        "prompt": (
            "Write a SQL query to find the top 10 customers by total revenue, "
            "grouped by region, for the last 12 months."
        )
    },
    {
        "id": 8,
        "label": "Creative with persona, vague output",
        "prompt": (
            "Act as a creative director at a branding agency. "
            "Come up with a brand name and slogan for a new eco-friendly coffee brand "
            "targeting millennials in urban areas."
        )
    },
    {
        "id": 9,
        "label": "Educational, well-structured",
        "prompt": (
            "You are an expert data science tutor. "
            "Explain the difference between L1 and L2 regularization to a student who "
            "understands basic linear regression but is new to machine learning. "
            "Use an analogy, then follow up with the mathematical definition. "
            "Keep the explanation under 300 words and use plain English where possible."
        )
    },
    {
        "id": 10,
        "label": "Fully specified prompt",
        "prompt": (
            "Act as a seasoned product manager with experience launching mobile apps. "
            "I am preparing a PRD (Product Requirements Document) for a new feature: "
            "an AI-powered meeting summariser integrated into our Slack workspace. "
            "Our users are knowledge workers at mid-size companies (200–1000 employees). "
            "Write the 'Problem Statement' and 'Success Metrics' sections of the PRD. "
            "Use the following format:\n"
            "- Problem Statement: 2–3 paragraphs\n"
            "- Success Metrics: a table with columns 'Metric', 'Definition', and 'Target'\n"
            "Tone: professional, concise, data-driven."
        )
    },
]


def main():
    results = []
    print(f"Evaluating {len(SAMPLE_PROMPTS)} prompts...\n")

    for item in SAMPLE_PROMPTS:
        print(f"[{item['id']}/10] {item['label']}")
        result = evaluate_prompt(item["prompt"], verbose=True)
        results.append({
            "id": item["id"],
            "label": item["label"],
            "prompt": item["prompt"],
            "evaluation": result,
        })

    output_path = "sample_results.json"
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n✅  All results saved to {output_path}")

    # Summary table
    print("\n" + "═" * 55)
    print("  SUMMARY")
    print("═" * 55)
    print(f"  {'#':<4} {'Label':<35} {'Score':>6}")
    print("─" * 55)
    for r in results:
        score = r["evaluation"]["final_score"]
        print(f"  {r['id']:<4} {r['label']:<35} {score:>5.1f}/10")
    print("═" * 55)


if __name__ == "__main__":
    main()
