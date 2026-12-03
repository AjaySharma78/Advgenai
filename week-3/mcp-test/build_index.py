"""build_index.py: turns python_chapter1.pdf into a Qdrant vector database in the folder qdrant_books. About 30 seconds.

Day 2's steps: read the PDF page by page, split it into small nodes, embed every node (Google's embedding model),
and store the nodes in Qdrant with two indexes: meaning (the embeddings) and keywords (BM25).
Run it again only if you change the PDF. Stop books_server.py first: only one program may open qdrant_books."""
import shutil
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from llama_index.core import Settings, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.readers.file import PyMuPDFReader
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

HERE = Path(__file__).parent
load_dotenv(find_dotenv())                                                    # GOOGLE_API_KEY, from the .env file

# 1. Read: one document per page, labelled with the file name and the page number.
pages = PyMuPDFReader().load_data(file_path=HERE / "python_chapter1.pdf")
for page in pages:
    page.metadata = {"file": "python_chapter1.pdf", "page": int(page.metadata["source"])}
print(len(pages), "pages")

# 2. Split: nodes of about 300 tokens, overlapping by 40.
nodes = SentenceSplitter(chunk_size=300, chunk_overlap=40).get_nodes_from_documents(pages)
print(len(nodes), "nodes")

# 3. Embed: Google's embedding model turns every node into 3,072 numbers.
#    retries=10: the free plan has a per-minute limit; when it is reached, wait and try again instead of failing.
Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-001", retries=10)

# 4. Store: a Qdrant database in the folder qdrant_books, with hybrid search (meaning + BM25 keywords), as on Day 2.
if (HERE / "qdrant_books").exists():
    shutil.rmtree(HERE / "qdrant_books")                                      # start from an empty database
client = QdrantClient(path=str(HERE / "qdrant_books"))
vector_store = QdrantVectorStore(collection_name="books", client=client,
                                 enable_hybrid=True, fastembed_sparse_model="Qdrant/bm25")
VectorStoreIndex(nodes, storage_context=StorageContext.from_defaults(vector_store=vector_store), show_progress=True)
print("Saved", client.count("books").count, "nodes in", HERE / "qdrant_books")
client.close()
