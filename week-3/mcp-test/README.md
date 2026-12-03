# MCP test folder · Week 3, Day 4

Two MCP servers you run on your own computer, and a script that tests them with an agent.

| File | What it is |
|---|---|
| `books_server.py` | your **books server**: a hybrid search over `python_chapter1.pdf`, as the MCP tool `search_books` |
| `notes_server.py` | your **notes server**, kept in `notes.txt`: `save_note`, `read_notes` (numbered), `search_notes`, `delete_note`, `clear_notes` |
| `test_mcp.py` | connects to both servers **and** the LangChain docs server, then asks a study agent 4 questions |
| `python_chapter1.pdf` | Chapter 1 (Statements) of the textbook *Introduction to Python Programming*, 32 pages |
| `qdrant_books/` | the **Qdrant vector database** of the PDF: 58 nodes, Google embeddings + BM25 keywords (Day 2) |
| `build_index.py` | builds `qdrant_books/` again from the PDF (about 30 seconds) |
| `requirements.txt` | the libraries, with the exact versions this folder was tested with |
| `.env.example` | where your two keys go |
| `DEPLOY.md` | how to put both servers on the internet (Render), with a password |

You need **Python 3.12 or 3.14** (both tested; 3.10 to 3.13 should work) and two free keys:
**Groq** (console.groq.com -> API Keys) and **Google** (aistudio.google.com -> Get API key).

## 1. Set up (once, about 3 minutes)

Open a terminal **in this folder**.

**Windows (PowerShell)**
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

**Mac / Linux**
```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Open `.env` in any editor and paste your keys after `GROQ_API_KEY=` and `GOOGLE_API_KEY=`.

**Windows with Git Bash**: use forward slashes, `.venv/Scripts/python -m pip install -r requirements.txt` and `cp .env.example .env`
(with backslashes, Git Bash says `.venvScriptspython: command not found`).

In the commands below, `python` means the Python inside `.venv`:
Windows PowerShell `.venv\Scripts\python`, Git Bash `.venv/Scripts/python`, Mac / Linux `.venv/bin/python`
(or activate the venv first, then plain `python` works).

## 2. Test everything (one command, about a minute)

```
python test_mcp.py
```

It starts both servers itself, connects to the LangChain docs server too, calls two tools, then asks an agent 4 questions.
You should see:

```
books server: ['search_books']
notes server: ['save_note', 'read_notes', 'search_notes', 'delete_note', 'clear_notes']
docs server : ['search_docs_by_lang_chain', 'query_docs_filesystem_docs_by_lang_chain', 'submit_feedback']

search_books -> [python_chapter1.pdf p.9]
save_note    -> Saved.
search_notes -> 1. My exam is on Friday.

Q: Hi! | tools: []
Q: Can a Python variable name start with a digit? | tools: ['search_books']
Q: How do I add short-term memory to a LangChain agent? | tools: ['search_docs']
Q: When is my exam? | tools: ['read_notes']
```
(each question is followed by its answer). The agent picks the right server for each question.

## 3. Run a server on its own: one server, many apps

Each server runs until you press **Ctrl+C**. Use one terminal per server.

```
python books_server.py http      # http://127.0.0.1:8000/mcp   (ready in about 10 seconds)
python notes_server.py http      # http://127.0.0.1:8001/mcp
```

The third server, the LangChain docs, is always running on the internet: nothing to start.
With your two servers running, a third terminal connects to all three by their addresses:

```
python test_mcp.py http          # uses the two running servers, and the docs server
```

**Only one program may open `qdrant_books` at a time** (Day 2's rule). While the books server runs with `http`,
plain `python test_mcp.py` would start a second books server, which cannot open the folder (`MCPError: Connection closed`).

Without `http` (`python books_server.py`), a server talks through **stdio**: it waits silently for an app to talk to it.
That is normal; apps start it this way themselves.

## 4. Use your servers in other apps

Write the tool once, use it everywhere. Replace `FOLDER` with the full path of this folder,
for example `C:\Users\you\mcp-test` (Windows) or `/Users/you/mcp-test` (Mac).

**Claude Code**: start the books server with `http` first (step 3) and leave it running, then, where you start `claude`:
```
claude mcp add --transport http books http://127.0.0.1:8000/mcp
claude mcp add --transport stdio notes -- FOLDER\.venv\Scripts\python.exe FOLDER\notes_server.py
```
(Mac / Linux: `FOLDER/.venv/bin/python FOLDER/notes_server.py`.) Type `/mcp` in Claude Code to see them, and ask:
"Use search_books: can a Python variable name start with a digit?" For the notes: "Remember that my exam is on Friday",
"Which of my notes mention the exam?", "Delete note 1". Try "Clear all my notes" too: would you give `clear_notes` to an agent?
Remove them with `claude mcp remove books` and `claude mcp remove notes`.

**Claude Desktop**: Settings -> Developer -> Edit Config, add the servers, then quit and restart Claude Desktop.
On Windows, write every `\` in a path as `\\`. Claude Desktop starts the books server itself, so stop any other books server first.
```json
{"mcpServers": {
  "books": {"command": "FOLDER\\.venv\\Scripts\\python.exe", "args": ["FOLDER\\books_server.py"]},
  "notes": {"command": "FOLDER\\.venv\\Scripts\\python.exe", "args": ["FOLDER\\notes_server.py"]}
}}
```

**VS Code (Copilot)**: a file `.mcp.json` in your project with the same `"mcpServers"` block, and `"type": "stdio"` in each server.

**ChatGPT** can only use servers on the internet (HTTP, at a public address), not files on your computer.
Anyone who has a public address can use your tools, so never share one without a login.

**On the internet**: [DEPLOY.md](DEPLOY.md) puts both servers on Render, with a password, step by step.

## 5. Build the database yourself (optional)

Stop the books server first, then:

```
python build_index.py
```

Day 2's steps on the PDF: read it page by page, split it into 58 nodes, embed each node with Google's
`gemini-embedding-001`, and store them in Qdrant with hybrid search (meaning + BM25 keywords).
Run it again after you change or replace the PDF.

## If something goes wrong

| You see | Do this |
|---|---|
| `No GROQ_API_KEY` or `No GOOGLE_API_KEY` | copy `.env.example` to `.env` and paste both keys |
| `The folder qdrant_books is missing` | `python build_index.py` |
| `MCPError: Connection closed`, or `Storage folder qdrant_books is already accessed` | a books server is already running (another terminal, Claude): use `python test_mcp.py http`, or stop the other one |
| `429 RESOURCE_EXHAUSTED` from Google, or a slow build | the free plan has a per-minute limit; the scripts wait and retry by themselves |
| `RateLimitError` from Groq, or a pause | the free Groq plan allows about 8,000 tokens a minute: wait a minute |
| `No matching distribution` while installing | your Python is too new or too old: use Python 3.12 |

`python_chapter1.pdf` is Chapter 1 of *Introduction to Python Programming* by OpenStax (openstax.org), licensed CC BY 4.0.
