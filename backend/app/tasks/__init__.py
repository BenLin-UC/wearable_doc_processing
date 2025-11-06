from celery import Celery
from app.config import settings

celery_app = Celery(
    "constructcam",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Pacific/Auckland',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max per task
    worker_prefetch_multiplier=1,  # Process one task at a time per worker
)

# Import tasks to register them
from app.tasks.process_video import process_video_task
from app.tasks.generate_report import generate_report_task
