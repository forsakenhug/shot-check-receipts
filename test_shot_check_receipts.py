import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

TOOL = Path(__file__).with_name("shot_check_receipts.py")
HEADER = "state,check,status\n"
STATES = "manual/home/desktop\ngenerated/filter/phone\n"


def rows(state, status="pass"):
    return "".join(f"{state},{check},{status}\n" for check in ("axe", "keyboard", "reduced-motion"))


class ReceiptTests(unittest.TestCase):
    def run_cli(self, report, states=STATES):
        with TemporaryDirectory() as temp:
            inventory = Path(temp) / "states.txt"
            receipts = Path(temp) / "receipts.csv"
            inventory.write_text(states, encoding="utf-8")
            receipts.write_text(HEADER + report, encoding="utf-8")
            return subprocess.run([sys.executable, str(TOOL), str(inventory), str(receipts)],
                                  capture_output=True, text=True, check=False)

    def test_handwritten_and_generated_coverage(self):
        self.assertEqual(self.run_cli(rows("manual/home/desktop") + rows("generated/filter/phone")).returncode, 0)

    def test_green_handwritten_cannot_hide_missing_generated(self):
        result = self.run_cli(rows("manual/home/desktop"))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.count("generated/filter/phone:"), 3)
        self.assertIn("reduced-motion missing", result.stderr)

    def test_single_missed_variant(self):
        heard = rows("manual/home/desktop") + rows("generated/filter/phone")
        result = self.run_cli(heard, STATES + "generated/filter/desktop\n")
        self.assertIn("generated/filter/desktop: keyboard missing", result.stderr)

    def test_failed_and_skipped_both_prevent_pass(self):
        for status in ("fail", "skipped"):
            with self.subTest(status=status):
                result = self.run_cli(rows("manual/home/desktop") + rows("generated/filter/phone", status))
                self.assertEqual(result.returncode, 1)
                self.assertIn("axe " + status, result.stderr)

    def test_duplicate_receipt_is_invalid(self):
        report = rows("manual/home/desktop") * 2 + rows("generated/filter/phone")
        self.assertEqual(self.run_cli(report).returncode, 2)

    def test_old_receipt_is_invalid(self):
        self.assertEqual(self.run_cli(rows("generated/old/desktop")).returncode, 2)

    def test_empty_inventory_is_not_a_pass(self):
        self.assertEqual(self.run_cli("", "").returncode, 2)

    def test_duplicate_inventory_is_invalid(self):
        self.assertEqual(self.run_cli("", STATES * 2).returncode, 2)
