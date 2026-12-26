"""Talks to the AI model. Any service with an OpenAI-style API works.

Settings come from Streamlit secrets or environment variables:
  LLM_API_KEY    the key (never put it in the code or the repository)
  LLM_BASE_URL   default: Groq
  LLM_MODEL      default: openai/gpt-oss-20b
"""

from __future__ import annotations

import json
import os

import openai

GROQ = "https://api.groq.com/openai/v1"
MODEL = "openai/gpt-oss-20b"


class LLMUnavailable(RuntimeError):
    """No key, no quota left, or the service is down. The message is safe to show."""


TYPES = {"string": str, "boolean": bool, "integer": int, "array": list, "object": dict}


def _check(value, schema: dict) -> None:
    if not isinstance(value, TYPES[schema["type"]]) or value not in schema.get("enum", [value]):
        raise ValueError("The reply does not follow the format.")
    if schema["type"] == "object":
        for key, part in schema["properties"].items():
            if key not in value:
                raise ValueError(f"The reply has no {key}.")
            _check(value[key], part)
    elif schema["type"] == "array":
        for item in value:
            _check(item, schema["items"])


def read_json(text: str, schema: dict) -> dict:
    """The JSON object in a reply, checked against the schema. ValueError if it doesn't fit."""
    value = json.loads(text[text.find("{"):text.rfind("}") + 1])
    _check(value, schema)
    return value


class LLM:
    def __init__(self, api_key: str = "", base_url: str = "", model: str = ""):
        self.api_key = api_key or os.environ.get("LLM_API_KEY", "")
        self.base_url = base_url or os.environ.get("LLM_BASE_URL", "") or GROQ
        self.model = model or os.environ.get("LLM_MODEL", "") or MODEL
        self.calls = 0

    @property
    def ready(self) -> bool:
        return bool(self.api_key)

    def ask_json(self, system: str, user: str, name: str, schema: dict) -> dict:
        """One request. The reply always follows the schema."""
        if not self.ready:
            raise LLMUnavailable("No AI key is set up, so only the saved examples work.")
        # No automatic retries: on a free plan they would use up the daily limit.
        client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url, timeout=300, max_retries=0)
        for seed in (1, 2):     # Not every service enforces the format, so check it and ask once more.
            self.calls += 1
            try:
                reply = client.chat.completions.create(
                    model=self.model, temperature=0 if seed == 1 else 0.3, seed=seed,
                    max_completion_tokens=1500, reasoning_effort="low",
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                    response_format={"type": "json_schema",
                                     "json_schema": {"name": name, "strict": True, "schema": schema}})
                return read_json(reply.choices[0].message.content or "", schema)
            except ValueError:
                continue
            except openai.RateLimitError as error:
                raise LLMUnavailable("The free AI limit is used up for now. Try again in a minute, or tomorrow "
                                     "if it still says this. The saved examples keep working.") from error
            except openai.AuthenticationError as error:
                raise LLMUnavailable("The AI key was not accepted.") from error
            except openai.APIError as error:
                raise LLMUnavailable("The AI service did not reply. Please try again.") from error
        raise LLMUnavailable("The AI did not give a usable reply. Please ask in a different way.")
