# ICON · Mega Zergers

[![CI](https://github.com/Mega-Zergers-2027-ASC/icon/actions/workflows/ci.yml/badge.svg)](https://github.com/Mega-Zergers-2027-ASC/icon/actions/workflows/ci.yml)

CPU optimization of the ICON atmospheric model for the **ASC26 Group Competition**. We maintain reproducible patches against [the organizers’ source and test case](https://github.com/ASC-Competition/ASC26-icon/tree/a53a212c22ae142cfbbe2e62d698a6c68dd3326f). The organization name refers to 2027. The workload and rules here are specifically for ASC26.

**[Marking scheme and worked example](docs/scoring.md)** · [Setup](docs/setup.md) · [Optimization](docs/optimization.md) · [Validation](docs/validation.md)

## First checkout

```bash
git clone https://github.com/Mega-Zergers-2027-ASC/icon.git
cd icon
scripts/bootstrap.sh --check  # check patches without downloading the test case
scripts/bootstrap.sh          # fetch the full package and Git LFS files
```

On a configured CPU cluster, run `scripts/build.sh` followed by `scripts/run.sh prepare`. Inspect the generated launch script before starting the job. See [setup](docs/setup.md) for dependencies and scheduling.

## What matters

The group can earn **8 points**. Faster correct workloads earn more credit. A failed correctness check earns zero on that workload. GPU use scores zero. Preserve mathematical equivalence and keep the model settings fixed.

Claim an issue before editing shared code. [Contributing](CONTRIBUTING.md) covers branches, reviews and merge checks. [AGENTS.md](AGENTS.md) gives coding agents the same team rules. Keep the source checkout, test data, raw results and cluster credentials out of this public repository.
