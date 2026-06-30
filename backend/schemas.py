"""
Pydantic schemas used for request validation and response serialization.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    success: bool = False
    error_code: str
    message: str


class PaperUploadResponse(BaseModel):
    success: bool = True
    paper_id: str
    original_filename: str
    page_count: int
    file_size_bytes: int
    message: str = "File uploaded and text extracted successfully."


class PaperSummaryItem(BaseModel):
    id: str
    original_filename: str
    page_count: Optional[int]
    status: str
    created_at: str


class PaperListResponse(BaseModel):
    success: bool = True
    papers: List[PaperSummaryItem]


class FeatureRequest(BaseModel):
    paper_id: str


class FeatureResponse(BaseModel):
    success: bool = True
    paper_id: str
    feature: str
    data: Dict[str, Any]
    cached: bool = False


class FlashcardItem(BaseModel):
    question: str
    answer: str


class QuizQuestionItem(BaseModel):
    question: str
    options: List[str]
    correct_answer: str
    explanation: str


class SlideItem(BaseModel):
    title: str
    bullets: List[str]
