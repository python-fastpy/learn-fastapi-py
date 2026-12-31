"""Lesson 13 - Tool design: help the model pick the right tool
==========================================================

The model sees only a tool's name, description and inputs. If those are vague,
it guesses. Good tools have:

    clear name         get_order_status, not get_data
    clear description  what it does AND when to use it
    few tools          two similar tools = wrong choices
    short results      return the 3 useful fields, not 200
    helpful errors     say what to do next, not just "error 400"

This lesson: ask the same questions with vague tools and with clear tools.

Picture:  diagrams/13_tool_design.svg
Run:  uv run python 13_tool_design.py
"""

from common import HF_TOKEN, chat, title

# Same two tools, described badly and well. Order: [help articles, order status].
VAGUE = [("get_info", "Gets info"), ("get_data", "Gets data")]
CLEAR = [
    ("search_help_articles", "Search help articles. Use for how to questions."),
    ("get_order_status", "Get the status of one order. Use when the user asks where an order is."),
]

# Each question, and the position of the right tool in the lists above.
QUESTIONS = [("How to reset my password?", 0), ("Where is order 1234?", 1)]


def pick_tool(tools, question: str) -> str:
    if HF_TOKEN:
        inputs = {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}
        definitions = [
            {"type": "function", "function": {"name": name, "description": text, "parameters": inputs}}
            for name, text in tools
        ]
        calls = chat([{"role": "user", "content": question}], tools=definitions)["tool_calls"]
        return calls[0]["name"] if calls else "(no tool)"

    # Offline stand-in for the model: the description sharing the most words wins.
    asked = set(question.lower().strip("?").split())
    return max(tools, key=lambda tool: len(asked & set(tool[1].lower().replace(".", "").split())))[0]


title("Lesson 13 - Tool design")

for label, tools in (("vague tools", VAGUE), ("clear tools", CLEAR)):
    print(label)
    for question, right in QUESTIONS:
        picked = pick_tool(tools, question)
        print("  ", "RIGHT" if picked == tools[right][0] else "WRONG", f"{question} -> {picked}")


# Short results and helpful errors, in one tool.
ORDERS = {"1234": {"status": "shipped", "arrives": "Friday", "warehouse_log": "scan " * 500}}


def get_order_status(order_id: str) -> str:
    if order_id not in ORDERS:
        return f"No order '{order_id}'. Order ids are 4 digits, like 1234. Ask the user to check it."
    order = ORDERS[order_id]
    return f"{order['status']}, arrives {order['arrives']}"  # leave out the huge warehouse_log


print("\ngood result:", get_order_status("1234"))
print("good error: ", get_order_status("#12"))
# Next lesson: 14_context_failures.py
