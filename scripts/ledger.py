#!/usr/bin/env python3
"""Decision Ledger: log predictions, review them, and score your judgment.

Standard library only. Data stays in one local JSON Lines file.
"""
import argparse
import html
import json
import os
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

DEFAULT_FILE = Path.home() / ".decision-ledger" / "decisions.jsonl"
MIN_SAMPLE = 10
EDITABLE = ("title", "choice", "prediction", "confidence", "review", "flip")


class LedgerError(Exception):
    """A problem the user can fix."""


def load(path):
    if not path.exists():
        return []
    entries = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError as error:
            raise LedgerError(f"{path}, line {number} is not valid JSON: {error}")
    return entries


def save(path, entries):
    """Write to a temporary file first, so a crash cannot damage the ledger."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            for entry in entries:
                file.write(json.dumps(entry, ensure_ascii=False) + "\n")
        os.replace(temp, path)
    except BaseException:
        if os.path.exists(temp):
            os.unlink(temp)
        raise


def parse_date(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a date like 2027-03-15")


def parse_confidence(text):
    try:
        value = int(text.strip().rstrip("%"))
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a whole number")
    if not 1 <= value <= 99:
        raise argparse.ArgumentTypeError("confidence must be from 1 to 99")
    return value


def parse_text(text):
    if not text.strip():
        raise argparse.ArgumentTypeError("must not be empty")
    return text.strip()


def add(entries, args, today):
    if args.review <= today:
        raise LedgerError("the review date must be in the future")
    entry = {
        "id": max((e["id"] for e in entries), default=0) + 1,
        "created": today.isoformat(),
        "title": args.title,
        "choice": args.choice,
        "prediction": args.prediction,
        "confidence": args.confidence,
        "review": args.review.isoformat(),
        "flip": args.flip,
        "outcome": None,
        "closed": None,
        "note": "",
    }
    entries.append(entry)
    return entry


def find_open(entries, wanted):
    for entry in entries:
        if entry["id"] == wanted:
            if entry["outcome"] is not None:
                raise LedgerError(f"#{wanted} is already closed as '{entry['outcome']}'")
            return entry
    raise LedgerError(f"there is no decision #{wanted}")


def close(entries, args, today):
    entry = find_open(entries, args.id)
    entry.update(outcome=args.outcome, closed=today.isoformat(), note=args.note)
    return entry


def edit(entries, args, today):
    """Correct an entry before its review date, keeping the old values."""
    entry = find_open(entries, args.id)
    if entry["review"] <= today.isoformat():
        raise LedgerError("the review date has come, so this entry can no longer be edited")
    if args.review and args.review <= today:
        raise LedgerError("the review date must be in the future")
    old = {}
    for field in EDITABLE:
        value = getattr(args, field)
        if value is None:
            continue
        value = value.isoformat() if field == "review" else value
        if value != entry[field]:
            old[field] = entry[field]
            entry[field] = value
    if not old:
        raise LedgerError("nothing to change")
    entry.setdefault("history", []).append({"edited": today.isoformat(), "old": old})
    return entry


def calendar(entry):
    """Build an all-day calendar event (.ics) for the review date."""
    def clean(text):
        text = text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
        return "\\n".join(text.splitlines())

    def fold(line):
        """Calendar lines may hold 75 bytes; continue on a new line after a space."""
        parts, current = [], ""
        for char in line:
            if len((current + char).encode("utf-8")) > 74:
                parts.append(current)
                current = " "
            current += char
        return "\r\n".join(parts + [current])

    day = date.fromisoformat(entry["review"])
    stamp = datetime.now(timezone.utc)
    details = f"Prediction ({entry['confidence']}%): {entry['prediction']}\nDid it come true? Close #{entry['id']} in your ledger."
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//decision-ledger//EN", "BEGIN:VEVENT",
        f"UID:{entry['id']}-{entry['created']}@decision-ledger",
        f"DTSTAMP:{stamp:%Y%m%dT%H%M%SZ}",
        f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
        f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}",
        f"SUMMARY:{clean('Review decision: ' + entry['title'])}",
        f"DESCRIPTION:{clean(details)}",
        "END:VEVENT", "END:VCALENDAR",
    ]
    return "\r\n".join(map(fold, lines)) + "\r\n"


def score(entries):
    """Return calibration figures for closed yes/no predictions."""
    judged = [e for e in entries if e["outcome"] in ("yes", "no")]
    if not judged:
        return None
    pairs = [(e["confidence"] / 100, e["outcome"] == "yes") for e in judged]
    count = len(pairs)
    bands = []
    for low in range(0, 100, 20):
        band = [(p, hit) for p, hit in pairs if low <= round(p * 100) < low + 20]
        if band:
            mean = sum(p for p, _ in band) / len(band)
            bands.append((low, low + 19, len(band), sum(hit for _, hit in band), mean))
    return {
        "count": count,
        "brier": sum((p - hit) ** 2 for p, hit in pairs) / count,
        "expected": sum(p for p, _ in pairs) / count,
        "actual": sum(hit for _, hit in pairs) / count,
        "bands": bands,
    }


def describe(entry):
    state = entry["outcome"] or "open"
    text = (
        f"#{entry['id']} [{state}] {entry['title']}\n"
        f"   Choice: {entry['choice']}\n"
        f"   Prediction ({entry['confidence']}%): {entry['prediction']}\n"
        f"   Review: {entry['review']}"
    )
    if entry.get("flip"):
        text += f"\n   Would flip it: {entry['flip']}"
    if entry.get("history"):
        text += f"\n   Edited: {len(entry['history'])} time(s), old values kept"
    if entry.get("note"):
        text += f"\n   Note: {entry['note']}"
    return text


def report(result):
    if result is None:
        return "No closed predictions yet."
    lines = [
        f"Closed predictions: {result['count']}",
        f"Average confidence: {result['expected']:.0%}",
        f"Came true:          {result['actual']:.0%}",
        f"Brier score:        {result['brier']:.3f}  (0 is perfect, 0.250 is always saying 50%)",
        "",
        "Confidence   Came true",
    ]
    for low, high, total, hits, _ in result["bands"]:
        lines.append(f"{max(low, 1):>3}-{high}%      {hits} of {total}")
    if result["count"] < MIN_SAMPLE:
        lines += ["", f"Fewer than {MIN_SAMPLE} closed predictions: treat this as noise for now."]
    return "\n".join(lines)


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Decision Ledger</title>
<style>
:root{color-scheme:light dark;--bg:#f6f7f4;--ink:#1c2621;--soft:#5b6861;--line:#d5dbd6;--mark:#0b7a5b}
@media(prefers-color-scheme:dark){:root{--bg:#141a17;--ink:#e8eeea;--soft:#9fada5;--line:#33403a;--mark:#4cc79f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:960px;margin:auto;padding:32px 20px}h1{font-size:28px;margin:0 0 24px}h2{font-size:18px;margin:0 0 8px}
.top{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:32px;margin-bottom:32px}
dl{display:grid;grid-template-columns:1fr auto;margin:0}dt,dd{margin:0;padding:10px 0;border-bottom:1px solid var(--line)}
dd{font-weight:600;font-variant-numeric:tabular-nums;text-align:right}p{color:var(--soft);margin:12px 0}
svg{width:100%;height:auto;display:block}svg text{fill:var(--soft);font-size:12px}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:620px}
th,td{text-align:start;padding:10px 12px 10px 0;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--soft);font-size:14px;font-weight:500}td small{color:var(--soft);display:block}
</style></head><body><main><h1>Decision Ledger</h1>
<div class="top"><section>@SUMMARY@</section><section>@CHART@</section></div>
<h2>Decisions</h2><div class="wrap"><table><thead><tr><th>Decision</th><th>Prediction</th>
<th>Confidence</th><th>Review</th><th>Came true</th></tr></thead><tbody>@ROWS@</tbody></table></div>
</main></body></html>
"""


