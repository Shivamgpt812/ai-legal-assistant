# Simple NLP stubs for Phase 1.
# These are placeholders you can replace with real Hugging Face + spaCy code later.

import re
def extract_text_from_bytes(content: bytes, filename: str):
    # naive text extractor: try decode utf-8, fallback to latin-1
    try:
        text = content.decode("utf-8")
    except:
        try:
            text = content.decode("latin-1")
        except:
            text = ""
    # remove excessive whitespace
    text = " ".join(text.split())
    if not text:
        text = f"(Could not extract text reliably from {filename}. Please upload a plaintext or DOCX/PDF converted file.)"
    return text

def summarize_text(text: str, max_sentences: int = 3):
    # very naive summarizer: take first N sentences
    sentences = re.split(r'(?<=[.!?]) +', text)
    summary = " ".join(sentences[:max_sentences]).strip()
    if not summary:
        return "(No summary available.)"
    return summary

def extract_clauses(text: str):
    # naive clause extraction by keywords
    keywords = ["termination", "liability", "confidentiality", "payment", "warranty", "notice"]
    clauses = {}
    lower = text.lower()
    for kw in keywords:
        idx = lower.find(kw)
        if idx != -1:
            snippet = text[max(0, idx-80):idx+120]
            clauses[kw] = snippet + ("..." if idx+120 < len(text) else "")
    if not clauses:
        return {"note": "No common clause keywords found (phase-1 stub)."}
    return clauses

def ner(text: str):
    # naive NER using regex for dates, money, and capitalized phrases
    import re
    dates = re.findall(r'\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b \d{1,2},? \d{4})', text)
    money = re.findall(r'\b(?:Rs\.?|INR|\$)\s*\d{1,3}(?:[,]\d{3})*(?:\.\d+)?', text)
    parties = re.findall(r'\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){0,3})\b', text)
    return {"dates": list(set(dates)), "money": list(set(money)), "possible_parties": parties[:10]}
