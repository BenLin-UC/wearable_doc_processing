from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import List, Dict
import logging
from datetime import datetime
from app.models import Observation, Project, Media
from app.database import SessionLocal
import os
import subprocess

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate construction site reports in Word/PDF format"""

    def __init__(self, template_path: str = None):
        """
        Initialize report generator

        Args:
            template_path: Optional path to custom Word template
        """
        self.template_path = template_path

    def generate_daily_field_report(
        self,
        project_id: int,
        report_date: datetime,
        observations: List[Observation],
        output_path: str
    ) -> str:
        """
        Generate daily field report

        Args:
            project_id: Project ID
            report_date: Date of report
            observations: List of observations for the day
            output_path: Where to save report (.docx)

        Returns:
            Path to generated report
        """
        db = SessionLocal()

        try:
            # Get project details
            project = db.query(Project).filter_by(id=project_id).first()

            # Create document
            if self.template_path:
                doc = Document(self.template_path)
            else:
                doc = Document()

            # Add title
            title = doc.add_heading('Daily Field Report', level=1)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Project info table
            doc.add_heading('Project Information', level=2)
            table = doc.add_table(rows=4, cols=2)
            table.style = 'Light Grid Accent 1'

            # Populate project info
            cells = table.rows[0].cells
            cells[0].text = 'Project Name'
            cells[1].text = project.name

            cells = table.rows[1].cells
            cells[0].text = 'Date'
            cells[1].text = report_date.strftime('%d %B %Y')

            cells = table.rows[2].cells
            cells[0].text = 'Site Manager'
            cells[1].text = project.manager_name or 'N/A'

            cells = table.rows[3].cells
            cells[0].text = 'Location'
            cells[1].text = project.location or 'N/A'

            doc.add_paragraph()  # Spacing

            # Group observations by type
            by_type = self._group_observations_by_type(observations)

            # Safety Concerns section
            if by_type.get('safety_concern'):
                self._add_observation_section(
                    doc,
                    'Safety Concerns',
                    by_type['safety_concern'],
                    include_photos=True
                )

            # Quality Issues section
            if by_type.get('issue'):
                self._add_observation_section(
                    doc,
                    'Quality Issues',
                    by_type['issue'],
                    include_photos=True
                )

            # Tasks Completed/Identified section
            if by_type.get('task'):
                self._add_observation_section(
                    doc,
                    'Tasks',
                    by_type['task'],
                    include_photos=False
                )

            # Action Items section
            if by_type.get('action_item'):
                self._add_observation_section(
                    doc,
                    'Action Items',
                    by_type['action_item'],
                    include_photos=False
                )

            # Summary section
            doc.add_page_break()
            doc.add_heading('Summary', level=2)
            summary = doc.add_paragraph()
            summary.add_run(f"Total Observations: {len(observations)}\n")
            summary.add_run(f"Safety Concerns: {len(by_type.get('safety_concern', []))}\n")
            summary.add_run(f"Issues: {len(by_type.get('issue', []))}\n")
            summary.add_run(f"Tasks: {len(by_type.get('task', []))}\n")
            summary.add_run(f"Action Items: {len(by_type.get('action_item', []))}\n")

            # Save document
            doc.save(output_path)
            logger.info(f"Generated report: {output_path}")

            return output_path

        finally:
            db.close()

    def _group_observations_by_type(self, observations: List[Observation]) -> Dict:
        """Group observations by type"""
        grouped = {}
        for obs in observations:
            if obs.type not in grouped:
                grouped[obs.type] = []
            grouped[obs.type].append(obs)
        return grouped

    def _add_observation_section(
        self,
        doc: Document,
        title: str,
        observations: List[Observation],
        include_photos: bool = True
    ):
        """Add observation section to document"""
        doc.add_heading(title, level=2)

        for obs in observations:
            # Location as bold prefix
            p = doc.add_paragraph()
            p.add_run(f"{obs.location}: ").bold = True
            p.add_run(obs.description)

            # Metadata in smaller font
            meta = doc.add_paragraph()
            meta.style = 'Caption'
            meta_text = f"Time: {obs.timestamp.strftime('%I:%M %p')}"

            if obs.severity:
                meta_text += f" | Severity: {obs.severity.title()}"

            if obs.assigned_to:
                meta_text += f" | Assigned to: {obs.assigned_to}"

            if obs.due_date:
                meta_text += f" | Due: {obs.due_date.strftime('%d %B %Y')}"

            meta.text = meta_text

            # Add photo if available and requested
            if include_photos and obs.media:
                for media in obs.media:
                    if media.media_type == 'photo':
                        try:
                            # Download photo from S3
                            from app.services.storage.factory import get_storage_provider
                            storage = get_storage_provider()

                            temp_photo_path = f"/tmp/{os.path.basename(media.file_path)}"
                            storage.download_file(media.file_path, temp_photo_path)

                            # Insert into document
                            doc.add_picture(temp_photo_path, width=Inches(4))

                            # Clean up
                            if os.path.exists(temp_photo_path):
                                os.remove(temp_photo_path)

                        except Exception as e:
                            logger.warning(f"Failed to insert photo: {e}")

            doc.add_paragraph()  # Spacing between observations

    def convert_to_pdf(self, docx_path: str, pdf_path: str) -> str:
        """
        Convert Word document to PDF

        Uses LibreOffice headless mode (requires LibreOffice installed)
        """
        try:
            # Use LibreOffice to convert
            subprocess.run([
                'libreoffice',
                '--headless',
                '--convert-to', 'pdf',
                '--outdir', os.path.dirname(pdf_path),
                docx_path
            ], check=True, capture_output=True)

            logger.info(f"Converted to PDF: {pdf_path}")
            return pdf_path

        except subprocess.CalledProcessError as e:
            logger.error(f"PDF conversion failed: {e}")
            raise RuntimeError(f"PDF conversion failed: {e.stderr}")
