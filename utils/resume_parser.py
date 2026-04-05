"""
AI Job Analyzer — Resume Parser
=================================
Extracts text from PDF and DOCX files.
"""

import io
import re


def parse_pdf(file) -> str:
    """Extract text from a PDF file."""
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(file)
        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception as e:
        return f"[Error parsing PDF: {e}]"


def parse_docx(file) -> str:
    """Extract text from a DOCX file."""
    try:
        from docx import Document
        doc = Document(file)
        text_parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        # Also extract from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    text_parts.append(row_text)
        return "\n".join(text_parts)
    except Exception as e:
        return f"[Error parsing DOCX: {e}]"


def parse_resume_file(file, filename: str) -> str:
    """Parse a resume file based on its extension."""
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext == "pdf":
        return parse_pdf(file)
    elif ext in ("docx", "doc"):
        return parse_docx(file)
    else:
        # Try to read as plain text
        try:
            if hasattr(file, "read"):
                return file.read().decode("utf-8", errors="ignore")
            return str(file)
        except Exception:
            return "[Unsupported file format]"


def clean_text(text: str) -> str:
    """Normalize whitespace and clean up text."""
    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)
    # Remove non-printable characters
    text = re.sub(r"[^\x20-\x7E\n\r\t]", "", text)
    return text.strip()


def extract_email(text: str) -> str | None:
    """Extract email address from text."""
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else None


def extract_phone(text: str) -> str | None:
    """Extract phone number from text."""
    match = re.search(r"[\+]?[(]?[0-9]{1,4}[)]?[-\s\./0-9]{7,15}", text)
    return match.group(0).strip() if match else None


def extract_sections(text: str) -> dict:
    """
    Attempt to split resume text into common sections.
    Returns a dict with section names as keys.
    """
    sections = {
        "contact": "",
        "summary": "",
        "experience": "",
        "education": "",
        "skills": "",
        "projects": "",
        "certifications": "",
        "other": "",
    }

    # Common section headers
    section_patterns = {
        "summary": r"(?:summary|objective|about|profile|overview)",
        "experience": r"(?:experience|work\s*history|employment|professional\s*experience)",
        "education": r"(?:education|academic|qualification|degree)",
        "skills": r"(?:skills|technical\s*skills|competencies|technologies|tools)",
        "projects": r"(?:projects|portfolio|work\s*samples)",
        "certifications": r"(?:certifications?|licenses?|credentials)",
    }

    lines = text.split("\n")
    current_section = "contact"

    for line in lines:
        line_lower = line.strip().lower()
        matched = False
        for sec_name, pattern in section_patterns.items():
            if re.search(pattern, line_lower) and len(line.strip()) < 60:
                current_section = sec_name
                matched = True
                break
        if not matched:
            sections[current_section] += line + "\n"

    # Clean up
    for key in sections:
        sections[key] = sections[key].strip()

    return sections
