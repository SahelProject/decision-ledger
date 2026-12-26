# Example: workshop or course?

*An invented case, written by hand to show the format. It is not a recorded session.*

> I teach pottery. I have 400 people on my email list. Should I spend two months making a €200 online course, or run a €45 live workshop first?

**Size:** Light. A workshop can be cancelled and the course can still be made later.

### Recommendation

Run the workshop first. It shows whether these 400 people will pay you for online teaching before you spend two months on it.

### What it rests on

| Claim | Label | Source |
|---|---|---|
| The list has 400 people | Fact | You told me |
| The course takes two months | Assumption | Your estimate |
| People on the list want to learn online, not in person | Assumption | Nobody has asked them |
| Workshop buyers resemble course buyers | Assumption | Plausible, but the price is very different |
| You prefer teaching live | Opinion | Yours to weigh |

### What would flip it

**"The list has not shown it will pay."** If at least 10 people have already asked you for a course, start the course.

**Cheapest test:** email the list one question, "What would you most like to learn from me, and would you rather learn it live or at your own pace?" Cost: nothing. Time: three days.

### The case against

A workshop pays once, and a course can sell for years. If €45 attracts people who would never pay €200, the workshop tells you little about the course.

### First step

Send that email tomorrow.

### Prediction to log

"At least 12 people will have paid for the workshop by 15 March 2027." That is 3% of the list.

I would say 55%. What is your number?

---

The user answers 65%, so 65 is what gets logged:

```bash
python3 scripts/ledger.py add --title "Workshop or course" --choice "Workshop first" \
  --prediction "At least 12 people will have paid for the workshop by 15 March 2027" \
  --confidence 65 --review 2027-03-15 \
  --flip "10 or more people already asked for a course"
```

On 15 March, nine people have paid. The prediction is closed as `no`. The choice may still have been a good one: the answer cost a few evenings, not two months.
