"""
Whisper STT (Speech-to-Text) сервис
"""
import io

from faster_whisper import WhisperModel

from backend.config import (
    MIN_SILENCE_DURATION_MILLISECONDS,
    TRANSCRIPTION_BEAM_SIZE,
    TRANSCRIPTION_VAD_ENABLED,
)
from backend.constants import WHISPER_LOADED_MESSAGE, WHISPER_LOADING_MESSAGE_TEMPLATE


class WhisperService:
    def __init__(self, model_size, device, compute_type):
        """
        Инициализация Whisper модели

        Args:
            model_size: tiny, base, small, medium, large-v3
            device: cpu, cuda или auto
            compute_type: int8, float16, float32 или default
        """
        print(WHISPER_LOADING_MESSAGE_TEMPLATE.format(
            model_size=model_size, device=device, compute_type=compute_type,
        ))
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
        )
        print(WHISPER_LOADED_MESSAGE)

    def transcribe(self, audio_data: bytes, language: str = None) -> dict:
        """
        Транскрипция аудио в текст

        Args:
            audio_data: байты аудио файла (WAV, WebM, MP3 и т.д. — формат определяется по содержимому)
            language: код языка ('ru', 'en') или None для автоопределения

        Returns:
            dict с полями:
                - text: распознанный текст
                - language: определённый язык
        """
        segments, info = self.model.transcribe(
            io.BytesIO(audio_data),
            language=language,
            beam_size=TRANSCRIPTION_BEAM_SIZE,
            vad_filter=TRANSCRIPTION_VAD_ENABLED,
            vad_parameters=dict(min_silence_duration_ms=MIN_SILENCE_DURATION_MILLISECONDS)
        )

        # segments — генератор: распознавание идёт по мере итерации
        return {
            "text": "".join(segment.text for segment in segments).strip(),
            "language": info.language,
        }
