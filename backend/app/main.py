from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import os
from dotenv import load_dotenv   # ✅ for reading environment variables
import fitz  # PyMuPDF
import docx

# =====================================================
# 🔐 Load API Key securely from .env
# =====================================================
load_dotenv()
AI_API_KEY = os.getenv("AI_API_KEY")

if not AI_API_KEY:
    raise ValueError("❌ AI_API_KEY not found. Please check your .env file.")

AI_CHAT_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={AI_API_KEY}"
AI_SUMMARY_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={AI_API_KEY}"

# =====================================================
# 🚀 FastAPI App Setup
# =====================================================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "✅ Backend is running successfully!"}


# =====================================================
# 💬 Chat API (AI Legal Assistant)
# =====================================================
@app.post("/api/chat/")
async def chat_api(request: Request):
    data = await request.json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return {"reply": "Please enter a valid question."}

    prompt = f"""
    You are an intelligent and reliable *AI Legal Assistant*.
    Your goal is to help users understand **general legal concepts** clearly and simply,
    while maintaining a professional yet friendly tone.

    - Always respond in natural, conversational English.
    - Keep responses short but informative (3–5 sentences).
    - Avoid disclaimers unless absolutely necessary.
    - Do NOT provide personal legal advice—only general educational guidance.

    Example:
    Q: What is a contract?
    A: A contract is a legally binding agreement between two or more parties. It defines each party’s rights and duties. 
       If one side breaks it, the other may have legal remedies like damages or cancellation.

    ---
    User Question: {user_message}
    """

    try:
        response = requests.post(
            AI_CHAT_URL,
            headers={"Content-Type": "application/json"},
            json={"contents": [{"parts": [{"text": prompt}]}]},
        )

        if response.status_code == 200:
            result = response.json()
            reply_text = (
                result.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "Sorry, I couldn’t generate a response.")
            )
            return {"reply": reply_text}

        return {
            "reply": f"⚠️ AI API error: {response.status_code} - {response.text}"
        }

    except Exception as e:
        return {"reply": f"⚠️ There was an issue contacting the AI API: {str(e)}"}


# =====================================================
# 📂 File Upload + Summarization
# =====================================================
UPLOAD_FOLDER = "uploaded_docs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file"""
    text = ""
    with fitz.open(file_path) as pdf:
        for page in pdf:
            text += page.get_text("text")
    return text.strip()


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file"""
    doc = docx.Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs]).strip()


def extract_text_from_txt(file_path: str) -> str:
    """Extract text from a TXT file"""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().strip()


@app.post("/api/upload/")
async def upload_document(file: UploadFile = File(...)):
    """Upload and summarize a document using AI"""
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    # Save the uploaded file
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Detect file type and extract text
    ext = file.filename.lower().split(".")[-1]
    text = ""

    try:
        if ext == "pdf":
            text = extract_text_from_pdf(file_path)
        elif ext == "docx":
            text = extract_text_from_docx(file_path)
        elif ext == "txt":
            text = extract_text_from_txt(file_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use PDF, DOCX, or TXT.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")

    if not text:
        raise HTTPException(status_code=400, detail="The document appears to be empty.")

        # AI summarization prompt (structured)
    prompt = f"""
    You are an intelligent AI Legal Document Analyzer.

    Read the document and output the following three labeled sections **exactly in this order**:

    1. SUMMARY:
       - Give a short overview of the document’s purpose and main ideas.
       - Write naturally, 3–5 sentences.

    2. CLAUSES:
       - List important clauses or legal sections with short explanations.

    3. ENTITIES:
       - List all key entities or parties (companies, people, organizations) mentioned.

    ⚠️ Important:
    - Do NOT include JSON or Markdown formatting (no asterisks, no bullet emojis).
    - Use plain text, clearly separated by the labels “SUMMARY:”, “CLAUSES:”, and “ENTITIES:”.

    ---
    Document Content:
    {text[:7000]}
    """

    try:
        response = requests.post(
            AI_SUMMARY_URL,
            headers={"Content-Type": "application/json"},
            json={"contents": [{"parts": [{"text": prompt}]}]},
        )

        if response.status_code == 200:
            result = response.json()
            full_text = (
                result.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )

            # ✅ Parse AI text into 3 sections
            summary_text, clauses_text, entities_text = "", "", ""

            # Split based on keywords
            if "CLAUSES:" in full_text and "ENTITIES:" in full_text:
                summary_text = full_text.split("CLAUSES:")[0].replace("SUMMARY:", "").strip()
                clauses_text = full_text.split("CLAUSES:")[1].split("ENTITIES:")[0].strip()
                entities_text = full_text.split("ENTITIES:")[1].strip()
            else:
                summary_text = full_text.strip()

            return {
                "message": f"File '{file.filename}' uploaded successfully!",
                "filename": file.filename,
                "summary": summary_text,
                "clauses": clauses_text,
                "entities": entities_text,
            }

        else:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"AI API error: {response.text}",
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI summarization failed: {str(e)}")
