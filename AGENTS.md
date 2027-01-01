# Working on ICON

These instructions apply to the whole repository. Read the issue and [marking scheme](docs/scoring.md) before changing performance-sensitive code.

## Coordinate across five contributors

- GalenoJiao, Thearthman, frozenLin, Benson-mk and Wang-Yujing share responsibility for the full project. Check open PRs and claim a GitHub issue before editing. Record the routines, configuration or benchmark hardware you intend to use.
- For overlapping routines, agree on patch order and separate responsibilities with the other author. Reserve the next four-digit patch number on the issue. Use separate worktrees and separate run directories for simultaneous experiments.
- Branch from current main using feat/<issue>-<description>, perf/<issue>-<description>, fix/<issue>-<description> or docs/<description>. Keep one hypothesis per PR. Use Conventional Commits.
- Preserve other people's edits and results. Never reset another checkout, force-push shared work, bypass reviews or push to main. Keep unrelated formatting changes out of optimization patches.

## Protect scientific correctness

- Use CPUs only. Preserve model settings, precision, restart state, mathematical behavior and the input tree. Never specialize algorithms to sample values, dimensions or expected outputs.
- Use the official ASC-Competition/ASC26-icon commit in upstream/icon.lock. Make changes under .work/ASC26-icon/icon-model and export only your incremental changes as patches/NNNN-description.patch. Never commit an entire source checkout or edit the upstream test case.
- Keep cluster paths, access tokens, SSH keys, PDFs, datasets, logs and compiled products local. Review the staged diff before publishing.
- Compare baseline and candidate on the same CPU allocation, compiler, flags, rank/thread layout and inputs. Change one variable at a time and record it. Validate the full July–September restart interval for the sample case and test generality where possible.

## Before requesting review

1. Run the commands in CONTRIBUTING.md. Report exactly what passed, failed or could not run.
2. For code affecting results or speed, provide reproduction steps and a sanitized benchmark summary. Include timings, variability, speedup, correctness checks and any differences. Never claim scientific validation on the strength of CI alone.
3. The team owns every path. A workflow requests one rotating reviewer for team branches. If unavailable, request another non-author teammate. Review the entire patch series, methodology and failure cases before approving.
4. Resolve review threads and refresh stale approvals after changes. Enable squash auto-merge only when requested. Leave final human approval to a teammate.
