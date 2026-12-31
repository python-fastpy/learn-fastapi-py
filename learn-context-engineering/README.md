# Learn Context Engineering (step by step, with Hugging Face)

Hands-on companion to the Hugging Face
[Context Course](https://huggingface.co/learn/context-course/unit0/introduction).
Each lesson is one short script. The explanation and diagram are in the
docstring at the top; comments explain each step.

| Script | Course unit | You learn |
|---|---|---|
| `00_hf_model_setup.py` | (prep) | **Start here.** Token, `InferenceClient`, roles, response, options, streaming, errors |
| `01_onboarding.py` | 0 Onboarding | Context window as a budget |
| `02_agent_skills.py` | 1 Agent Skills | Load knowledge only when needed |
| `03_mcp.py` | 2 MCP | Tools: list, call, return result |
| `03b_mcp_real.py` | 2 MCP | Real server: tool, resource, prompt |
| `04_plugins.py` | 3 Plugins | Bundle skills + MCP servers + commands |
| `05_subagents.py` | 4 Sub-agents | Separate context, fan-out, pipeline |
| `06_hooks.py` | 5 Hooks | Block, add context, log |
| `07_nano_harness.py` | 6 Bonus | The whole agent loop |
| `08_compaction.py` | (extra) | Shrink a conversation that is too long |
| `09_memory.py` | (extra) | Remember facts between sessions |
| `10_evals.py` | (extra) | Score a context change |
| `11_retrieval.py` | (extra) | Find the right pieces in many documents (RAG) |
| `12_prompt_caching.py` | (extra) | Order the prompt so text can be reused |
| `13_tool_design.py` | (extra) | Names, descriptions, results, errors |
| `14_context_failures.py` | (extra) | Clean up buried and conflicting text |
| `15_prompt_injection.py` | (extra) | Stop attacks hidden in outside text |

"Extra" lessons go beyond the Hugging Face course.

`common.py` has the shared `chat()` helper (the call from lesson 00).

## Run

```powershell
cd learn-fastapi-py\learn-context-engineering
uv sync
$env:HF_TOKEN = "hf_..."   # https://huggingface.co/settings/tokens (permission: Inference Providers)
uv run python 00_hf_model_setup.py
```

Lesson 00 needs a token. Lessons 01-15 also run without one (placeholder model answers).
Set `HF_MODEL` to use a different model; it must support tool calling for lessons 03, 07 and 13.
