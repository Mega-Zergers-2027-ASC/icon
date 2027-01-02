# CPU experiment plan for [issue #2](https://github.com/Mega-Zergers-2027-ASC/icon/issues/2)

Use the [15-day reference](2-ape-15d.md) to check the first 15 days
of a future July run on the same eight physical cores. All experiments
use the pinned input tree and one-minute atmospheric step. Leave the
grid, dynamics, physics, precision, diagnostics and daily averages fixed.

## First night, January 2–3, 2027 (UTC+8)

**Question.** Can we reduce time per simulated day without changing the
observed restart or daily fields? Use the reference binary throughout.
Compare the I/O split against A, then the thread split and main block
length individually against B. Keep the sub-block length at 32.

| ID | MPI ranks | Threads/rank | Dedicated I/O ranks | nproma | Purpose |
| --- | ---: | ---: | ---: | ---: | --- |
| A | 8 | 1 | 2 | 32 | Reference |
| D | 8 | 1 | 1 | 32 | Retain one asynchronous writer |
| B | 8 | 1 | 0 | 32 | Synchronous output on compute ranks |
| T2 | 4 | 2 | 0 | 32 | Reduce MPI traffic |
| T4 | 2 | 4 | 0 | 32 | Test a larger thread team |
| N48, N64, N96, N128 | 8 | 1 | 0 | 48, 64, 96, 128 | Vary main block length for cache and vectorization |

1. Start a fresh [named trial](../docs/setup.md#separate-local-trials)
   from July 1 for each row, in table order and then reverse order.
   Use 181 steps. Compare the first 180 completed steps (nine radiation
   cycles) and record wall time including startup and final checkpoint.
2. Verify actual MPI, OpenMP and block settings in each log. Check all
   81 restart fields against the first A of the same length after aligning
   global indices. Require identical valid values, matching masks, finite
   data and matching times to promote a configuration. Retain failure
   diagnostics and differences. This conservative screening rule is local.
3. Run 1,440 steps with A, eligible B and the fastest other qualifying
   configuration by median step time. Reverse the order for repeats as
   time permits. Compare wall times, all restart fields against the
   one-day A and the 49 daily fields against day one of the 15-day run.
   Check dimensions, coordinates and masks. Distinguish a daily write
   from a full month of sustained output.
4. Use remaining time for matched repeats, shortening the window only
   when needed. Keep 181, 81 and 45 step results separate. Stop by
   06:00. Exclude incomplete jobs from all speedups.

For example, reproduce N64 with the same build and stack limits as A.
Choose a unique trial name each time. To reproduce another row, change the
four layout settings in the table and use the same thread policy.

```bash
ulimit -s unlimited
export MPI_RANKS=8 OMP_NUM_THREADS=1 OMP_STACKSIZE=256M
export OMP_PLACES=cores OMP_PROC_BIND=close OMP_DYNAMIC=FALSE
export GFORTRAN_UNBUFFERED_PRECONNECTED=y
export APE_TRIAL=sample-n64 APE_STEPS=181 APE_NPROMA=64 APE_IO_RANKS=0
scripts/run.sh prepare --openmpi
case_dir=.work/ASC26-icon/icon-model/experiments/$APE_TRIAL/ape_from_spinup
grep -E 'nproma|num_io_procs|modeltimestep|experimentstopdate|cpus_per_task' "$case_dir/scripts/ape_from_spinup.run"
time scripts/run.sh start
python3 scripts/ape_progress.py "$case_dir/scripts/ape_from_spinup.run.log" --expected-steps "$APE_STEPS"
```

## Follow-up within the five-day budget

| Day | Decision and evidence |
| --- | --- |
| 2 | Repeat the leading configuration against A and B. Inspect the solver, exchange and I/O timers and look for drift across trials. |
| 3 | Isolate affinity and conservative compiler changes in separate trials. Investigate the [native build differences](2-ape-trials.md) before considering it. |
| 4 | If validation passes, run July for the best supported candidate. Compare days 1–15 directly with A. |
| 5 | Examine days 16–31 for failures or slowdowns. Recheck discrepancies and prepare reproduction instructions and uncertainty estimates. |

Days 2–5 are a proposed use of the remaining budget. One run per layout
cannot quantify long-run variance. A month on one node cannot validate
the full competition interval or performance on other workloads.
