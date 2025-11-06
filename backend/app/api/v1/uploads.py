from fastapi import APIRouter, UploadFile, File, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.storage.factory import get_storage_provider
from app.tasks.process_video import process_video_task
from app.models import Device, Project
from app.schemas.upload import UploadResponse
import logging
from datetime import datetime
import os

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/upload", response_model=UploadResponse)
async def upload_video(
    device_serial: str,
    project_id: int,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload video from device and trigger processing pipeline

    Expected file naming: YYYYMMDD_device-XXXX_HHMMSS.mp4
    """
    # Validate device exists
    device = db.query(Device).filter_by(serial_number=device_serial).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    # Validate project exists
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Generate remote path
    upload_date = datetime.now().strftime("%Y/%m/%d")
    filename = file.filename
    remote_path = f"{project.organization_id}/raw/{upload_date}/{filename}"

    # Save uploaded file temporarily
    temp_path = f"/tmp/{filename}"
    with open(temp_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    logger.info(f"Received upload: {filename} ({len(content)} bytes)")

    # Upload to S3
    storage = get_storage_provider()
    try:
        s3_url = storage.upload_file(
            local_path=temp_path,
            remote_path=remote_path,
            metadata={
                'device_serial': device_serial,
                'project_id': str(project_id),
                'upload_date': datetime.now().isoformat()
            }
        )
    except Exception as e:
        logger.error(f"Storage upload failed: {e}")
        raise HTTPException(status_code=500, detail="Upload failed")
    finally:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)

    # Trigger background processing
    background_tasks.add_task(
        process_video_task.delay,
        remote_path=remote_path,
        device_id=device.id,
        project_id=project_id
    )

    logger.info(f"Queued processing for: {remote_path}")

    return UploadResponse(
        status="success",
        message="Upload successful, processing started",
        remote_path=remote_path,
        s3_url=s3_url,
        device=device_serial,
        project=project.name
    )


@router.get("/upload/status/{remote_path:path}")
async def get_upload_status(remote_path: str):
    """
    Check processing status of uploaded video

    TODO: Implement Celery task status checking
    """
    return {
        "remote_path": remote_path,
        "status": "processing",
        "message": "Status checking not yet implemented"
    }
