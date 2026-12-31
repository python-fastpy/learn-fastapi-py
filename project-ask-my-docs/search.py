"""Step 1 - Find the chunks that match a question (lesson 11)."""

import math
import re
from pathlib import Path

DOCS = Path(__file__).parent / "docs"

# Very common words say nothing about the topic, so ignore them.
STOPWORDS = set("a an and are can do does for from how i in is it my of on or the to what when where which with you your".split())


def words(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower())) - STOPWORDS


def load_chunks(folder: Path = DOCS) -> list[tuple[str, str]]:
    """Return (file name, paragraph) for every paragraph in every .md file."""
    return [
        (file.name, part.strip())
        for file in sorted(folder.glob("*.md"))
        for part in file.read_text(encoding="utf-8").split("\n\n")
        if part.strip()
    ]


CHUNKS = load_chunks()  # read once at startup; restart the app after changing docs/


def score(question: str, text: str) -> float:
    """Add up the shared words. Rare words count more than common ones."""
    total = 0.0
    for word in words(question) & words(text):
        chunks_with_word = sum(word in words(chunk) for _, chunk in CHUNKS)
        total += math.log(1 + len(CHUNKS) / chunks_with_word)
    return total


def search(question: str, top: int = 3) -> list[tuple[str, str]]:
    """Return the best chunks, or an empty list if nothing matches."""
    matches = [chunk for chunk in CHUNKS if score(question, chunk[1]) > 0]
    return sorted(matches, key=lambda chunk: score(question, chunk[1]), reverse=True)[:top]
