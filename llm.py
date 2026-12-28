"""Talks to Google Gemini. Everything that needs the AI goes through here,
so switching to another model only means changing this file.

Made demo-proof: busy servers (503/429) are retried, and if a model is
missing or keeps failing, the next model in the list is tried."""

import json
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash")

RETRYABLE = ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "overloaded", "high demand")
MISSING = ("404", "NOT_FOUND", "no longer available")


def _get_key():
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets.get("GEMINI_API_KEY")
    except Exception:
        return None


def has_key() -> bool:
    return bool(_get_key())


def _models():
    out = [MODEL]
    if FALLBACK_MODEL and FALLBACK_MODEL != MODEL:
        out.append(FALLBACK_MODEL)
    return out


def ask(system: str, user: str, max_tokens: int = 4000, json_mode: bool = False) -> str:
    key = _get_key()
    if not key:
        raise ValueError("GEMINI_API_KEY not found. Check your .env file.")

    client = genai.Client(api_key=key)
    cfg = dict(system_instruction=system, max_output_tokens=max_tokens)
    if json_mode:
        cfg["response_mime_type"] = "application/json"

    last = None
    for model in _models():
        for attempt in range(3):
            try:
                resp = client.models.generate_content(
                    model=model,
                    contents=user,
                    config=types.GenerateContentConfig(**cfg),
                )
                return resp.text or ""
            except Exception as e:  # noqa: BLE001 - we inspect the message
                last = e
                msg = str(e)
                if any(m in msg for m in MISSING):
                    break  # this model is gone: go to the next one
                if any(m in msg for m in RETRYABLE):
                    time.sleep(2 * (attempt + 1))  # 2s, 4s, 6s
                    continue
                raise
    raise last if last else RuntimeError("The AI did not answer.")


def ask_json(system: str, user: str, max_tokens: int = 4500) -> dict:
    """Ask for JSON and parse it safely."""
    raw = ask(
        system + "\nReply with valid JSON only. No extra words.",
        user,
        max_tokens,
        json_mode=True,
    )
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    return json.loads(raw)
