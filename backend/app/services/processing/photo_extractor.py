import subprocess
import os
import logging
from typing import List, Dict, Optional
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import piexif
from datetime import datetime

logger = logging.getLogger(__name__)


class PhotoExtractor:
    """Extract photos from video at specific timestamps"""

    @staticmethod
    def extract_frame_at_timestamp(
        video_path: str,
        timestamp_seconds: float,
        output_path: str,
        resolution: str = "1920x1080"
    ) -> str:
        """
        Extract single frame from video at specific timestamp

        Args:
            video_path: Path to video file
            timestamp_seconds: Timestamp in seconds (e.g., 31523.5)
            output_path: Where to save extracted frame
            resolution: Output resolution (WxH)

        Returns:
            Path to extracted photo
        """
        command = [
            'ffmpeg',
            '-ss', str(timestamp_seconds),  # Seek to timestamp
            '-i', video_path,
            '-frames:v', '1',  # Extract 1 frame
            '-q:v', '2',  # JPEG quality (1=best, 31=worst)
            '-vf', f'scale={resolution}',  # Scale to resolution
            '-y',  # Overwrite
            output_path
        ]

        try:
            subprocess.run(command, check=True, capture_output=True)

            if not os.path.exists(output_path):
                raise RuntimeError("Frame extraction completed but file not found")

            logger.info(f"Extracted frame at {timestamp_seconds}s: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Frame extraction failed: {e.stderr}")
            raise RuntimeError(f"Frame extraction failed: {e.stderr}")

    @staticmethod
    def add_exif_metadata(
        image_path: str,
        metadata: Dict
    ) -> None:
        """
        Add EXIF metadata to photo

        Metadata dict can include:
        - timestamp: datetime object
        - gps_coordinates: (latitude, longitude) tuple
        - device_id: str
        - project_id: str
        - observation_description: str
        """
        try:
            # Load existing EXIF or create new
            try:
                exif_dict = piexif.load(image_path)
            except:
                exif_dict = {"0th": {}, "Exif": {}, "GPS": {}}

            # Add timestamp
            if 'timestamp' in metadata:
                dt = metadata['timestamp']
                if isinstance(dt, str):
                    dt = datetime.fromisoformat(dt)

                exif_dict["Exif"][piexif.ExifIFD.DateTimeOriginal] = dt.strftime("%Y:%m:%d %H:%M:%S")

            # Add GPS coordinates
            if 'gps_coordinates' in metadata:
                lat, lon = metadata['gps_coordinates']
                exif_dict["GPS"] = PhotoExtractor._gps_to_exif(lat, lon)

            # Add description
            if 'observation_description' in metadata:
                exif_dict["0th"][piexif.ImageIFD.ImageDescription] = metadata['observation_description'].encode('utf-8')

            # Add user comment with device/project info
            if 'device_id' in metadata or 'project_id' in metadata:
                comment = f"Device: {metadata.get('device_id', 'N/A')}, Project: {metadata.get('project_id', 'N/A')}"
                exif_dict["Exif"][piexif.ExifIFD.UserComment] = comment.encode('utf-8')

            # Write EXIF to image
            exif_bytes = piexif.dump(exif_dict)
            piexif.insert(exif_bytes, image_path)

            logger.info(f"Added EXIF metadata to: {image_path}")

        except Exception as e:
            logger.warning(f"Failed to add EXIF metadata: {e}")
            # Non-critical, continue without EXIF

    @staticmethod
    def _gps_to_exif(lat: float, lon: float) -> Dict:
        """Convert GPS decimal degrees to EXIF format"""
        def to_deg(value, loc):
            """Convert decimal degrees to degrees, minutes, seconds"""
            if value < 0:
                loc_value = loc[0]
            else:
                loc_value = loc[1]

            abs_value = abs(value)
            deg = int(abs_value)
            t1 = (abs_value - deg) * 60
            min = int(t1)
            sec = round((t1 - min) * 60, 5)

            return (deg, min, sec), loc_value

        lat_deg, lat_ref = to_deg(lat, ["S", "N"])
        lon_deg, lon_ref = to_deg(lon, ["W", "E"])

        gps_ifd = {
            piexif.GPSIFD.GPSLatitudeRef: lat_ref,
            piexif.GPSIFD.GPSLatitude: [(lat_deg[0], 1), (lat_deg[1], 1), (int(lat_deg[2] * 100), 100)],
            piexif.GPSIFD.GPSLongitudeRef: lon_ref,
            piexif.GPSIFD.GPSLongitude: [(lon_deg[0], 1), (lon_deg[1], 1), (int(lon_deg[2] * 100), 100)]
        }

        return gps_ifd

    @staticmethod
    def create_thumbnail(
        image_path: str,
        thumbnail_path: str,
        size: tuple = (400, 300)
    ) -> str:
        """Create thumbnail of image"""
        try:
            with Image.open(image_path) as img:
                img.thumbnail(size, Image.Resampling.LANCZOS)
                img.save(thumbnail_path, "JPEG", quality=85)

            logger.info(f"Created thumbnail: {thumbnail_path}")
            return thumbnail_path

        except Exception as e:
            logger.error(f"Thumbnail creation failed: {e}")
            raise
