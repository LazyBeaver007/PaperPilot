import chromadb
from chromadb.utils import embedding_functions
import ollama
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "chroma_db"
MODEL_NAME = "llama3.2"  
EMBED_MODEL = "all-MiniLM-L6-v2"

# load vector db
chroma_client = chromadb.PersistentClient(path=str(DB_PATH))
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
collection = chroma_client.get_or_create_collection(
    name="research_papers", embedding_function=embedding_fn
)

def ask_research_assistant(query):
    print(f"\nThinking about: {query}...")
    # retrive docs
    results = collection.query(query_texts=[query], n_results=5)

    ids_list = results.get("ids", [[]])[0]
    docs_list = results.get("documents", [[]])[0]
    metas_list = results.get("metadatas", [[]])[0]

    # context strng
    context_blocks = []
    sources = set()
    for i, (doc_text, meta) in enumerate(zip(docs_list, metas_list)):
        paper_id = meta.get("paper_id", "Unknown") if isinstance(meta, dict) else "Unknown"
        sources.add(paper_id)
        context_blocks.append(
            f"Source {i+1} (paper_id={paper_id}):\n{doc_text}"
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

    # ollama from python
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        options={"temperature": 0.1, "num_ctx": 4096},
    )

    answer = response["message"]["content"]

    print("\n ANSWER ")
    print(answer)
    print("\nSOURCES ")
    # Show which papers were used for this answer
    for s in sources:
        print(f"- Paper ID: {s}")

if __name__ == "__main__":
    while True:
        user_query = input("\nAsk about your papers (or type 'exit'): ")
        if user_query.lower() == 'exit':
            break
        ask_research_assistant(user_query)
