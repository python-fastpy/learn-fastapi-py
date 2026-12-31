"""Lesson 11 - Retrieval (RAG): find the right pieces in many documents
===================================================================

You cannot put 10,000 documents in the context. So search first, then send
only the best pieces:

    documents --> split into CHUNKS --> SCORE against the question --> top 2 --> model

Two ways to score:

    keyword      matches exact words; good for names, codes, error messages
    embeddings   matches meaning ("car" finds "vehicle"); needs an embedding model

Many real systems use both, then a RERANKER model re-sorts the best results.
This lesson uses keywords, because you can see exactly how the score is made.

Picture:  diagrams/11_retrieval.svg
Run:  uv run python 11_retrieval.py
"""

import math

from common import chat, count_tokens, title

DOCUMENTS = {
    "refunds.md": "Customers can ask for a refund within 30 days.\n\nThe refund is paid to the original card.",
    "shipping.md": "Standard shipping takes 5 days.\n\nExpress shipping takes 1 day and costs 12 euros.",
    "account.md": "Reset the password from the login page.\n\nThe account is locked after 5 wrong passwords.",
}


def words(text: str) -> set:
    return {word.strip("?.,").lower() for word in text.split()}


# Step 1: split each document into chunks (here: paragraphs), and remember the source.
chunks = [(name, part) for name, text in DOCUMENTS.items() for part in text.split("\n\n")]


# Step 2: score. A rare word ("express") says more than a common one ("the").
def score(question: str, chunk: str) -> float:
    total = 0.0
    for word in words(question) & words(chunk):
        chunks_with_word = sum(word in words(text) for _, text in chunks)
        total += math.log(len(chunks) / chunks_with_word)
    return total


def search(question: str, top: int = 2):
    return sorted(chunks, key=lambda chunk: score(question, chunk[1]), reverse=True)[:top]


title("Lesson 11 - Retrieval")

question = "How much does express shipping cost?"
results = search(question)
for source, text in results:
    print(f"{score(question, text):.2f}  {source}: {text}")

# Step 3: send only those chunks, with their source, and allow "I don't know".
context = "\n".join(f"[{source}] {text}" for source, text in results)
prompt = f"Answer from the text below and name the source. If it is not there, say so.\n\n{context}\n\nQuestion: {question}"
print(f"\nsent {count_tokens(context)} of {count_tokens(' '.join(DOCUMENTS.values()))} tokens")
print("answer:", chat([{"role": "user", "content": prompt}])["text"])

# Wrong answer? Look at the chunks first:
# - right chunk missing  -> fix the search (chunk size, embeddings, more results)
# - right chunk present  -> fix the prompt or the model
# Next lesson: 12_prompt_caching.py
