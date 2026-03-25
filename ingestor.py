import os
import multiprocessing as mp
from queue import Empty
from pathlib import Path
from docling.document_converter import DocumentConverter
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
import chromadb
from chromadb.utils import embedding_functions


PROJECT_ROOT = Path(__file__).resolve().parent
PAPER_DIR = PROJECT_ROOT / "papers_db"
DB_PATH = PROJECT_ROOT / "chroma_db"
EMBED_MODEL = "all-MiniLM-L6-v2"
DOCLING_MAX_PAGES = 60
DOCLING_TIMEOUT_SECONDS = 240
USE_DOCLING = os.getenv("USE_DOCLING", "0").strip().lower() in {"1", "true", "yes"}

# 1. Setup Vector DB
chroma_client = chromadb.PersistentClient(path=str(DB_PATH))
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
collection = chroma_client.get_or_create_collection(name="research_papers", embedding_function=embedding_fn)


def _count_pdf_pages(pdf_path: str) -> int | None:
    try:
        from pypdf import PdfReader

        reader = PdfReader(pdf_path)
        return len(reader.pages)
    except Exception:
        return None


def _extract_text_with_pypdf(pdf_path: str) -> str:
    try:
        from pypdf import PdfReader

        reader = PdfReader(pdf_path)
        text_parts: list[str] = []
        for page in reader.pages:
            text_parts.append(page.extract_text() or "")
        return "\n\n".join(text_parts).strip()
    except Exception as exc:
        print(f"Fallback extraction failed: {exc}")
        return ""


def _docling_convert_worker(pdf_path: str, output_queue: mp.Queue) -> None:
    try:
        converter = DocumentConverter()
        result = converter.convert(pdf_path)
        md_text = result.document.export_to_markdown()
        output_queue.put({"ok": True, "md_text": md_text})
    except Exception as exc:
        output_queue.put({"ok": False, "error": str(exc)})


def _convert_with_timeout(pdf_path: str, timeout_seconds: int) -> tuple[str | None, str | None]:
    output_queue: mp.Queue = mp.Queue(maxsize=1)
    process = mp.Process(target=_docling_convert_worker, args=(pdf_path, output_queue))
    process.start()
    process.join(timeout_seconds)

    if process.is_alive():
        process.terminate()
        process.join(5)
        return None, f"docling timeout after {timeout_seconds}s"

    try:
        result = output_queue.get_nowait()
    except Empty:
        return None, "docling produced no output"

    if result.get("ok"):
        return result.get("md_text"), None
    return None, result.get("error", "unknown docling error")

def ingest_papers():
    # Get all PDFs 
    if not PAPER_DIR.exists():
        print(f"No paper directory found at {PAPER_DIR}")
        return

    pdf_files = [f for f in os.listdir(PAPER_DIR) if f.endswith('.pdf')]
    
    for pdf_name in pdf_files:
        paper_id = pdf_name.replace(".pdf", "")
        
        # Check if already indexed to save time
        if collection.get(ids=[f"{paper_id}_chunk_0"])['ids']:
            print(f"Skipping {pdf_name}, already indexed.")
            continue

        print(f"Processing {pdf_name}...")
        pdf_path = str(PAPER_DIR / pdf_name)

        #Convert PDF to text.
        # Docling 
        page_count = _count_pdf_pages(pdf_path)
        md_text = _extract_text_with_pypdf(pdf_path)

        should_try_docling = USE_DOCLING and not md_text.strip()
        if should_try_docling:
            should_use_docling = page_count is None or page_count <= DOCLING_MAX_PAGES
            if should_use_docling:
                converted, error = _convert_with_timeout(pdf_path, DOCLING_TIMEOUT_SECONDS)
                if converted:
                    md_text = converted
                else:
                    print(f"Docling failed for {pdf_name}: {error}.")
            else:
                print(
                    f"Skipping docling for {pdf_name}: {page_count} pages exceeds "
                    f"limit {DOCLING_MAX_PAGES}."
                )

        if not md_text.strip():
            print(f"Failed to extract usable text from {pdf_name}, skipping.")
            continue

        # Chunking Split by Headers first, then characters
        headers_to_split_on = [("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3")]
        header_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
        md_header_splits = header_splitter.split_text(md_text)

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(md_header_splits)
        if not chunks:
            print(f"No chunks produced for {pdf_name}, skipping.")
            continue

        # Upsert to Chroma
        documents = []
        metadatas = []
        ids = []

        for i, chunk in enumerate(chunks):
            documents.append(chunk.page_content)
            # Carry over metadata 
            meta = dict(chunk.metadata or {})
            meta["paper_id"] = paper_id
            metadatas.append(meta)
            ids.append(f"{paper_id}_chunk_{i}")

        collection.add(documents=documents, metadatas=metadatas, ids=ids)
        print(f"Finished indexing {len(chunks)} chunks for {paper_id}")

if __name__ == "__main__":
    ingest_papers()
