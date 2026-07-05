from pathlib import Path
from datetime import datetime

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from app.models.schemas import DocumentDraft


class DocumentService:
    def __init__(self):
        self.output_dir = Path("output")
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def generate(
        self,
        draft: DocumentDraft,
    ) -> Path:

        document = Document()

        # Configure default font
        normal_style = document.styles["Normal"]
        normal_style.font.name = "Arial"
        normal_style.font.size = Pt(11)

        # Document title
        title = document.add_heading(
            draft.title,
            level=0,
        )

        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Generated date
        date_paragraph = document.add_paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y')}"
        )

        date_paragraph.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        # Executive Summary
        document.add_heading(
            "Executive Summary",
            level=1,
        )

        document.add_paragraph(
            draft.executive_summary
        )

        # Assumptions
        document.add_heading(
            "Assumptions",
            level=1,
        )

        for assumption in draft.assumptions:
            document.add_paragraph(
                assumption,
                style="List Bullet",
            )

        # Main sections
        for section in draft.sections:

            document.add_heading(
                section.heading,
                level=1,
            )

            document.add_paragraph(
                section.content
            )

        # Recommendations
        document.add_heading(
            "Recommendations",
            level=1,
        )

        for recommendation in draft.recommendations:
            document.add_paragraph(
                recommendation,
                style="List Bullet",
            )

        # Conclusion
        document.add_heading(
            "Conclusion",
            level=1,
        )

        document.add_paragraph(
            draft.conclusion
        )

        # Safe filename
        safe_title = "".join(
            character
            if character.isalnum()
            else "_"
            for character in draft.title
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = (
            f"{safe_title}_{timestamp}.docx"
        )

        output_path = (
            self.output_dir / filename
        )

        document.save(output_path)

        return output_path