import json
import tempfile
import unittest
from pathlib import Path

import library

FACT = {"text": "Built it.", "skills": ["C++"], "part": "mine", "tracks": ["ai"], "visibility": "public", "evidence": [], "checked": ""}
ENTRY = {"kind": "project", "name": "Game", "role": "Designer", "date": "2026", "visibility": "public",
         "repo": "secret/repo", "notes": "secret note", "facts": {"open": FACT, "hidden": {**FACT, "text": "secret fact", "visibility": "private"}}}


class Library(unittest.TestCase):
    def test_export_leaves_private_data_out(self):
        text = json.dumps(library.public({"game": ENTRY, "other": {**ENTRY, "name": "secret game", "visibility": "private"}}))
        self.assertIn("Built it.", text)
        self.assertNotIn("secret", text)

    def test_job_without_public_facts_keeps_only_its_header(self):
        job = {**ENTRY, "kind": "job", "facts": {"hidden": ENTRY["facts"]["hidden"]}}
        self.assertEqual(library.public({"job": job}), {"job": {"name": "Game", "role": "Designer", "date": "2026", "bullets": {}}})
        self.assertEqual(library.public({"game": {**job, "kind": "project"}}), {})

    def test_problems_are_found(self):
        self.assertEqual(library.problems({"game": ENTRY}), [])
        for change in ({"visibility": "maybe"}, {"part": "alone"}, {"tracks": ["art"]}, {"checked": "2026-12-25"}, {"text": "**odd"}):
            with self.subTest(change):
                self.assertEqual(len(library.problems({"game": {**ENTRY, "facts": {"open": {**FACT, **change}}}})), 1)

    def test_contact_details_are_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.md").write_text("Call 555-555-0100")
            Path(tmp, "b.md").write_text("Nothing here, 402 steps")
            self.assertEqual(len(library.contact_problems(Path(tmp))), 1)


if __name__ == "__main__":
    unittest.main()
