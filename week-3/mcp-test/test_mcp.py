"""test_mcp.py: one agent that uses tools from three MCP servers: your books server, your notes server, the LangChain docs.

Run it:   python test_mcp.py          it starts books_server.py and notes_server.py by itself
          python test_mcp.py http     it uses servers that are already running: on your computer
                                      (python books_server.py http  and  python notes_server.py http),
                                      or on Render (put BOOKS_URL, NOTES_URL and MCP_TOKEN in .env: see DEPLOY.md)"""
import asyncio
import os
import sys
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from fastmcp import Client
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.mcp import MCPAdapter
from langchain.tools import tool

load_dotenv(find_dotenv())                                         # your keys, from the .env file
if not os.getenv("GROQ_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
    sys.exit("Put GROQ_API_KEY and GOOGLE_API_KEY in a .env file (copy .env.example to .env).")
llm = init_chat_model("groq:openai/gpt-oss-120b", temperature=0, max_retries=10)
HERE = Path(__file__).parent


async def main():
    # 1. Connect to three servers. A web address = a server that is already running (HTTP). A Path = start that file here (stdio).
    if "http" in sys.argv:
        books_url = os.getenv("BOOKS_URL", "http://127.0.0.1:8000/mcp")    # your computer, or Render (from .env)
        notes_url = os.getenv("NOTES_URL", "http://127.0.0.1:8001/mcp")
        token = os.getenv("MCP_TOKEN")                                     # the servers' password, if they have one
        books_server = MCPAdapter(Client(books_url, auth=token))
        notes_server = MCPAdapter(Client(notes_url, auth=token))
    else:
        books_server = MCPAdapter(HERE / "books_server.py")
        notes_server = MCPAdapter(HERE / "notes_server.py")
    docs_server = MCPAdapter("https://docs.langchain.com/mcp")      # someone else's server, always running on the internet

    # 2. Ask each server for its tools, and keep them in a dictionary: name -> tool.
    books = {t.name: t for t in await books_server.list_tools()}
    notes = {t.name: t for t in await notes_server.list_tools()}
    docs = {t.name: t for t in await docs_server.list_tools()}
    print("books server:", list(books))
    print("notes server:", list(notes))
    print("docs server :", list(docs))

    # 3. Call two tools yourself. MCP tools are async: await tool.ainvoke({...}). The reply is a list; [0]["text"] is the text.
    found = await books["search_books"].ainvoke({"query": "naming rules for variables"})
    print("\nsearch_books ->", found[0]["text"].split("\n")[0])              # the first line: [python_chapter1.pdf p.N]
    saved = await notes["save_note"].ainvoke({"note": "My exam is on Friday."})
    print("save_note    ->", saved[0]["text"])
    matches = await notes["search_notes"].ainvoke({"word": "exam"})
    print("search_notes ->", matches[0]["text"].split("\n")[0])                # the first note with "exam"

    # 4. The docs search returns 10 long pages (about 7,000 tokens), half of them for JavaScript.
    #    Wrap it in a small tool of our own: only Python pages, the best 3, 1,000 characters each.
    @tool
    async def search_docs(query: str) -> str:
        """Search the official LangChain and LangGraph documentation (Python)."""
        found = await docs["search_docs_by_lang_chain"].ainvoke({"query": query})
        texts = []
        for result in found:
            if "/python/" in result["text"]:
                texts.append(result["text"][:1000])
        return "\n\n".join(texts[:3])

    # 5. One agent, with only the tools it needs, from three servers.
    agent = create_agent(llm, tools=[books["search_books"], search_docs, notes["read_notes"]],
                         system_prompt="You are a study assistant. Use search_books for Python questions, "
                                       "search_docs for LangChain questions, and read_notes for questions about the student. "
                                       "Answer in at most 3 sentences, and say which page or link you used.")
    for question in ["Hi!",
                     "Can a Python variable name start with a digit?",
                     "How do I add short-term memory to a LangChain agent?",
                     "When is my exam?"]:
        result = await agent.ainvoke({"messages": question})
        tools_used = [m.name for m in result["messages"] if m.type == "tool"]
        print("\nQ:", question, "| tools:", tools_used)
        print("A:", result["messages"][-1].content)

    await books_server.client.close()                              # close the connections (and stop the servers it started)
    await notes_server.client.close()


asyncio.run(main())
