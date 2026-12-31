"""Lesson 10 - Evals: did my context change actually help?
======================================================

Trying one question and thinking "looks better" is a guess. An eval is a fixed
list of questions with known answers, scored the same way every time.

    test cases --> context A --> score 2/4
               --> context B --> score 4/4    <- keep B

This lesson: compare two contexts on the same four questions.

Picture:  diagrams/10_evals.svg
Run:  uv run python 10_evals.py
"""

from common import HF_TOKEN, chat, count_tokens, title

# Each case: a question and a word the right answer must contain.
CASES = [
    ("How many days do customers have for a refund?", "30"),
    ("Which email address handles support?", "help@shop.test"),
    ("What does express shipping cost?", "12"),
    ("Which country is not served?", "Norway"),
]

CONTEXTS = {
    "A (short)": "Customers have 30 days for a refund.\nThe support email address is help@shop.test.",
    "B (complete)": "Customers have 30 days for a refund.\nThe support email address is help@shop.test.\n"
                    "The express shipping cost is 12 euros.\nThe only country not served is Norway.",
}


def answer(context: str, question: str) -> str:
    if HF_TOKEN:
        system = f"Answer only from this text. If it is not there, say 'unknown'.\n\n{context}"
        messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
        return chat(messages, max_tokens=50)["text"]

    # Offline stand-in for the model: return the line sharing the most words with the question.
    question_words = set(question.lower().strip("?").split())
    return max(context.split("\n"), key=lambda line: len(question_words & set(line.lower().strip(".").split())))


title("Lesson 10 - Evals")

for name, context in CONTEXTS.items():
    print(f"context {name}, {count_tokens(context)} tokens")
    passed = 0
    for question, expected in CASES:
        ok = expected.lower() in answer(context, question).lower()
        passed += ok
        print("  ", "PASS" if ok else "FAIL", question)
    print(f"   score: {passed}/{len(CASES)}\n")

# Tips:
# - Start with 10-20 real questions. Every bug you find becomes a new case.
# - Change ONE thing at a time, or you will not know what helped.
# - Model answers vary: run each case several times before trusting a small difference.
# - When no exact word can be checked, let a second model grade the answer
#   ("LLM as judge"), and check some of its grades yourself.
# Next lesson: 11_retrieval.py
