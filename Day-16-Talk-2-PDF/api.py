import os, tempfile, uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import settings
from src.ingestion.pdf_extractor import PDFExtractor
from src.llm.provider_factory import create_llm_provider
from src.pipeline.rag_pipeline import RAGPipeline

load_dotenv()
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_methods=["*"], allow_headers=["*"],
                   allow_origins=[os.getenv("ALLOWED_ORIGIN", "http://localhost:3000")])
SESSIONS: dict[str, RAGPipeline] = {}
MAX_BYTES, MAX_SESSIONS = 10 * 1024 * 1024, 5


class Question(BaseModel):
    session_id: str
    question: str


@app.post("/upload")
def upload(file: UploadFile = File(...)):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "PDF is larger than 10 MB.")
    session_id = uuid.uuid4().hex
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "upload.pdf"
        path.write_bytes(data)
        try:
            pages = PDFExtractor().extract_text(path)
            pipeline = RAGPipeline(
                llm=create_llm_provider(os.getenv("LLM_PROVIDER", "groq")),
                chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap,
                persist_directory=str(Path(tempfile.gettempdir()) / "chroma"),
                collection_name=f"pdf_{session_id}")
            chunks = pipeline.index(pages, source_name=file.filename)
        except Exception as exc:
            raise HTTPException(400, f"Could not process this PDF: {exc}")
    if not chunks:
        raise HTTPException(400, "No readable text was found in this PDF.")
    while len(SESSIONS) >= MAX_SESSIONS:
        SESSIONS.pop(next(iter(SESSIONS))).store.reset()
    SESSIONS[session_id] = pipeline
    return {"session_id": session_id, "pages": len(pages), "chunks": chunks}


@app.post("/ask")
def ask(body: Question):
    pipeline = SESSIONS.get(body.session_id)
    if not pipeline:
        raise HTTPException(404, "Session expired. Upload the PDF again.")
    try:
        answer, sources = pipeline.answer(body.question)
    except Exception as exc:
        raise HTTPException(502, str(exc))
    return {"answer": answer, "sources": [
        {"page": s.get("page_number"), "text": s.get("text", "")} for s in sources]}
