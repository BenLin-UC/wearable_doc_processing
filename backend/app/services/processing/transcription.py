import openai
from typing import Dict, List, Optional
import logging
import os
import math
from app.config import settings

logger = logging.getLogger(__name__)


class TranscriptionService:
    """Transcribe audio using OpenAI Whisper API"""

    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY

    def transcribe_audio(
        self,
        audio_path: str,
        language: str = "en",
        prompt: Optional[str] = None
    ) -> Dict:
        """
        Transcribe audio file using Whisper API

        Args:
            audio_path: Path to audio file
            language: Language code (en for English)
            prompt: Optional context for transcription

        Returns:
            Dict with transcript text and metadata
        """
        file_size = os.path.getsize(audio_path)
        max_size = 25 * 1024 * 1024  # 25 MB limit

        if file_size > max_size:
            logger.warning(f"Audio file too large ({file_size} bytes), chunking required")
            return self._transcribe_large_file(audio_path, language, prompt)

        try:
            logger.info(f"Transcribing audio: {audio_path}")

            with open(audio_path, 'rb') as audio_file:
                response = openai.Audio.transcribe(
                    model="whisper-1",
                    file=audio_file,
                    language=language,
                    response_format="verbose_json",  # Get timestamps and confidence
                    prompt=prompt or self._get_construction_prompt()
                )

            result = {
                'text': response['text'],
                'language': response.get('language', language),
                'duration': response.get('duration'),
                'segments': response.get('segments', []),
                'word_count': len(response['text'].split()),
                'avg_confidence': self._calculate_avg_confidence(response.get('segments', []))
            }

            logger.info(f"Transcription complete: {result['word_count']} words, "
                       f"confidence: {result['avg_confidence']:.2f}")

            return result

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise RuntimeError(f"Transcription failed: {e}")

    def _transcribe_large_file(
        self,
        audio_path: str,
        language: str,
        prompt: Optional[str]
    ) -> Dict:
        """
        Transcribe large audio file by chunking

        Splits audio into 10-minute segments, transcribes each, concatenates results
        """
        # TODO: Implement audio chunking with pydub or FFmpeg
        # For MVP, raise error if file too large
        raise NotImplementedError("Large file transcription not yet implemented. "
                                 "Please split audio files < 25MB for now.")

    @staticmethod
    def _get_construction_prompt() -> str:
        """
        Provide context prompt to improve construction vocabulary recognition
        """
        return (
            "This is a construction site manager's voice notes from a daily site tour. "
            "Common terms include: rebar, formwork, scaffolding, drywall, PPE, OSHA, "
            "grid lines (e.g., Grid B4), safety concerns, quality issues, and task assignments."
        )

    @staticmethod
    def _calculate_avg_confidence(segments: List[Dict]) -> float:
        """Calculate average confidence from Whisper segments"""
        if not segments:
            return 0.0

        # Note: Whisper verbose_json doesn't always include confidence scores
        # If available, calculate average; otherwise return 1.0 (assume high quality)
        confidences = [seg.get('confidence', 1.0) for seg in segments]
        return sum(confidences) / len(confidences) if confidences else 1.0

    def apply_construction_corrections(self, transcript: str) -> str:
        """
        Apply post-processing corrections for common construction misrecognitions
        """
        from app.utils.construction_vocab import CONSTRUCTION_VOCAB_CORRECTIONS
        import re

        corrected = transcript
        for pattern, replacement in CONSTRUCTION_VOCAB_CORRECTIONS.items():
            corrected = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)

        return corrected
