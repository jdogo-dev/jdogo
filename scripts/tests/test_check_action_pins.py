import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import check_action_pins as pins  # noqa: E402

SHA = "11bd71901bbe5b1630ceea73d27597364c9af683"


def check(text):
    with tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False) as f:
        f.write(text)
    try:
        return list(pins.find_pins([f.name]))
    finally:
        os.remove(f.name)


class TestCheckActionPins(unittest.TestCase):

    def test_repository_workflows_are_pinned(self):
        self.assertEqual(pins.main(["--offline"]), 0)

    def test_pinned_with_tag_comment_passes(self):
        [(_, _, action, sha, tag, problem)] = check(f"      - uses: actions/checkout@{SHA} # v4.2.2\n")
        self.assertEqual((action, sha, tag, problem), ("actions/checkout", SHA, "v4.2.2", None))

    def test_tag_reference_fails(self):
        [row] = check("      - uses: actions/checkout@v4\n")
        self.assertIn("not pinned", row[5])

    def test_short_sha_fails(self):
        [row] = check("      - uses: actions/checkout@11bd719\n")
        self.assertIn("not pinned", row[5])

    def test_missing_tag_comment_fails(self):
        [row] = check(f"        uses: actions/checkout@{SHA}\n")
        self.assertIn("no '# vX.Y.Z'", row[5])

    def test_local_actions_are_skipped(self):
        self.assertEqual(check("      - uses: ./.github/actions/setup\n"), [])


if __name__ == "__main__":
    unittest.main()
