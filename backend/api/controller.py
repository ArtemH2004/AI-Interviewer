"""HTTP routes delegating to model services."""
from fastapi import APIRouter, File, UploadFile

from backend.config import EMBEDDING_MODEL_NAME, QWEN_MODEL_NAME, WHISPER_MODEL_NAME
from backend.services.embedding_service import EmbeddingService
from backend.services.qwen_service import QwenService
from backend.services.transcription_service import TranscriptionService

from .schemas import QuestionRequest


class InterviewController:
    def __init__(self, transcription: TranscriptionService, qwen: QwenService, embedding: EmbeddingService):
        self.transcription = transcription
        self.qwen = qwen
        self.embedding = embedding
        self.router = APIRouter()
        self.router.add_api_route("/api/transcribe", self.transcribe_audio, methods=["POST"])
        self.router.add_api_route("/api/generate-answer", self.generate_answer, methods=["POST"])
        self.router.add_api_route("/api/health", self.health_check, methods=["GET"])

    async def transcribe_audio(self, audio: UploadFile = File(...)) -> dict:
        return await self.transcription.transcribe(audio)

    async def generate_answer(self, request: QuestionRequest) -> dict:
        context = await self.embedding.select_context(request.text, request.context.strip())
        return await self.qwen.generate_answer(request.text, request.language, context)

    async def health_check(self) -> dict:
        return {
            "status": "healthy",
            "models": {
                "whisper": self.transcription.models.status,
                "qwen": await self.qwen.health(),
                "embedding": await self.embedding.health(),
            },
            "whisper_model": WHISPER_MODEL_NAME,
            "qwen_model": QWEN_MODEL_NAME,
            "embedding_model": EMBEDDING_MODEL_NAME,
        }
