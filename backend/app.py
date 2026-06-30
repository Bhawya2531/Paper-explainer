"""
FastAPI application entrypoint.

Run with: uvicorn app:app --reload
"""

import logging
import os
import traceback

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

import pdf_utils
from ai_service import get_or_generate_feature
from config import settings
from database import get_db, init_db
from exceptions import AppError, PaperNotFoundError
from models import Paper
from prompts import VALID_FEATURES

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("paper_explainer")

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(title="AI Research Paper Explainer", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()
    logger.info("Application startup complete.")


# ---------------------------------------------------------------------------
# Global exception handlers - this is what guarantees we never leak a raw
# Internal Server Error for expected problems, and that unexpected ones
# still return a clean JSON body while full tracebacks go to the logs.
# ---------------------------------------------------------------------------


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    logger.warning("Handled AppError [%s]: %s", exc.error_code, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "error_code": exc.error_code, "message": exc.message},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception on %s %s:\n%s", request.method, request.url, traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error_code": "INTERNAL_ERROR",
            "message": "Something went wrong on our end. Please try again later.",
        },
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/")
def root():
    return {"status": "ok", "service": "AI Research Paper Explainer API"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.post("/api/papers/upload")
async def upload_paper(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload a PDF, validate it, extract its text, and store it.
    Returns the paper id used by all other endpoints.
    """
    pdf_utils.validate_extension(file.filename or "")

    content = await file.read()
    pdf_utils.validate_size(len(content))

    stored_filename, file_path = pdf_utils.save_upload(content, file.filename)

    paper = Paper(
        original_filename=file.filename,
        stored_filename=stored_filename,
        file_path=file_path,
        file_size_bytes=len(content),
        status="processing",
    )

    try:
        extracted_text, page_count = pdf_utils.extract_text(file_path)
    except AppError as exc:
        # Persist the failed attempt for traceability, then clean up the file.
        paper.status = "failed"
        paper.error_message = exc.message
        db.add(paper)
        db.commit()
        if os.path.exists(file_path):
            os.remove(file_path)
        raise

    paper.extracted_text = extracted_text
    paper.page_count = page_count
    paper.status = "done"
    db.add(paper)
    db.commit()
    db.refresh(paper)

    return {
        "success": True,
        "paper_id": paper.id,
        "original_filename": paper.original_filename,
        "page_count": paper.page_count,
        "file_size_bytes": paper.file_size_bytes,
        "message": "File uploaded and text extracted successfully.",
    }


@app.get("/api/papers")
def list_papers(db: Session = Depends(get_db)):
    papers = db.query(Paper).order_by(Paper.created_at.desc()).all()
    return {
        "success": True,
        "papers": [
            {
                "id": p.id,
                "original_filename": p.original_filename,
                "page_count": p.page_count,
                "status": p.status,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
            for p in papers
        ],
    }


def _get_paper_or_404(db: Session, paper_id: str) -> Paper:
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise PaperNotFoundError(f"No paper found with id '{paper_id}'.")
    if paper.status != "done":
        raise PaperNotFoundError(
            f"Paper '{paper_id}' is not ready (status: {paper.status})."
        )
    return paper


@app.get("/api/papers/{paper_id}")
def get_paper(paper_id: str, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise PaperNotFoundError(f"No paper found with id '{paper_id}'.")
    return {
        "success": True,
        "id": paper.id,
        "original_filename": paper.original_filename,
        "page_count": paper.page_count,
        "status": paper.status,
        "error_message": paper.error_message,
        "created_at": paper.created_at.isoformat() if paper.created_at else None,
    }


@app.post("/api/papers/{paper_id}/analyze/{feature}")
def analyze_feature(paper_id: str, feature: str, db: Session = Depends(get_db)):
    """
    Generate (or fetch cached) output for a given feature:
    summary | methodology | contributions | limitations | future_work |
    literature_review | flashcards | quiz | presentation
    """
    if feature not in VALID_FEATURES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown feature '{feature}'. Valid features are: {', '.join(VALID_FEATURES)}.",
        )

    paper = _get_paper_or_404(db, paper_id)
    data, cached = get_or_generate_feature(db, paper, feature)

    return {"success": True, "paper_id": paper.id, "feature": feature, "data": data, "cached": cached}


@app.get("/api/papers/{paper_id}/analyses")
def get_all_analyses(paper_id: str, db: Session = Depends(get_db)):
    """Returns all already-generated (cached) feature results for a paper."""
    import json as _json

    paper = _get_paper_or_404(db, paper_id)
    results = {}
    for analysis in paper.analyses:
        try:
            results[analysis.feature] = _json.loads(analysis.content_json)
        except _json.JSONDecodeError:
            continue
    return {"success": True, "paper_id": paper.id, "analyses": results}


@app.delete("/api/papers/{paper_id}")
def delete_paper(paper_id: str, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise PaperNotFoundError(f"No paper found with id '{paper_id}'.")
    file_path = paper.file_path
    db.delete(paper)
    db.commit()
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except OSError as exc:
            logger.warning("Could not delete file %s: %s", file_path, exc)
    return {"success": True, "message": "Paper deleted."}
