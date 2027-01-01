# Optimization loop

1. Establish an unmodified baseline at the locked ASC commit in a separate checkout. Preserve the case settings, hardware and compiler environment for comparison.
2. Profile the CPU workload and choose a general bottleneck. Record a hypothesis and agree on patch order in the issue.
3. Run bootstrap in the candidate checkout. Existing patches are staged in the nested repository. Edit the source and export only the new unstaged diff from the package root. For new files, first use git add -N in the nested checkout.

```bash
git -C .work/ASC26-icon diff --check -- icon-model
git -C .work/ASC26-icon diff -- icon-model > patches/0001-example.patch
scripts/bootstrap.sh --check
```

Choose an unused patch filename. Save the patch and verify the series in a fresh worktree before relying on it. If the series or pin changes, save local edits and move the old package aside before bootstrapping again.

4. Build and prepare both cases. Run repeated trials in equivalent fresh experiment directories. Record the actual CPU allocation, settings and compiler. For a synchronous launch within an allocation, set MPI_RANKS, OMP_NUM_THREADS, COMPILER and BUILD_FLAGS in the environment, then run `scripts/benchmark.sh`. Metadata, timing and logs go under .work/results.
5. Use the job's measured application time for scheduler submissions. Timing sbatch alone measures submission latency. Compare corresponding outputs and report all discrepancies. Publish only sanitized summaries.
