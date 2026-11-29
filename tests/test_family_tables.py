"""The routers' family tables are generated from the registry and cannot drift."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from family_tables import ROUTERS, first_sentence, outputs, registry, similar_pairs


class FamilyTableTests(unittest.TestCase):
    def test_generated_files_match_the_registry(self):
        stale = [str(path.relative_to(ROOT)) for path, text in outputs(ROOT).items()
                 if not path.exists() or path.read_text(encoding="utf-8") != text]
        self.assertEqual(stale, [], "run python3 tools/family_tables.py")

    def test_every_specialist_skill_is_in_its_router_table(self):
        skills = registry(ROOT)
        for domain, router in ROUTERS.items():
            table = (ROOT / "skills" / router / "references/skill-family.md").read_text()
            expected = sorted(s["skill_id"] for s in skills if s["domain"] == domain and s["skill_id"] != router)
            links = [line.split(" | ", 1)[0].removeprefix("| ") for line in table.splitlines()
                     if line.startswith("| [")]
            self.assertEqual(links, [f"[{skill}](../../{skill}/SKILL.md)" for skill in expected])

    def test_similar_symmetric_and_public_key_names_are_told_apart(self):
        pairs = similar_pairs(registry(ROOT))
        self.assertIn(("security-model-and-claim-formalizer",
                       "public-key-security-model-and-claim-formalizer"), pairs)
        for router in ("symmetric-cryptanalysis-orchestrator", "public-key-cryptanalysis-orchestrator"):
            text = (ROOT / "skills" / router / "SKILL.md").read_text()
            for symmetric, public_key in pairs:
                self.assertIn(f"`{symmetric}` (symmetric) / `{public_key}` (public-key)", text)

    def test_scope_retains_the_whole_first_sentence(self):
        scope = ("Checks a formal claim against its specification, the hypotheses used "
                 "in its proof and the correspondence with the original problem.")
        self.assertEqual(first_sentence(scope + " Use for review."), scope)


if __name__ == "__main__":
    unittest.main()
