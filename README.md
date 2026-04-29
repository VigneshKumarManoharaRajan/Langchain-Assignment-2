# 🔍 Prompt Quality Evaluator Agent

A LangChain agent powered by OpenAI GPT-4o that evaluates the quality of any AI prompt across five structured criteria, returns a score out of 10, and provides actionable improvement suggestions.

---

## 🚀 What It Does

**Input:** Any text prompt you want to evaluate  
**Output:**
- **Final score** (0–10) — the average of all five criteria
- **Per-criteria scores** (0–10 each)
- **Short explanation** of the prompt's overall quality
- **2–3 concrete suggestions** to improve the prompt

---

## 📊 Evaluation Criteria

| # | Criterion | What It Checks |
|---|-----------|---------------|
| 1 | **Clarity** | Is the prompt easy to understand with a clear goal? |
| 2 | **Speciality / Details** | Does it include sufficient specifics and requirements? |
| 3 | **Context** | Is background, audience, or use-case mentioned? |
| 4 | **Output Format & Constraints** | Is the expected format, tone, or length specified? |
| 5 | **Persona Defined** | Does it assign a specific role to the AI? |

**Final Score** = average of the five criteria scores.

---

## 🗂️ Project Structure

```
prompt-evaluator/
├── agent.py            # Core LangChain agent & CLI entry point
├── batch_evaluate.py   # Runs all 10 sample prompts and saves results
├── sample_results.json # Pre-generated evaluation results for 10 prompts
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/prompt-evaluator.git
cd prompt-evaluator
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your OpenAI API key

```bash
cp .env.example .env
```

Open `.env` and replace `your_openai_api_key_here` with your key from [platform.openai.com](https://platform.openai.com).

Then load the variable in your shell:

```bash
export OPENAI_API_KEY=$(grep OPENAI_API_KEY .env | cut -d= -f2)
# Windows PowerShell:
# $env:OPENAI_API_KEY = "your_key_here"
```

---

## 🛠️ Usage

### Option A — Interactive CLI (type or paste a prompt)

```bash
python agent.py
```

You will be prompted to paste your text; press **Enter twice** to submit.

### Option B — Inline prompt argument

```bash
python agent.py "Explain machine learning to a 10-year-old in under 100 words."
```

### Option C — From a text file

```bash
python agent.py --file my_prompt.txt
```

### Option D — Raw JSON output (for scripting / pipelines)

```bash
python agent.py "Your prompt here" --json
```

### Option E — Batch evaluation of all 10 sample prompts

```bash
python batch_evaluate.py
```

Results are saved to `sample_results.json` and a summary table is printed.

---

## 📋 Sample Output

```
════════════════════════════════════════════════════════════
  🔍  PROMPT QUALITY EVALUATION
════════════════════════════════════════════════════════════

Prompt: "Act as a senior Python developer. Review the following Python..."

────────────────────────────────────────────────────────────
  CRITERIA SCORES
────────────────────────────────────────────────────────────
  Clarity                        ████████████████░░░░  9.0/10
  Speciality / Details           ████████████████░░░░  8.0/10
  Context                        ██████████████░░░░░░  7.0/10
  Output Format & Constraints    ████████████████████  9.0/10
  Persona Defined                ████████████████████  9.0/10
────────────────────────────────────────────────────────────
  FINAL SCORE                    ████████████████░░░░  8.4/10
════════════════════════════════════════════════════════════

📋 EXPLANATION
  This is a well-constructed prompt with a clear persona ...

💡 SUGGESTIONS TO IMPROVE
  1. Include the actual Python function to review ...
  2. Add project context: e.g., 'This function is part of a data pipeline ...'
  3. Clarify priority: e.g., 'Prioritise performance issues over style ...'
```

---

## 📊 Sample Prompts & Scores

The following 10 prompts span a range of quality levels. Full evaluations are in [`sample_results.json`](./sample_results.json).

| # | Label | Prompt (truncated) | Final Score |
|---|-------|--------------------|:-----------:|
| 1 | Vague / Minimal | "Write something about dogs." | 1.2 / 10 |
| 2 | Basic question | "Explain machine learning." | 1.8 / 10 |
| 3 | Moderate clarity, no persona | "Write a blog post about the benefits of remote work..." | 4.4 / 10 |
| 4 | Good context, missing persona & format | "I'm building a SaaS product for small businesses. Help me write an email..." | 5.8 / 10 |
| 5 | Strong on most criteria | "Act as a senior Python developer. Review the following Python function..." | 8.4 / 10 |
| 6 | Near-perfect prompt | "You are an experienced UX writer with 10 years of experience..." | 9.6 / 10 |
| 7 | Technical but missing context | "Write a SQL query to find the top 10 customers by total revenue..." | 4.2 / 10 |
| 8 | Creative with persona, vague output | "Act as a creative director at a branding agency..." | 6.2 / 10 |
| 9 | Educational, well-structured | "You are an expert data science tutor. Explain the difference between L1 and L2..." | 8.8 / 10 |
| 10 | Fully specified prompt | "Act as a seasoned product manager with experience launching mobile apps..." | 9.8 / 10 |

### Score Distribution

```
9–10  ██████  (prompts 6, 10)         — Excellent
7–9   ████    (prompts 5, 9)           — Good
5–7   ████    (prompts 4, 8)           — Average
3–5   ████    (prompts 3, 7)           — Below average
0–3   ████    (prompts 1, 2)           — Poor
```

---

## 🧠 How It Works

```
User Prompt
     │
     ▼
ChatPromptTemplate
(System: scoring rubric + JSON schema)
     │
     ▼
ChatOpenAI (gpt-4o, temp=0)
     │
     ▼
JsonOutputParser → EvaluationResult (Pydantic)
     │
     ▼
Final score recalculated (guaranteed accuracy)
     │
     ▼
Formatted report printed to stdout
```

The agent uses:
- **`langchain-openai`** — GPT-4o as the LLM backbone
- **`JsonOutputParser`** — forces structured JSON output
- **`Pydantic`** — validates the schema of every evaluation
- **Temperature = 0** — ensures deterministic, consistent scoring

---

## 🔧 Customisation

- **Change the model**: Edit `model=` in `build_agent()` inside `agent.py`
- **Adjust the rubric**: Modify `SYSTEM_PROMPT` to change scoring guidance
- **Add criteria**: Extend `CriteriaScores` and update the system prompt
- **Use as a library**: Import `evaluate_prompt()` into your own code:

```python
from agent import evaluate_prompt

result = evaluate_prompt("Your prompt here", verbose=False)
print(result["final_score"])
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `langchain` | Agent orchestration |
| `langchain-openai` | OpenAI GPT integration |
| `langchain-core` | Prompts, parsers |
| `openai` | OpenAI SDK |
| `pydantic` | Output schema validation |
| `python-dotenv` | `.env` key loading |

---

## 📄 License

MIT — free to use and modify.
