# Short CPU trials for [issue #2](https://github.com/Mega-Zergers-2027-ASC/icon/issues/2)

**Team exercise, 2027-01-02.** This single-node test estimates the cost of
simulating July. The local CPU budget allows a 15-day reference and a
one-month candidate. The official case still spans July and August.

## Measurements

All six runs started from the same 1979-07-01 00:00 restart on a Ryzen 7
8845HS, with eight MPI ranks pinned to physical cores and one OpenMP thread
per rank. Each run ended after 45 one-minute steps and wrote a restart at
00:45. The order was A, B, C, C, B, A. We kept the grid, 90 levels, physics,
precision, dynamics substeps and daily mean output schedule unchanged.

| Layout | First 40 steps (s) | End-to-end (s) | Mean s/step | Speedup | July estimate (h) |
| --- | --- | --- | ---: | ---: | ---: |
| A · 6 compute + 2 I/O | 72.535, 72.215 | 87.97, 88.06 | 1.8094 | 1.000× | 22.44 |
| B · 8 compute | 65.432, 66.261 | 79.41, 80.64 | 1.6462 | 1.099× | 20.41 |
| C · 8 compute, native build | 64.661, 64.572 | 78.46, 78.25 | 1.6154 | 1.120× | 20.03 |

The wall times include launch, 45 model minutes, final restart and shutdown.
For the projection, use markers 65161 and 65201 to isolate the first 40
completed steps, with two full radiation cycles. Multiply the mean seconds
per step by 44,640 and divide by 3,600 for the July estimate in hours.
Speedups use the mean of the two timing windows per configuration.

The two windows differed by 0.44% for A, 1.26% for B and 0.14% for C,
relative to each pair's mean. B saved 9.0% of A's time. C saved another
1.9% over B. Two trials per layout provide limited evidence for such
a small incremental benefit. The
estimates exclude daily writes and changes in CPU frequency over long runs.
No power measurements were taken.

In the second C run, ICON reported 74.476 s average rank time in
`integrate_nh`, including 26.805 s in `nh_solve` and 12.454 s in
`interface_aes_rad`. Profile the solver next. Reaching 18 hours for July
would require an average of 1.452 s/step including output.

## Checks

All six logs reported OK at step 65205. After alignment by global grid
indices, both B restarts and the second A restart matched the first A
restart in **81/81 state fields**. Both C repeats matched each other but
differed from A in [38 fields](2-ape-native-differences.csv). Masks matched
and unmasked values were finite.

For C, the maximum absolute difference in `theta_v.TL2` was 0.00005205 K.
Relative errors use nonzero reference values. Near-zero values can dominate
this metric. For example, `prlr` has a reference near −6.4e−323 at its largest
relative difference. Differences at exactly zero reference values are
counted separately. No acceptance tolerance is assumed.

**Choose B for the next month-long trial.** Its estimated cost is 20.4 hours
and it preserves the short-run restart values. Daily output was not reached
in any short trial. Check synchronous write costs and numerical agreement
over the common 15 days before drawing a conclusion about longer runs.

An earlier 41-minute setup check kept the original two-month checkpoint
schedule. The model reached its stop time but the wrapper found no final
restart. That attempt is excluded. The accepted trials aligned checkpoint
events with 00:45, either by a 45-minute period or by setting the first
event after the January 1 experiment origin to that exact time. No earlier
checkpoint falls inside the measured interval.

## Reproduction

Start with the [reference build](2-ape-cpu.md) from team commit `dd491b7`
and unmodified ASC commit `a53a212c22ae142cfbbe2e62d698a6c68dd3326f`.
Use GCC 13.3.0, Open MPI 4.1.6 and the [named trial commands](../docs/setup.md#separate-local-trials)
on this branch. Set `APE_STEPS=45` and pick a fresh `APE_TRIAL` each time.

- A uses the reference build and `APE_IO_RANKS=2`.
- B uses the same binary and `APE_IO_RANKS=0`.
- C keeps B's layout. In a separate build replace Fortran `-O2` with
  `-O3 -march=native -ffp-contract=off`. C flags stay at `-O3`.

## Longer comparison

The original A build and layout are scheduled for July 1–16, or 21,600
steps. The proposed candidate covers July 1–August 1, or 44,640 steps.
Compare only the overlapping 15 days, using identical marker boundaries
and corresponding daily NetCDF fields, time coordinates and masks. Report
the last 16 candidate days separately to show any slowdowns or failures.
One long run per version does not measure run-to-run variance. No formal
two-month validation or long-run speedup is claimed.
