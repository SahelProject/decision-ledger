import contextlib
import io
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ledger  # noqa: E402

START = date(2027, 1, 1)
LATER = date(2027, 3, 15)


class LedgerTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "sub" / "decisions.jsonl"

    def run_cli(self, *argv, today=START):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ledger.main(["--file", str(self.path), *argv], today=today)
        return code, out.getvalue() + err.getvalue()

    def add(self, confidence="70", review="2027-03-15", title="Test"):
        return self.run_cli("add", "--title", title, "--choice", "A", "--prediction", "It works",
                            "--confidence", confidence, "--review", review)

    def test_add_and_list_keep_arabic_and_spanish(self):
        self.assertEqual(self.add(title="قرار / decisión")[0], 0)
        self.assertIn("قرار / decisión", self.run_cli("list")[1])
        self.assertIn("قرار", self.path.read_text(encoding="utf-8"))

    def test_due_only_shows_open_entries_on_or_after_review(self):
        self.add()
        self.assertIn("Nothing to show", self.run_cli("due")[1])
        self.assertIn("#1", self.run_cli("due", today=LATER)[1])
        self.run_cli("close", "1", "--outcome", "yes", today=LATER)
        self.assertIn("Nothing to show", self.run_cli("due", today=LATER)[1])

    def test_past_review_date_is_refused_and_nothing_is_saved(self):
        code, text = self.add(review="2026-12-31")
        self.assertEqual(code, 1)
        self.assertIn("future", text)
        self.assertFalse(self.path.exists())

    def test_confidence_limits(self):
        for bad in ("0", "100", "abc"):
            with self.assertRaises(SystemExit):
                self.add(confidence=bad)
        self.assertEqual(self.add(confidence="65%")[0], 0)

    def test_closed_entry_cannot_be_rewritten(self):
        self.add()
        self.run_cli("close", "1", "--outcome", "no")
        self.assertEqual(self.run_cli("close", "1", "--outcome", "yes")[0], 1)
        self.assertEqual(self.run_cli("close", "9", "--outcome", "yes")[0], 1)

    def test_score(self):
        entries = [{"confidence": 80, "outcome": "yes"}, {"confidence": 60, "outcome": "no"},
                   {"confidence": 90, "outcome": "void"}, {"confidence": 90, "outcome": None}]
        result = ledger.score(entries)
        self.assertEqual(result["count"], 2)
        self.assertAlmostEqual(result["brier"], (0.04 + 0.36) / 2)
        self.assertEqual(result["bands"], [(60, 79, 1, 0, 0.6), (80, 99, 1, 1, 0.8)])
        self.assertIsNone(ledger.score([]))

    def test_edit_keeps_old_values(self):
        self.add()
        self.assertEqual(self.run_cli("edit", "1", "--confidence", "60")[0], 0)
        entry = ledger.load(self.path)[0]
        self.assertEqual(entry["confidence"], 60)
        self.assertEqual(entry["history"][0]["old"], {"confidence": 70})
        self.assertEqual(self.run_cli("edit", "1")[0], 1)

    def test_edit_is_refused_once_the_result_may_be_known(self):
        self.add()
        self.assertEqual(self.run_cli("edit", "1", "--confidence", "5", today=LATER)[0], 1)
        self.run_cli("close", "1", "--outcome", "no")
        self.assertEqual(self.run_cli("edit", "1", "--confidence", "5")[0], 1)

    def test_calendar_file(self):
        self.add(title="قرار, " * 20)
        out = self.path.parent / "r.ics"
        self.assertEqual(self.run_cli("remind", "1", "--out", str(out))[0], 0)
        raw = out.read_bytes()
        self.assertTrue(all(len(line) <= 75 for line in raw.split(b"\r\n")))
        text = raw.decode("utf-8").replace("\r\n ", "")
        self.assertIn("DTSTART;VALUE=DATE:20270315\r\nDTEND;VALUE=DATE:20270316", text)
        self.assertIn("قرار\\, قرار", text)

    def test_page_escapes_user_text(self):
        self.add(title="<script>x</script> @CHART@")
        out = self.path.parent / "p.html"
        self.run_cli("page", "--out", str(out))
        self.assertIn("No closed predictions", out.read_text(encoding="utf-8"))
        self.run_cli("close", "1", "--outcome", "yes")
        self.run_cli("page", "--out", str(out))
        text = out.read_text(encoding="utf-8")
        self.assertNotIn("<script>", text)
        self.assertIn("&lt;script&gt;x&lt;/script&gt; @CHART@", text)
        self.assertIn("1 of 1", text)

    def test_damaged_file_is_reported_and_left_alone(self):
        self.add()
        self.path.write_text("not json\n", encoding="utf-8")
        code, text = self.add()
        self.assertEqual(code, 1)
        self.assertIn("line 1", text)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "not json\n")


if __name__ == "__main__":
    unittest.main()
