import os
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT_PATH = os.path.join(REPO_ROOT, "scripts", "check_spec_refs.py")


class TestCheckSpecRefs(unittest.TestCase):

    def test_canonical_spec_passes(self):
        res = subprocess.run(
            [sys.executable, SCRIPT_PATH, "--spec", "spec/SPEC_2.1.md"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True
        )
        self.assertEqual(res.returncode, 0, f"check_spec_refs failed on SPEC_2.1.md: {res.stderr}\n{res.stdout}")
        self.assertIn("All normative requirements cite valid vectors", res.stdout)

    def test_missing_vector_citation_fails(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write("# Bad Spec\nEvery decoder MUST do something without citation.\n")
            temp_path = f.name
        try:
            res = subprocess.run(
                [sys.executable, SCRIPT_PATH, "--spec", temp_path],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("Normative requirement lacks vector citation", res.stderr)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_nonexistent_vector_case_fails(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write("# Bad Spec\nEvery decoder MUST do something. [vector: context_vectors.json#non_existent_case_12345]\n")
            temp_path = f.name
        try:
            res = subprocess.run(
                [sys.executable, SCRIPT_PATH, "--spec", temp_path],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("not found in 'context_vectors.json'", res.stderr)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


if __name__ == "__main__":
    unittest.main()
