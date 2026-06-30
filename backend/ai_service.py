"""
AI service layer: ties together prompts.py and groq_client.py, and handles
caching generated results in the database (Analysis table) so we never call
the AI twice for the same paper + feature.
"""

import json
import logging

from sqlalchemy.orm import Session

from exceptions import InvalidFeatureError
from groq_client import groq_client
from models import Analysis, Paper
from prompts import SYSTEM_PROMPTS, VALID_FEATURES, build_user_prompt

logger = logging.getLogger(__name__)


def get_or_generate_feature(db: Session, paper: Paper, feature: str) -> tuple[dict, bool]:
    """
    Returns (data, cached) for the requested feature on the given paper.
    If a cached Analysis row exists, returns it. Otherwise calls the AI,
    stores the result, and returns it.
    """
    if feature not in VALID_FEATURES:
        raise InvalidFeatureError(
            f"Unknown feature '{feature}'. Valid features are: {', '.join(VALID_FEATURES)}."
        )

    existing = (
        db.query(Analysis)
        .filter(Analysis.paper_id == paper.id, Analysis.feature == feature)
        .first()
    )
    if existing:
        try:
            return json.loads(existing.content_json), True
        except json.JSONDecodeError:
            logger.warning("Corrupted cached analysis for paper %s feature %s; regenerating.", paper.id, feature)

    system_prompt = SYSTEM_PROMPTS[feature]
    user_prompt = build_user_prompt(paper.extracted_text or "")

    data = groq_client.chat_completion_json(system_prompt, user_prompt)

    analysis = Analysis(paper_id=paper.id, feature=feature, content_json=json.dumps(data))
    db.add(analysis)
    db.commit()

    return data, False
