# Model Downloader Guide

This folder contains the script to download required AI models for the RAG system. Since models are large files (>15GB total), they cannot be stored in the GitHub repository.

## 📦 Models Required

### 1. **Embedding Model** (435 MB)
- **Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **Purpose**: Converts documents and queries into semantic embeddings for similarity search
- **Location after download**: `models/all-MiniLM-L6-v2/`

### 2. **Language Model** (7B parameters, ~14 GB)
- **Model**: `mistralai/Mistral-7B-Instruct-v0.1`
- **Purpose**: Generates answers based on retrieved documents
- **Location after download**: `models/Mistral-7B-Instruct-v0.1/`

## 🚀 How to Download Models

### Prerequisites

1. **Python 3.10+** installed
2. **huggingface_hub** package:
   ```bash
   pip install huggingface_hub
   ```

### Download Steps

1. **Navigate to the models folder:**
   ```bash
   cd models
   ```

2. **Run the model downloader script:**
   ```bash
   python model_downloader.py
   ```

   The script will:
   - Create necessary directories
   - Download embedding model files
   - Download Mistral LLM tokenizer files
   - Download Mistral LLM model files
   - Save everything to the correct locations

3. **Wait for completion** (10-30 minutes depending on internet speed):
   ```
   Downloading config.json from sentence-transformers/all-MiniLM-L6-v2...
   Saved: F:\Rag_project\models\all-MiniLM-L6-v2\config.json
   ...
   All downloads completed successfully.
   ```

## 🔐 Authentication (Optional)

If downloading the Mistral model requires authentication:

1. Get a HuggingFace token from: https://huggingface.co/settings/tokens
2. Open `model_downloader.py` and update:
   ```python
   HF_TOKEN = "hf_your_token_here"
   ```

3. Re-run the script

## 📁 Directory Structure After Download

```
models/
├── all-MiniLM-L6-v2/
│   ├── config.json
│   ├── model.safetensors
│   ├── tokenizer.json
│   ├── tokenizer_config.json
│   └── vocab.txt
├── Mistral-7B-Instruct-v0.1/
│   ├── model/
│   │   ├── config.json
│   │   ├── model-00001-of-00002.safetensors
│   │   ├── model-00002-of-00002.safetensors
│   │   └── model.safetensors.index.json
│   └── tokenizer/
│       ├── tokenizer.json
│       └── tokenizer.model
└── model_downloader.py
```

## ⚙️ Customization

If you want to use a different base path, edit the `model_downloader.py` file:

```python
# Change this line to your desired path
BASE_PATH = r"F:\Rag_project\models"
```

## 🆘 Troubleshooting

### Error: `ModuleNotFoundError: No module named 'huggingface_hub'`
**Solution**: Install the package:
```bash
pip install huggingface_hub
```

### Error: `Unable to download... 401 Client Error`
**Solution**: The model requires authentication. Get your token and update `HF_TOKEN` in the script.

### Download is slow or interrupted
**Solution**: The script can be resumed. Run it again and it will skip already-downloaded files.

### Disk space error
**Solution**: Ensure you have at least 50GB free space on your drive:
- Models: ~15GB
- FAISS embeddings: ~10GB
- Documents cache: ~5GB

## 📊 Disk Space Requirements

| Component | Size | Notes |
|-----------|------|-------|
| Embedding Model | 435 MB | all-MiniLM-L6-v2 |
| Mistral Model | 14 GB | 7B parameters in SafeTensors |
| Tokenizer Cache | 100 MB | Temporary, cleaned up after processing |
| Document Embeddings | Variable | Depends on document size |
| **Total** | **~15GB minimum** | Plus space for your documents |

## 🔄 Updating Models

To use different models:

1. Edit `model_downloader.py` to change the `embedding_repo` and `mistral_repo` variables
2. Update the download file lists accordingly
3. Run the script to download the new models

## 📝 Notes

- Models are downloaded once and cached locally
- The script uses `local_dir_use_symlinks=False` to create real files (not symbolic links)
- Cache is stored in `models/.hf_cache/` to keep everything on the same drive
- Once downloaded, the backend will automatically load these models

## ✅ Verification

After download completes, verify the models are correctly placed:

```bash
# Windows PowerShell
dir models\all-MiniLM-L6-v2\
dir models\Mistral-7B-Instruct-v0.1\model\
dir models\Mistral-7B-Instruct-v0.1\tokenizer\
```

All files should be present as shown in the Directory Structure section above.
