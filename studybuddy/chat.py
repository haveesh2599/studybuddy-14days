"""Keep StudyBuddy's conversation state in a caller-owned list of messages."""
from functools import lru_cache

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from .llm import get_llm

PERSONA = (
    "You are StudyBuddy, a friendly, encouraging tutor for beginners. "
    "Keep replies brief and use simple language. For explanations, give one short "
    "explanation followed by one quick question to check understanding. "
    "For a request to recall personal details, answer in one sentence using only "
    "what the learner stated in the visible conversation. Say which details are "
    "missing instead of guessing. Avoid repeating personal details in other replies."
)
WINDOW = 4


def _with_persona(history: list[BaseMessage]) -> list[BaseMessage]:
    if not history or not isinstance(history[0], SystemMessage):
        return [SystemMessage(content=PERSONA), *history]
    return history


def trim_history(history: list[BaseMessage]) -> list[BaseMessage]:
    """Keep the tutor's instructions and the last two completed exchanges."""
    messages = _with_persona(history)
    start = max(1, len(messages) - WINDOW)
    return [messages[0], *messages[start:]]


@lru_cache(maxsize=1)
def _model():
    return get_llm(temperature=0)


def chat(
    history: list[BaseMessage], user_text: str, *, full: bool = False
) -> tuple[str, list[BaseMessage]]:
    """Return the reply and the next history. Start with an empty list."""
    text = user_text.strip()
    if not text:
        raise ValueError("Enter a message.")
    # Trim before the request as well, so switching modes takes effect immediately.
    previous = _with_persona(history) if full else trim_history(history)
    request = [*previous, HumanMessage(content=text)]
    reply = _model().invoke(request).text.strip()
    if not reply:
        raise ValueError("The model returned an empty reply.")
    updated = [*request, AIMessage(content=reply)]
    return reply, updated if full else trim_history(updated)
