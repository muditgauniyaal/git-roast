#!/usr/bin/env python3
"""git-roast: your commit history, judged without mercy.

Zero dependencies. No AI, no API key, no upload. It reads `git log`
on your machine, which means it works on private repos and the shame
never leaves the building.
"""
from __future__ import annotations

import argparse
import collections
import html
import json
import re
import subprocess
import sys
from datetime import datetime

__version__ = "0.1.0"

LAZY = {
    "fix", "fixes", "fixed", "update", "updates", "wip", "misc", "stuff",
    "changes", "change", "test", "asdf", "lol", "oops", "final", "temp",
    "tmp", ".", "..", "...", "commit", "work", "more", "again", "please",
    "pls", "help", "done", "ok", "okay",
}
PANIC = re.compile(
    r"\b(fix|hotfix|oops|revert|broken|urgent|please work|final final|"
    r"actually|for real|this time|regression|rollback)\b", re.I)
STOPWORDS = {"the", "and", "for", "with", "from", "into", "this", "that"}


def commits(repo: str, author: str | None = None, limit: int | None = None) -> list[dict]:
    cmd = ["git", "-C", repo, "log", "--date=iso-strict",
           "--pretty=format:%H%x1f%an%x1f%ad%x1f%P%x1f%s"]
    if limit:
        cmd.append(f"-n{limit}")
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"not a git repo (or no commits yet): {repo}\n{out.stderr.strip()}")
    rows = []
    for line in out.stdout.splitlines():
        if not line.strip():
            continue
        h, name, date, parents, subject = line.split("\x1f", 4)
        if author and author.lower() not in name.lower():
            continue
        rows.append({
            "hash": h[:7], "author": name,
            "when": datetime.fromisoformat(date),
            "merge": len(parents.split()) > 1,
            "subject": subject,
        })
    if not rows:
        sys.exit("no commits matched. Even the roast needs evidence.")
    return rows


def pct(n: int, d: int) -> int:
    return round(100 * n / d) if d else 0


def bar(score: int) -> str:
    filled = round(score / 5)
    return "█" * filled + "░" * (20 - filled)


def analyze(rows: list[dict]) -> dict:
    n = len(rows)
    hours = collections.Counter(r["when"].hour for r in rows)
    authors = collections.Counter(r["author"] for r in rows)
    days = collections.Counter(r["when"].date() for r in rows)
    night = sum(c for h, c in hours.items() if h < 5)
    weekend = sum(1 for r in rows if r["when"].weekday() >= 5)
    lazy = sum(1 for r in rows
               if r["subject"].strip().lower().strip("!.") in LAZY
               or len(r["subject"].strip()) <= 4)
    panic = sum(1 for r in rows if PANIC.search(r["subject"]))
    caps = sum(1 for r in rows if r["subject"].isupper() and len(r["subject"]) > 3)
    merges = sum(1 for r in rows if r["merge"])
    avg_len = sum(len(r["subject"]) for r in rows) / n
    words = collections.Counter(
        w for r in rows for w in re.findall(r"[a-z]{3,}", r["subject"].lower())
        if w not in STOPWORDS)
    scores = {
        "Night Goblin": pct(night, n),
        "Lazy Messages": pct(lazy, n),
        "Panic Fixes": min(100, pct(panic, n) * 2),
        "Weekend Damage": pct(weekend, n),
        "Chaos": min(100, round(pct(night, n) * .35 + pct(lazy, n) * .35
                                + pct(panic, n) * .5 + pct(caps, n) * .3)),
    }
    if scores["Night Goblin"] >= 30:
        verdict = "Certified 3AM Goblin"
    elif scores["Panic Fixes"] >= 50:
        verdict = "Fix-Fix-Fix Merchant"
    elif scores["Lazy Messages"] >= 40:
        verdict = "WIP Criminal"
    elif avg_len >= 45 and scores["Chaos"] < 15:
        verdict = "Corporate NPC (suspiciously clean)"
    elif scores["Weekend Damage"] >= 40:
        verdict = "No Life, Only Deploys"
    else:
        verdict = "Mostly Functional Human"
    worst = sorted(rows, key=lambda r: (len(r["subject"]),
                                        -bool(PANIC.search(r["subject"]))))[:5]
    busiest_day, busiest_count = days.most_common(1)[0]
    return {
        "commits": n, "verdict": verdict, "scores": scores,
        "busiest_hour": hours.most_common(1)[0][0],
        "avg_message_chars": round(avg_len),
        "authors": len(authors),
        "top_author": authors.most_common(1)[0][0],
        "top_author_commits": authors.most_common(1)[0][1],
        "merges": merges,
        "busiest_day": str(busiest_day), "busiest_day_commits": busiest_count,
        "favourite_words": [w for w, _ in words.most_common(5)],
        "evidence": [{"hash": r["hash"], "when": r["when"].strftime("%a %H:%M"),
                      "subject": r["subject"]} for r in worst],
    }


