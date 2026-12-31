"""Step 0 - Call a model on Hugging Face (beginner setup)
=======================================================

Every lesson sends text to a model and reads text back. This file shows
how, one small step at a time.

HOW A CALL WORKS

    your code  --(messages + token)-->  Hugging Face  -->  a model (Qwen, Llama, ...)
    your code  <--------(reply)--------  Hugging Face  <--  the model

You never download the model. Hugging Face runs it and sends back the reply.

SETUP (do once)

    1. Create an account:        https://huggingface.co/join
    2. Create a token:           https://huggingface.co/settings/tokens
       - type "Fine-grained"
       - permission "Make calls to Inference Providers"
       - copy it (starts with hf_). It is shown only once.
    3. Install the library:      uv sync
    4. Give the token to Python (PowerShell, this terminal only):
                                 $env:HF_TOKEN = "hf_xxxxxxxx"
       Never write the token inside your code or commit it to git.

Picture:  diagrams/00_hf_model_setup.svg
Run:  uv run python 00_hf_model_setup.py
"""

import os

token = os.environ.get("HF_TOKEN")
if not token:
    raise SystemExit("HF_TOKEN is not set. Follow SETUP in this file's docstring, then run again.")

from huggingface_hub import InferenceClient  # noqa: E402  (after the token check on purpose)
from huggingface_hub.errors import HfHubHTTPError  # noqa: E402

MODEL = os.environ.get("HF_MODEL", "Qwen/Qwen2.5-72B-Instruct")

# The client holds your token and knows where Hugging Face lives.
client = InferenceClient(token=token)


def ask(messages, **options):
    """Send a list of messages, get the full response object back."""
    return client.chat.completions.create(model=MODEL, messages=messages, **options)


# ---------------------------------------------------------------------------
# Step 1: the simplest call
# ---------------------------------------------------------------------------
# A message is a dict with a "role" (who is speaking) and "content" (the text).
response = ask([{"role": "user", "content": "Say hello in five words."}], max_tokens=30)
print("1. reply:", response.choices[0].message.content)

# ---------------------------------------------------------------------------
# Step 2: roles and memory
# ---------------------------------------------------------------------------
# system    = rules for the model ("answer briefly")
# user      = what the person says
# assistant = what the model said earlier
#
# The model remembers NOTHING between calls. "Memory" means you send the
# earlier messages again. That list of messages is the CONTEXT.
history = [
    {"role": "system", "content": "Answer in one short sentence."},
    {"role": "user", "content": "My name is Sam."},
    {"role": "assistant", "content": "Nice to meet you, Sam."},
    {"role": "user", "content": "What is my name?"},
]
print("2. with history:   ", ask(history, max_tokens=30).choices[0].message.content)
print("   without history:", ask(history[-1:], max_tokens=30).choices[0].message.content)

# ---------------------------------------------------------------------------
# Step 3: what is inside the response
# ---------------------------------------------------------------------------
response = ask([{"role": "user", "content": "Name three colors."}], max_tokens=40)
print("3. text:         ", response.choices[0].message.content)
print("   finish_reason:", response.choices[0].finish_reason)  # "stop" = finished, "length" = cut off
print("   tokens in/out:", response.usage.prompt_tokens, "/", response.usage.completion_tokens)

# ---------------------------------------------------------------------------
# Step 4: options that change the answer
# ---------------------------------------------------------------------------
# max_tokens   = the longest reply allowed (too small = the reply is cut off)
# temperature  = 0 gives the same answer each time, higher gives more variety
question = [{"role": "user", "content": "Describe the sea in one sentence."}]
cut = ask(question, max_tokens=6)
print("4. max_tokens=6:", cut.choices[0].message.content, f"(finish_reason={cut.choices[0].finish_reason})")
for temperature in (0, 1.2):
    answer = ask(question, max_tokens=30, temperature=temperature).choices[0].message.content
    print(f"   temperature={temperature}:", answer)

# ---------------------------------------------------------------------------
# Step 5: streaming (show words while they are being written)
# ---------------------------------------------------------------------------
print("5. streaming: ", end="")
for chunk in ask([{"role": "user", "content": "Count from 1 to 5."}], max_tokens=30, stream=True):
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()

# ---------------------------------------------------------------------------
# Step 6: errors you will see
# ---------------------------------------------------------------------------
# 401  wrong or missing token          -> create a new token
# 403  token lacks the permission      -> edit the token, tick "Inference Providers"
# 404  model name is wrong             -> copy the exact name from the model page
# 429  too many requests               -> wait a bit, or use a smaller model
try:
    client.chat.completions.create(
        model="no-such-org/no-such-model", messages=[{"role": "user", "content": "hi"}], max_tokens=5
    )
except HfHubHTTPError as error:
    print("6. wrong model name gives HTTP", error.response.status_code)

# ---------------------------------------------------------------------------
# What next
# ---------------------------------------------------------------------------
# Pick a model at https://huggingface.co/models (filter: Inference Providers).
# Small models (7-8B) are fast and cheap. Large ones (70B+) reason and use tools better.
# For Unit 2 onward the model must support "tools" (function calling).
# Next lesson: 01_onboarding.py
