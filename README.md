# AI Research Paper Explainer

Upload a research paper (PDF) and get an AI-generated summary, methodology
breakdown, contributions, limitations, future work, literature review,
flashcards, a quiz, and a slide-by-slide presentation (as structured JSON).

Built with a deliberately simple, synchronous stack: **FastAPI + SQLite +
SQLAlchemy** on the backend, **React + Vite + Tailwind** on the frontend,
and the **Groq API** for generation. No Docker, no auth, no background
workers, no vector DB — just a straightforward app that runs locally.

## Project structure

```
paper-explainer/
├── backend/
│   ├── app.py            # FastAPI app, routes, error handlers
│   ├── config.py         # Settings loaded from .env
│   ├── database.py       # SQLAlchemy engine/session
│   ├── models.py         # Paper, Analysis ORM models
│   ├── schemas.py         # Pydantic response/request schemas
│   ├── pdf_utils.py       # PDF validation + text extraction (PyMuPDF)
│   ├── groq_client.py     # Single reusable Groq API client (httpx)
│   ├── prompts.py         # Prompt templates per feature
│   ├── ai_service.py      # Orchestrates prompts + Groq + DB caching
│   ├── exceptions.py      # Custom exceptions -> clean JSON errors
│   ├── requirements.txt
│   ├── .env.example
│   └── uploads/           # Uploaded PDFs are stored here
└── frontend/
    ├── src/
    │   ├── pages/UploadPage.jsx
    │   ├── pages/ResultsPage.jsx
    │   ├── components/...  # Flashcards, Quiz, Presentation, etc.
    │   ├── api.js           # Axios client for the backend
    │   └── App.jsx / main.jsx
    ├── package.json
    └── .env.example
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- A free Groq API key from https://console.groq.com/keys

## Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env            # then edit .env and set GROQ_API_KEY

uvicorn app:app --reload
```

The API runs at `http://localhost:8000`. The SQLite database (`app.db`) and
the `uploads/` folder are created automatically on first run — no manual
setup needed.

## Frontend setup

In a second terminal:

```bash
cd frontend
npm install

cp .env.example .env            # defaults already point at localhost:8000

npm run dev
```

The app runs at `http://localhost:5173`.

## How it works

1. **Upload** — Drop a PDF on the upload page. The backend validates the
   file type, size (max 20 MB by default), and checks that it isn't
   corrupted, encrypted, or scanned/image-only (no extractable text). Text
   is extracted with PyMuPDF and the paper is stored in SQLite.
2. **Explore** — You're taken to a results page with a tab for each
   feature. Switching to a tab triggers generation for that feature only
   (so you're not waiting on 9 AI calls up front). Results are cached in
   the database, so reopening a paper or switching tabs back and forth
   never re-calls the AI for the same feature.
3. **Features**:
   - **Summary, Methodology, Literature Review** — prose explanations.
   - **Contributions, Limitations, Future Work** — bullet lists.
   - **Flashcards** — flip cards (question on front, answer on back).
   - **Quiz** — 5 multiple-choice questions with scoring and explanations.
   - **Presentation** — 8 slides (title, bullets) with a slide navigator,
     returned as structured JSON rather than a `.pptx` file.

## Error handling

Every expected failure mode returns a clean JSON error with an
`error_code` and a human-readable `message` — never a raw 500:

| Situation                          | error_code            |
|-------------------------------------|------------------------|
| Non-PDF file                        | `INVALID_FILE_TYPE`    |
| File over the size limit            | `FILE_TOO_LARGE`       |
| Corrupted / unreadable PDF          | `CORRUPTED_PDF`        |
| Password-protected PDF              | `ENCRYPTED_PDF`        |
| Scanned / image-only / empty PDF    | `EMPTY_OR_SCANNED_PDF` |
| Paper ID not found                  | `PAPER_NOT_FOUND`      |
| Unknown feature name                | `INVALID_FEATURE`      |
| Groq API failure / timeout / no key | `AI_SERVICE_ERROR`     |

Full stack traces for *unexpected* errors are logged on the backend, while
the client always receives a generic, friendly `INTERNAL_ERROR` message —
the raw exception is never leaked to the browser.

## Environment variables

**backend/.env**

```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
MAX_FILE_SIZE_MB=20
DATABASE_URL=sqlite:///./app.db
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

**frontend/.env**

```
VITE_API_URL=http://localhost:8000
```

## Notes

- All AI calls are synchronous (no streaming, no background workers) — the
  request simply waits for the Groq response, which keeps the system easy
  to reason about for a project of this size.
- The Groq client requests `response_format: json_object`, and every
  prompt fully specifies the expected JSON shape, so responses are parsed
  reliably; any malformed response is caught and turned into a friendly
  `AI_SERVICE_ERROR` instead of crashing the request.
- There is no authentication layer by design — anyone with access to the
  running server can upload papers and view results.
