"""Check the two personal wrappers and their links into the skill catalog."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prune-agent-text/scripts"))
from inventory_agent_text import parse_frontmatter

CPO = ROOT / "chief-of-product"
ENGINEERING = ROOT / "me-engineering"


def read(path):
    return path.read_text(encoding="utf-8")


class SkillRoutes(unittest.TestCase):
    def test_entry_points(self):
        for folder in (CPO, ENGINEERING):
            with self.subTest(folder=folder.name):
                fields = parse_frontmatter(read(folder / "SKILL.md"))
                self.assertEqual(fields["name"], folder.name)
                self.assertTrue(fields["description"].strip())
                self.assertEqual(fields.get("disable-model-invocation", "false"),
                                 "true" if folder == ENGINEERING else "false")

    def test_commands(self):
        router = read(ENGINEERING / "SKILL.md")
        hint = parse_frontmatter(router)["argument-hint"]
        commands = re.match(r"\[([^]]+)\]", hint).group(1).split("|")
        rows = re.findall(r"^\| `([\w-]+)[^\n]*?\((reference/[^)]+\.md)\)", router, re.M)
        self.assertCountEqual(rows, [(name, f"reference/{name}.md") for name in commands])
        self.assertEqual(len(commands), len(set(commands)))

    def test_mandate(self):
        template = read(CPO / "MANDATE.md").split("<mandate-template>")[1]
        self.assertIn("</mandate-template>", template)
        self.assertEqual(re.findall(r"^## (.+)$", template, re.M),
                         ["Decide by", "Reserved for the owner", "Standing facts"])
        self.assertIn("### Product intake and prioritization\n", template)

    def test_local_links(self):
        for folder in (CPO, ENGINEERING):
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
                            slugs = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                     for h in headings]
                            self.assertIn(section, slugs)
