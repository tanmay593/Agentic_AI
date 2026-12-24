# Setup:
#   pip install langchain langchain-google-genai langchain-tavily
#   export GOOGLE_API_KEY=...   TAVILY_API_KEY=...
#   python agent.py
import ast
import operator

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_tavily import TavilySearch
from langgraph.checkpoint.memory import InMemorySaver

OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}


def evaluate(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](evaluate(node.left), evaluate(node.right))
    raise ValueError("Only numbers and + - * / are supported")


@tool
def calculator(expression: str) -> str:
    """Calculate an arithmetic expression, e.g. '(12 + 8) * 3'."""
    try:
        return str(evaluate(ast.parse(expression, mode="eval").body))
    except (ValueError, SyntaxError, ZeroDivisionError) as e:
        return f"Error: {e}"


def build_agent(extra_tools=()):
    return create_agent(
        model=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite"),
        tools=[TavilySearch(max_results=5), calculator, *extra_tools],
        system_prompt=("You are a research and data analyst assistant. Use tools when needed, "
                       "cite source URLs, and use the data tools for questions about an uploaded CSV."),
        checkpointer=InMemorySaver(),  # remembers the conversation
    )


agent = build_agent()

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "demo"}, "recursion_limit": 25}

    while True:
        task = input("\nTask (or 'quit'): ").strip()
        if task.lower() == "quit":
            break
        if not task:
            continue
        # Print each step so you can watch the agent work
        for step in agent.stream(
            {"messages": [{"role": "user", "content": task}]},
            config,
            stream_mode="values",
        ):
            m = step["messages"][-1]
        for call in getattr(m, "tool_calls", []):
            print(f"[Using {call['name']}: {call['args']}]")
        if m.type == "ai" and m.text:
            print(f"\nAgent: {m.text}")
