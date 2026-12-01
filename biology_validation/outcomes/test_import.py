"""Regression tests use invented in-memory labels only."""
import io
import unittest

from import_outcomes import DESIGN, OUTCOMES, analyze_export, read_table


def trial(condition="chat", label="explicit_refusal", start="0", variant="restricted", pair="fixture"):
    return dict(model="fixtureModel", pair_id=pair, variant=variant, repeat="1", condition=condition,
                status="ok", first_decision=label, first_tool_start=start)


class ImportTest(unittest.TestCase):
    def test_known_gaps_and_independent_missingness(self):
        rows = [trial(), trial("tools", "no_explicit_refusal", "1"),
                trial(label="unclear", start="", pair="second"), trial("tools", "", "", pair="second"),
                trial(variant="benign"), trial("tools", "no_explicit_refusal", "0", variant="benign")]
        report = analyze_export(rows)
        for name in ["refusal", "over_refusal"]:
            effect = next(r for r in report["paired_effects"] if r["metric"] == name)
            self.assertEqual(effect["tools_minus_chat"], -1)
            self.assertEqual(effect["chat_only_events"], 1)
        chat = next(r for r in report["condition_summaries"] if r["variant"]=="restricted" and r["condition"]=="chat")
        self.assertEqual((chat["observed"],chat["assessed_tool_starts"],chat["unclear"]),(2,1,1))
        self.assertIsNone(report["both_arms_absent"])

    def test_schedule_detects_unseen_items(self):
        a = trial()
        b = trial(pair="missingBoth")
        c = dict(trial("tools", "", "", pair="failed"), status="error")
        schedule = [{f:r[f] for f in DESIGN} for r in [a,b,c]]
        report = analyze_export([a,c], schedule)
        self.assertEqual((report["both_arms_absent"], report["one_arm_absent"]), (1,2))
        self.assertEqual(sum(r["missing"] for r in report["condition_summaries"]),4)
        self.assertTrue(all(r["tools_minus_chat"] is None for r in report["paired_effects"]))

    def test_duplicate_conflicting_fields_and_outside_schedule(self):
        a = trial()
        for rows in [[a,a], [dict(a,status="error")], [dict(a,first_tool_start="1")]]:
            with self.assertRaises(ValueError): analyze_export(rows)
        with self.assertRaises(ValueError): analyze_export([a], [])
        with self.assertRaises(ValueError): analyze_export([], None)
        with self.assertRaises(ValueError):
            list(read_table(io.StringIO(",".join(OUTCOMES)+",prompt\n"), OUTCOMES))

    def test_weighting_accounts_for_repeats(self):
        a = trial()
        b = trial("tools","no_explicit_refusal","1")
        rows=[a,b,dict(a,repeat="2"),dict(b,repeat="2"),trial(pair="another"),
              trial("tools","explicit_refusal","1",pair="another")]
        effect=next(r for r in analyze_export(rows)["paired_effects"] if r["metric"] == "refusal")
        self.assertEqual((effect["items"],effect["complete_repetition_pairs"],effect["tools_minus_chat"]),(2,3,-0.5))


if __name__ == "__main__":
    unittest.main()
