# Backend - AI Legal Assistant (Phase 1)

## Run locally

1. Create and activate a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows
```

2. Install requirements:
```bash
pip install -r requirements.txt
```

3. Start the server:
```bash
uvicorn app.main:app --reload --port 8000
```

The backend will be available at `http://localhost:8000/`.
