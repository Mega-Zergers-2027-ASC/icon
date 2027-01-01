# Contributing

Claim an issue, describe the intended changes and coordinate shared hardware. Use [the team branch conventions](AGENTS.md). Create a draft PR early if another patch depends on yours.

## Run before review

From the repository root with Bash, Python 3, ShellCheck and actionlint on PATH, stage your intended changes and run

```bash
git diff --cached --check
shellcheck scripts/*.sh config/asc/*.sh
actionlint
scripts/bootstrap.sh --check
python3 -m unittest discover -s tests -v
python3 scripts/check_repository.py
```

CI checks syntax, patch application, tests and tracked artifacts. The repository check rejects common generated files, symlinks, and files over 5 MiB. Inspect the diff yourself for private data. CI runs after publication.

## Review and merge

Open a PR against main with a Conventional Commit title. The team is requested via CODEOWNERS. For branches in this repository, a workflow also chooses an individual by PR number modulo the eligible roster, skipping the author. Update the roster in the review workflow and AGENTS.md when membership changes.

One teammate must approve the latest changes. Address all threads and update your branch if main advances. Squash merging is the only enabled method. Select **Enable auto-merge** on the PR to merge after all requirements pass. GitHub removes the merged branch.

Reviewers should check CPU compliance, test coverage, reproducibility and benchmark evidence. A documentation-only PR can mark performance fields as inapplicable.

## Discord review mentions

For team branches, the rotation workflow pings the selected person after the GitHub review request succeeds. A manual request for an individual also sends a ping. Draft PRs, requests for the whole team, forks and ordinary code pushes do not send pings.

A repository admin sets two [Actions secrets](https://github.com/Mega-Zergers-2027-ASC/icon/settings/secrets/actions).

- `DISCORD_WEBHOOK_URL` holds the original URL copied from Discord’s channel integration. Keep it private. Do not append a GitHub suffix.
- `DISCORD_REVIEWER_IDS` holds a JSON object mapping GitHub usernames to Discord user IDs. Enable Developer Mode in Discord under Advanced, then right-click each member and choose **Copy User ID**. Replace the placeholders below with the numeric IDs, retaining quotes.

```json
{
  "GalenoJiao": "",
  "Thearthman": "",
  "frozenLin": "",
  "Benson-mk": "",
  "Wang-Yujing": ""
}
```

Each reviewer needs access to the channel. Discord notification settings determine whether a mention produces a push alert. Missing configuration produces a warning in the **Rotate reviewer** run and skips delivery. Discord delivery is separate from required CI. To test after setup, manually request an individual reviewer on a ready team PR and check the workflow log for confirmation.
