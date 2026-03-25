import os

from google import genai

from docling.document_converter import DocumentConverter


def is_useful(title, abstract):
    model = "gemini-2.0-flash"
    api_key = os.getenv("GEMINI_API_KEY")

    # Fallback heuristic when Gemini is unavailable.
    if not api_key:
        text = f"{title} {abstract}".lower()
        keywords = (
            "federated",
            "continual",
            "machine learning",
            "deep learning",
            "neural",
            "llm",
            "language model",
            "artificial intelligence",
            "ai ",
        )
        return any(keyword in text for keyword in keywords)

    prompt = (
        "You are an expert AI researcher.\n"
        "Review this paper and decide if it is relevant to Federated Learning, "
        "Continual Learning, AI, Machine Learning, Deep Learning, or LLMs.\n"
        f"Title: {title}\n"
        f"Abstract: {abstract}\n"
        "Return only YES or NO."
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=model, contents=prompt)
        answer = (response.text or "").strip().upper()
        return answer.startswith("YES")
    except Exception:
        # Preserve crawler throughput on transient API issues.
        text = f"{title} {abstract}".lower()
        return any(term in text for term in ("federated", "continual", "machine learning", "llm"))


    
def process_pdf(self, pdf_path):
    converter = DocumentConverter()
    result = converter.convert(pdf_path)
    markdown_output = result.document.export_to_markdown()

    return markdown_output
