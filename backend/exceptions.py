"""
Custom exceptions used to signal expected, user-facing error conditions.

Each carries an `error_code` and a `message` safe to show to end users.
These are caught explicitly in app.py and converted into clean JSON
responses (never a raw 500 / Internal Server Error).
"""


class AppError(Exception):
    """Base class for all expected application errors."""

    status_code = 400
    error_code = "APP_ERROR"

    def __init__(self, message: str, error_code: str | None = None, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        if error_code:
            self.error_code = error_code
        if status_code:
            self.status_code = status_code


class InvalidFileTypeError(AppError):
    status_code = 400
    error_code = "INVALID_FILE_TYPE"


class FileTooLargeError(AppError):
    status_code = 400
    error_code = "FILE_TOO_LARGE"


class CorruptedPDFError(AppError):
    status_code = 400
    error_code = "CORRUPTED_PDF"


class EncryptedPDFError(AppError):
    status_code = 400
    error_code = "ENCRYPTED_PDF"


class EmptyOrScannedPDFError(AppError):
    status_code = 400
    error_code = "EMPTY_OR_SCANNED_PDF"


class PaperNotFoundError(AppError):
    status_code = 404
    error_code = "PAPER_NOT_FOUND"


class AIServiceError(AppError):
    status_code = 502
    error_code = "AI_SERVICE_ERROR"


class InvalidFeatureError(AppError):
    status_code = 400
    error_code = "INVALID_FEATURE"
