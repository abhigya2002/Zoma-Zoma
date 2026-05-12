import os
from typing import Dict, List

import requests


class GroqGatewayError(Exception):
    """Raised when Groq API call fails."""


class GroqGateway:
    def __init__(self) -> None:
        self.api_key = os.getenv("GROQ_API_KEY", "").strip()
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self.timeout_seconds = int(os.getenv("GROQ_TIMEOUT_SECONDS", "20"))
        self.max_retries = int(os.getenv("GROQ_MAX_RETRIES", "2"))
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"

        if not self.api_key:
            raise GroqGatewayError("GROQ_API_KEY is missing. Set it in environment variables.")

    def complete(self, messages: List[Dict[str, str]]) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }

        last_error = None
        for _ in range(self.max_retries + 1):
            try:
                response = requests.post(
                    self.base_url,
                    headers=headers,
                    json=payload,
                    timeout=self.timeout_seconds,
                )
                if response.status_code >= 400:
                    raise GroqGatewayError(
                        f"Groq API error {response.status_code}: {response.text[:300]}"
                    )

                body = response.json()
                return body["choices"][0]["message"]["content"]
            except (requests.RequestException, KeyError, ValueError, GroqGatewayError) as exc:
                last_error = exc

        raise GroqGatewayError(f"Groq completion failed after retries: {last_error}")
