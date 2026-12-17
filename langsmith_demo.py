"""Smallest LangSmith demo: one agent run, traced.

Setup:  pip install -U langchain langchain-groq python-dotenv
.env:   GROQ_API_KEY=...
        LANGSMITH_API_KEY=lsv2_...
Run:    python langsmith_demo.py   -> open smith.langchain.com, project "advgenai-demo"
"""
import os
from dotenv import load_dotenv

load_dotenv()
# Set these before any LangChain call: langsmith caches them on first read.
os.environ["LANGSMITH_TRACING"] = "true"
os.environ.setdefault("LANGSMITH_PROJECT", "advgenai-demo")
assert os.environ.get("LANGSMITH_API_KEY"), "Put LANGSMITH_API_KEY in .env"

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.tracers.langchain import wait_for_all_tracers


@tool
def get_fee(item: str) -> str:
    """Get one fee in Nepali rupees: 'exam fee' or 'lab fee'."""
    return {"exam fee": "Rs 1500", "lab fee": "Rs 800"}.get(item.lower(), f"Error: no fee called '{item}'.")


agent = create_agent(init_chat_model("groq:openai/gpt-oss-120b", temperature=0),
                     tools=[get_fee], system_prompt="You are a college helper. Use tools for facts.")
result = agent.invoke({"messages": "How much are the exam fee and the lab fee together?"})
print(result["messages"][-1].content)

wait_for_all_tracers()  # a script exits fast; without this the trace may never be sent
print("Trace sent: smith.langchain.com -> project", os.environ["LANGSMITH_PROJECT"])
