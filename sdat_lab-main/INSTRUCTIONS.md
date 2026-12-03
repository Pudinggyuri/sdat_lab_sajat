# Quiz Application Development Instructions

## Development workflow

Develop the application in the three stages below. Use test-driven development
(TDD) for every behavior:

1. **Red:** write a focused test for one requirement and run it. Confirm it
   fails for the expected reason.
2. **Green:** implement only enough code to make that test pass, then rerun the
   relevant tests.
3. **Refactor:** improve the implementation without changing behavior, then
   rerun the tests.

Do not implement a whole stage before writing its tests. Keep each change small,
and keep the test suite passing as work progresses.

Run a stage's tests from the project root in PowerShell:

```powershell
python -m pip install -r stage_one\requirements.txt
python run_tests.py stage_one
```

Replace `stage_one` with `stage_two` or `stage_three` as appropriate, and
install that stage's requirements file. The Python runner displays the test
results and saves each run, including failures and the exit code, as a separate
timestamped log in `test_logs/`. Include the relevant test-session log when
committing the corresponding work. Never overwrite or remove earlier logs.

## Stage 1: Basic command-line quiz

### Tasks and TDD milestones

1. **Question data**
   - Add at least five reviewable questions.
   - Give each question exactly four options labeled `A`, `B`, `C`, and `D`,
     with one correct option.
   - Test the question count, labels, and correct-answer data.
2. **Answer checking**
   - Check whether the selected option is the correct one.
   - Test correct and incorrect choices.
3. **Input normalization**
   - Accept lowercase labels and surrounding whitespace.
   - Treat empty and invalid input as incorrect without asking again.
   - Test these valid and invalid inputs.
4. **Scoring**
   - Calculate the number correct and the total question count.
   - Test ordinary results and an empty result set.
5. **Question flow**
   - Display the questions and their four choices once, in order.
   - Collect one answer per question.
   - Test the complete flow with mocked input and captured output.
6. **Feedback and final score**
   - Tell the player whether each answer is correct.
   - For incorrect answers, reveal the correct choice.
   - Display the final score as correct answers out of total questions.
   - Test feedback and the final displayed score.

### Stage 1 acceptance criteria

- The game runs in a terminal without requiring third-party runtime packages.
- It meets all question, input, feedback, and scoring requirements above.
- Focused automated tests cover the rules and full quiz flow.
- The tests and implementation were developed using red-green-refactor.

## Stage 2: File-backed questions and weighted scoring

### Tasks and TDD milestones

1. **Choose and document a data format**
   - Use JSON or XML consistently.
   - Store question text, four labeled options, a separate `correct_answer`
     label, and a `difficulty` for each question.
2. **Load valid question data**
   - Implement a separate question-loading module.
   - Load at least five questions from the data file at game startup.
   - Test loading using temporary files.
3. **Validate and reject invalid data**
   - Report clear errors for unreadable files and malformed data.
   - Validate required fields, question text, exactly four `A`–`D` options,
     a valid correct-answer label, and difficulty (`easy`, `medium`, or `hard`).
   - Do not silently skip invalid questions or substitute defaults.
   - Test missing fields, invalid option sets, invalid correct answers, and
     unsupported difficulty values.
4. **Use loaded questions in the quiz**
   - Present every loaded question once with all choices.
   - Accept normalized `A`–`D` answers; invalid answers are incorrect and are
     not retried.
   - Preserve per-question feedback and reveal the correct option.
   - Test the file-backed interaction.
5. **Calculate weighted results**
   - Use weights: easy = 1, medium = 2, hard = 3.
   - Award points only for correct answers.
   - Display the number correct and earned points out of maximum points, plus
     the percentage rounded to the nearest whole number.
   - Test all weights, incorrect answers, maximum score, and percentage.

### Stage 2 acceptance criteria

- The game loads and validates the data file at startup.
- Invalid or unreadable data produces a clear error.
- The quiz meets the question, answer, difficulty, and weighted-score rules.
- Automated tests cover loading, validation, interaction, and scoring.
- The tests and implementation were developed using red-green-refactor.

## Stage 3: Multiple rounds and adaptive quiz engine

### Tasks and TDD milestones

1. **Shuffle each round**
   - Present every question available to that round once, in shuffled order.
   - Test rounds with a controlled shuffle.
2. **Record response times**
   - Measure elapsed seconds from displaying a question and its choices until
     the player submits an answer.
   - Record elapsed time and correctness for every answer, including incorrect
     and invalid selections.
   - Test with a controlled clock, not real delays.
3. **Calculate averages and identify fast correct answers**
   - Calculate the average response time across all questions in the round.
   - A question qualifies only if answered correctly and strictly faster than
     the average.
   - Test incorrect, equal-to-average, and faster-than-average cases.
4. **Update the available question pool**
   - Retire qualifying questions only when at least five questions will remain.
   - Never begin a round with fewer than five questions.
   - Keep qualifying questions when retiring them would leave fewer than five.
   - Test pools where retiring questions would leave five and fewer than five.
5. **Set next-round weights**
   - Use normal difficulty weights in the first round: easy = 1, medium = 2,
     hard = 3.
   - In subsequent rounds, add one to a question's normal weight if it was
     missed or took at least 10 seconds in the immediately previous round.
   - Add only one even when an answer was both missed and slow.
   - Otherwise use its normal difficulty weight.
   - Test misses, the 10-second boundary, and fast correct answers.
6. **Add replay flow**
   - Ask whether to play again after each round.
   - On replay, use the updated pool and weights; on decline, finish the game.
   - Test both replay and exit behavior.
7. **Display round results**
   - Calculate each round's correct-answer count and weighted earned and
     maximum scores using that round's questions and weights.
   - Test the displayed results.

### Stage 3 acceptance criteria

- Question order, timing, pool updates, weights, and replay follow the rules
  above.
- No round contains fewer than five questions.
- Automated tests cover timing, adaptive behavior, replay, and round results
  without relying on real-time delays.
- The tests and implementation were developed using red-green-refactor.
