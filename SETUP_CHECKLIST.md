# Quick Setup Checklist

Use this checklist after cloning the repository to ensure everything is set up correctly.

## ✅ Prerequisites Check
- [ ] Python 3.10 or higher installed
- [ ] Node.js 18 or higher installed
- [ ] NVIDIA GPU with 8GB+ VRAM (RTX 4060 or better)
- [ ] 50GB+ free disk space
- [ ] Internet connection (for model downloads)

## ✅ Backend Setup
- [ ] Navigate to `backend/` folder
- [ ] Created virtual environment: `python -m venv venv`
- [ ] Activated virtual environment: `.\venv\Scripts\activate` (Windows)
- [ ] Installed dependencies: `pip install -r requirements.txt`
- [ ] `.env` file exists and is configured
- [ ] Created `data/` subdirectories (should already exist)

## ✅ Frontend Setup
- [ ] Navigate to `frontend/` folder
- [ ] Installed dependencies: `npm install`
- [ ] `package.json` exists and has all scripts

## ✅ Model Download (Critical!)
- [ ] Navigated to `models/` folder
- [ ] Read `models/README.md` for detailed instructions
- [ ] Ran `python model_downloader.py`
- [ ] Verified downloads completed without errors:
  - [ ] `models/all-MiniLM-L6-v2/` contains embedding model files
  - [ ] `models/Mistral-7B-Instruct-v0.1/model/` contains model weights
  - [ ] `models/Mistral-7B-Instruct-v0.1/tokenizer/` contains tokenizer files

## ✅ Configuration
- [ ] Backend `.env` configured for your GPU (default settings usually work)
- [ ] `LLM_MODEL` setting points to `Mistral-7B-Instruct-v0.1` in backend/.env
- [ ] `EMBEDDING_MODEL` setting points to local model path
- [ ] `DEVICE` is set to `cuda` for GPU acceleration

## ✅ Data Directories
- [ ] Created `backend/data/documents/` directory
- [ ] Created `backend/data/vector_store/` directory
- [ ] Created `backend/data/embeddings/` directory
- [ ] All directories exist and are readable/writable

## ✅ Running the Application

### Start Backend
- [ ] Open Terminal 1
- [ ] Navigate to `backend/` folder
- [ ] Activate virtual environment: `.\venv\Scripts\activate`
- [ ] Run: `uvicorn main:app --reload --port 8000`
- [ ] Confirm: "Uvicorn running on http://127.0.0.1:8000"

### Start Frontend
- [ ] Open Terminal 2
- [ ] Navigate to `frontend/` folder
- [ ] Run: `npm run dev`
- [ ] Confirm: "Local: http://localhost:3000"

### Access Application
- [ ] Open browser to `http://localhost:3000`
- [ ] Confirm page loads without errors
- [ ] Check that UI shows status as "Connected"

## ✅ Verification Tests

### Test 1: Check System Status
- [ ] Click "Status" tab in UI
- [ ] Verify embedding model is loaded
- [ ] Verify LLM model is loaded
- [ ] Confirm no error messages

### Test 2: Upload a Test Document
- [ ] Click "Upload" tab
- [ ] Select a PDF file
- [ ] Upload completes without errors
- [ ] Document appears in list

### Test 3: Query the System
- [ ] Click "Chat" tab
- [ ] Enter a test question
- [ ] System generates an answer
- [ ] Sources are displayed

### Test 4: Monitor Performance
- [ ] Open Windows Task Manager or resource monitor
- [ ] Check GPU utilization (should show usage during query)
- [ ] Confirm no out-of-memory errors
- [ ] Check response times (~3-8 seconds per query)

## 🆘 Troubleshooting

### Issue: Models folder is empty
**Solution**: 
1. Ensure internet connection is stable
2. Install huggingface_hub: `pip install huggingface_hub`
3. Re-run: `python models/model_downloader.py`
4. See `models/README.md` for detailed troubleshooting

### Issue: "CUDA device not available"
**Solution**:
1. Verify NVIDIA GPU is installed: `nvidia-smi`
2. Install CUDA 11.8+
3. Ensure torch is installed: `pip install torch --index-url https://download.pytorch.org/whl/cu118`

### Issue: Backend won't start
**Solution**:
1. Check Python version: `python --version` (should be 3.10+)
2. Verify all dependencies installed: `pip install -r requirements.txt`
3. Check port 8000 is not in use: `netstat -ano | findstr :8000`
4. Review error messages in terminal for specific issues

### Issue: Frontend won't connect to backend
**Solution**:
1. Verify backend is running on `http://localhost:8000`
2. Check CORS_ORIGINS in `backend/.env` includes `http://localhost:3000`
3. Restart both frontend and backend services

## 📊 Expected Performance (RTX 4060)

| Task | Expected Time |
|------|---|
| Model loading on startup | 30-60 seconds |
| Document upload (10 pages) | 5-10 seconds |
| Query processing | 3-8 seconds |
| Full E2E latency | 5-15 seconds |

## ✨ Success Criteria

Your setup is complete when:
- ✅ Backend running without errors
- ✅ Frontend accessible at http://localhost:3000
- ✅ Both models loaded (shown in Status tab)
- ✅ Can upload a PDF document
- ✅ Can ask a question and get an answer
- ✅ Response time is < 10 seconds

## 📚 Additional Resources

- **Model Setup Details**: See `models/README.md`
- **Architecture Overview**: See main `README.md`
- **API Documentation**: See main `README.md` (API Reference section)
- **Troubleshooting**: See main `README.md` (Troubleshooting section)

---

**Questions?** Check the README.md or models/README.md for detailed documentation.

**Got stuck?** Review the troubleshooting section above or check terminal error messages.

**All set?** Start building amazing RAG applications! 🚀
