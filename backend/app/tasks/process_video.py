from celery import Task
from app.tasks import celery_app
from app.database import SessionLocal
from app.models import Device, Project, Observation, Media
from app.services.storage.factory import get_storage_provider
from app.services.processing.audio_extractor import AudioExtractor
from app.services.processing.transcription import TranscriptionService
from app.services.processing.extraction import ExtractionService
from app.services.processing.photo_extractor import PhotoExtractor
import logging
import os
import tempfile
from datetime import datetime

logger = logging.getLogger(__name__)


class DatabaseTask(Task):
    """Base task with database session handling"""

    def __call__(self, *args, **kwargs):
        """Wrap task execution with database session"""
        db = SessionLocal()
        try:
            return super().__call__(*args, **kwargs)
        finally:
            db.close()


@celery_app.task(base=DatabaseTask, bind=True, name="process_video")
def process_video_task(self, remote_path: str, device_id: int, project_id: int):
    """
    Main video processing pipeline

    Steps:
    1. Download video from S3
    2. Extract audio
    3. Transcribe with Whisper
    4. Extract observations with Claude
    5. Extract photos for each observation
    6. Save to database
    7. Clean up temp files
    """
    db = SessionLocal()

    try:
        logger.info(f"Starting video processing: {remote_path}")

        # Update task state
        self.update_state(state='PROCESSING', meta={'step': 'downloading'})

        # 1. Download video
        storage = get_storage_provider()
        with tempfile.TemporaryDirectory() as temp_dir:
            video_path = os.path.join(temp_dir, "video.mp4")
            storage.download_file(remote_path, video_path)
            logger.info(f"Downloaded video: {video_path}")

            # 2. Extract audio
            self.update_state(state='PROCESSING', meta={'step': 'audio_extraction'})
            extractor = AudioExtractor()
            audio_path = extractor.extract_audio(video_path)

            # Apply noise reduction
            cleaned_audio = extractor.apply_noise_reduction(audio_path)
            logger.info(f"Extracted audio: {cleaned_audio}")

            # 3. Transcribe
            self.update_state(state='PROCESSING', meta={'step': 'transcription'})
            transcription_service = TranscriptionService()
            transcript_result = transcription_service.transcribe_audio(cleaned_audio)

            # Apply construction corrections
            corrected_text = transcription_service.apply_construction_corrections(
                transcript_result['text']
            )
            transcript_result['text'] = corrected_text

            logger.info(f"Transcription complete: {transcript_result['word_count']} words")

            # 4. Extract observations
            self.update_state(state='PROCESSING', meta={'step': 'extraction'})
            extraction_service = ExtractionService()

            # Get project details
            project = db.query(Project).filter_by(id=project_id).first()

            observations_data = extraction_service.extract_observations(
                transcript=transcript_result['text'],
                date=datetime.now().strftime("%Y-%m-%d"),
                project_name=project.name
            )

            logger.info(f"Extracted {len(observations_data['items'])} observations")

            # 5. Save observations to database
            self.update_state(state='PROCESSING', meta={'step': 'saving'})

            observation_records = []
            for obs_data in observations_data['items']:
                observation = Observation(
                    project_id=project_id,
                    device_id=device_id,
                    type=obs_data['type'],
                    category=obs_data.get('category'),
                    location=obs_data.get('location'),
                    description=obs_data['description'],
                    severity=obs_data.get('severity'),
                    status=obs_data.get('status', 'open'),
                    assigned_to=obs_data.get('assigned_to'),
                    due_date=datetime.fromisoformat(obs_data['due_date']) if obs_data.get('due_date') else None,
                    timestamp=datetime.now(),
                    transcript_text=transcript_result['text'],
                    confidence_score=obs_data.get('confidence', 0.0),
                    requires_review=obs_data.get('requires_review', False),
                    metadata={
                        'transcription': transcript_result,
                        'extraction': obs_data
                    }
                )

                db.add(observation)
                observation_records.append(observation)

            db.commit()

            # 6. Extract photos for observations (if video timestamp available)
            self.update_state(state='PROCESSING', meta={'step': 'photo_extraction'})
            photo_extractor = PhotoExtractor()

            for observation in observation_records:
                if observation.video_timestamp_seconds:
                    try:
                        # Extract frame
                        photo_filename = f"obs_{observation.id}_{int(observation.video_timestamp_seconds)}.jpg"
                        photo_path = os.path.join(temp_dir, photo_filename)

                        photo_extractor.extract_frame_at_timestamp(
                            video_path=video_path,
                            timestamp_seconds=observation.video_timestamp_seconds,
                            output_path=photo_path
                        )

                        # Add EXIF metadata
                        photo_extractor.add_exif_metadata(photo_path, {
                            'timestamp': observation.timestamp,
                            'gps_coordinates': (observation.latitude, observation.longitude) if observation.latitude else None,
                            'device_id': str(device_id),
                            'project_id': str(project_id),
                            'observation_description': observation.description
                        })

                        # Create thumbnail
                        thumb_path = os.path.join(temp_dir, f"thumb_{photo_filename}")
                        photo_extractor.create_thumbnail(photo_path, thumb_path)

                        # Upload to S3
                        photo_date = observation.timestamp.strftime("%Y/%m/%d")
                        remote_photo_path = f"{project.organization_id}/photos/{photo_date}/{photo_filename}"
                        remote_thumb_path = f"{project.organization_id}/photos/{photo_date}/thumb_{photo_filename}"

                        photo_url = storage.upload_file(photo_path, remote_photo_path)
                        thumb_url = storage.upload_file(thumb_path, remote_thumb_path)

                        # Save media record
                        media = Media(
                            observation_id=observation.id,
                            media_type='photo',
                            file_path=remote_photo_path,
                            thumbnail_path=remote_thumb_path,
                            mime_type='image/jpeg',
                            file_size_bytes=os.path.getsize(photo_path),
                            width=1920,
                            height=1080
                        )
                        db.add(media)

                    except Exception as e:
                        logger.warning(f"Failed to extract photo for observation {observation.id}: {e}")

            db.commit()

            logger.info(f"Video processing complete: {remote_path}")

            return {
                'status': 'success',
                'remote_path': remote_path,
                'observations_count': len(observations_data['items']),
                'transcript_word_count': transcript_result['word_count']
            }

    except Exception as e:
        logger.error(f"Video processing failed: {e}", exc_info=True)
        db.rollback()
        raise

    finally:
        db.close()
