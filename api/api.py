from fastapi import FastAPI, UploadFile, Form, File
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import os, shutil
from typing import List
from pipeline.pipeline import RAGPipeline
from config import DATA_PATH
from logger import logger

app = FastAPI(title="RAG System API")
pipeline = RAGPipeline()

# Mount static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve home.html
@app.get("/", response_class=HTMLResponse)
async def get_home():
    return FileResponse("static/home.html")

# Upload files API
@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    os.makedirs(DATA_PATH, exist_ok=True)
    uploaded_files = []

    for file in files:
        file_path = os.path.join(DATA_PATH, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        uploaded_files.append(file.filename)
        logger.info(f"File uploaded: {file.filename}")

    return {"message": f"{len(uploaded_files)} file(s) uploaded successfully", "files": uploaded_files}

# Embedding API
@app.post("/embed")
async def embed_documents():
    pipeline.create_vector_store()
    return {"message": "Embeddings created successfully"}

# Ask question API
@app.post("/ask")
async def ask_question(query: str = Form(...)):
    answer = pipeline.generate_answer(query)
    return {"query": query, "answer": answer}
