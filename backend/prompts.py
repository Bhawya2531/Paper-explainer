"""
System + user prompt builders for each supported feature.

Each feature has a fixed system prompt describing the required JSON shape,
and a user prompt that embeds the (possibly truncated) paper text.
"""

# Truncate very long papers so we stay comfortably within context/token limits.
MAX_CHARS_FOR_PROMPT = 18000


def _truncate(text: str) -> str:
    if len(text) <= MAX_CHARS_FOR_PROMPT:
        return text
    return text[:MAX_CHARS_FOR_PROMPT] + "\n\n...[content truncated for length]..."


SYSTEM_PROMPTS = {
    "summary": (
        "You are an expert research paper analyst. Read the paper text and respond with a "
        'JSON object of the exact shape: {"summary": "<a clear, thorough summary of 4-8 '
        'sentences written in plain English for a non-expert reader>"}. '
        "Respond with ONLY the JSON object, no extra text."
    ),
    "methodology": (
        "You are an expert research paper analyst. Read the paper text and respond with a "
        'JSON object of the exact shape: {"methodology": "<a description of the methodology, '
        'experimental setup, datasets, and techniques used, written in clear plain English>"}. '
        "Respond with ONLY the JSON object, no extra text."
    ),
    "contributions": (
        "You are an expert research paper analyst. Read the paper text and respond with a "
        'JSON object of the exact shape: {"contributions": ["<contribution 1>", "<contribution 2>", '
        '"..."]}. List the main novel contributions of the paper as 3-7 concise bullet strings. '
        "Respond with ONLY the JSON object, no extra text."
    ),
    "limitations": (
        "You are an expert research paper analyst. Read the paper text and respond with a "
        'JSON object of the exact shape: {"limitations": ["<limitation 1>", "<limitation 2>", "..."]}. '
        "List the limitations, weaknesses, or open issues acknowledged or implied in the paper as "
        "3-6 concise bullet strings. Respond with ONLY the JSON object, no extra text."
    ),
    "future_work": (
        "You are an expert research paper analyst. Read the paper text and respond with a "
        'JSON object of the exact shape: {"future_work": ["<idea 1>", "<idea 2>", "..."]}. '
        "List 3-6 concise suggestions for future research directions mentioned in or reasonably "
        "inferred from the paper. Respond with ONLY the JSON object, no extra text."
    ),
    "literature_review": (
        "You are an expert research paper analyst. Read the paper text and respond with a "
        'JSON object of the exact shape: {"literature_review": "<a short literature review summary '
        'describing how this paper relates to prior work, what it builds on, and how it differs, in '
        '4-8 sentences>"}. Respond with ONLY the JSON object, no extra text.'
    ),
    "flashcards": (
        "You are an expert teacher creating study material. Read the paper text and respond with a "
        'JSON object of the exact shape: {"flashcards": [{"question": "<question>", "answer": '
        '"<concise answer>"}, ...]}. Create exactly 8 flashcards covering the most important concepts, '
        "terms, and findings in the paper. Respond with ONLY the JSON object, no extra text."
    ),
    "quiz": (
        "You are an expert teacher creating an assessment. Read the paper text and respond with a "
        'JSON object of the exact shape: {"quiz": [{"question": "<question>", "options": '
        '["<option A>", "<option B>", "<option C>", "<option D>"], "correct_answer": "<must exactly '
        'match one of the options>", "explanation": "<short explanation of why this is correct>"}, ...]}. '
        "Create exactly 5 multiple-choice questions, each with exactly 4 options. "
        "Respond with ONLY the JSON object, no extra text."
    ),
    "presentation": (
        "You are an expert at turning research papers into presentation slides. Read the paper text "
        'and respond with a JSON object of the exact shape: {"slides": [{"title": "<slide title>", '
        '"bullets": ["<bullet 1>", "<bullet 2>", "..."]}, ...]}. Create exactly 8 slides covering: '
        "title/overview, problem statement, methodology, key results, contributions, limitations, "
        "future work, and conclusion (in that order). Each slide should have 3-5 short bullets. "
        "Respond with ONLY the JSON object, no extra text."
    ),
}

VALID_FEATURES = list(SYSTEM_PROMPTS.keys())


def build_user_prompt(paper_text: str) -> str:
    return f"Here is the research paper text:\n\n{_truncate(paper_text)}"