def chart(bands):
    """Draw confidence against results. Dots on the diagonal mean good calibration."""
    def x(share):
        return 48 + share * 300

    def y(share):
        return 230 - share * 210

    parts = ['<svg viewBox="0 0 370 280" role="img" aria-label="Confidence compared with results">']
    for tick in (0, 0.5, 1):
        parts.append(f'<line x1="48" x2="348" y1="{y(tick)}" y2="{y(tick)}" stroke="var(--line)"/>'
                     f'<text x="40" y="{y(tick) + 4}" text-anchor="end">{tick:.0%}</text>'
                     f'<text x="{x(tick)}" y="248" text-anchor="middle">{tick:.0%}</text>')
    parts.append(f'<line x1="{x(0)}" y1="{y(0)}" x2="{x(1)}" y2="{y(1)}" stroke="var(--soft)" stroke-dasharray="4 4"/>')
    for _, _, total, hits, mean in bands:
        cx, cy, radius = x(mean), y(hits / total), min(6 + total, 14)
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius}" fill="var(--mark)"/>'
                     f'<text x="{cx - radius - 5:.1f}" y="{cy + 4:.1f}" text-anchor="end">{hits} of {total}</text>')
    parts.append('<text x="198" y="272" text-anchor="middle">Your confidence</text></svg>')
    return "".join(parts)


