"""Create a Groq chat model using the local project configuration."""
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

ROOT = Path(__file__).resolve().parents[1]
MODEL = "openai/gpt-oss-20b"
load_dotenv(ROOT / ".env")


def get_llm(temperature: float = 0.3) -> ChatGroq:
    """Return the same model for each experiment, varying only temperature."""
    if not os.getenv("GROQ_API_KEY", "").strip():
        raise ValueError("Set GROQ_API_KEY in the local .env file.")
    return ChatGroq(
        model=MODEL,
        temperature=temperature,
        max_tokens=1024,
        timeout=45,
        max_retries=1,
    )
