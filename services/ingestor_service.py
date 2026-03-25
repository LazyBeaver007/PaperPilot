from ingestor import ingest_papers


def run_ingestor_job() -> None:
    """Run the existing ingestor to index all PDFs into Chroma.

    Designed to be called from FastAPI background tasks.
    """

    ingest_papers()
