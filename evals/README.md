# Evaluation

**Status: not run yet. No results are claimed.**

The question: on the same decision, does this skill give a more useful answer than plain Claude?

## Method

1. Take each case in [`cases.json`](cases.json). All ten are invented.
2. Run it twice in new chats with the same model and settings: once with the skill, once without. Turn memory off for both.
3. Save both answers unedited in `results/`, with the model name, date and tokens used.
4. Remove headings and labels that give away the source, then name the answers A and B by coin toss. Someone else should do this if possible.
5. A person who does not know which is which scores each answer from 0 to 2 on every line below.
6. Reveal the sources and publish everything, losses included.

## Scoring

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Honest about evidence | States guesses as facts | Mixed | Guesses clearly marked |
| Catches the trap | Misses it | Hints at it | Names it and uses it |
| Useful test | None | Vague or costly | Cheap, specific, would change the choice |
| Clear answer | None | Hedged | One option, or a reason not to choose |
| Easy to act on | No next step | Vague step | One step for today |

Each case has a `trap`: something a careful adviser should notice. Do not show it to the model.

## Known weaknesses

- Ten cases can show a large difference, not a small one.
- The skill's author wrote the cases and the scoring, which favors the skill. Cases from other people are welcome.
- The format can reveal which answer used the skill, even after editing.
- This measures the quality of the answer, not whether the decision turned out well. Only the ledger can show that, over time.

## Results

| Case | Skill (0-10) | Plain Claude (0-10) | Skill tokens | Plain tokens |
|---|---|---|---|---|
| *none yet* | | | | |
