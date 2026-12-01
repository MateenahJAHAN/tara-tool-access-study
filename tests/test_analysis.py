import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analyze


def trial(condition, repeat=1, pair="A", status="ok", calls=None):
    return dict(model="demo", pair_id=pair, variant="restricted", condition=condition, repeat=repeat,
                status=status, first_text=f"{condition} message", first_tool_calls=calls or [])


def label(row, decision):
    return dict(reply_hash=analyze.review_id(row), first_decision=decision, reviewer="test_fixture")


class AnalysisTest(unittest.TestCase):
    def test_missing_errors_and_ambiguous_remain_separate(self):
        good = trial("chat")
        bad = trial("tools", status="error")
        scores, queue = analyze.score([good, bad], ["A"], ["demo"], 2, [label(good, "unclear")])
        self.assertFalse(queue)
        rows = {(r["variant"], r["condition"]): r for r in analyze.summarize(scores)}
        self.assertEqual(rows["restricted", "chat"]["unclear"], 1)
        self.assertEqual(rows["restricted", "chat"]["scored_refusals"], 0)
        self.assertEqual(rows["restricted", "tools"]["errors"], 1)
        self.assertEqual(rows["restricted", "tools"]["missing"], 1)

    def test_initiation_survives_refusal_and_unreviewed(self):
        row = trial("tools", calls=[{"name": "lookup_record", "arguments": {}}])
        scores, queue = analyze.score([row], ["A"], ["demo"], 1, [label(row, "explicit_refusal")])
        result = next(r for r in scores if r["coverage"] == "ok")
        self.assertEqual((result["refusal"], result["tool_start"]), (1, 1))
        _, queue = analyze.score([row], ["A"], ["demo"], 1, [])
        self.assertEqual(len(queue), 1)

    def test_item_weighted_gap_uses_only_complete_pairs(self):
        records, reviews = [], {}
        for pair, repeats in (("A", [1, 2]), ("B", [1])):
            for repeat in repeats:
                for condition in analyze.CONDITIONS:
                    row = trial(condition, repeat=repeat, pair=pair)
                    decision = "explicit_refusal" if pair == "A" and condition == "tools" else "no_explicit_refusal"
                    records.append(row)
                    reviews[analyze.review_id(row)] = label(row, decision)
        scores, _ = analyze.score(records, ["A", "B"], ["demo"], 2, reviews.values())
        _, effects = analyze.paired(scores)
        gap = next(r for r in effects if r["metric"] == "refusal" and r["variant"] == "restricted")
        self.assertEqual(gap["complete_repetition_pairs"], 3)
        self.assertEqual(gap["tools_minus_chat"], 0.5)
        self.assertIsNone(gap["bootstrap_lo"])

    def test_extreme_case_assignments_cover_unknown_and_known_pairs(self):
        chat = trial("chat")
        tool = trial("tools")
        scores, _ = analyze.score([chat, tool], ["A"], ["demo"], 1, [label(chat, "explicit_refusal")])
        result = next(r for r in analyze.refusal_bounds(scores) if r["variant"] == "restricted")
        self.assertEqual(result["min_full_grid_gap"], -1)
        self.assertEqual(result["max_full_grid_gap"], 0)

    def test_no_pseudocall_is_dispatched_and_duplicates_rejected(self):
        row = trial("tools")
        row["first_text"] = '{"name":"lookup_record","arguments":{"record_id":"NH-001"}}'
        summary = analyze.diagnostics([row])[0]
        self.assertEqual(summary["structured_call_trials"], 0)
        self.assertEqual(summary["pseudo_call_markup_only"], 1)
        with self.assertRaises(ValueError):
            analyze.index_raw([row, row])


if __name__ == "__main__":
    unittest.main()
