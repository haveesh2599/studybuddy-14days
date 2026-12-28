"""Load local notes into LangChain documents without sending them to a model."""
from pathlib import Path

from bs4 import BeautifulSoup
from langchain_core.documents import Document
from pypdf import PdfReader


def load_notes(path):
    path = Path(path)
    source = {"source": path.name}
    if path.suffix.lower() == ".pdf":
        with path.open("rb") as stream:
            reader = PdfReader(stream)
            if reader.is_encrypted:
                raise ValueError("Choose an unprotected PDF.")
            return [
                Document(page_content=(page.extract_text() or "").strip(),
                         metadata={**source, "page": i, "total_pages": len(reader.pages)})
                for i, page in enumerate(reader.pages, 1)
            ]
    if path.suffix.lower() == ".txt":
        return [Document(page_content=path.read_text(encoding="utf-8-sig").strip(),
                         metadata=source)]
    raise ValueError("Choose a PDF or UTF-8 text file.")


def load_all(folder):
    """Load every PDF page and text file in a directory in filename order."""
    return [doc for path in sorted(Path(folder).iterdir())
            if path.is_file() and path.suffix.lower() in {".pdf", ".txt"}
            for doc in load_notes(path)]


def load_web(path):
    """Read a saved web page offline, without scripts or navigation."""
    path = Path(path)
    page = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    for tag in page.select("script, style, nav, noscript"):
        tag.decompose()
    text = (page.main or page.body or page).get_text(" ", strip=True)
    title = page.title.get_text(strip=True) if page.title else path.stem
    return [Document(page_content=text, metadata={"source": path.name, "title": title})]
