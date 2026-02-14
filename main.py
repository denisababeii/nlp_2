from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel
import pymupdf4llm
import nltk
import re
import unicodedata
import tempfile
import os

app = FastAPI()
nltk.download('punkt')
nltk.download('punkt_tab')
from nltk.tokenize import sent_tokenize

def clean_text(text):
    text = unicodedata.normalize('NFKD', text)
    text = re.sub(r'(?<=\w)\n(?=\w)', ' ', text)
    text = re.sub(r'\*\*[^*]+\*\*', '', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)
    text = re.sub(r'`\[([^\]]+)\]\(([^\)]+)\)`', r'\2', text)
    text = re.sub(r'\ \.', '.', text)
    text = re.sub(r'(https?://[^\s\n]+)\n\1', r'\1', text)
    return text

def clean_sentences(sentences):
    sentences = [re.sub(r'\s+', ' ', s).strip() for s in sentences]
    sentences = [s.replace('Wikidata, Wikibase, SPARQL', '').strip() for s in sentences]
    sentences = [s for s in sentences if re.match(r'^[A-Z].*\.$', s) and len(s) > 10]
    return sentences

@app.post("/v1/extract-sentences")
async def extract_sentences(pdf_file: UploadFile = File(...)):
    contents = await pdf_file.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(contents)
        tmp_path = tmp_file.name
    try:
        sentences = []
        text = pymupdf4llm.to_markdown(tmp_path)
        text = clean_text(text)
        sentences = sent_tokenize(text)
        sentences = clean_sentences(sentences)
        return {"sentences": sentences}
    
    finally:
        os.unlink(tmp_path)