"""
Extracts raw text from uploaded resume/JD files (PDF or DOCX).
"""
import io
import pdfplumber
import docx


def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_text_from_docx(file_bytes: bytes) -> str:
    document = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in document.paragraphs if p.text.strip())


def extract_text(filename: str, file_bytes: bytes) -> str:
    lower = filename.lower()
    try:
        if lower.endswith(".pdf"):
            return extract_text_from_pdf(file_bytes)
        elif lower.endswith(".docx"):
            return extract_text_from_docx(file_bytes)
    except Exception as exc:
        raise ValueError("The document could not be read. Upload a valid text-based PDF or DOCX.") from exc
    raise ValueError("Unsupported file type. Only .pdf and .docx are allowed.")
