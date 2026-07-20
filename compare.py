"""
Cohere vs Gemini — Reasoning Puzzle Showdown
==============================================

Sends the SAME logical reasoning question to THREE Cohere Command models
(general-purpose, dedicated-reasoning, and the newest flagship) plus
Google's Gemini model, then checks all answers against the known correct
answer.

SETUP (one-time):
    pip install cohere google-genai --break-system-packages

    export COHERE_API_KEY="your-cohere-trial-key"
    export GEMINI_API_KEY="your-gemini-key"

RUN:
    python compare.py
"""

import os
import sys
import time

import cohere
from google import genai


# 1. The puzzle

PUZZLE = """A, B, C, D, E, F, G and H are eight friends travelling in three different
cars, viz, X, Y and Z, with at least two in one car to three different
places, viz, Delhi, Chandigarh and Agra. There is at least one female member
in each car. D is travelling with G to Delhi but not in car Y. A is
travelling with only H in car Z but not to Chandigarh. C is not travelling
with either D or E. F and D are studying in the same only girls' college.
H, B and G are studying in the same only boys' college.

Question 23: Which of the following represents the group of females?
(a) F, C, A
(b) F, G, A
(c) D, C, A
(d) data inadequate
(e) None of these
"""

CORRECT_ANSWER = "d" 

PROMPT = (
    PUZZLE
    + "\n\nSolve this step by step. Work through every constraint explicitly, "
    "show your deduction chain, and end your response with a final line in "
    "exactly this format:\nFINAL ANSWER: <letter>"
)


# 2. Model callers

# Cohere models to compare, current as of mid-2026:
COHERE_MODELS = {
    "Cohere — Command A (general)": "command-a-03-2025",
    "Cohere — Command A Reasoning": "command-a-reasoning-08-2025",  # built specifically for reasoning
    "Cohere — Command A+ (flagship)": "command-a-plus-05-2026",
}


def ask_cohere(prompt: str, model_id: str) -> str:
    co = cohere.ClientV2(api_key=os.environ["COHERE_API_KEY"])
    response = co.chat(
        model=model_id,
        messages=[{"role": "user", "content": prompt}],
    )
    for item in response.message.content:
        if item.type == "text":
            return item.text
    raise ValueError(f"No text content block in response: {response.message.content}")


def ask_gemini(prompt: str) -> str:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
    )
    return response.text


# 3. Helpers

def extract_final_answer(text: str) -> str:
    """Pull the letter after 'FINAL ANSWER:' — falls back to '?' if not found."""
    marker = "FINAL ANSWER:"
    if marker in text.upper():
        idx = text.upper().rfind(marker)
        tail = text[idx + len(marker):].strip()
        for ch in tail:
            if ch.isalpha():
                return ch.lower()
    return "?"


def run_model(name: str, fn) -> dict:
    print(f"\n{'=' * 60}\n{name}\n{'=' * 60}")
    start = time.time()
    try:
        text = fn(PROMPT)
    except Exception as e:
        print(f"[ERROR calling {name}]: {e}")
        return {"name": name, "text": "", "answer": "?", "correct": False, "elapsed": 0}
    elapsed = time.time() - start
    print(text)
    answer = extract_final_answer(text)
    correct = answer == CORRECT_ANSWER
    print(f"\n--- {name} final answer: {answer.upper()} "
          f"({'CORRECT' if correct else 'INCORRECT'}) | {elapsed:.1f}s ---")
    return {"name": name, "text": text, "answer": answer, "correct": correct, "elapsed": elapsed}


# 4. Run comparison

def main():
    missing = [k for k in ("COHERE_API_KEY", "GEMINI_API_KEY") if k not in os.environ]
    if missing:
        print(f"Missing environment variables: {', '.join(missing)}")
        print("Set them first, e.g.:\n  export COHERE_API_KEY=...\n  export GEMINI_API_KEY=...")
        sys.exit(1)

    print(f"Correct answer is: {CORRECT_ANSWER.upper()} (data inadequate)\n")

    results = []
    for name, model_id in COHERE_MODELS.items():
        results.append(run_model(name, lambda p, m=model_id: ask_cohere(p, m)))
    results.append(run_model("Gemini — 3.5 Flash", ask_gemini))

    print(f"\n{'=' * 60}\nSUMMARY\n{'=' * 60}")
    for r in results:
        status = "CORRECT" if r["correct"] else "INCORRECT"
        print(f"{r['name']:<35} -> {r['answer'].upper()}  [{status}]  ({r['elapsed']:.1f}s)")


if __name__ == "__main__":
    main()
