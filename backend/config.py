import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"

# Ensure directories exist
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)

# Environment variables
ENV = os.getenv("ENV", "development")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
PORT = int(os.getenv("PORT", 8000))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

# GPU Configuration
DEVICE = os.getenv("DEVICE", "cuda")
GPU_MEMORY_FRACTION = float(os.getenv("GPU_MEMORY_FRACTION", 0.8))

# Model Configuration
# Can be either:
#   1. HuggingFace model ID: "sentence-transformers/all-MiniLM-L6-v2"
#   2. Local path: "../models/all-MiniLM-L6-v2"

def _resolve_local_model_path(path_value: str) -> str:
    if not path_value:
        return path_value

    candidate = Path(path_value)
    if candidate.is_absolute():
        return str(candidate)

    resolved = BASE_DIR / path_value
    if resolved.exists():
        return str(resolved)

    return path_value

EMBEDDING_MODEL = _resolve_local_model_path(os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"))
LLM_MODEL = _resolve_local_model_path(os.getenv("LLM_MODEL", "mistralai/Mistral-7B-Instruct-v0.1"))
QUANTIZATION = os.getenv("QUANTIZATION", "4bit")  # Options: "4bit", "8bit", "None"

# Vector Store
VECTOR_STORE_PATH = BASE_DIR / os.getenv("VECTOR_STORE_PATH", "data/vector_store/faiss_index")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 50))

# LLM Parameters
MAX_NEW_TOKENS = int(os.getenv("MAX_NEW_TOKENS", 512))
TEMPERATURE = float(os.getenv("TEMPERATURE", 0.7))
TOP_P = float(os.getenv("TOP_P", 0.9))

# Accepted file types
ALLOWED_EXTENSIONS = {".pdf"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
