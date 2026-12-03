"""books_server.py: a search over python_chapter1.pdf, offered as an MCP tool (the Day 4 notebook's TODO 3, as a file).

Run it:   python books_server.py          stdio: an app starts this file (test_mcp.py, Claude Desktop)
          python books_server.py http     HTTP: serves http://127.0.0.1:8000/mcp; start it once, then many apps can connect
On Render (see DEPLOY.md) it serves on the internet, on the port Render gives it, and asks for the password MCP_TOKEN.

It searches the Qdrant database in qdrant_books (if it is missing: python build_index.py). Only one program may open
qdrant_books at a time (Day 2's rule): to use the books server from several apps at once, run it with http.
Never print() in this file: in stdio mode, the output carries the messages."""
import os
import sys
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from llama_index.core import Settings, VectorStoreIndex
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

HERE = Path(__file__).parent
load_dotenv(find_dotenv())          # GOOGLE_API_KEY, to embed each question (an app does not pass its own keys to the server)
if not (HERE / "qdrant_books").exists():
    sys.exit("The folder qdrant_books is missing: run  python build_index.py  first.")    # sys.exit writes to stderr

Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-001", retries=10)   # the same model as build_index.py
vector_store = QdrantVectorStore(collection_name="books", client=QdrantClient(path=str(HERE / "qdrant_books")),
                                 enable_hybrid=True, fastembed_sparse_model="Qdrant/bm25")
book = VectorStoreIndex.from_vector_store(vector_store).as_retriever(
    vector_store_query_mode="hybrid", similarity_top_k=3, sparse_top_k=3)               # Day 3's search: 3 nodes

auth = None
if os.getenv("MCP_TOKEN"):                        # on the internet: only apps that send this password may use the tools
    auth = StaticTokenVerifier(tokens={os.getenv("MCP_TOKEN"): {"client_id": "student", "scopes": []}})
mcp = FastMCP("books", auth=auth)                                                    # step 1: the server's name


@mcp.tool                                                                            # step 2: this function is a tool
def search_books(query: str) -> str:
    """Search Chapter 1 of the textbook Introduction to Python Programming: printing, input, variables,
    strings, numbers, error messages and comments. Returns the 3 best passages, each with its page."""
    texts = []
    for result in book.retrieve(query):
        label = "[python_chapter1.pdf p." + str(result.node.metadata["page"]) + "]"
        texts.append(label + "\n" + result.node.get_content())
    return "\n\n".join(texts)


if __name__ == "__main__":                                                           # step 3: start serving
    if os.getenv("PORT"):                         # on Render: the internet (0.0.0.0), on the port Render gives
        mcp.run(transport="http", host="0.0.0.0", port=int(os.getenv("PORT")))
    elif "http" in sys.argv:                      # on your computer, as an HTTP server
        mcp.run(transport="http", host="127.0.0.1", port=8000)
    else:                                         # stdio: an app starts this file
        mcp.run()
