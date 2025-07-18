"""
Document parser service for resume text extraction.

Supports PDF and DOCX formats using PyMuPDF, pdfplumber, and python-docx.
Extracts raw text, normalizes it, and attempts structured data extraction.
"""

import io
import re
from dataclasses import dataclass, field
from typing import Any

import structlog

logger = structlog.get_logger(__name__)


@dataclass
class ParsedResume:
    """Structured output from resume parsing."""

    raw_text: str = ""
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    summary: str | None = None
    skills: list[str] = field(default_factory=list)
    experience: list[dict[str, Any]] = field(default_factory=list)
    education: list[dict[str, Any]] = field(default_factory=list)
    certifications: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)
    extraction_metadata: dict[str, Any] = field(default_factory=dict)


class DocumentParserService:
    """Service for extracting text and structured data from resume documents."""

    # Section header patterns for structured extraction
    SECTION_PATTERNS = {
        "experience": re.compile(
            r"(?i)(?:work\s+)?experience|employment\s+history|professional\s+experience|work\s+history",
        ),
        "education": re.compile(
            r"(?i)education|academic|qualifications|degrees",
        ),
        "skills": re.compile(
            r"(?i)skills|technical\s+skills|competencies|technologies|tools",
        ),
        "summary": re.compile(
            r"(?i)summary|objective|profile|about\s+me|professional\s+summary",
        ),
        "certifications": re.compile(
            r"(?i)certifications?|licenses?|accreditations?",
        ),
        "projects": re.compile(
            r"(?i)projects|portfolio|personal\s+projects",
        ),
    }

    EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
    PHONE_PATTERN = re.compile(
        r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}"
    )
    URL_PATTERN = re.compile(
        r"https?://(?:www\.)?[-\w@:%.+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b[-\w()@:%+.~#?&/=]*"
    )
    LINKEDIN_PATTERN = re.compile(r"linkedin\.com/in/[\w-]+")
    GITHUB_PATTERN = re.compile(r"github\.com/[\w-]+")

    async def parse_pdf(self, file_content: bytes) -> ParsedResume:
        """Extract text from a PDF file using PyMuPDF with pdfplumber fallback.

        Args:
            file_content: Raw PDF bytes.

        Returns:
            ParsedResume with extracted content.
        """
        raw_text = ""
        metadata: dict[str, Any] = {"parser": "pymupdf", "pages": 0}

        try:
            # Primary: PyMuPDF (fitz)
            import fitz

            doc = fitz.open(stream=file_content, filetype="pdf")
            metadata["pages"] = len(doc)

            pages_text = []
            for page in doc:
                pages_text.append(page.get_text("text"))

            raw_text = "\n".join(pages_text)
            doc.close()

            # If PyMuPDF yields little text, try pdfplumber
            if len(raw_text.strip()) < 50:
                raw_text = await self._parse_pdf_pdfplumber(file_content)
                metadata["parser"] = "pdfplumber_fallback"

        except Exception as e:
            logger.warning("pymupdf_failed", error=str(e))
            try:
                raw_text = await self._parse_pdf_pdfplumber(file_content)
                metadata["parser"] = "pdfplumber"
            except Exception as e2:
                logger.error("pdf_parsing_failed", error=str(e2))
                metadata["error"] = str(e2)

        # Normalize and extract structured data
        raw_text = self._normalize_text(raw_text)
        parsed = self._extract_structured_data(raw_text)
        parsed.extraction_metadata = metadata

        return parsed

    async def _parse_pdf_pdfplumber(self, file_content: bytes) -> str:
        """Fallback PDF parser using pdfplumber."""
        import pdfplumber

        text_parts = []
        with pdfplumber.open(io.BytesIO(file_content)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

        return "\n".join(text_parts)

    async def parse_docx(self, file_content: bytes) -> ParsedResume:
        """Extract text from a DOCX file.

        Args:
            file_content: Raw DOCX bytes.

        Returns:
            ParsedResume with extracted content.
        """
        metadata: dict[str, Any] = {"parser": "python-docx"}

        try:
            from docx import Document

            doc = Document(io.BytesIO(file_content))

            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)

            # Also extract from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text)

            raw_text = "\n".join(paragraphs)
            metadata["paragraphs"] = len(doc.paragraphs)

        except Exception as e:
            logger.error("docx_parsing_failed", error=str(e))
            raw_text = ""
            metadata["error"] = str(e)

        raw_text = self._normalize_text(raw_text)
        parsed = self._extract_structured_data(raw_text)
        parsed.extraction_metadata = metadata

        return parsed

    async def parse(self, file_content: bytes, file_type: str) -> ParsedResume:
        """Parse a document based on file type.

        Args:
            file_content: Raw file bytes.
            file_type: File extension (e.g., '.pdf', '.docx').

        Returns:
            ParsedResume with extracted content.

        Raises:
            ValueError: If file type is not supported.
        """
        file_type = file_type.lower().lstrip(".")

        if file_type == "pdf":
            return await self.parse_pdf(file_content)
        elif file_type in ("docx", "doc"):
            return await self.parse_docx(file_content)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def _normalize_text(self, text: str) -> str:
        """Normalize extracted text by cleaning whitespace and formatting."""
        if not text:
            return ""

        # Replace multiple whitespace with single space within lines
        lines = text.split("\n")
        cleaned_lines = []

        for line in lines:
            # Collapse multiple spaces
            line = re.sub(r"[ \t]+", " ", line).strip()
            if line:
                cleaned_lines.append(line)

        # Collapse multiple blank lines
        result = "\n".join(cleaned_lines)
        result = re.sub(r"\n{3,}", "\n\n", result)

        return result.strip()

    def _extract_structured_data(self, raw_text: str) -> ParsedResume:
        """Extract structured information from raw text.

        Uses regex patterns and heuristics to identify contact info,
        skills, experience sections, etc.
        """
        parsed = ParsedResume(raw_text=raw_text)

        if not raw_text:
            return parsed

        # Extract contact information
        emails = self.EMAIL_PATTERN.findall(raw_text)
        if emails:
            parsed.email = emails[0]

        phones = self.PHONE_PATTERN.findall(raw_text)
        if phones:
            parsed.phone = phones[0].strip()

        # Extract URLs
        urls = self.URL_PATTERN.findall(raw_text)
        parsed.links = urls

        # Try to extract name (usually first non-empty line)
        lines = raw_text.split("\n")
        for line in lines[:5]:
            line = line.strip()
            if line and not self.EMAIL_PATTERN.search(line) and not self.PHONE_PATTERN.search(line):
                if len(line.split()) <= 5 and not any(c.isdigit() for c in line):
                    parsed.name = line
                    break

        # Extract sections
        sections = self._identify_sections(raw_text)

        # Extract skills from skills section
        if "skills" in sections:
            parsed.skills = self._extract_skills(sections["skills"])

        # Extract summary
        if "summary" in sections:
            parsed.summary = sections["summary"].strip()

        # Extract certifications
        if "certifications" in sections:
            certs = [
                line.strip()
                for line in sections["certifications"].split("\n")
                if line.strip() and len(line.strip()) > 3
            ]
            parsed.certifications = certs

        return parsed

    def _identify_sections(self, text: str) -> dict[str, str]:
        """Split resume text into labeled sections."""
        sections: dict[str, str] = {}
        lines = text.split("\n")

        current_section = None
        current_content: list[str] = []

        for line in lines:
            matched_section = None
            for section_name, pattern in self.SECTION_PATTERNS.items():
                if pattern.search(line) and len(line.strip()) < 60:
                    matched_section = section_name
                    break

            if matched_section:
                # Save previous section
                if current_section:
                    sections[current_section] = "\n".join(current_content)

                current_section = matched_section
                current_content = []
            elif current_section:
                current_content.append(line)

        # Save last section
        if current_section:
            sections[current_section] = "\n".join(current_content)

        return sections

    def _extract_skills(self, skills_text: str) -> list[str]:
        """Extract individual skills from a skills section."""
        skills = []

        # Try splitting by common delimiters
        for delimiter in [",", "|", "•", "·", "►", "■", "●", "\n"]:
            if delimiter in skills_text:
                parts = skills_text.split(delimiter)
                for part in parts:
                    skill = part.strip().strip("-•·►■●").strip()
                    if skill and len(skill) < 50 and len(skill) > 1:
                        skills.append(skill)
                if skills:
                    return skills

        # Fallback: split by newlines
        for line in skills_text.split("\n"):
            skill = line.strip().strip("-•·►■●").strip()
            if skill and len(skill) < 50 and len(skill) > 1:
                skills.append(skill)

        return skills


# Singleton instance
document_parser_service = DocumentParserService()
