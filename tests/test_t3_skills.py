"""Check the T3 orchestration skills, links, anchors, and model-agnostic routing policy."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prune-agent-text/scripts"))
from inventory_agent_text import parse_frontmatter

T3_SKILLS = (
    ROOT / "t3-orchestration",
    ROOT / "t3-orchestrator-mode",
    ROOT / "t3-new",
)
ROUTING_POLICY = ROOT / "t3-orchestration/reference/routing-policy.md"
HARDCODED_MODELS = re.compile(
    r"\b(neon|carbon|hydrogen|astra|sol|luna|fable|opus|sonnet|haiku)\b",
    re.I,
)


def read(path):
    return path.read_text(encoding="utf-8")


class T3Skills(unittest.TestCase):
    def test_entry_points(self):
        for folder in T3_SKILLS:
            with self.subTest(folder=folder.name):
                fields = parse_frontmatter(read(folder / "SKILL.md"))
                self.assertEqual(fields["name"], folder.name)
                self.assertTrue(fields["description"].strip())

    def test_local_links_and_anchors(self):
        for folder in T3_SKILLS:
            for page in folder.rglob("*.md"):
                for link in re.findall(r"\]\(([^)\s]+)\)", read(page)):
                    if "://" in link:
                        continue
                    with self.subTest(source=page.relative_to(ROOT), link=link):
                        path, _, section = link.partition("#")
                        target = (page.parent / path).resolve() if path else page
                        target.relative_to(ROOT)
                        self.assertTrue(target.is_file(), str(target))
                        if section:
                            headings = re.findall(r"^#+ (.+)$", read(target), re.M)
                            slugs = [
                                re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                for h in headings
                            ]
                            self.assertIn(section, slugs)

    def test_routing_policy_has_no_hardcoded_models(self):
        matches = HARDCODED_MODELS.findall(read(ROUTING_POLICY))
        self.assertEqual(matches, [], f"Found hardcoded model names: {matches}")
