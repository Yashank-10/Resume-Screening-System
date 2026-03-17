from pathlib import Path
import PyPDF2
from docx import Document

class ResumeParser:
    def __init__(self, supported_formats=None, text_encoding: str = "utf-8"):
        self.supported_formats = [fmt.lower() for fmt in (supported_formats or ["pdf", "docx", "txt"])]
        self.text_encoding = text_encoding

    def extract(self, file_path: str) -> str:
        path = Path(file_path)
        extension = path.suffix.lower().lstrip('.')

        if extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {extension}")

        if extension == 'pdf':
            return self._extract_pdf(path)
        elif extension == 'docx':
            return self._extract_docx(path)
        elif extension == "txt":
            return self._extract_txt(path)
        raise ValueError(f"No extractor configured for format: {extension}")

    def _extract_pdf(self, file_path: Path) -> str:
        text = ""
        with open(file_path, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()

    def _extract_docx(self, file_path: Path) -> str:
        doc = Document(file_path)
        return "\n".join(
            para.text for para in doc.paragraphs
        ).strip()

    def _extract_txt(self, file_path: Path) -> str:
        with open(file_path, "r", encoding=self.text_encoding) as file:
            return file.read().strip()
