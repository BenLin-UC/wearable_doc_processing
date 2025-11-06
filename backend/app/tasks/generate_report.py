from celery import Task
from app.tasks import celery_app
from app.database import SessionLocal
from app.models import Observation, Project, Report
from app.services.report_generator import ReportGenerator
from app.services.storage.factory import get_storage_provider
from datetime import datetime, timedelta
import logging
import tempfile
import os

logger = logging.getLogger(__name__)


@celery_app.task(name="generate_report")
def generate_report_task(project_id: int, report_date: str):
    """
    Generate daily field report for project

    Args:
        project_id: Project ID
        report_date: Report date (YYYY-MM-DD)
    """
    db = SessionLocal()

    try:
        logger.info(f"Generating report for project {project_id}, date {report_date}")

        # Get observations for date
        date_obj = datetime.strptime(report_date, "%Y-%m-%d")
        observations = db.query(Observation).filter(
            Observation.project_id == project_id,
            Observation.timestamp >= date_obj,
            Observation.timestamp < date_obj + timedelta(days=1)
        ).all()

        if not observations:
            logger.warning(f"No observations found for {report_date}")
            return {'status': 'no_data', 'observations_count': 0}

        # Generate report
        generator = ReportGenerator()

        with tempfile.TemporaryDirectory() as temp_dir:
            docx_path = os.path.join(temp_dir, f"report_{report_date}.docx")

            generator.generate_daily_field_report(
                project_id=project_id,
                report_date=date_obj,
                observations=observations,
                output_path=docx_path
            )

            # Convert to PDF
            pdf_path = docx_path.replace('.docx', '.pdf')
            generator.convert_to_pdf(docx_path, pdf_path)

            # Upload to S3
            storage = get_storage_provider()
            project = db.query(Project).filter_by(id=project_id).first()

            remote_docx = f"{project.organization_id}/reports/{report_date}_report.docx"
            remote_pdf = f"{project.organization_id}/reports/{report_date}_report.pdf"

            docx_url = storage.upload_file(docx_path, remote_docx)
            pdf_url = storage.upload_file(pdf_path, remote_pdf)

            # Create report record
            report = Report(
                project_id=project_id,
                report_date=date_obj.date(),
                title=f"Daily Field Report - {report_date}",
                docx_path=remote_docx,
                pdf_path=remote_pdf,
                observation_count=len(observations),
                task_count=len([o for o in observations if o.type == 'task']),
                issue_count=len([o for o in observations if o.type == 'issue']),
                safety_concern_count=len([o for o in observations if o.type == 'safety_concern'])
            )

            db.add(report)
            db.commit()

            logger.info(f"Report generated: {remote_pdf}")

            return {
                'status': 'success',
                'report_id': report.id,
                'docx_url': docx_url,
                'pdf_url': pdf_url,
                'observations_count': len(observations)
            }

    except Exception as e:
        logger.error(f"Report generation failed: {e}", exc_info=True)
        db.rollback()
        raise

    finally:
        db.close()