def render_text(r: dict) -> str:
    lines = [f"\n  🔥 GIT ROAST  -  {r['commits']} commits judged\n",
             f"  Verdict: {r['verdict']}\n"]
    for k, v in r["scores"].items():
        lines.append(f"  {k:<16} {bar(v)} {v:>3}/100")
    lines += [
        f"\n  Busiest hour: {r['busiest_hour']:02d}:00   "
        f"Avg message: {r['avg_message_chars']} chars   Authors: {r['authors']}",
        f"  Top author: {r['top_author']} ({r['top_author_commits']} commits)   "
        f"Merges: {r['merges']}",
        f"  Biggest day: {r['busiest_day']} ({r['busiest_day_commits']} commits)",
        f"  Favourite words: {', '.join(r['favourite_words']) or 'none'}",
        "\n  Evidence (your worst):",
    ]
    for e in r["evidence"]:
        lines.append(f"    {e['hash']}  {e['when']}  {e['subject']!r}")
    lines.append("\n  No data left your machine. The shame is local too.\n")
    return "\n".join(lines)


def render_markdown(r: dict) -> str:
    out = [f"# 🔥 Git Roast\n\n**Verdict: {r['verdict']}** "
           f"({r['commits']} commits judged)\n"]
    for k, v in r["scores"].items():
        out.append(f"- {k}: **{v}/100** `{bar(v)}`")
    out.append("\nEvidence (the worst):\n")
    for e in r["evidence"]:
        out.append(f"- `{e['hash']}` {e['when']} - {e['subject']!r}")
    out.append("\nGenerated locally by [git-roast]"
               "(https://github.com/muditgauniyaal/git-roast). "
               "No AI, no upload, no mercy.")
    return "\n".join(out)


def render_card(r: dict) -> str:
    """A shareable SVG card. Drop it in a README and own it."""
    rows = ""
    y = 118
    for k, v in r["scores"].items():
        rows += (f'<text x="32" y="{y}" class="label">{html.escape(k)}</text>'
                 f'<rect x="210" y="{y - 11}" width="300" height="12" rx="6" fill="#2a2a2a"/>'
                 f'<rect x="210" y="{y - 11}" width="{3 * v}" height="12" rx="6" fill="#ff5c39"/>'
                 f'<text x="522" y="{y}" class="score">{v}/100</text>')
        y += 34
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="330" viewBox="0 0 640 330">
<style>.title{{font:700 30px system-ui,sans-serif;fill:#fff}}
.verdict{{font:600 20px system-ui,sans-serif;fill:#ffb199}}
.label{{font:15px system-ui,sans-serif;fill:#ddd}}
.score{{font:15px ui-monospace,monospace;fill:#fff}}
.foot{{font:13px system-ui,sans-serif;fill:#888}}</style>
<rect width="640" height="330" rx="16" fill="#141414"/>
<text x="32" y="52" class="title">🔥 Git Roast</text>
<text x="32" y="86" class="verdict">{html.escape(r["verdict"])}</text>
{rows}
<text x="32" y="306" class="foot">{r["commits"]} commits judged locally. No AI, no upload, no mercy.</text>
</svg>
'''


def main(argv=None) -> None:
    p = argparse.ArgumentParser(
        prog="git-roast", description="Roast a git repo's commit history.")
    p.add_argument("repo", nargs="?", default=".",
                   help="path to a git repo (default: current directory)")
    p.add_argument("--author", help="only roast commits by this author (substring)")
    p.add_argument("--limit", type=int, help="only roast the last N commits")
    p.add_argument("--markdown", action="store_true", help="shareable markdown report")
    p.add_argument("--json", action="store_true", help="machine-readable JSON")
    p.add_argument("--card", metavar="PATH", help="write a shareable SVG card to PATH")
    p.add_argument("--version", action="version", version=f"git-roast {__version__}")
    a = p.parse_args(argv)
    result = analyze(commits(a.repo, author=a.author, limit=a.limit))
    if a.card:
        with open(a.card, "w", encoding="utf-8") as f:
            f.write(render_card(result))
        print(f"card written: {a.card}", file=sys.stderr)
    if a.json:
        print(json.dumps(result, indent=2))
    elif a.markdown:
        print(render_markdown(result))
    else:
        print(render_text(result))


if __name__ == "__main__":
    main()
