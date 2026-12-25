"""Validation rules shared by the model, the example deck and the quiz."""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class StudyRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


def _check_unique(values):
    normalized = {" ".join(value.casefold().split()) for value in values}
    if len(normalized) != len(values):
        raise ValueError("Duplicate options or questions are not allowed.")


class Flashcard(StudyRecord):
    question: ShortText = Field(description="One short recall question.")
    answer: ShortText = Field(description="A concise answer in one sentence.")


class FlashcardSet(StudyRecord):
    topic: ShortText = Field(description="The subject of all five cards.")
    cards: list[Flashcard] = Field(
        min_length=5, max_length=5, description="Exactly five distinct flashcards."
    )

    @field_validator("cards")
    @classmethod
    def unique_cards(cls, cards):
        _check_unique([card.question for card in cards])
        return cards


class QuizQuestion(StudyRecord):
    question: ShortText = Field(description="A question with one correct answer.")
    options: list[ShortText] = Field(
        min_length=4, max_length=4, description="Four distinct options without letter prefixes."
    )
    correct_index: int = Field(
        ge=0, le=3, description="Zero-based index of the correct option. The first option is 0."
    )

    @field_validator("options")
    @classmethod
    def unique_options(cls, options):
        _check_unique(options)
        return options


class Quiz(StudyRecord):
    questions: list[QuizQuestion] = Field(
        min_length=3, max_length=3, description="Exactly three distinct multiple-choice questions."
    )

    @field_validator("questions")
    @classmethod
    def unique_questions(cls, questions):
        _check_unique([q.question for q in questions])
        return questions
