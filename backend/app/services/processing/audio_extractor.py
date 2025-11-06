import subprocess
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class AudioExtractor:
    """Extract audio from video files using FFmpeg"""

    @staticmethod
    def extract_audio(
        video_path: str,
        output_path: Optional[str] = None,
        format: str = "mp3",
        bitrate: str = "192k"
    ) -> str:
        """
        Extract audio from video file

        Args:
            video_path: Path to input video file
            output_path: Path for output audio file (generated if not provided)
            format: Audio format (mp3, wav, flac)
            bitrate: Audio bitrate for compressed formats

        Returns:
            Path to extracted audio file
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")

        # Generate output path if not provided
        if not output_path:
            base_name = os.path.splitext(video_path)[0]
            output_path = f"{base_name}.{format}"

        # FFmpeg command
        command = [
            'ffmpeg',
            '-i', video_path,          # Input file
            '-vn',                      # No video
            '-acodec', 'libmp3lame' if format == 'mp3' else 'pcm_s16le',
            '-b:a', bitrate,            # Audio bitrate
            '-ar', '16000',             # Sample rate (16kHz for Whisper)
            '-ac', '1',                 # Mono channel
            '-y',                       # Overwrite output
            output_path
        ]

        try:
            logger.info(f"Extracting audio from: {video_path}")
            result = subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True
            )

            # Check output file exists
            if not os.path.exists(output_path):
                raise RuntimeError("FFmpeg completed but output file not found")

            file_size = os.path.getsize(output_path)
            logger.info(f"Audio extracted successfully: {output_path} ({file_size} bytes)")

            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg extraction failed: {e.stderr}")
            raise RuntimeError(f"Audio extraction failed: {e.stderr}")

    @staticmethod
    def get_audio_duration(audio_path: str) -> float:
        """Get duration of audio file in seconds"""
        command = [
            'ffprobe',
            '-i', audio_path,
            '-show_entries', 'format=duration',
            '-v', 'quiet',
            '-of', 'csv=p=0'
        ]

        result = subprocess.run(command, capture_output=True, text=True)
        return float(result.stdout.strip())

    @staticmethod
    def apply_noise_reduction(audio_path: str, output_path: Optional[str] = None) -> str:
        """
        Apply basic noise reduction (high-pass filter for construction noise)

        Removes low-frequency rumble (<100 Hz) common in construction sites
        """
        if not output_path:
            base_name = os.path.splitext(audio_path)[0]
            output_path = f"{base_name}_cleaned.mp3"

        command = [
            'ffmpeg',
            '-i', audio_path,
            '-af', 'highpass=f=100,lowpass=f=3000',  # Band-pass filter for speech
            '-y',
            output_path
        ]

        try:
            subprocess.run(command, check=True, capture_output=True)
            logger.info(f"Noise reduction applied: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.warning(f"Noise reduction failed, using original: {e}")
            return audio_path  # Return original if noise reduction fails
