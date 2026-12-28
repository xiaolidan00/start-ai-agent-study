from pathlib import Path
from pypdf import PdfReader
from docx import Document as WordDocument
"""
pip install pypdf  python-docx
"""


def load_pdf(path: str) -> list[dict]:
    reader = PdfReader(path)
    return [{
        "text": page.extract_text() or "",
        "source": path,
        "page": i + 1
    } for i, page in enumerate(reader.pages)]


def load_docx(path: str) -> list[dict]:
    doc = WordDocument(path)
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return [{"text": text, "source": path, "page": None}]


def load_markdown(path: str) -> list[dict]:
    text = Path(path).read_text(encoding="utf-8")
    return [{"text": text, "source": path, "page": None}]


print('-' * 30)
print(load_pdf('workspace/test.pdf'))
print('-' * 30)
print(load_docx('workspace/test.docx'))
print('-' * 30)
print(load_markdown('workspace/test.md'))
