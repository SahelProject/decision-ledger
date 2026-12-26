# Decision Ledger

**A Claude skill that helps you decide, then keeps score of whether you were right.**

[العربية](README.ar.md) · [Español](README.es.md)

Ask an AI for advice and you get a confident answer. Months later, nobody checks it. Decision Ledger ends every decision with a prediction that has a date and a confidence, then brings it back for review. After enough decisions you can see how far to trust your own judgment.

## What you get

- **Claims sorted into fact, assumption and opinion.** Facts need a source.
- **The flip point.** The one claim that would change the answer, and the cheapest way to test it.
- **A recommendation, with the best case against it.**
- **A local ledger.** One text file on your computer, plus a small Python script with no dependencies. The script never uses the network.
- **Reminders.** A calendar file for each review date, for Google Calendar, Outlook or Apple Calendar.
- **A score and a page.** Your confidence compared with what really happened, in one offline HTML file.
- **No rewriting history.** You can fix an entry until its review date, and the old values are kept. After that it is locked.

![A page showing a chart of confidence against results and a table of decisions](docs/page.png)

*Sample data. This person is overconfident: they expected 76% and got 58%.*

## Install

**Claude Code**

```bash
git clone https://github.com/SahelProject/decision-ledger ~/.claude/skills/decision-ledger
```

**Claude app:** download [`decision-ledger.skill`](https://github.com/SahelProject/decision-ledger/raw/main/dist/decision-ledger.skill) and upload it as a skill, if your plan and organization allow it. Files may not last between chats there, so Claude hands you the ledger file to keep and attach next time.

The ledger script needs Python 3.9 or later. On Windows, type `python` where the examples say `python3`.

## Use

Ask in any language:

- "Help me decide: raise my prices now or in the summer?"
- "Log this decision."
- "Which decisions are due for review?"
- "How good are my predictions?"

See a [full worked example](examples/workshop-or-course.md).

## Why not a council of agents?

Asking several AI personas and merging their answers is a popular approach, and it can surface new angles. It also costs more, and more agents do not reliably mean better answers: [one study across nine benchmarks](https://arxiv.org/abs/2502.08788) found that multi-agent debate often failed to beat simpler single-agent methods.

So this skill uses one agent by default, and answers small matters of taste in a couple of sentences. For decisions that are costly and hard to undo, it adds three sub-agents with separate jobs: check the facts, explain a future failure, and find the cheapest test. None of them votes.

## Tests

The ledger script has automated tests that run on Windows and Linux: `python3 -m unittest discover -s tests`

To compare the skill with plain Claude yourself, use the ten sample decisions and the blind scoring method in [evals/](evals/README.md). Results from other people are welcome.

## Limits

- A ledger measures your calibration. It cannot tell you what would have happened had you chosen differently.
- Below 10 closed predictions, the score is mostly noise.
- It is not medical, legal or investment advice. On those topics it organizes facts and questions and leaves the choice to you and a professional.
- The ledger is plain, unencrypted text. Keep secrets out of it, and do not commit it to a public repository.

## Credits

[Andrej Karpathy's LLM Council](https://github.com/karpathy/llm-council) and the Claude skills it inspired prompted this project. The workflow, text and code here were written separately. The "it already failed" exercise comes from Gary Klein's premortem, and the score from Glenn Brier (1950).

Made by [Sahel Yahya](https://sahelproject.es). [MIT license](LICENSE). Bug reports and test results are welcome in Issues.
