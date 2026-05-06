import os
from huggingface_hub import hf_hub_download

# ==========================================================
# CHANGE THIS IF NEEDED
# ==========================================================
BASE_PATH = r"F:\Rag_project\models"

# Optional:
# If Mistral requires authentication, paste your HF token here
# Get token from: https://huggingface.co/settings/tokens
HF_TOKEN = None
# Example:
# HF_TOKEN = "hf_xxxxxxxxxxxxxxxxx"

# ==========================================================
# Create folder structure
# ==========================================================
embedding_path = os.path.join(BASE_PATH, "all-MiniLM-L6-v2")

mistral_path = os.path.join(BASE_PATH, "Mistral-7B-Instruct-v0.1")
mistral_tokenizer_path = os.path.join(mistral_path, "tokenizer")
mistral_model_path = os.path.join(mistral_path, "model")

os.makedirs(embedding_path, exist_ok=True)
os.makedirs(mistral_tokenizer_path, exist_ok=True)
os.makedirs(mistral_model_path, exist_ok=True)

# ==========================================================
# Force Hugging Face cache to F drive
# (prevents C drive usage)
# ==========================================================
hf_cache = os.path.join(BASE_PATH, ".hf_cache")
os.makedirs(hf_cache, exist_ok=True)

os.environ["HF_HOME"] = hf_cache
os.environ["HUGGINGFACE_HUB_CACHE"] = hf_cache

# ==========================================================
# Helper function
# ==========================================================
def download_file(repo_id, filename, local_dir):
    print(f"Downloading {filename} from {repo_id}...")

    path = hf_hub_download(
        repo_id=repo_id,
        filename=filename,
        local_dir=local_dir,
        local_dir_use_symlinks=False,  # real files, not links
        token=HF_TOKEN
    )

    print(f"Saved: {path}")


# ==========================================================
# 1) Download Embedding Model
# Repo: sentence-transformers/all-MiniLM-L6-v2
# ==========================================================
embedding_repo = "sentence-transformers/all-MiniLM-L6-v2"

embedding_files = [
    "config.json",
    "model.safetensors",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.txt"
]

for file in embedding_files:
    download_file(
        repo_id=embedding_repo,
        filename=file,
        local_dir=embedding_path
    )


# ==========================================================
# 2) Download Mistral Model
# Repo: mistralai/Mistral-7B-Instruct-v0.1
# ==========================================================
mistral_repo = "mistralai/Mistral-7B-Instruct-v0.1"

# Tokenizer files
tokenizer_files = [
    "tokenizer.model",
    "tokenizer.json"
]

for file in tokenizer_files:
    download_file(
        repo_id=mistral_repo,
        filename=file,
        local_dir=mistral_tokenizer_path
    )


# Model files
model_files = [
    "model-00001-of-00002.safetensors",
    "model-00002-of-00002.safetensors",
    "model.safetensors.index.json"
]

for file in model_files:
    download_file(
        repo_id=mistral_repo,
        filename=file,
        local_dir=mistral_model_path
    )


print("\nAll downloads completed successfully.")
