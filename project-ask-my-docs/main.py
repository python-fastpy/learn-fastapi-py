"""Step 3 - Serve it with FastAPI.

Run:   uv run uvicorn main:app --reload
Open:  http://127.0.0.1:8000/docs   (try /ask in the browser)
"""

import logging

import httpx
from fastapi import FastAPI, HTTPException
from huggingface_hub.errors import HfHubHTTPError, InferenceTimeoutError
from pydantic import BaseModel, Field

from answer import Answer, BadModelReply, ask

app = FastAPI(title="Ask my docs")
log = logging.getLogger("uvicorn.error")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)  # anything else gets a 422 error


@app.post("/ask")
def ask_endpoint(body: Question) -> Answer:
    # Plain "def" (not async): FastAPI runs it in a thread, so a slow model
    # call does not stop other requests.
    try:
        return ask(body.question)
    except (HfHubHTTPError, InferenceTimeoutError, httpx.HTTPError, BadModelReply) as error:
        log.error("model call failed: %s", error)  # details for you, not for the caller
        raise HTTPException(502, "The model is not available right now. Try again.")
