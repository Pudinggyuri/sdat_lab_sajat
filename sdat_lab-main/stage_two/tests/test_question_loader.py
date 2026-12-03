import json
from copy import deepcopy
from pathlib import Path

import pytest

from question_loader import QuestionDataError, load_questions


def valid_payload():
    return {
        "questions": [
            {
                "question": f"Question {number}?",
                "options": {
                    "A": "First",
                    "B": "Second",
                    "C": "Third",
                    "D": "Fourth",
                },
                "correct_answer": "A",
                "difficulty": "easy",
            }
            for number in range(1, 6)
        ]
    }


def write_payload(path: Path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_loads_valid_question_data(tmp_path):
    path = tmp_path / "questions.json"
    payload = valid_payload()
    write_payload(path, payload)

    questions = load_questions(path)

    assert len(questions) == 5
    assert questions[0] == payload["questions"][0]


def test_loads_project_question_file():
    question_file = Path(__file__).resolve().parents[2] / "quiz_questions.json"

    questions = load_questions(question_file)

    assert len(questions) >= 5
    assert all(
        question["difficulty"] in {"easy", "medium", "hard"}
        for question in questions
    )


def test_missing_file_raises_clear_data_error(tmp_path):
    path = tmp_path / "missing.json"

    with pytest.raises(QuestionDataError, match="Unable to read"):
        load_questions(path)


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda data: data.pop("questions"), "questions"),
        (lambda data: data.update(questions=[]), "at least five"),
        (lambda data: data.update(questions="not a list"), "list"),
        (lambda data: data["questions"][0].pop("question"), "Question 1"),
        (lambda data: data["questions"][0].update(question="  "), "Question 1"),
        (lambda data: data["questions"][0].pop("options"), "Question 1"),
        (lambda data: data["questions"][0].pop("correct_answer"), "Question 1"),
        (lambda data: data["questions"][0].pop("difficulty"), "Question 1"),
        (
            lambda data: data["questions"][0]["options"].update(A=" "),
            "option text",
        ),
        (
            lambda data: data["questions"][0]["options"].pop("D"),
            "exactly A, B, C, and D",
        ),
        (
            lambda data: data["questions"][0]["options"].update(E="Fifth"),
            "exactly A, B, C, and D",
        ),
        (
            lambda data: data["questions"][0].update(correct_answer="E"),
            "correct_answer",
        ),
        (
            lambda data: data["questions"][0].update(difficulty="extreme"),
            "difficulty",
        ),
    ],
)
def test_rejects_invalid_question_data(tmp_path, mutate, message):
    payload = deepcopy(valid_payload())
    mutate(payload)
    path = tmp_path / "invalid.json"
    write_payload(path, payload)

    with pytest.raises(QuestionDataError, match=message):
        load_questions(path)


@pytest.mark.parametrize(
    ("contents", "message"),
    [
        ("{not json", "valid UTF-8 JSON"),
        ('{"questions": []}', "at least five"),
    ],
)
def test_rejects_invalid_file_contents(tmp_path, contents, message):
    path = tmp_path / "invalid.json"
    path.write_text(contents, encoding="utf-8")

    with pytest.raises(QuestionDataError, match=message):
        load_questions(path)
