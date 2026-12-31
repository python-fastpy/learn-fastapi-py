# How LLMs work: one picture per concept

Read them in order. The bar at the top of each picture shows which part of the path it explains.
In pictures 1 to 20, the real numbers come from one small model,
[SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct).
Examples marked TOY use small made-up numbers that you can calculate by hand.

## Start

| # | Picture | Question it answers |
|---|---|---|
| 1 | [What is an LLM?](01_what_is_an_llm.svg) | What does it do, and what is it not? |

## Input: from text to numbers

| # | Picture | Question it answers |
|---|---|---|
| 2 | [How the model gets your input](02_input_messages_to_text.svg) | What does the model really receive? |
| 3 | [The tokenizer](03_tokenizer.svg) | How does text become numbers? |
| 4 | [How the tokenizer learned its tokens](04_tokenizer_training.svg) | Where does the list of tokens come from? |
| 5 | [Embeddings](05_embeddings.svg) | How do numbers get a meaning? |
| 6 | [Word order](06_position.svg) | How does the model know the order? |

## Inside the model

| # | Picture | Question it answers |
|---|---|---|
| 7 | [Attention](07_attention.svg) | How do words share information? |
| 8 | [Attention heads](08_attention_heads.svg) | Why several at once, and why only look back? |
| 9 | [Feed-forward](09_feed_forward.svg) | What happens to each token alone? |
| 10 | [Layers](10_layers.svg) | How does the meaning grow? |

## Output: from numbers to an answer

| # | Picture | Question it answers |
|---|---|---|
| 11 | [Scores (logits)](11_scores_logits.svg) | How well does each next token fit? |
| 12 | [Softmax](12_softmax.svg) | How do scores become percentages? |
| 13 | [Picking a token](13_picking_a_token.svg) | What do temperature, top_k and top_p do? |
| 14 | [The loop](14_generation_loop.svg) | How does one token become a full answer? |
| 15 | [KV cache](15_kv_cache.svg) | Why is it fast after the first word? |
| 16 | [Context window](16_context_window.svg) | How much can the model see? |

## How models are made, and where they fail

| # | Picture | Question it answers |
|---|---|---|
| 17 | [Training](17_training.svg) | How did it learn? |
| 18 | [Fine-tuning](18_fine_tuning.svg) | How does it become an assistant? |
| 19 | [Model size](19_model_size.svg) | What does 7B mean, and how much memory is that? |
| 20 | [Why LLMs make mistakes](20_why_llms_make_mistakes.svg) | Why does it invent things, and what helps? |

## Beyond the basics

| # | Picture | Question it answers |
|---|---|---|
| 21 | [Reasoning models](21_reasoning_models.svg) | What does "thinking" mean, and what does it cost? |
| 22 | [Tool calling](22_tool_calling.svg) | How can a text model search or run code? |
| 23 | [RAG and embedding search](23_rag_embedding_search.svg) | How do my own documents get into the answer? |
| 24 | [Images and audio](24_images_and_audio.svg) | How does a model read a picture? |
| 25 | [Mixture of experts](25_mixture_of_experts.svg) | How can a huge model still be fast? |

Pictures 21 to 25 use other small or well-known models for their real examples. Each one is named in its picture.
