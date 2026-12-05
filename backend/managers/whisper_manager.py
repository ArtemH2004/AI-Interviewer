"""Thread-safe loading and release of the shared Whisper model."""
import logging
from threading import Lock

from backend.constants import (
    STATUS_LOADED,
    STATUS_NOT_LOADED,
    WHISPER_LOAD_ERROR_MESSAGE,
)

from backend.config import WHISPER_COMPUTE_TYPE, WHISPER_DEVICE, WHISPER_MODEL_NAME

from backend.services.whisper_service import WhisperService

logger = logging.getLogger(__name__)


class WhisperManager:
    def __init__(self):
        self.service: WhisperService | None = None
        self._lock = Lock()

    def load(self) -> WhisperService | None:
        """Retry failed initialization on the next request; serialize concurrent loads."""
        with self._lock:
            if self.service is None:
                try:
                    self.service = WhisperService(WHISPER_MODEL_NAME, WHISPER_DEVICE, WHISPER_COMPUTE_TYPE)
                except Exception:
                    logger.exception(WHISPER_LOAD_ERROR_MESSAGE)
            return self.service

    def release(self) -> None:
        """Drop the manager's reference to the model."""
        with self._lock:
            self.service = None

    @property
    def status(self) -> str:
        return STATUS_LOADED if self.service is not None else STATUS_NOT_LOADED
