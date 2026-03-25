from typing import Dict, Generator, Iterable, List, Set

import chromadb
from chromadb.utils import embedding_functions
import ollama

DB_PATH = "./chroma_db"
COLLECTION_NAME = "research_papers"
EMBED_MODEL = "all-MiniLM-L6-v2"
MODEL_NAME = "llama3.2"


_chroma_client = chromadb.PersistentClient(path=DB_PATH)
_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=EMBED_MODEL
)
_collection = _chroma_client.get_or_create_collection(
    name=COLLECTION_NAME,
    embedding_function=_embedding_fn,
)


def _retrieve_context(query: str, k: int = 5) -> Dict[str, List]:
    return _collection.query(query_texts=[query], n_results=k)


def stream_rag_query(query: str) -> Generator[Dict, None, None]:
    """Yield streaming events for a RAG query.

    Each yielded dict has at least a 'type' field. Types:
      - 'token': {'type': 'token', 'content': str}
      - 'done':  {'type': 'done', 'sources': [paper_id, ...]}
    """

    results = _retrieve_context(query)

    docs_list = results.get("documents", [[]])[0]
    metas_list = results.get("metadatas", [[]])[0]

    context_blocks: List[str] = []
    sources: Set[str] = set()

    for i, (doc_text, meta) in enumerate(zip(docs_list, metas_list)):
        paper_id = meta.get("paper_id", "Unknown") if isinstance(meta, dict) else "Unknown"
        sources.add(paper_id)
        context_blocks.append(
            f"Source {i + 1} (paper_id={paper_id}):\n{doc_text}"
        )

    if context_blocks:
        context_text = "\n\n".join(context_blocks)
    else:
        context_text = "(no relevant context found in the vector DB)"

    system_prompt = (
        "You are an Academic Research Assistant. Use the provided context from research papers "
        "to answer the user's question. If the answer is not supported by the context, say that "
        "you don't know. Keep the answer concise and use bullet points for technical details."
    )

    user_message = (
        f"Context:\n{context_text}\n\n"
        f"Question: {query}"
    )

    try:
        stream = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            options={"temperature": 0.1, "num_ctx": 4096},
            stream=True,
        )

        for chunk in stream:
            message = chunk.get("message") or {}
            content_part = message.get("content") or ""
            if content_part:
                yield {"type": "token", "content": content_part}

        # After streaming finishes, send final sources
        yield {"type": "done", "sources": sorted(sources)}

    except Exception as exc:  
        yield {"type": "error", "error": str(exc)}
