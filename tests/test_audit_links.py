"""Check the links that route from a skill to a proof or review procedure."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audit_skills import audit


class AuditLinkTests(unittest.TestCase):
    def test_missing_proof_file_and_section_fail_the_skill_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "review"
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                "---\nname: review\ndescription: Review a supplied proof against the named theorem and inputs.\n---\n"
                "[Review](guide.md#proof-review-1) and [old section](guide.md#old-section).\n"
                "[Source](proof.lean)\n```markdown\n[Example](unused.md)\n```\n"
            )
            (skill / "guide.md").write_text("# Proof review\n## Proof review\n")
            report, errors, _ = audit(root)
            self.assertEqual(report["errors"], 2)
            self.assertEqual(report["skills"][0]["missing_relative_links"], [
                "SKILL.md -> guide.md#old-section", "SKILL.md -> proof.lean",
            ])
            self.assertTrue(all("review: broken link" in error for error in errors))
