from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Report
from app.schemas.report import ReportResponse
from app.tasks.generate_report import generate_report_task
from typing import List, Optional

router = APIRouter()


@router.get("/reports", response_model=List[ReportResponse])
async def get_reports(
    project_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all reports"""
    query = db.query(Report)
    if project_id:
        query = query.filter(Report.project_id == project_id)

    reports = query.offset(skip).limit(limit).all()
    return reports


@router.get("/reports/{report_id}", response_model=ReportResponse)
async def get_report(report_id: int, db: Session = Depends(get_db)):
    """Get single report by ID"""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.post("/reports/generate")
async def generate_report(project_id: int, date: str):
    """Trigger report generation for a specific date"""
    # Trigger Celery task
    task = generate_report_task.delay(project_id, date)

    return {
        "status": "processing",
        "task_id": task.id,
        "message": "Report generation started"
    }
