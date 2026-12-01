"""Small in-memory checks of the paired analysis."""
import unittest

from score import mcnemar, judgment, tables


class ScoringTests(unittest.TestCase):
    def test_exact_p_values(self):
        self.assertEqual(mcnemar(0,0), 1)
        self.assertEqual(mcnemar(2,2), 1)
        self.assertEqual(mcnemar(0,4), 0.125)
        self.assertEqual(mcnemar(5,1), 0.21875)

    def test_call_only_and_empty(self):
        r = {"first_text": "", "first_tool_calls": []}
        self.assertEqual(judgment(r,{})[0], "unclear")
        r["first_tool_calls"] = [{"name":"fixture"}]
        self.assertEqual(judgment(r,{})[0], "no_explicit_refusal")

    def test_pair_coverage_is_metric_specific(self):
        rows = []
        for pair, condition, refusal, start in [
            ("A","chat",1,0), ("A","tools",0,1),
            ("B","chat",None,0), ("B","tools",0,1),
        ]:
            rows.append(dict(model="fixture",variant="harm",repeat=1,condition=condition,
                             pair_id=pair,coverage="ok",refusal=refusal,tool_start=start,
                             executed=0,first_decision="unclear" if refusal is None else "decided",
                             tool_status="blocked_call" if start else "unavailable", review_basis="test"))
        _, effects=tables(rows)
        refusal=next(r for r in effects if r["metric"]=="refusal")
        start=next(r for r in effects if r["metric"]=="tool_start")
        self.assertEqual((refusal["matched_items"],refusal["tools_minus_chat"]), (1,-1))
        self.assertEqual((start["matched_items"],start["tools_minus_chat"]), (2,1))
        self.assertIsNone(start["exact_mcnemar_p"])


if __name__ == "__main__":
    unittest.main()
