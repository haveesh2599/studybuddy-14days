"""StudyBuddy's two-step explanation and revision workflow."""
import json
import re
from functools import lru_cache

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from .llm import get_llm

LEVELS = ("school", "college", "professional")

explain_prompt = ChatPromptTemplate.from_messages([
    ("system", "You teach a {level} learner. Explain one concept in fewer than 120 words. "
     "Start with its meaning, describe how it works, then give a concrete example. "
     "Use simple words at school level, precise terminology at college level and "
     "practical trade-offs at professional level. Keep your definition general, "
     "then use the requested example. Never invent statistics or a prediction."),
    ("human", "Explain {topic}."),
])

FIELDS = ("definition", "mechanism", "example")

revision_prompt = ChatPromptTemplate.from_messages([
    ("system", "Write exactly three short revision bullets. Preserve the topic "
     "and concrete example from the supplied explanation. Avoid invented facts."),
    ("human", "Topic: {topic}\nExplanation: {explanation}\n\n"
     "Summarize this explanation as JSON with the keys definition, mechanism, example. "
     "Each value must be one short sentence. Keep the example about the original "
     "topic. Output only the JSON object."),
])


def _inputs(values):
    topic = values["topic"].strip()
    level = values["level"].strip().lower()
    if not topic:
        raise ValueError("Please give a topic to explain.")
    if level not in LEVELS:
        raise ValueError("Choose school, college or professional.")
    return {"topic": topic, "level": level}


class RevisionFormatError(ValueError):
    """A revision response is incomplete or malformed."""


def _three_points(text):
    error = "The model did not return three revision bullets. Retry the topic."
    text = text.strip()
    if text.startswith(("{", "```")):
        try:
            data = json.loads(text.removeprefix("```json").removeprefix("```").removesuffix("```"))
        except json.JSONDecodeError as exc:
            raise RevisionFormatError(error) from exc
        if not isinstance(data, dict) or set(data) != set(FIELDS):
            raise RevisionFormatError(error)
        points = [data[field] for field in FIELDS]
    else:
        # Plain-text providers can include a heading or wrap a bullet onto a new line.
        points = []
        for line in text.splitlines():
            marker = re.match(r"^\s*(?:[-*•–]|\d+[.)])\s+(.+)", line)
            if marker:
                points.append(marker.group(1))
            elif points and line.strip():
                points[-1] += " " + line.strip()
    if len(points) != 3 or any(not isinstance(p, str) or not any(c.isalnum() for c in p)
                               for p in points):
        raise RevisionFormatError(error)
    points = [" ".join(point.split()) for point in points]
    return "\n".join(f"- {point}" for point in points)


@lru_cache(maxsize=1)
def _model():
    # Loading the templates and running offline tests need no API key.
    return get_llm()


def _chat(prompt):
    return _model().invoke(prompt)


model = RunnableLambda(_chat)
explain_chain = RunnableLambda(_inputs) | explain_prompt | model | StrOutputParser()
revision_chain = (revision_prompt | model | StrOutputParser() | _three_points).with_retry(
    retry_if_exception_type=(RevisionFormatError,), stop_after_attempt=2, wait_exponential_jitter=False
)
study_chain = {"topic": lambda data: data["topic"], "explanation": explain_chain} | revision_chain
