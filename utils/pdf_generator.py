"""
AI Job Analyzer — PDF Generator
=================================
Generates professional, ATS-friendly resume PDFs using fpdf2.
"""

import io
import re
from fpdf import FPDF


def sanitize_text(text: str) -> str:
    """Replace common unicode chars with ASCII equivalents for standard FPDF fonts."""
    if not isinstance(text, str):
        text = str(text)
    replacements = {
        '•': '-', '●': '-', '▪': '-', '❖': '-', '✓': '-',
        '“': '"', '”': '"', '‘': "'", '’': "'",
        '–': '-', '—': '-', '…': '...',
        '™': '(TM)', '©': '(C)', '®': '(R)'
    }
    for search, replace in replacements.items():
        text = text.replace(search, replace)
    
    # Strip any remaining non-latin1 characters
    return text.encode('latin-1', 'replace').decode('latin-1')


class ResumePDF(FPDF):
    """Custom PDF class for resume generation."""

    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        pass  # No header — clean resume style

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def add_section_title(self, title: str):
        """Add a section header with a line underneath."""
        title = sanitize_text(title)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(40, 40, 40)
        self.cell(0, 8, title.upper(), new_x="LMARGIN", new_y="NEXT")
        # Line
        self.set_draw_color(100, 100, 255)
        self.set_line_width(0.5)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def add_body_text(self, text: str):
        """Add body text."""
        text = sanitize_text(text)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(60, 60, 60)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def add_bullet(self, text: str):
        """Add a bullet point."""
        text = sanitize_text(text)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(60, 60, 60)
        bullet = "-  "
        self.cell(10, 5.5, bullet)
        self.multi_cell(0, 5.5, text)
        self.ln(1)


def generate_resume_pdf(resume_data: dict) -> bytes:
    """
    Generate a professional resume PDF.

    Args:
        resume_data: {
            name, email, phone, summary,
            experience (str or list), education (str or list),
            skills (list), projects (str or list)
        }

    Returns:
        PDF as bytes
    """
    pdf = ResumePDF()
    pdf.add_page()

    # ── Name Header ──
    name = sanitize_text(resume_data.get("name", "Your Name"))
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 12, name, new_x="LMARGIN", new_y="NEXT", align="C")

    # ── Contact Info ──
    contact_parts = []
    if resume_data.get("email"):
        contact_parts.append(sanitize_text(resume_data["email"]))
    if resume_data.get("phone"):
        contact_parts.append(sanitize_text(resume_data["phone"]))
    if contact_parts:
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 7, "  |  ".join(contact_parts), new_x="LMARGIN", new_y="NEXT", align="C")

    pdf.ln(6)

    # ── Professional Summary ──
    summary = resume_data.get("summary", "")
    if summary:
        pdf.add_section_title("Professional Summary")
        pdf.add_body_text(summary)
        pdf.ln(2)

    # ── Experience ──
    experience = resume_data.get("experience", "")
    if experience:
        pdf.add_section_title("Experience")
        if isinstance(experience, list):
            for item in experience:
                pdf.add_bullet(str(item))
        else:
            for line in str(experience).split("\n"):
                line = line.strip()
                if line:
                    if line.startswith(("•", "-", "*")):
                        pdf.add_bullet(line.lstrip("•-* "))
                    else:
                        pdf.add_body_text(line)
        pdf.ln(2)

    # ── Education ──
    education = resume_data.get("education", "")
    if education:
        pdf.add_section_title("Education")
        if isinstance(education, list):
            for item in education:
                pdf.add_bullet(str(item))
        else:
            pdf.add_body_text(str(education))
        pdf.ln(2)

    # ── Skills ──
    skills = resume_data.get("skills", [])
    if skills:
        pdf.add_section_title("Skills")
        if isinstance(skills, list):
            # Display in a compact format
            skills_text = "  •  ".join(skills)
            pdf.add_body_text(skills_text)
        else:
            pdf.add_body_text(str(skills))
        pdf.ln(2)

    # ── Projects ──
    projects = resume_data.get("projects", "")
    if projects:
        pdf.add_section_title("Projects")
        if isinstance(projects, list):
            for item in projects:
                pdf.add_bullet(str(item))
        else:
            for line in str(projects).split("\n"):
                line = line.strip()
                if line:
                    if line.startswith(("•", "-", "*")):
                        pdf.add_bullet(line.lstrip("•-* "))
                    else:
                        pdf.add_body_text(line)
        pdf.ln(2)

    # ── ATS Keywords ──
    ats_keywords = resume_data.get("ats_keywords", [])
    if ats_keywords:
        pdf.add_section_title("Key Competencies")
        keywords_text = sanitize_text("  |  ".join(ats_keywords))
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(80, 80, 80)
        pdf.multi_cell(0, 5, keywords_text, align="C")

    # Output
    return pdf.output()
