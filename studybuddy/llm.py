"""Use one LangChain interface for cloud and local StudyBuddy models."""
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_groq import ChatGroq

ROOT = Path(__file__).resolve().parents[1]
MODEL = "openai/gpt-oss-20b"
LOCAL_MODEL = "llama3.2"
load_dotenv(ROOT / ".env")


def get_llm(temperature: float = 0.3, *, provider: str | None = None,
            model: str | None = None) -> BaseChatModel:
    """Use the configured provider unless an experiment requests a specific one."""
    selected = (provider or os.getenv("LLM_PROVIDER") or "groq").strip().lower()
    if selected == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=model or LOCAL_MODEL,
            temperature=temperature,
            num_predict=1024,
            client_kwargs={"timeout": 180},
        )
    if selected != "groq":
        raise ValueError("LLM_PROVIDER must be groq or ollama.")
    if not os.getenv("GROQ_API_KEY", "").strip():
        raise ValueError("Set GROQ_API_KEY in the local .env file.")
    return ChatGroq(
        model=model or MODEL,
        temperature=temperature,
        max_tokens=1024,
        timeout=45,
        max_retries=1,
    )
