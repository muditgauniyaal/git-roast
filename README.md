<p align="center"><img src="assets/logo.svg" alt="git-roast" width="720"></p>

**Your commit history, judged without mercy.**

Every other roast tool wants your GitHub profile, an AI API key, and an upload. This one reads `git log` on your own machine. No AI, no account, no network. It works on private repos, and the shame never leaves the building.

![Example roast card](examples/roast-card.svg)

## Run it

```bash
git clone https://github.com/muditgauniyaal/git-roast
cd git-roast
python3 git_roast.py /path/to/any/repo
```

Or install it properly:

```bash
pipx install git+https://github.com/muditgauniyaal/git-roast
git-roast .
```

Python 3.10+, zero dependencies. That is the whole install story.

## What you get

```text
  🔥 GIT ROAST  -  10 commits judged

  Verdict: Certified 3AM Goblin

  Night Goblin     ██████████████░░░░░░  70/100
  Lazy Messages    ██████████░░░░░░░░░░  50/100
  Panic Fixes      ████████████████████ 100/100
  Weekend Damage   ████░░░░░░░░░░░░░░░░  20/100
  Chaos            ███████████████░░░░░  75/100

  Busiest hour: 03:00   Avg message: 12 chars   Authors: 1
  Evidence (your worst):
    87dbcbb  Tue 03:12  'fix'
    327d84e  Wed 02:05  'wip'
    efdb30c  Mon 04:44  'oops'
```

Scores: **Night Goblin** (commits before 5am), **Lazy Messages** (`fix`, `wip`, `asdf`, anything 4 chars or less), **Panic Fixes** (`hotfix`, `revert`, `please work`, `final final`), **Weekend Damage**, and overall **Chaos**.

Verdicts include *Certified 3AM Goblin*, *Fix-Fix-Fix Merchant*, *WIP Criminal*, *No Life, Only Deploys*, *Corporate NPC (suspiciously clean)* and *Mostly Functional Human*.

## Options

```bash
git-roast . --author mudit        # roast one person, not the whole team
git-roast . --limit 100           # only the last 100 commits (recent behaviour)
git-roast . --markdown            # shareable report for a PR or README
git-roast . --json                # machine-readable, for your own dashboards of shame
git-roast . --card roast.svg      # shareable SVG card, drop it in your README
```

## Privacy

Local only. There is no server, no account, no telemetry and no network call in this tool. Nothing you run it on is uploaded, stored, logged or seen by anyone but you. The only file it ever writes is a card you explicitly ask for with `--card`.

Commit messages are where developers are most honest and least professional. That data should not be shipped to some roast API for a joke. Everything here is deterministic rules over `git log` output: every score is explainable, every flag has a receipt, and it runs the same offline on a plane as it does at your desk.

## Tests

```bash
python3 -m unittest discover -s tests
```

## Disclaimer

Provided "as is", without warranty of any kind. This is a small open-source tool for information and entertainment. The author is not responsible for anything that follows from using it: not for decisions you make, conclusions you draw, data you lose, or outcomes of any kind. You use it entirely at your own risk. Verify anything that matters yourself.

## Support

If this made you laugh or made you fix your commit messages, there is a tip jar at [ko-fi.com/muditgauniyaal](https://ko-fi.com/muditgauniyaal).

MIT. Roast responsibly.
