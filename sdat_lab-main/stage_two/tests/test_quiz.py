import json
from unittest.mock import Mock

import pytest

from question_loader import QuestionDataError
from quiz import QuizScore, calculate_weighted_score, main, play_quiz


def make_questions():
    difficulties = ("easy", "medium", "hard", "easy", "hard")
    return tuple(
        {
            "question": f"Question {number}?",
            "options": {
                "A": f"Answer {number}",
                "B": "Wrong answer",
                "C": "Another wrong answer",
                "D": "Last wrong answer",
            },
            "correct_answer": "A",
            "difficulty": difficulty,
        }
        for number, difficulty in enumerate(difficulties, start=1)
    )


def test_calculate_weighted_score_uses_difficulty_and_only_awards_correct_answers():
    result = calculate_weighted_score(
        [
            (True, "easy"),
            (True, "medium"),
            (False, "hard"),
            (False, "easy"),
            (True, "hard"),
        ]
    )

    assert result == QuizScore(
        correct_count=3,
        total_count=5,
        earned_points=6,
        maximum_points=10,
        percentage=60,
    )


@pytest.mark.parametrize(
    ("results", "expected_percentage"),
    [
        ([(True, "easy"), (False, "easy")], 50),
        ([(True, "easy"), (False, "easy"), (False, "easy")], 33),
        ([(True, "easy"), (True, "easy"), (False, "easy")], 67),
    ],
)
def test_calculate_weighted_score_rounds_percentage_to_nearest_integer(
    results, expected_percentage
):
    assert calculate_weighted_score(results).percentage == expected_percentage


def test_play_quiz_shows_choices_feedback_and_weighted_final_result():
    questions = make_questions()
    answers = Mock(side_effect=[" a ", "B", "X", "A", "A"])
    output = []

    result = play_quiz(questions, input_fn=answers, output_fn=output.append)

    assert result == QuizScore(3, 5, 5, 10, 50)
    assert answers.call_count == len(questions)
    displayed = "\n".join(output)
    assert "A) Answer 1" in displayed
    assert "B) Wrong answer" in displayed
    assert "Correct!" in displayed
    assert "Not quite. The correct answer is A) Answer 2." in displayed
    assert "You answered 3 out of 5 questions correctly." in displayed
    assert "Weighted score: 5 out of 10 points (50%)." in displayed
    assert [
        line for line in output if line.startswith("\nQuestion ")
    ] == [f"\nQuestion {number}: Question {number}?" for number in range(1, 6)]


def test_main_loads_questions_from_file_and_runs_quiz(tmp_path):
    question_file = tmp_path / "questions.json"
    question_file.write_text(
        json.dumps({"questions": list(make_questions())}), encoding="utf-8"
    )
    output = []
    answers = Mock(side_effect=["A"] * 5)

    exit_code = main(
        question_path=question_file,
        input_fn=answers,
        output_fn=output.append,
    )

    assert exit_code == 0
    assert answers.call_count == 5
    assert "Weighted score: 10 out of 10 points (100%)." in "\n".join(output)


def test_main_reports_invalid_question_file(tmp_path, capsys):
    question_file = tmp_path / "invalid.json"
    question_file.write_text('{"questions": []}', encoding="utf-8")

    exit_code = main(question_path=question_file)

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "at least five" in captured.err
