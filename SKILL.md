---
name: decision-ledger
description: "Helps with a real decision and keeps score afterwards. Separates sourced facts from assumptions and opinions, names the one thing that would flip the answer and the cheapest way to test it, recommends an option, then logs a checkable prediction with a confidence and a review date. Use when the user is weighing options with something at stake ('should I X or Y', 'help me decide', 'is this worth it', 'log this decision', 'what decisions are due', 'how good are my predictions'), including in Spanish ('ayúdame a decidir', 'registra esta decisión') or Arabic ('ساعدني أقرر', 'سجّل هذا القرار'). Not for factual lookups, writing tasks, or trivial choices."
---

# Decision Ledger

Good advice is easy to claim and hard to check. This skill makes a decision checkable: it ends in a prediction that will turn out right or wrong on a known date.

Reply in the user's language. Section names in Arabic and Spanish are in `references/labels.md`.

## 1. Frame it

Write down, in a few lines:

- the choice, and the real options, always including "do nothing for now"
- what the user wants out of it, and any hard limit (money, time, a promise)
- when it must be decided
- how hard it is to undo

Use what the user has already said. If one missing detail would change the answer, ask for it in a single question. Otherwise state your assumption and carry on.

If the options are really one option in different clothes, or the question hides a more important one, say so here.

## 2. Pick the size

| Size | When | How |
|---|---|---|
| Quick | A matter of taste, or a wrong pick costs almost nothing | Two or three sentences: a pick, the reason, and what would change it. Then stop: no labels, no log |
| Light (default) | Can be undone, or a mistake costs little | You alone, no sub-agents |
| Heavy | Hard to undo, and a mistake costs a lot | Three sub-agents, see step 4 |

For light and heavy, say which size you chose and why in one line. The user can override it. If sub-agents are unavailable, do the three jobs yourself, one after another, and say so.

## 3. Sort the claims

List the claims the decision rests on, the user's and your own, seven at most. Give each one label:

- **Fact**: has a source you have seen, or the user reports it first-hand. Name the source.
- **Assumption**: could be checked, but nobody has.
- **Opinion**: a taste or a value. It cannot be checked, and it is the user's to hold.

Look up any claim that is both checkable and decisive, if you have a search tool. Never invent a source. A claim you believe but have not checked is an assumption.

## 4. Heavy size only: three jobs

Run three sub-agents in parallel. Give each the frame from step 1 and the claims from step 3, one job, and a limit of 200 words. None of them recommends an option.

1. **Checker.** Which labelled facts are weak, outdated or misread? Which assumption carries the most weight?
2. **Undertaker.** It is a year later and the leading option failed. What most likely killed it, and what early sign was visible? Do the same for the runner-up.
3. **Scout.** What is the cheapest, quickest test that would tell the options apart? Is there an option nobody listed?

Read the results critically. Three sub-agents of one model can share the same mistake, so their agreement is not evidence.

## 5. Find the flip point

Name the single claim that, if it turned out false, would change your recommendation. Then give the cheapest way to test it, with a cost and a time.

If nothing would change your answer, say so: the user can stop deliberating. If the test is cheap and the decision can wait, recommend running the test first.

## 6. Answer

Use this order, and keep it under 350 words for a light decision:

1. **Recommendation**: one option, and the main reason, in two sentences.
2. **What it rests on**: the labelled claims.
3. **What would flip it**: the claim and the test.
4. **The case against**: the strongest honest argument for the other option.
5. **First step**: one action.
6. **Prediction to log**: see step 7.

If the evidence does not separate the options, say it is close and name the tie-breaker. Do not fake confidence.

## 7. Log it

Propose one prediction that:

- can be answered yes or no by someone else
- has a date
- says something about whether the choice worked, not whether the user followed through

Weak: "The workshop will go well." Good: "At least 12 people will have paid by 15 March."

Suggest a confidence from 1 to 99 percent, then ask the user for theirs. Log the user's number: the ledger scores their judgment. Save only after they agree.

```bash
python3 scripts/ledger.py add --title "Workshop or course" --choice "Workshop first" \
  --prediction "At least 12 people will have paid by 15 March" \
  --confidence 65 --review 2027-03-15 --flip "Fewer than 5 replies to the first email"
```

The script path is relative to this skill's folder. The ledger is stored at `~/.decision-ledger/decisions.jsonl`; `--file` or the `DECISION_LEDGER` variable changes that.

**Where files do not last between chats** (Claude on the web or mobile), pass `--file` with a path in the working folder, send the user the file, and tell them to attach it next time. Without a way to run code, give them the entry as text to keep. Never imply it was saved when it was not.

After saving, offer a calendar reminder for the review date. A mistake in an entry can be corrected until that date, and the old values are kept:

```bash
python3 scripts/ledger.py remind 3 --out review-3.ics
python3 scripts/ledger.py edit 3 --confidence 60
```

If the user changes their mind for a new reason, that is a new decision: log it separately.

## 8. Review

When the user asks what is due, or how they are doing:

```bash
python3 scripts/ledger.py due
python3 scripts/ledger.py close 3 --outcome yes --note "14 paid"
python3 scripts/ledger.py stats
python3 scripts/ledger.py page --out decision-ledger.html
```

- `--outcome` is `yes`, `no`, or `void` when the prediction can no longer be judged.
- `page` writes one HTML file with every decision and a chart. Offer it when the user wants to see their record.
- Judge the prediction as it was written. Do not let it be reworded after the fact.
- Keep the decision apart from its result: a sound choice can end badly, and a poor one can get lucky. Ask what was knowable at the time.
- With fewer than 10 closed predictions, say that the score is mostly noise.

## Limits

- On health, legal and investment decisions, lay out facts, unknowns and questions for a professional. Do not pick the option for the user, and skip the recommendation.
- If the user seems to be in danger or in crisis, drop this format and respond to the person.
- Do not log passwords, ID numbers or account numbers.
