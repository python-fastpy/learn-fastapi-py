# How an LLM works, step by step

> **Prefer pictures?** [All the steps in one detailed picture](llm_steps_in_detail.svg) (open it in a browser).

This guide follows **one question** through a language model, from the text you type
to the answer you read. Each step has the idea, a diagram, and the real input and output.

> **The question:** `What is the capital of France?`
> **The answer:** `The capital of France is Paris.`

The numbers come from running [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct),
a small open model on Hugging Face. Large models such as GPT, Claude and Llama are much
bigger and differ in details, but the main steps are the same. Examples marked **toy** use
made-up numbers that are small enough to check by hand.

## Contents

1. [The big idea](#1-the-big-idea)
2. [The complete flow](#2-the-complete-flow)
3. [Step 1: Chat template](#3-step-1-chat-template)
4. [Step 2: Tokens](#4-step-2-tokens)
5. [Step 3: Embeddings](#5-step-3-embeddings)
6. [Step 4: Transformer layers](#6-step-4-transformer-layers)
7. [Step 5: Scores (logits)](#7-step-5-scores-logits)
8. [Step 6: Probabilities (softmax)](#8-step-6-probabilities-softmax)
9. [Step 7: Pick one token](#9-step-7-pick-one-token)
10. [Step 8: Loop until done](#10-step-8-loop-until-done)
11. [How the model learned this](#11-how-the-model-learned-this)
12. [What this explains](#12-what-this-explains)
13. [Check yourself](#13-check-yourself)
14. [References](#14-references)

---

## 1. The big idea

**An LLM does one thing: given some text, it gives every possible next piece of text a probability.**

```
 INPUT                              OUTPUT
 "The capital of France is"  ──▶    " Paris"    46.9%
                                    " the"      26.6%
                                    " located"   8.3%
                                    " called"    1.8%
                                    ... and 49,148 more, all with small chances
```

To write a full answer, the program picks one piece, adds it to the text, and asks again.
Chat, code and tool calls are all made by repeating this.

**Three words to know**

| Word | Meaning | In our model |
|---|---|---|
| **Token** | A piece of text: a word, part of a word, or a symbol | 49,152 possible tokens |
| **Vector** | A list of numbers that represents a token | 576 numbers per token |
| **Parameters** (weights) | The numbers learned in training. They do not change while you chat | 134,515,008 |

---

## 2. The complete flow

[Open the big picture](how_llms_work.svg) in a browser to zoom in. It shows every step with its real values:

[![How an LLM answers a question: the complete flow](how_llms_work.svg)](how_llms_work.svg)

**The same flow, short version**

```
  YOU TYPE:  "What is the capital of France?"
      │
      ▼
 ┌─────────────────────┐
 │ 1. CHAT TEMPLATE    │  adds role markers (system / user / assistant)
 └─────────┬───────────┘
           │  one long text
           ▼
 ┌─────────────────────┐
 │ 2. TOKENIZER        │  cuts the text into tokens, gives each its number (ID)
 └─────────┬───────────┘
           │  37 token IDs   ◀──────────────────────────────────────┐
           ▼                                                        │
╔═ THE MODEL ══════════════════════════════════════════════╗        │
║ ┌─────────────────────┐                                  ║        │
║ │ 3. EMBEDDINGS       │  each ID becomes 576 numbers     ║        │
║ └─────────┬───────────┘                                  ║        │
║           │  table: 37 × 576                             ║        │
║           ▼                                              ║        │
║ ┌─────────────────────┐                                  ║        │
║ │ 4. LAYERS  (× 30)   │  attention:    tokens share info ║        │
║ │                     │  feed-forward: each is processed ║        │
║ └─────────┬───────────┘                                  ║        │
║           │  table: 37 × 576 (same size, richer meaning) ║        │
║           ▼                                              ║        │
║ ┌─────────────────────┐                                  ║        │
║ │ 5. SCORES (logits)  │  one score per possible token    ║        │
║ └─────────┬───────────┘                                  ║        │
╚═══════════╪══════════════════════════════════════════════╝        │
            │  49,152 scores                                        │
            ▼                                                       │
 ┌─────────────────────┐                                            │
 │ 6. SOFTMAX          │  scores become probabilities (sum = 100%)  │
 └─────────┬───────────┘                                            │
           ▼                                                        │
 ┌─────────────────────┐                                            │
 │ 7. PICK ONE TOKEN   │  "The"                                     │
 └─────────┬───────────┘                                            │
           ▼                                                        │
 ┌─────────────────────┐   no: add the token to the list            │
 │ 8. FINISHED?        │────────────────────────────────────────────┘
 └─────────┬───────────┘
           │  yes: the end token was picked, or a limit was reached
           ▼
  YOU SEE:  "The capital of France is Paris."
```

**The same flow as inputs and outputs**

| Step | Input | Output |
|---|---|---|
| 1. Chat template | Your question | One text with role markers |
| 2. Tokenizer | That text | 37 IDs: `[1, 9690, 198, ...]` |
| 3. Embeddings | 37 IDs | 37 vectors of 576 numbers |
| 4. Layers | 37 vectors | 37 vectors that now include context |
| 5. Scores | The last vector | 49,152 scores |
| 6. Softmax | 49,152 scores | 49,152 probabilities |
| 7. Pick | Probabilities | 1 token: `The` |
| 8. Loop | The list + 1 token | Back to step 3, or stop |

Only steps 3–5 are the neural network. The rest is ordinary code around it.

---

## 3. Step 1: Chat template

**Idea:** the model does not receive "messages". It receives **one long text**. A template
joins your messages, using special markers to show who is speaking.

**Input**

```json
[{"role": "user", "content": "What is the capital of France?"}]
```

**Output**

```
<|im_start|>system
You are a helpful AI assistant named SmolLM, trained by Hugging Face<|im_end|>
<|im_start|>user
What is the capital of France?<|im_end|>
<|im_start|>assistant
                      ◀── the model continues from here
```

- This model's template added a default system message, because we did not send one.
- The text ends with `assistant`, so the likely continuation is an answer.
- In a longer chat, all the earlier messages are included again. **That is the model's only
  memory of the conversation.**

Read more: [Chat templates (Hugging Face)](https://huggingface.co/docs/transformers/chat_templating)

---

## 4. Step 2: Tokens

**Idea:** a neural network works with numbers, not letters. The tokenizer cuts text into
known pieces and replaces each with its ID from a fixed list, the **vocabulary**.

**Input → output** (the question part only)

```
 text    What    is   the   capital   of   France    ?
          │      │     │       │       │      │      │
          ▼      ▼     ▼       ▼       ▼      ▼      ▼
 ID     1780    314   260    3575     282   4649    47
```

The question is 7 tokens. The markers and the system message bring the total to **37**.

**Not every word is one token**

| Text | Tokens | Why |
|---|---|---|
| `·Paris` | `·Paris` (7042) | A common word is one token |
| `Paris` | `Paris` (38634) | Without the space it is a **different** token |
| `hello` | `hello` | Common |
| `HELLO` | `H` `EL` `LO` | Rarer spelling, so more pieces |
| `unbelievable` | `un` `belie` `vable` | Built from parts |
| `strawberry` | `st` `raw` `berry` | The model does not see the letters |
| `1234567` | `1` `2` `3` `4` `5` `6` `7` | This tokenizer splits every digit |

(`·` stands for a space.)

**Where does the vocabulary come from?** Usually from **Byte-Pair Encoding (BPE)**. Start with
single characters or bytes, find the pair that appears together most often, join it, repeat:

```
 toy text:  low lower lowest

 start      l o w      l o w e r      l o w e s t
 join l+o   lo w       lo w e r       lo w e s t
 join lo+w  low        low e r        low e s t       ◀── "low" is now one token
```

**Why it matters:** price, speed and length limits are all counted in tokens. In English, one
token is roughly 4 characters. Code and many other languages often need more.

Try it: [Tokenizer Playground](https://huggingface.co/spaces/Xenova/the-tokenizer-playground) ·
Read more: [Tokenizers](https://huggingface.co/learn/llm-course/chapter2/4),
[BPE](https://huggingface.co/learn/llm-course/chapter6/5) (Hugging Face)

---

## 5. Step 3: Embeddings

**Idea:** an ID is only a label. ID 4649 is not "bigger" than ID 282. So the model looks up each
ID in a big table and gets a **vector**: 576 numbers, learned in training, that say how the
token is used.

```
        EMBEDDING TABLE (49,152 rows × 576 columns)

 ID 282   " of"      │  ...                                        │
 ID 314   " is"      │ -0.059   0.013  -0.067   0.038   0.176 ...  │
 ID 4649  " France"  │ -0.129   0.036   0.025   0.005  -0.016 ...  │ ◀── take this row
```

**Input:** `4649` → **Output:** `[-0.129, 0.036, 0.025, 0.005, -0.016, ... 571 more]`

A single number has no clear meaning by itself. What matters is **direction**: tokens used in
similar ways point in similar directions. Cosine similarity measures this. Closer to 1 = more alike.

| Pair | Similarity |
|---|---|
| king / queen | 0.62 |
| Paris / London | 0.61 |
| cat / dog | 0.58 |
| Paris / banana | 0.36 |
| cat / Tuesday | 0.21 |

At this point `France` has the same vector in every sentence. The next step adds context.

**What about word order?** "Dog bites man" and "man bites dog" contain the same tokens. The model
also needs each token's **position**. Many current models, including this one, add it inside
attention, using a method called RoPE that rotates the vectors by an amount that depends on position.

---

## 6. Step 4: Transformer layers

This is the main part of the model. The table of vectors passes through **30 layers**, one after
another. Each layer has the same two parts, with its own learned weights:

```
   vectors in (37 × 576)
        │
        ├─────────────────┐
        ▼                 │
 ┌──────────────────┐     │
 │ ATTENTION        │     │   Tokens look at earlier tokens
 │ "who is relevant │     │   and copy useful information.
 │  to me?"         │     │
 └──────┬───────────┘     │
        ▼                 │
       (+)◀───────────────┘   ADD the result to the old vector (nothing is replaced)
        │
        ├─────────────────┐
        ▼                 │
 ┌──────────────────┐     │
 │ FEED-FORWARD     │     │   Each token is processed on its own.
 │ "what do I know  │     │   A lot of the learned facts seem to
 │  about this?"    │     │   be stored in these weights.
 └──────┬───────────┘     │
        ▼                 │
       (+)◀───────────────┘
        │
        ▼
   vectors out (37 × 576) ──▶ next layer
```

(Small "normalization" steps, which keep the numbers in a stable range, are left out.)

### 6a. Attention

**Idea:** to continue "The capital of France is", the token `is` needs information from `capital`
and `France`. Attention lets it collect that information.

Each token makes three vectors:

| Vector | Question it answers | Like a library |
|---|---|---|
| **Query (Q)** | What am I looking for? | Your search request |
| **Key (K)** | What do I contain? | The label on a book |
| **Value (V)** | What do I give if chosen? | The text inside the book |

**Toy example:** the token `is` looks at four tokens. Its query is `Q = [1, 2]`.

```
 token     Key     ① Q·K   ② ÷ √2   ③ softmax = weight   Value       ④ weight × Value
 capital   [1,1]     3      2.12         29.5%           [1.0, 0.0]   [0.295, 0.000]
 of        [0,0]     0      0.00          3.5%           [0.0, 0.0]   [0.000, 0.000]
 France    [0,2]     4      2.83         59.8%           [0.0, 1.0]   [0.000, 0.598]
 is        [1,0]     1      0.71          7.2%           [0.5, 0.5]   [0.036, 0.036]
                                        ──────                        ──────────────
                                         100%              ⑤ sum  =   [0.331, 0.634]
```

1. Compare the query with each key: multiply matching numbers and add. For France: `1×0 + 2×2 = 4`.
2. Divide by √(vector length), here √2, to keep the numbers from getting too large.
3. Softmax turns the scores into weights that add up to 100% (explained in [step 6](#8-step-6-probabilities-softmax)).
4. Multiply each value by its weight.
5. Add them. The result is mostly France, with some capital. It is added to the vector of `is`.

As one formula:

```
 Attention(Q, K, V) = softmax( Q·Kᵀ / √d ) · V
```

**In the real model:** each layer runs 9 of these in parallel, called **heads**. Different heads
can look for different things. This is where the last token, `is`, looks in one head (layer 24, head 5):

```
 The      3.4%  █
 capital  2.3%  █
 of       0.6%
 France  93.5%  ███████████████████████████████
 is       0.3%
```

This head was chosen because it has the strongest link to `France`. Most heads are harder to
read, and many put most of their weight on the very first token.

**Tokens can only look back.** When predicting the next token, the future does not exist yet, so
those weights are always 0:

```
                looks at:  The   capital   of   France   is
 The                       yes     0       0      0      0
 capital                   yes    yes      0      0      0
 of                        yes    yes     yes     0      0
 France                    yes    yes     yes    yes     0
 is                        yes    yes     yes    yes    yes   ◀── only this row predicts the next token
```

### 6b. Feed-forward

After attention, each vector goes through a small network alone: it grows from 576 to 1,536
numbers, passes a non-linear function, and shrinks back to 576. No information moves between
tokens here. In this model about 59% of all parameters are in these parts.

### 6c. Watching the answer appear

We can stop after any layer and ask: "if you had to answer now, which token is best?"

| After layer | Best guess | Probability |
|---|---|---|
| 0 (only embeddings) | ` is` | 100% (it just repeats the input) |
| 10 | `.` | 67% |
| 20 | a space | 94% |
| 28 | ` the` | 89% |
| 29 | ` the` | 37% |
| **30** | **` Paris`** | **47%** |

Early layers do not have an answer yet. In this example `Paris` only takes the lead at the very end.
(This trick is called the *logit lens*. It is a rough view, because middle layers are not trained
to give answers.)

See it move: [Transformer Explainer](https://poloclub.github.io/transformer-explainer/),
[LLM Visualization in 3D](https://bbycroft.net/llm) ·
Read more: [How do Transformers work? (Hugging Face)](https://huggingface.co/learn/llm-course/chapter1/4)

---

## 7. Step 5: Scores (logits)

**Idea:** the **last** token's vector now holds what the model needs for the next token. It is
compared with the vector of every token in the vocabulary. A better match gives a higher score,
called a **logit**.

From here, steps 5–7 use the shorter text `The capital of France is`, because it has several
reasonable next tokens to choose from.

```
 last vector (576 numbers)  ×  49,152 token vectors  ──▶  49,152 scores
```

| Token | Logit |
|---|---|
| ` Paris` | 15.97 |
| ` the` | 15.40 |
| ` located` | 14.23 |
| ` called` | 12.68 |
| ... | ... |

A logit is not a probability. It can be any number, and only the differences matter.

---

## 8. Step 6: Probabilities (softmax)

**Idea:** softmax turns any list of scores into positive numbers that add up to 100%.

```
 probability of a token = e^(its score) ÷ (sum of e^(score) for all tokens)          e ≈ 2.718
```

**Toy example with 3 tokens**

| Token | Score | e^score | ÷ 11.11 | Probability |
|---|---|---|---|---|
| A | 2 | 7.39 | 7.39 ÷ 11.11 | 66.5% |
| B | 1 | 2.72 | 2.72 ÷ 11.11 | 24.5% |
| C | 0 | 1.00 | 1.00 ÷ 11.11 | 9.0% |
| **Sum** | | **11.11** | | **100%** |

One point more in score means about 2.7 times more likely.

**Real output:** ` Paris` 46.9%, ` the` 26.6%, ` located` 8.3%, ` called` 1.8%, ...

Why is ` the` so high? "The capital of France is **the** largest city..." is also good English. The
model predicts likely **text**, not only facts.

---

## 9. Step 7: Pick one token

The network's work is finished. Ordinary code now chooses one token from the list.

```
 49,152 scores ─▶ ÷ temperature ─▶ softmax ─▶ top_k / top_p remove unlikely tokens ─▶ random pick
```

**Temperature** divides the scores before softmax. Low = the favourite wins more. High = more variety.

| Temperature | ` Paris` | ` the` | ` located` | Effect |
|---|---|---|---|---|
| 0 | 100% | 0% | 0% | Always the top token ("greedy") |
| 0.2 | 94.5% | 5.5% | 0.0% | Nearly always the same |
| 0.7 | 63.6% | 28.2% | 5.4% | Some variety |
| 1.0 | 46.9% | 26.6% | 8.3% | The model's own probabilities |
| 2.0 | 4.2% | 3.1% | 1.8% | Close to random: about 91% goes to other tokens |

**top_k** keeps the k best tokens. **top_p** keeps the best tokens until they add up to p:

| Setting | Tokens kept here |
|---|---|
| `top_k = 3` | 3, always |
| `top_p = 0.5` | 2 (46.9% + 26.6% is over 50%) |
| `top_p = 0.9` | 16 |

These settings change **variety, not knowledge**. Temperature 0 gives the most likely answer, which
can still be wrong. Some newer hosted models do not let you change these settings.

Read more: [How to generate text](https://huggingface.co/blog/how-to-generate),
[Generation strategies](https://huggingface.co/docs/transformers/generation_strategies) (Hugging Face)

---

## 10. Step 8: Loop until done

Back to the full question. The chosen token is added to the list and the model runs again. This is
the complete real run, always picking the top token:

| Round | Tokens in | Token picked | Probability |
|---|---|---|---|
| 1 | 37 | `The` | 83.1% |
| 2 | 38 | ` capital` | 99.7% |
| 3 | 39 | ` of` | 98.6% |
| 4 | 40 | ` France` | 99.9% |
| 5 | 41 | ` is` | 96.5% |
| 6 | 42 | ` Paris` | 98.7% |
| 7 | 43 | `.` | 77.6% |
| 8 | 44 | `<\|im_end\|>` | 37.3% → **stop** |

Compare round 6 with section 1: with the question in the context, ` Paris` rises from 46.9% to
**98.7%**. Same model, same weights, better context. This is why context engineering works.

**When does it stop?**
- The model picks the end token, as above.
- It reaches `max_tokens`. The answer may be cut off in the middle.
- It writes a stop text that you set.

**The KV cache: do not repeat work.** Old tokens keep the same keys and values, because they only
look back. So the model saves them and processes only the new token:

```
 without cache   round 2: [37 old tokens + 1 new]   all calculated again
 with cache      round 2: [37 saved]  + 1 new       only the new one is calculated
```

Measured on a laptop CPU for 60 tokens: 6.0 seconds without the cache, 3.6 seconds with it. The gap
grows with longer texts. This is also why the first word of an answer can take a while (the whole
prompt must be read) and the rest then streams steadily.

**The context window** is the most tokens the model can handle, input and output together. Here it
is 8,192. Many large models accept 100,000 or more.

Read more: [How caching works](https://huggingface.co/docs/transformers/cache_explanation),
[Text generation](https://huggingface.co/docs/transformers/llm_tutorial) (Hugging Face)

---

## 11. How the model learned this

At the start, all the weights are random and the output is nonsense. Training adjusts them.

```
 ┌───────────────────┐    ┌──────────────────────┐    ┌───────────────────────┐
 │ 1. PRE-TRAINING   │    │ 2. FINE-TUNING (SFT) │    │ 3. PREFERENCE TUNING  │
 │ huge amounts of   │──▶ │ example questions    │──▶ │ people or AI compare  │──▶ chat
 │ text              │    │ with good answers    │    │ answers (RLHF, DPO)   │    model
 └───────────────────┘    └──────────────────────┘    └───────────────────────┘
  learns: language, facts   learns: to answer          learns: which answers
  result: continues text    result: follows requests   people prefer
```

**What each stage changes** (illustrative, not real output). Input: `What is the capital of France?`

| After stage | Typical output |
|---|---|
| Random weights | `berry the7 ~~ Lo` |
| 1. Pre-training | `What is the capital of Spain? What is the capital of...` (continues the pattern, like a quiz) |
| 2. Fine-tuning | `Paris.` |
| 3. Preference tuning | `The capital of France is Paris.` |

**One training step**

```
 text from the data:  "The capital of France is Paris"
                       └──────── input ───────┘ └ target ┘

 ① predict        ' Paris' gets 1%
 ② measure loss   loss = -ln(0.01) = 4.61          high = bad prediction
 ③ backpropagate  work out how each weight added to the loss
 ④ update         move every weight a tiny step to reduce it
 ⑤ repeat         over huge amounts of text
                  later: ' Paris' gets 46.9%  →  loss = -ln(0.469) = 0.76
```

Nobody writes the rule "France → Paris". It comes from many small updates, because it helps predict text.

**Training or using (inference)?**

| | Training | Inference (your chat) |
|---|---|---|
| Weights change? | Yes | **No** |
| How often | Rarely, by the model maker | On every request |
| Direction | Forward and backward | Forward only |

Read more: [Supervised fine-tuning](https://huggingface.co/learn/llm-course/chapter11/1),
[RLHF explained](https://huggingface.co/blog/rlhf) (Hugging Face)

---

## 12. What this explains

| What you see | Why it happens | What helps |
|---|---|---|
| **It invents facts** | It always predicts likely text. Nothing in steps 1–8 checks the truth | Put the facts in the context (RAG), ask for sources |
| **It forgets old chats** | Weights do not change. Only text in the context exists | Send the history again, save notes |
| **It does not know recent news** | Training data ends on some date | Give it search or documents |
| **It counts letters badly** | It sees `st` `raw` `berry`, not letters | Let it run code |
| **Answers differ each time** | Step 7 picks at random | Lower the temperature, if your model allows it |
| **Long prompts cost more and are slower** | Every token goes through every layer | Send only what is needed |
| **It misses facts in long text** | More tokens compete for attention; the middle is often used less well | Short context, key facts near the start or end |
| **It follows instructions hidden in a document** | Everything becomes one list of tokens (step 1) | Treat outside text as untrusted, limit tools |

**A real example of inventing.** We asked the same model to continue this text:

```
 INPUT   The 2031 Nobel Prize in Physics was won by
 OUTPUT  John Bardeen, Walter Brattain, and William Shockley.
```

Those three did win a Nobel Prize in Physics, in 1956. The sentence is fluent, the pattern is
right, and the fact is wrong. The model has no built-in step that says "I cannot know this".

**How do larger models differ?** Mostly more layers, longer vectors, more training data and more
fine-tuning. Many also use *mixture of experts*, where only part of the network runs for each token
([explained here](https://huggingface.co/blog/moe)). *Reasoning* models write extra thinking tokens
before the answer, using the same loop.

---

## 13. Check yourself

Try to answer before opening each one.

<details><summary>1. What exactly does the model output in one round?</summary>

One score for every token in the vocabulary (49,152 here). Other code turns the scores into
probabilities and picks a token.
</details>

<details><summary>2. Why are embeddings not enough? Why do we need attention?</summary>

An embedding is the same in every sentence. Attention mixes in information from the other tokens,
so `bank` in "river bank" and "bank account" gets a different vector.
</details>

<details><summary>3. An answer has 200 tokens. How many times does the model run?</summary>

About 200, once per token. The KV cache makes each run cheaper but does not remove it.
</details>

<details><summary>4. You correct the model and it then answers correctly. Did it learn?</summary>

No. Your correction is in the context, so it affects the next prediction. In a new chat it is gone.
</details>

<details><summary>5. Does temperature 0 stop invented facts?</summary>

No. It always picks the most likely token. If the most likely text is wrong, you get the same wrong
answer every time.
</details>

<details><summary>6. Scores are A = 3 and B = 2. Which probabilities do you get?</summary>

e³ = 20.09 and e² = 7.39, sum 27.48. A = 73.1%, B = 26.9%.
</details>

---

## 14. References

**Start with these three**

1. Watch: [Transformers, the tech behind LLMs](https://www.youtube.com/watch?v=wjZofJX0v4M) (3Blue1Brown): the best pictures of the whole idea
2. Play: [Transformer Explainer](https://poloclub.github.io/transformer-explainer/): type a sentence and watch the numbers change
3. Read: [Hugging Face LLM Course, chapter 1](https://huggingface.co/learn/llm-course/chapter1/1): free, and continues into code

**Hugging Face, by topic**

| Topic | Link |
|---|---|
| How transformers work | [LLM Course 1.4](https://huggingface.co/learn/llm-course/chapter1/4) |
| How they solve different tasks | [LLM Course 1.5](https://huggingface.co/learn/llm-course/chapter1/5) |
| Inference in depth | [LLM Course 1.8](https://huggingface.co/learn/llm-course/chapter1/8) |
| Tokenizers | [LLM Course 2.4](https://huggingface.co/learn/llm-course/chapter2/4) · [BPE, 6.5](https://huggingface.co/learn/llm-course/chapter6/5) · [Playground](https://huggingface.co/spaces/Xenova/the-tokenizer-playground) |
| Chat templates | [Transformers docs](https://huggingface.co/docs/transformers/chat_templating) |
| Generating text and sampling | [Blog: How to generate](https://huggingface.co/blog/how-to-generate) · [Strategies](https://huggingface.co/docs/transformers/generation_strategies) |
| KV cache | [Transformers docs](https://huggingface.co/docs/transformers/cache_explanation) |
| Fine-tuning and RLHF | [LLM Course 11](https://huggingface.co/learn/llm-course/chapter11/1) · [Blog: RLHF](https://huggingface.co/blog/rlhf) |
| Mixture of experts | [Blog: MoE](https://huggingface.co/blog/moe) |

**Visual explanations**

- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) and [The Illustrated GPT-2](https://jalammar.github.io/illustrated-gpt2/) (Jay Alammar)
- [LLM Visualization](https://bbycroft.net/llm) (Brendan Bycroft): a 3D walk through every calculation
- [Attention in transformers, step by step](https://www.youtube.com/watch?v=eMlx5fFNoYc) (3Blue1Brown)

**Longer videos (Andrej Karpathy)**

- [Deep Dive into LLMs like ChatGPT](https://www.youtube.com/watch?v=7xTGNNLPyMI): the full story, little code
- [Let's build the GPT Tokenizer](https://www.youtube.com/watch?v=zduSFxRajkE)
- [Let's build GPT from scratch](https://www.youtube.com/watch?v=kCc8FmEb1nY): Python needed

**Original papers**

- [Attention Is All You Need](https://arxiv.org/abs/1706.03762): the transformer
- [Training language models to follow instructions](https://arxiv.org/abs/2203.02155): fine-tuning + RLHF
- [Lost in the Middle](https://arxiv.org/abs/2307.03172): why long contexts can fail
