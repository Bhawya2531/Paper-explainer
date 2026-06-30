"""
PDF validation + text extraction helpers, built on PyMuPDF (fitz).

All functions here raise the custom exceptions from exceptions.py for any
expected failure (corrupted file, encrypted file, scanned/empty file, etc.)
so the API layer can turn them into clean JSON error responses.
"""

import logging
import uuid
from pathlib import Path
from typing import Tuple

import fitz  # PyMuPDF

from config import settings
from exceptions import (
    CorruptedPDFError,
    EmptyOrScannedPDFError,
    EncryptedPDFError,
    FileTooLargeError,
    InvalidFileTypeError,
)

logger = logging.getLogger(__name__)


def validate_extension(filename: str) -> None:
    if not filename or not filename.lower().endswith(".pdf"):
        raise InvalidFileTypeError("Only PDF files are accepted. Please upload a .pdf file.")


def validate_size(file_size: int) -> None:
    if file_size <= 0:
        raise CorruptedPDFError("The uploaded file is empty.")
    if file_size > settings.MAX_FILE_SIZE_BYTES:
        raise FileTooLargeError(
            f"File is too large. Maximum allowed size is {settings.MAX_FILE_SIZE_MB} MB."
        )


def generate_unique_filename(original_filename: str) -> str:
    safe_stem = Path(original_filename).stem.replace(" ", "_")[:50] or "paper"
    unique_id = uuid.uuid4().hex[:12]
    return f"{safe_stem}_{unique_id}.pdf"


def save_upload(content: bytes, original_filename: str) -> Tuple[str, str]:
    """Saves raw bytes to disk with a unique filename. Returns (stored_filename, file_path)."""
    stored_filename = generate_unique_filename(original_filename)
    file_path = settings.UPLOAD_DIR / stored_filename
    with open(file_path, "wb") as f:
        f.write(content)
    return stored_filename, str(file_path)


def open_pdf(file_path: str) -> fitz.Document:
    """Opens a PDF with fitz, raising clean errors for corrupted/encrypted files."""
    try:
        doc = fitz.open(file_path)
    except Exception as exc:
        logger.warning("Failed to open PDF %s: %s", file_path, exc)
        raise CorruptedPDFError(
            "The uploaded file could not be read. It may be corrupted or not a valid PDF."
        ) from exc

    if doc.is_encrypted:
        # Try an empty password (some "encrypted" PDFs are just permission-restricted)
        try:
            unlocked = doc.authenticate("")
        except Exception:
            unlocked = False
        if not unlocked:
            doc.close()
            raise EncryptedPDFError(
                "This PDF is password-protected. Please upload an unencrypted PDF."
            )

    if doc.page_count == 0:
        doc.close()
        raise CorruptedPDFError("The PDF has no pages.")

    return doc


def extract_text(file_path: str) -> Tuple[str, int]:
    """
    Extracts all text from a PDF file.

    Returns (full_text, page_count). Raises EmptyOrScannedPDFError if the
    extracted text is too short to be useful (e.g. scanned image-only PDF).
    """
    doc = open_pdf(file_path)
    try:
        page_count = doc.page_count
        chunks = []
        for page in doc:
            try:
                chunks.append(page.get_text("text"))
            except Exception as exc:
                logger.warning("Failed to extract text from a page: %s", exc)
                continue
        full_text = "\n".join(chunks).strip()
    finally:
        doc.close()

    if len(full_text) < settings.MIN_EXTRACTED_TEXT_CHARS:
        raise EmptyOrScannedPDFError(
            "Could not extract readable text from this PDF. It may be a scanned "
            "document (image-only) or contain no text. Please upload a text-based PDF."
        )

    return full_text, page_count
