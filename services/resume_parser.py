import io
import pdfplumber
from docx import Document

def parse_resume(filename: str, file_bytes: bytes):
    if filename.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() + "\n"
    elif filename.endswith(".docx"):
        doc = Document(io.BytesIO(file_bytes))
        text = "\n".join([para.text for para in doc.paragraphs])
    else:
        text = "Unsupported file format"

    return {
        "filename": filename,
        "text_snippet": text[:1000]  # Return snippet for now
    }
