"""Step 4 - Measure it (lesson 10). Run this after every change.

Two scores, so you know WHAT to fix:
    search   was the right file found?    low -> fix search.py
    answer   is the expected word there?  low -> fix the RULES or the model

Run:  uv run python evals.py
"""

from answer import HF_TOKEN, ask
from search import search

# (question, right file, word the answer must contain). None, None = not in the docs.
CASES = [
    ("How much does express shipping cost?", "shipping.md", "12"),
    ("How long do I have to ask for a refund?", "refunds.md", "30"),
    ("Who won the world cup?", None, None),
    # TODO: write 7 more. Ideas:
    #   - different words than the document ("money back" instead of "refund")
    #   - a question that needs two files
    #   - a question that sounds right but is not in the docs ("Do you ship to Japan?")
]


def main():
    search_ok = answer_ok = 0
    for question, file, expected in CASES:
        found_files = {source for source, _ in search(question)}
        result = ask(question)

        if file is None:
            good_search = True  # finding extra text is fine if the model then says "not found"
            good_answer = not result.found
        else:
            good_search = file in found_files
            good_answer = expected.lower() in result.answer.lower()

        search_ok += good_search
        answer_ok += good_answer
        print(f"search {'ok  ' if good_search else 'FAIL'}  answer {'ok  ' if good_answer else 'FAIL'}  {question}")

    print(f"\nsearch {search_ok}/{len(CASES)}   answer {answer_ok}/{len(CASES)}")
    if not HF_TOKEN:
        print("OFFLINE: no model was used. Set HF_TOKEN for real answer scores.")


if __name__ == "__main__":
    main()
