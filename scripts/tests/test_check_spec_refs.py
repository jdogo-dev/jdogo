"""Tests for the spec checker, which lives in the jdogo-spec submodule (spec/scripts/check_spec_refs.py)."""
import os
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC_DIR = os.path.join(REPO_ROOT, "spec")
SCRIPT_PATH = os.path.join(SPEC_DIR, "scripts", "check_spec_refs.py")


def run(spec_text=None):
    args = [sys.executable, SCRIPT_PATH, "--root", REPO_ROOT]
    tmp = None
    if spec_text is not None:
        # Inside spec/, so [vector: fixtures/...] resolves as it does for the real spec
        tmp = tempfile.NamedTemporaryFile("w", suffix=".md", dir=SPEC_DIR, delete=False)
        tmp.write(spec_text)
        tmp.close()
        args += ["--spec", tmp.name]
    try:
        return subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True)
    finally:
        if tmp:
            os.remove(tmp.name)


class TestCheckSpecRefs(unittest.TestCase):

    def test_canonical_spec_passes_with_its_tests(self):
        res = run()
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("OK", res.stdout)
        self.assertNotIn("not checked", res.stdout)

    def test_rule_without_citation_fails(self):
        res = run("1.1. Every decoder MUST do something.\n")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("1.1: no citation", res.stdout)

    def test_requirement_outside_a_rule_fails(self):
        res = run("# Bad\nEvery decoder MUST do something without a rule number.\n")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("outside a numbered rule", res.stdout)

    def test_nonexistent_vector_case_fails(self):
        res = run("1.1. Decoders MUST work. [vector: fixtures/value_vectors.json#non_existent_case_12345]\n")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("does not exist", res.stdout)

    def test_vector_not_tagged_with_the_rule_fails(self):
        res = run("9.9. Decoders MUST work. [vector: fixtures/value_vectors.json#comma]\n")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("not tagged with this rule", res.stdout)

    def test_missing_test_name_fails(self):
        res = run("1.1. Decoders MUST work. [test: sdk/python/tests/test_doc.py::test_no_such_thing]\n")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("has no test named", res.stdout)


if __name__ == "__main__":
    unittest.main()
