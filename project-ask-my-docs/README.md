# Ask my docs

Practice project for [learn-context-engineering](../learn-context-engineering/README.md):
ask a question about the files in `docs/`, get a JSON answer with its sources.

```
question -> search.py (best 3 chunks) -> answer.py (model + JSON check) -> main.py (/ask)
```

| File | What it does |
|---|---|
| `search.py` | Finds matching paragraphs in `docs/` |
| `answer.py` | Asks the model, checks the JSON, retries once |
| `main.py` | The FastAPI endpoint and error handling |
| `evals.py` | Scores search and answers on fixed questions |
| `test_app.py` | Tests with a fake model |

## Run

```powershell
cd learn-fastapi-py\project-ask-my-docs
uv sync
$env:HF_TOKEN = "hf_..."          # optional: without it you get the best paragraph, not a model answer
uv run pytest
uv run python evals.py
uv run uvicorn main:app --reload  # then open http://127.0.0.1:8000/docs
```

With a token, the question and the matching paragraphs are sent to Hugging Face
and the provider running the model. Do not put confidential documents in `docs/`
unless that is allowed.

## Your tasks, in order

Run `evals.py` before and after each one.

1. Write 7 more questions in `evals.py`. Some should fail. That is the point.
2. Replace the files in `docs/` with your own, and update the questions.
3. Fix what fails. "Money back" does not find "refund": add embeddings to `search.py`.
4. Log each question, the chunks found and the time taken (tracing).
5. Add follow-up questions: keep the conversation (lesson 09), then shorten it (lesson 08).
