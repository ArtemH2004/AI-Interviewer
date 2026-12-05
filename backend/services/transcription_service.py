"""Bounded audio upload processing and transcription."""
from http import HTTPStatus

from fastapi import HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from backend.constants import (
    AUDIO_TOO_LARGE_ERROR,
    EMPTY_AUDIO_ERROR,
    TRANSCRIPTION_ERROR_TEMPLATE,
    WHISPER_UNAVAILABLE_ERROR,
)

from backend.api.limits import MAX_AUDIO_UPLOAD_BYTES

from backend.managers.whisper_manager import WhisperManager


class TranscriptionService:
    def __init__(self, models: WhisperManager, max_audio_bytes: int = MAX_AUDIO_UPLOAD_BYTES):
        self.models = models
        self.max_audio_bytes = max_audio_bytes

    async def transcribe(self, audio: UploadFile) -> dict:
        audio_data = await self._read_audio(audio)
        model = await run_in_threadpool(self.models.load)
        if model is None:
            raise HTTPException(HTTPStatus.SERVICE_UNAVAILABLE, WHISPER_UNAVAILABLE_ERROR)
        try:
            result = await run_in_threadpool(model.transcribe, audio_data)
        except Exception as exc:
            raise HTTPException(HTTPStatus.INTERNAL_SERVER_ERROR, TRANSCRIPTION_ERROR_TEMPLATE.format(error=exc)) from exc
        return {"success": True, **result}

    async def _read_audio(self, audio: UploadFile) -> bytes:
        try:
            audio_data = await audio.read(self.max_audio_bytes + 1)
        finally:
            await audio.close()
        if not audio_data:
            raise HTTPException(HTTPStatus.BAD_REQUEST, EMPTY_AUDIO_ERROR)
        if len(audio_data) > self.max_audio_bytes:
            raise HTTPException(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, AUDIO_TOO_LARGE_ERROR)
        return audio_data
