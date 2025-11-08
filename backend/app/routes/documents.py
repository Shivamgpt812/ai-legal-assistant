from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import fitz  # PyMuPDF
import docx
import re
import string
import math
from collections import Counter

router = APIRouter()

UPLOAD_FOLDER = "uploaded_docs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -----------------------------------
# 📄 Helper Functions
# -----------------------------------
def extract_text_from_pdf(file_path):
    text = ""
    with fitz.open(file_path) as pdf:
        for page in pdf:
            text += page.get_text("text") + "\n"
    return text.strip()

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs]).strip()

def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().strip()

def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    text = text.replace("\n", " ")
    return text.strip()

# -----------------------------------
# 🧠 Internal Summarization Logic
# -----------------------------------
def tokenize_sentences(text):
    sentences = re.split(r'(?<=[.!?]) +', text)
    return [s.strip() for s in sentences if len(s.strip()) > 0]

def tokenize_words(text):
    text = text.lower()
    text = re.sub(f"[{re.escape(string.punctuation)}]", "", text)
    return text.split()

def build_frequency_table(text):
    words = tokenize_words(text)
    stopwords = {
        "the", "and", "is", "in", "it", "of", "to", "a", "for", "on", "this",
        "that", "with", "as", "by", "an", "be", "from", "at", "which", "or"
    }
    freq = Counter(w for w in words if w not in stopwords)
    max_freq = max(freq.values()) if freq else 1
    for w in freq.keys():
        freq[w] = freq[w] / max_freq
    return freq

def score_sentences(sentences, freq_table):
    sentence_scores = {}
    for sent in sentences:
        words = tokenize_words(sent)
        for word in words:
            if word in freq_table:
                if len(sent.split(" ")) < 40:  # avoid long noisy sentences
                    sentence_scores[sent] = sentence_scores.get(sent, 0) + freq_table[word]
    return sentence_scores

def generate_summary(text, ratio=0.25):
    sentences = tokenize_sentences(text)
    if not sentences:
        return "No readable content found."

    freq_table = build_frequency_table(text)
    sentence_scores = score_sentences(sentences, freq_table)

    sorted_sentences = sorted(sentence_scores, key=sentence_scores.get, reverse=True)
    select_count = max(1, int(len(sentences) * ratio))
    summary_sentences = sorted_sentences[:select_count]
    summary_sentences = sorted(summary_sentences, key=lambda s: sentences.index(s))
    summary = " ".join(summary_sentences)

    if len(summary.split()) < 40 and len(sentences) > 3:
        extra = sentences[min(3, len(sentences)-1)]
        summary += " " + extra

    return summary.strip()

def extract_keywords(text, top_n=8):
    words = tokenize_words(text)
    freq = Counter(words)
    common = [w for w, _ in freq.most_common(top_n)]
    return [w.capitalize() for w in common if len(w) > 3]

# -----------------------------------
# 🚀 Upload + Summarize Endpoint
# -----------------------------------
@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    # Save uploaded file
    with open(file_path, "wb") as f:
        f.write(await file.read())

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
            raise HTTPException(status_code=400, detail="Unsupported file type. Only PDF, DOCX, and TXT allowed.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="Document is empty or unreadable.")

    text = clean_text(text)
    raw_length = len(text.split())

    # Dynamic summarization ratio
    ratio = 0.15 if raw_length > 1500 else 0.25 if raw_length > 600 else 0.4
    summary = generate_summary(text, ratio)
    keywords = extract_keywords(text)

    # Enhance readability
    title = "Summary Report"
    divider = "=" * len(title)
    final_summary = (
        f"{title}\n{divider}\n\n"
        f"Keywords: {', '.join(keywords)}\n\n"
        f"Document Summary:\n{summary}\n\n"
        f"Original Length: {raw_length} words | Summary Length: {len(summary.split())} words"
    )

    return {
        "message": f"File '{file.filename}' uploaded and summarized successfully.",
        "summary": final_summary,
    }
