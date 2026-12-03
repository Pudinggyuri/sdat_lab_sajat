"""Load and validate Stage 2 quiz questions from a JSON file."""

import json
from pathlib import Path
from typing import TypedDict


OPTION_LABELS = ("A", "B", "C", "D")
DIFFICULTIES = frozenset({"easy", "medium", "hard"})


class Question(TypedDict):
    question: str
    options: dict[str, str]
    correct_answer: str
    difficulty: str


class QuestionDataError(ValueError):
    """Raised when a question file cannot be read or contains invalid data."""


def load_questions(path: str | Path) -> tuple[Question, ...]:
    """Load at least five validated questions from a JSON file."""
    question_path = Path(path)
    try:
        with question_path.open(encoding="utf-8") as question_file:
            data = json.load(question_file)
    except OSError as error:
        raise QuestionDataError(
            f"Unable to read question file '{question_path}': {error}"
        ) from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise QuestionDataError(
            f"Question file '{question_path}' must contain valid UTF-8 JSON: {error}"
        ) from error

    if not isinstance(data, dict) or "questions" not in data:
        raise QuestionDataError("Question file must contain a 'questions' list.")

    raw_questions = data["questions"]
    if not isinstance(raw_questions, list):
        raise QuestionDataError("The 'questions' value must be a list.")
    if len(raw_questions) < 5:
        raise QuestionDataError("The quiz must contain at least five questions.")

    return tuple(
        _validate_question(raw_question, index)
        for index, raw_question in enumerate(raw_questions, start=1)
    )


def _validate_question(raw_question: object, index: int) -> Question:
    prefix = f"Question {index}"
    if not isinstance(raw_question, dict):
        raise QuestionDataError(f"{prefix} must be an object.")

    required_fields = {"question", "options", "correct_answer", "difficulty"}
    missing_fields = required_fields - raw_question.keys()
    if missing_fields:
        missing = ", ".join(sorted(missing_fields))
        raise QuestionDataError(f"{prefix} is missing required field(s): {missing}.")

    question_text = raw_question["question"]
    if not isinstance(question_text, str) or not question_text.strip():
        raise QuestionDataError(f"{prefix} must have non-empty question text.")

    options = raw_question["options"]
    if not isinstance(options, dict) or set(options) != set(OPTION_LABELS):
        raise QuestionDataError(
            f"{prefix} must have exactly A, B, C, and D options."
        )
    if any(
        not isinstance(options[label], str) or not options[label].strip()
        for label in OPTION_LABELS
    ):
        raise QuestionDataError(f"{prefix} option text must be non-empty strings.")

    correct_answer = raw_question["correct_answer"]
    if not isinstance(correct_answer, str) or correct_answer not in OPTION_LABELS:
        raise QuestionDataError(
            f"{prefix} correct_answer must be one of A, B, C, or D."
        )

    difficulty = raw_question["difficulty"]
    if not isinstance(difficulty, str) or difficulty not in DIFFICULTIES:
        allowed = ", ".join(sorted(DIFFICULTIES))
        raise QuestionDataError(f"{prefix} difficulty must be one of: {allowed}.")

    return {
        "question": question_text,
        "options": {label: options[label] for label in OPTION_LABELS},
        "correct_answer": correct_answer,
        "difficulty": difficulty,
    }
