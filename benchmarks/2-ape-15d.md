# APE 15-day CPU reference for [issue #2](https://github.com/Mega-Zergers-2027-ASC/icon/issues/2)

**39,781.278 seconds (11 h 03 min 01 s)** elapsed from launch through
checkpoint writing and shutdown on January 2, 2027. All 21,600 one-minute
steps completed. Mean wall time was 1.8417 s/step. At this rate July would
take 22.84 hours. This extrapolation includes a single run's startup,
final checkpoint and system load. We have no measured July time yet.

## Configuration

- Team commit `f7d8de41cb7d7bbffb3dde770f9a608d4e9e69a0`, upstream
  `a53a212c22ae142cfbbe2e62d698a6c68dd3326f`, no model patches.
- One Ryzen 7 8845HS, eight physical cores, Open MPI 4.1.6, eight ranks
  pinned to cores, one OpenMP thread per rank, six compute ranks and
  two I/O ranks. No whole-node energy or power measurement.
- [Reference build and flags](2-ape-cpu.md), GNU Fortran 13.3.0
  `-O2`, C `-O3`. Supplied July 1 restart, R02B04, 20,480 cells,
  90 model levels, five dynamics substeps, unchanged daily means.
  The stop and checkpoint were aligned to July 16 for this team exercise.

## Timing

ICON reported success. The 1,079 complete 20-step windows took
39,737.215 s, with minimum, median and maximum block times of 35.170,
35.977 and 51.201 s. Step markers precede computation. The final step
has no following marker. Use the measured process wall time above for
the complete job.

Each row starts at that day's first step marker. The 1,420-step window
covers 71 complete radiation cycles every day. The last column extends
to the next day's first marker where available.

| Simulated day | First 1,420 steps (s) | s/step in window | Full marker interval (s) |
| --- | ---: | ---: | ---: |
| July 1 | 2564.246 | 1.8058 | 2600.196 |
| July 2 | 2553.766 | 1.7984 | 2589.670 |
| July 3 | 2953.602 | 2.0800 | 2989.720 |
| July 4 | 2554.289 | 1.7988 | 2589.983 |
| July 5 | 2552.971 | 1.7979 | 2588.749 |
| July 6 | 2550.239 | 1.7959 | 2585.876 |
| July 7 | 2547.747 | 1.7942 | 2583.456 |
| July 8 | 2544.152 | 1.7917 | 2579.775 |
| July 9 | 2546.381 | 1.7932 | 2582.210 |
| July 10 | 2543.094 | 1.7909 | 2578.647 |
| July 11 | 2543.746 | 1.7914 | 2579.323 |
| July 12 | 2546.695 | 1.7934 | 2582.582 |
| July 13 | 2539.073 | 1.7881 | 2574.496 |
| July 14 | 2822.960 | 1.9880 | 2863.216 |
| July 15 | 2869.316 | 2.0206 | — |

The 15 comparable windows have a median of 2,550.239 s and a population
coefficient of variation of 5.18%. Days 3, 14 and 15 were slower. We kept
them in the total. Their cause is undetermined. The spread within one run
does not estimate run-to-run variance.

ICON's mean per-rank accumulated times were 38,995.436 s for
`integrate_nh`, 13,810.713 s for `nh_solve`, 6,475.448 s for `transport`
and 6,087.396 s for `interface_aes_rad`. These timers can overlap.
Start with the [CPU layout and block size experiments](2-ape-plan.md).

## Output checks

| Check | Observed |
| --- | --- |
| Run log | Steps 65,161–86,760, one minute apart, no gaps. All 108,000 logged wind maximum pairs finite. |
| Daily timestamps | 15 per file, midnight July 2 through July 16 inclusive, spaced by 1,440 minutes. |
| 2D means | All 32 expected fields including the mapped name `hus2m`. 9,830,400 values. |
| 3D means | All 17 expected fields on levels 30–90. 318,566,400 values. |
| Final restart | July 16 00:00, step 86,760. Global cell, vertex and edge indices complete. 81 state fields, 53,862,400 values. |
| Valid data | All scanned daily and restart field values finite, no masked entries. |

There are 30,941 negative `pr` daily grid values out of 307,200. The
minimum is −5.742e−10 kg m⁻² s⁻¹. Day one has 1,774 negative values.
The reference already exhibits this behavior. Keep the signed values
unchanged for candidate comparisons and investigate separately. No
organizer tolerance or independent scientific reference was applied.

The first post-processing helper was named `inspect.py` and shadowed
Python's standard library, so the service wrapper returned a failure
after the model had finished. We retained the error, renamed the helper
and reran it on the closed files. A separate scan verified the counts,
coordinates, field names, masks and finiteness above. The model ran once.
This partial interval does not cover the two-month competition workload.

## Reproduction

Follow the [named trial setup](../docs/setup.md#separate-local-trials)
and use a fresh name. Record all steps, verify the output and retain
the raw files locally.

```bash
ulimit -s unlimited
export MPI_RANKS=8 OMP_NUM_THREADS=1 OMP_STACKSIZE=256M
export GFORTRAN_UNBUFFERED_PRECONNECTED=y
export APE_TRIAL=reference-15d APE_STEPS=21600 APE_IO_RANKS=2
unset APE_NPROMA
export COMPILER="$(mpif90 --version | head -1)"
export BUILD_FLAGS="$(grep -E '^(FCFLAGS|CFLAGS)=' .work/ASC26-icon/icon-model/icon.mk)"
scripts/run.sh prepare --openmpi
case_dir=.work/ASC26-icon/icon-model/experiments/$APE_TRIAL/ape_from_spinup
grep -E 'START=|modeltimestep|experimentstopdate|num_io_procs' "$case_dir/scripts/ape_from_spinup.run"
scripts/benchmark.sh
python3 scripts/ape_progress.py "$case_dir/scripts/ape_from_spinup.run.log" --expected-steps 21600
```
