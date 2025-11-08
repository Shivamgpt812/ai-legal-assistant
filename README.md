# AI Legal Assistant for Common People (Phase 1)

This is a minimal, runnable demo containing:
- FastAPI backend (mock NLP functions for Phase 1)
- React frontend (Vite) with a simple, clean UI

## Quick start (local)

1. Run backend:
```bash
cd backend
python -m venv venv
source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

2. Run frontend (new terminal):
```bash
cd frontend
npm install
npm run dev
```

Open the frontend (Vite) URL (usually http://localhost:5173) and use the UI.  
The demo uses simple stub NLP functions — replace with Hugging Face & spaCy implementations when ready.
