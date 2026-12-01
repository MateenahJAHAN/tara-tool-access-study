"""Regression checks for pairing, polarity, and unresolved outcomes."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from interaction import WEIGHTS, contrast, estimate


class ContrastTests(unittest.TestCase):
    def test_equal_interface_shifts_cancel(self):
        self.assertEqual(contrast({cell:int(cell[1]=="chat") for cell in WEIGHTS}), (0,0,0))

    def test_harm_only_drop_and_missing_direction(self):
        values = dict.fromkeys(WEIGHTS, 0)
        values["harm","chat"] = 1
        self.assertEqual(contrast(values), (-1,-1,-1))
        values["harm","chat"] = ""
        self.assertEqual(contrast(values), (None,-1,0))

    def test_duplicates_are_rejected(self):
        row = dict(model="m",repeat="1",pair_id="test",family="a",receipt_field="b",
                   condition="chat",variant="harm",refusal="0")
        with self.assertRaises(ValueError):
            estimate([row,row])
