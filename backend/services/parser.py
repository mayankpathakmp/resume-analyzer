import re
import pdfplumber
from docx import Document


class ResumeParser:
    """Extracts and structures text from resume files."""

    SECTION_HEADERS = [
        "education",
        "experience",
        "work experience",
        "professional experience",
        "skills",
        "technical skills",
        "projects",
        "certifications",
        "summary",
        "objective",
        "achievements",
        "publications",
        "languages",
    ]

    EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    PHONE_PATTERN = re.compile(
        r"(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}"
    )
    LINKEDIN_PATTERN = re.compile(r"linkedin\.com/in/[\w-]+", re.IGNORECASE)
    GITHUB_PATTERN = re.compile(r"github\.com/[\w-]+", re.IGNORECASE)

    def extract_text(self, file_path: str, content_type: str) -> str:
        if content_type == "application/pdf":
            return self._extract_pdf(file_path)
        elif content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            return self._extract_docx(file_path)
        else:
            return self._extract_txt(file_path)

    def _extract_pdf(self, path: str) -> str:
        text = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        return "\n".join(text)

    def _extract_docx(self, path: str) -> str:
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    def _extract_txt(self, path: str) -> str:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    def parse(self, raw_text: str) -> dict:
        return {
            "raw_text": raw_text,
            "contact": self._extract_contact(raw_text),
            "sections": self._extract_sections(raw_text),
            "word_count": len(raw_text.split()),
            "line_count": len(raw_text.strip().splitlines()),
        }

    def _extract_contact(self, text: str) -> dict:
        emails = self.EMAIL_PATTERN.findall(text)
        phones = self.PHONE_PATTERN.findall(text)
        linkedin = self.LINKEDIN_PATTERN.findall(text)
        github = self.GITHUB_PATTERN.findall(text)

        return {
            "email": emails[0] if emails else None,
            "phone": phones[0] if phones else None,
            "linkedin": linkedin[0] if linkedin else None,
            "github": github[0] if github else None,
        }

    def _extract_sections(self, text: str) -> dict:
        sections = {}
        lines = text.split("\n")
        current_section = "header"
        current_content = []

        for line in lines:
            stripped = line.strip().lower()
            clean = re.sub(r"[^a-z\s]", "", stripped).strip()

            if clean in self.SECTION_HEADERS:
                if current_content:
                    sections[current_section] = "\n".join(current_content).strip()
                current_section = clean
                current_content = []
            else:
                current_content.append(line)

        if current_content:
            sections[current_section] = "\n".join(current_content).strip()

        return sections
