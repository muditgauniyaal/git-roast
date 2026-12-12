import os, pathlib, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import git_roast
from datetime import datetime

def row(subject, hour=14, weekday_offset=0):
    # 2026-12-07 is a Monday
    return {"hash": "abc1234", "author": "Demo", "merge": False,
            "when": datetime(2026, 12, 7 + weekday_offset, hour), "subject": subject}

class Analyze(unittest.TestCase):
    def test_night_goblin(self):
        r = git_roast.analyze([row("fix", 3), row("wip", 2), row("oops", 4), row("real work here", 3)])
        self.assertEqual(r["verdict"], "Certified 3AM Goblin")
        self.assertEqual(r["scores"]["Night Goblin"], 100)

    def test_corporate_npc(self):
        rows = [row("Add a properly described feature with full context", 10) for _ in range(4)]
        r = git_roast.analyze(rows)
        self.assertIn("Corporate NPC", r["verdict"])
        self.assertEqual(r["scores"]["Chaos"], 0)

    def test_scores_bounded(self):
        r = git_roast.analyze([row("PLEASE WORK", 3), row("final final", 3)])
        self.assertTrue(all(0 <= v <= 100 for v in r["scores"].values()))

    def test_card_is_svg_and_escapes(self):
        r = git_roast.analyze([row("<script>fix</script>", 3)])
        card = git_roast.render_card(r)
        self.assertTrue(card.startswith("<svg"))
        self.assertNotIn("<script>", card)

class EndToEnd(unittest.TestCase):
    def test_real_repo(self):
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, "GIT_AUTHOR_DATE": "2026-12-07T03:00:00",
                   "GIT_COMMITTER_DATE": "2026-12-07T03:00:00"}
            subprocess.run(["git", "init", "-q", d], check=True)
            subprocess.run(["git", "-C", d, "config", "user.email", "d@example.com"], check=True)
            subprocess.run(["git", "-C", d, "config", "user.name", "Demo"], check=True)
            pathlib.Path(d, "f.txt").write_text("x")
            subprocess.run(["git", "-C", d, "add", "."], check=True, env=env)
            subprocess.run(["git", "-C", d, "commit", "-qm", "fix"], check=True, env=env)
            rows = git_roast.commits(d)
            self.assertEqual(len(rows), 1)
            self.assertEqual(git_roast.analyze(rows)["scores"]["Night Goblin"], 100)
            self.assertEqual(git_roast.commits(d, author="demo")[0]["subject"], "fix")

if __name__ == "__main__":
    unittest.main()