def page(entries):
    """Build one self-contained HTML page. All user text is escaped."""
    result = score(entries)
    if result is None:
        summary, drawing = "<p>No closed predictions yet.</p>", ""
    else:
        rows = [("Closed predictions", result["count"]), ("Average confidence", f"{result['expected']:.0%}"),
                ("Came true", f"{result['actual']:.0%}"), ("Brier score", f"{result['brier']:.3f}")]
        summary = "<dl>" + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"
        summary += "<p>Brier score: 0 is perfect, 0.250 is always saying 50%.</p>"
        if result["count"] < MIN_SAMPLE:
            summary += f"<p>Fewer than {MIN_SAMPLE} closed predictions: treat this as noise for now.</p>"
        drawing = ("<h2>How often you were right</h2>" + chart(result["bands"])
                   + "<p>Below the dashed line: overconfident. Above it: too cautious.</p>")
    body = "".join(
        f'<tr><td dir="auto">{html.escape(e["title"])}<small>{html.escape(e["choice"])}</small></td>'
        f'<td dir="auto">{html.escape(e["prediction"])}</td><td>{e["confidence"]}%</td>'
        f'<td>{html.escape(e["review"])}</td><td>{html.escape(e["outcome"] or "open")}</td></tr>'
        for e in reversed(entries))
    # The rows go in last, so user text can never be taken for a placeholder.
    return PAGE.replace("@SUMMARY@", summary).replace("@CHART@", drawing).replace("@ROWS@", body)


def build_parser():
    parser = argparse.ArgumentParser(description="Log decisions, review them, score your judgment.")
    parser.add_argument("--file", type=Path, help="ledger file (default: $DECISION_LEDGER or ~/.decision-ledger/decisions.jsonl)")
    commands = parser.add_subparsers(dest="command", required=True)

    new = commands.add_parser("add", help="log a decision")
    new.add_argument("--title", required=True, type=parse_text)
    new.add_argument("--choice", required=True, type=parse_text)
    new.add_argument("--prediction", required=True, type=parse_text, help="a yes/no statement about the result")
    new.add_argument("--confidence", required=True, type=parse_confidence, help="1 to 99")
    new.add_argument("--review", required=True, type=parse_date, help="YYYY-MM-DD")
    new.add_argument("--flip", default="", help="what would change the choice")

    fix = commands.add_parser("edit", help="correct an open decision before its review date")
    fix.add_argument("id", type=int)
    for field in ("title", "choice", "prediction", "flip"):
        fix.add_argument(f"--{field}", type=parse_text)
    fix.add_argument("--confidence", type=parse_confidence)
    fix.add_argument("--review", type=parse_date)

    remind = commands.add_parser("remind", help="write a calendar file for the review date")
    remind.add_argument("id", type=int)
    remind.add_argument("--out", type=Path, help="default: review-ID.ics")

    view = commands.add_parser("page", help="write an HTML page with your decisions and score")
    view.add_argument("--out", type=Path, default=Path("decision-ledger.html"))

    commands.add_parser("list", help="show every decision")
    commands.add_parser("due", help="show open decisions whose review date has come")

    end = commands.add_parser("close", help="record what happened")
    end.add_argument("id", type=int)
    end.add_argument("--outcome", required=True, choices=["yes", "no", "void"])
    end.add_argument("--note", default="")

    commands.add_parser("stats", help="score closed predictions")
    return parser


def main(argv=None, today=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    today = today or date.today()
    path = (args.file or Path(os.environ.get("DECISION_LEDGER") or DEFAULT_FILE)).expanduser()
    try:
        entries = load(path)
        if args.command == "add":
            entry = add(entries, args, today)
            save(path, entries)
            print(f"Saved to {path}\n{describe(entry)}")
        elif args.command in ("close", "edit"):
            entry = (close if args.command == "close" else edit)(entries, args, today)
            save(path, entries)
            print(describe(entry))
        elif args.command == "remind":
            out = args.out or Path(f"review-{args.id}.ics")
            out.write_bytes(calendar(find_open(entries, args.id)).encode("utf-8"))
            print(f"Saved {out}. Open it to add the reminder to your calendar.")
        elif args.command == "page":
            args.out.write_text(page(entries), encoding="utf-8")
            print(f"Saved {args.out}")
        elif args.command == "stats":
            print(report(score(entries)))
        else:
            if args.command == "due":
                entries = [e for e in entries if e["outcome"] is None and e["review"] <= today.isoformat()]
            print("\n\n".join(map(describe, entries)) or "Nothing to show.")
    except (LedgerError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
