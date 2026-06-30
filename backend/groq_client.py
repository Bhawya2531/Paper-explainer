"""
A single, reusable Groq API client.

Uses httpx (synchronous) to call Groq's OpenAI-compatible chat completions
endpoint. No streaming, no async - kept deliberately simple.
"""

import json
import logging

import httpx

from config import settings
from exceptions import AIServiceError

logger = logging.getLogger(__name__)


class GroqClient:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.api_url = settings.GROQ_API_URL
        self.model = settings.GROQ_MODEL

    def chat_completion_json(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> dict:
        """
        Sends a chat completion request and parses the response as JSON.
        Raises AIServiceError on any failure (network, auth, bad JSON, etc.)
        """
        if not self.api_key:
            raise AIServiceError(
                "AI service is not configured. Please set GROQ_API_KEY on the server.",
                error_code="MISSING_API_KEY",
                status_code=500,
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }

        try:
            with httpx.Client(timeout=90.0) as client:
                response = client.post(self.api_url, headers=headers, json=payload)
        except httpx.TimeoutException as exc:
            logger.error("Groq API request timed out: %s", exc)
            raise AIServiceError(
                "The AI service took too long to respond. Please try again."
            ) from exc
        except httpx.HTTPError as exc:
            logger.error("Groq API network error: %s", exc)
            raise AIServiceError(
                "Could not reach the AI service. Please check your connection and try again."
            ) from exc

        if response.status_code == 401:
            logger.error("Groq API authentication failed.")
            raise AIServiceError(
                "AI service authentication failed. Please check the server's GROQ_API_KEY.",
                status_code=500,
            )
        if response.status_code == 429:
            logger.error("Groq API rate limit exceeded.")
            raise AIServiceError(
                "The AI service is currently rate-limited. Please try again in a moment.",
                status_code=503,
            )
        if response.status_code >= 400:
            logger.error("Groq API error %s: %s", response.status_code, response.text[:500])
            raise AIServiceError(
                "The AI service returned an error while processing this request."
            )

        try:
            data = response.json()
            raw_content = data["choices"][0]["message"]["content"]

            print("\n================== GROQ RESPONSE ==================")
            print(raw_content)
            print("===================================================\n")
        except (KeyError, IndexError, ValueError) as exc:
            logger.error("Unexpected Groq API response shape: %s", exc)
            raise AIServiceError("Received an unexpected response from the AI service.") from exc

        try:
           raw_content = raw_content.strip()

    # Find the first JSON object
           start = raw_content.find("{")
           end = raw_content.rfind("}")

           if start != -1 and end != -1:
            raw_content = raw_content[start:end + 1]

            parsed = json.loads(raw_content)

        except json.JSONDecodeError as exc:
            logger.error("Groq response was not valid JSON: %s", raw_content[:500])
            raise AIServiceError(
            "The AI service returned a response that could not be parsed. Please try again."
             ) from exc

        return parsed


# Single shared instance used throughout the app.
groq_client = GroqClient()
