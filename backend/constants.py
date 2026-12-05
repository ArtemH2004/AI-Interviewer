"""Static API, model protocol, validation and message constants.

Environment-dependent settings and model tuning live in backend.config;
request limits live in backend.api.limits; prompts live in backend.prompts.
"""

API_TITLE = "AI Interview Assistant API"
TRANSCRIBE_ENDPOINT = "/api/transcribe"
GENERATE_ANSWER_ENDPOINT = "/api/generate-answer"
HEALTH_ENDPOINT = "/api/health"
CORS_ALLOW_ORIGINS = ("*",)
CORS_ALLOW_METHODS = ("*",)
CORS_ALLOW_HEADERS = ("*",)

OLLAMA_CHAT_ENDPOINT = "/api/chat"
OLLAMA_EMBED_ENDPOINT = "/api/embed"
OLLAMA_TAGS_ENDPOINT = "/api/tags"
SYSTEM_MESSAGE_ROLE = "system"
USER_MESSAGE_ROLE = "user"

STATUS_HEALTHY = "healthy"
STATUS_READY = "ready"
STATUS_MODEL_MISSING = "model_missing"
STATUS_UNAVAILABLE = "unavailable"
STATUS_LOADED = "loaded"
STATUS_NOT_LOADED = "not_loaded"

SENTENCE_SPLIT_PATTERN = r"(?<=[.!?])\s+|\n+"
CONTEXT_CHUNK_SEPARATOR = "\n"

WHISPER_UNAVAILABLE_ERROR = "Whisper service not available"
TRANSCRIPTION_ERROR_TEMPLATE = "Transcription error: {error}"
EMPTY_AUDIO_ERROR = "Empty audio file"
AUDIO_TOO_LARGE_ERROR = "Audio file is too large"
EMPTY_ANSWER_ERROR = "Empty answer"
INVALID_ANSWER_ERROR = "Ollama returned an invalid or empty answer."
VECTOR_LENGTH_ERROR = "Vectors must have the same length"
EMBEDDING_COUNT_ERROR = "Embedding count mismatch"
INVALID_EMBEDDING_VECTOR_ERROR = "Invalid embedding vector"
EMBEDDING_DIMENSIONS_ERROR = "Embedding dimensions mismatch"
INVALID_EMBEDDINGS_ERROR = "Ollama returned invalid embeddings."
RETRIEVED_CHUNK_COUNT_ERROR = "Retrieved chunk count must be positive"
CHUNK_SIZE_ERROR = "Chunk size must be positive"
BLANK_QUESTION_ERROR = "Question must not be blank"
MODEL_TIMEOUT_ERROR_TEMPLATE = "Model {model_name} timed out. Retry or increase the request timeout."
OLLAMA_UNAVAILABLE_ERROR = "Ollama is unavailable. Start Ollama and check OLLAMA_BASE_URL."
MODEL_UNAVAILABLE_ERROR_TEMPLATE = "Model unavailable. Run: ollama pull {model_name}"
OLLAMA_REQUEST_ERROR = "Ollama request failed. Check Ollama logs."

WHISPER_LOADING_MESSAGE_TEMPLATE = "Загрузка Whisper модели: {model_size} ({device}, {compute_type})"
WHISPER_LOADED_MESSAGE = "Whisper модель загружена успешно"
WHISPER_LOAD_ERROR_MESSAGE = "Whisper model could not be loaded"
