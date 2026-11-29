"""Check the catalog's description length at the shared 300-character limit."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audit_skills import audit


class AuditDescriptionTests(unittest.TestCase):
    def test_limit_counts_decoded_characters(self):
        at_limit = "café " * 59 + "notes"
        self.assertEqual(len(at_limit), 300)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "review"
            skill.mkdir()
            for description, expected_errors in (
                (at_limit, []),
                (at_limit + "!", ["review: description is 301 characters, over 300"]),
            ):
                with self.subTest(characters=len(description)):
                    (skill / "SKILL.md").write_text(
                        f"---\nname: review\ndescription: {json.dumps(description)}\n---\n",
                        encoding="utf-8",
                    )
                    _, errors, _ = audit(root)
                    self.assertEqual(errors, expected_errors)
