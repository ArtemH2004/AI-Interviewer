"""Application composition; run with uvicorn backend.api.server:app."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware

from backend.services.embedding_service import EmbeddingService
from backend.services.qwen_service import QwenService
from backend.services.transcription_service import TranscriptionService
from backend.managers.whisper_manager import WhisperManager

from .controller import InterviewController


@asynccontextmanager
async def lifespan(application: FastAPI):
    models = application.state.controller.transcription.models
    await run_in_threadpool(models.load)
    try:
        yield
    finally:
        await run_in_threadpool(models.release)


def create_app(controller: InterviewController | None = None) -> FastAPI:
    if controller is None:
        controller = InterviewController(
            TranscriptionService(WhisperManager()), QwenService(), EmbeddingService()
        )
    application = FastAPI(title="AI Interview Assistant API", lifespan=lifespan)
    application.state.controller = controller
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(controller.router)
    return application


app = create_app()
