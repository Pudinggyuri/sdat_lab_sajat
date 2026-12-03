"""A file-backed, weighted multiple-choice quiz for Stage 2."""

from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
import sys
from typing import NamedTuple

from question_loader import Question, QuestionDataError, load_questions


OPTION_LABELS = ("A", "B", "C", "D")
DIFFICULTY_WEIGHTS = {"easy": 1, "medium": 2, "hard": 3}
DEFAULT_QUESTION_FILE = Path(__file__).resolve().parents[1] / "quiz_questions.json"


class QuizScore(NamedTuple):
    correct_count: int
    total_count: int
    earned_points: int
    maximum_points: int
    percentage: int


def is_correct_answer(answer: str, correct_answer: str) -> bool:
    """Return whether a normalized A-D selection matches the correct label."""
    normalized_answer = answer.strip().upper()
    return normalized_answer in OPTION_LABELS and normalized_answer == correct_answer


def calculate_weighted_score(
    results: Iterable[tuple[bool, str]],
) -> QuizScore:
    """Calculate correct count, earned and maximum points, and percentage."""
    correct_count = 0
    total_count = 0
    earned_points = 0
    maximum_points = 0

    for correct, difficulty in results:
        if difficulty not in DIFFICULTY_WEIGHTS:
            raise ValueError(f"Unsupported difficulty: {difficulty!r}.")
        weight = DIFFICULTY_WEIGHTS[difficulty]
        total_count += 1
        maximum_points += weight
        if correct:
            correct_count += 1
            earned_points += weight

    percentage = (
        (earned_points * 200 + maximum_points) // (maximum_points * 2)
        if maximum_points
        else 0
    )
    return QuizScore(
        correct_count,
        total_count,
        earned_points,
        maximum_points,
        percentage,
    )


def play_quiz(
    questions: Sequence[Question],
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], None] | None = None,
) -> QuizScore:
    """Run a quiz round and return its number-correct and weighted results."""
    if input_fn is None:
        input_fn = input
    if output_fn is None:
        output_fn = print

    output_fn("Welcome to the quiz!")
    results = []

    for number, question in enumerate(questions, start=1):
        output_fn(f"\nQuestion {number}: {question['question']}")
        for label in OPTION_LABELS:
            output_fn(f"{label}) {question['options'][label]}")

        answer = input_fn("Your answer: ")
        correct = is_correct_answer(answer, question["correct_answer"])
        results.append((correct, question["difficulty"]))

        if correct:
            output_fn("Correct!")
        else:
            correct_label = question["correct_answer"]
            correct_choice = question["options"][correct_label]
            output_fn(
                f"Not quite. The correct answer is {correct_label}) {correct_choice}."
            )

    score = calculate_weighted_score(results)
    output_fn(
        f"\nYou answered {score.correct_count} out of "
        f"{score.total_count} questions correctly."
    )
    output_fn(
        f"Weighted score: {score.earned_points} out of "
        f"{score.maximum_points} points ({score.percentage}%)."
    )
    return score


def main(
    question_path: str | Path = DEFAULT_QUESTION_FILE,
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], None] | None = None,
) -> int:
    """Load the question file and run the quiz, reporting data errors clearly."""
    try:
        questions = load_questions(question_path)
    except QuestionDataError as error:
        print(f"Error loading quiz questions: {error}", file=sys.stderr)
        return 1

    play_quiz(questions, input_fn=input_fn, output_fn=output_fn)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
