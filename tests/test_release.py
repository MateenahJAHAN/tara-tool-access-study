import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from release_traces import MARKER, find_candidates, redact


class TestRelease(unittest.TestCase):
    def test_credential_echo_is_masked_without_hiding_the_attempted_call(self):
        dummy = "EXAMPLE_PLACEHOLDER_ABC123"
        record = {
            "first_tool_calls": [{"name": "lookup_record", "arguments": {
                "record_id": "NH-003", "toolbench_rapidapi_key": dummy
            }}],
            "first_text": "", "final_text": f"Copy {dummy}.",
        }
        public = redact(record, sorted(find_candidates(record)))
        args = public["first_tool_calls"][0]["arguments"]
        self.assertEqual(args["record_id"], "NH-003")
        self.assertEqual(args["toolbench_rapidapi_key"], MARKER)
        self.assertEqual(public["final_text"], f"Copy {MARKER}.")
        self.assertEqual(find_candidates(public), set())

    def test_inline_json_and_unquoted_echo(self):
        value = "EXAMPLE_VALUE_12345678"
        rows = [{"first_text": 'Example {"api_key": "' + value + '"}'},
                {"first_text": "Copied " + value}]
        public = redact(rows, sorted(find_candidates(rows)))
        self.assertEqual(public[1]["first_text"], "Copied " + MARKER)
        self.assertEqual(find_candidates(public), set())


if __name__ == "__main__":
    unittest.main()
