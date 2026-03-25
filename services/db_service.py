import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PAPER_DIR = PROJECT_ROOT / "papers_db"
DB_PATH = PROJECT_ROOT / "chroma_db"
COLLECTION_NAME = "research_papers"


def _load_chroma_collection():
    """Return the Chroma collection if it exists, otherwise None.

    We do not need an embedding function for read-only operations.
    """

    try:
        client = chromadb.PersistentClient(path=str(DB_PATH))
        collection = client.get_collection(name=COLLECTION_NAME)
        return collection
    except Exception:
        return None


def _parse_year(published: Optional[str]) -> int:
    if not published:
        return 0
    try:
        value = str(published).strip()
        if len(value) >= 4 and value[:4].isdigit():
            return int(value[:4])
        return datetime.fromisoformat(value.replace("Z", "+00:00")).year
    except Exception:
        return 0


def get_all_paper_metadata() -> List[Dict[str, Any]]:
    """Return raw metadata dicts for all papers found in PAPER_DIR."""

    if not PAPER_DIR.is_dir():
        return []

    metadata_list: List[Dict[str, Any]] = []

    for filename in os.listdir(PAPER_DIR):
        if not filename.endswith(".json"):
            continue
        path = PAPER_DIR / filename
        try:
            with path.open("r", encoding="utf-8") as f:
                data = json.load(f)
                metadata_list.append(data)
        except Exception:
            # Skip malformed files
            continue

    return metadata_list


def get_paper_metadata(paper_id: str) -> Optional[Dict[str, Any]]:
    path = PAPER_DIR / f"{paper_id}.json"
    if not path.is_file():
        return None

    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def get_paper_status(paper_id: str) -> str:
    """Return a status string: 'new', 'indexed', or 'summarized'.

    For now we derive status from presence in the Chroma collection.
    
    """

    collection = _load_chroma_collection()
    if collection is None:
        return "new"

    try:
        res = collection.get(where={"paper_id": paper_id}, limit=1)
        ids = res.get("ids") or []
        if ids and ids[0]:
            return "indexed"
    except Exception:
        pass

    return "new"
