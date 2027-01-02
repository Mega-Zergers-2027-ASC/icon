# APE CPU baseline for [issue #2](https://github.com/Mega-Zergers-2027-ASC/icon/issues/2)

**120 steps took 214.670 s (1.789 s/step).** This measures the first two
simulated hours of one July restart. The job was intentionally stopped at the
next step marker. Startup, daily output and final restart writing are outside
this measurement.

| Item | Observed setting |
| --- | --- |
| Source | Team base `90b4190`, ASC `a53a212c22ae142cfbbe2e62d698a6c68dd3326f`, ICON 2025.10-2, no model patches |
| Case | `ape_from_spinup`, R02B04, 20,480 cells, 90 levels, PT1M, P2M |
| Host | One AMD Ryzen 7 8845HS, 8 physical cores, Ubuntu 24.04, power unmeasured |
| Build | GCC and GNU Fortran 13.3.0, Fortran -O2, C -O3, Open MPI 4.1.6, NetCDF C 4.9.2 and Fortran 4.5.4 |
| Parallelism | 8 ranks bound to distinct cores, 1 thread each, 6 compute and 2 I/O ranks |
| Simulated interval measured | 1979-07-01 00:00 through 02:00, steps 65161–65280 |
| Consecutive 20-step blocks (s) | 35.341, 35.524, 35.684, 35.945, 36.105, 36.071 |
| Block median and range (s) | 35.8145, range 35.341–36.105 |

Each block includes one radiation update. The six update steps averaged
7.623 s each. The other 114 averaged 1.482 s each. These are whole-step
measurements. Profile the radiation routines separately before attributing
the difference to a specific kernel. The blocks belong to one trial, so
run-to-run variation and speedup remain unmeasured.

## Checks and limits

Git LFS integrity passed. The copied restart matched the original and its
metadata gave `tc_startdate=1979-07-01T00:00:00.000` and `jstep=65160`.
The generated script disabled reading legacy restart namelists. ICON reported
`PT01M`, read patch 1 and advanced by one minute at each of 121 consecutive
markers. All 600 logged pairs of maximum absolute wind components were finite.
Startup warnings concerned sea-ice stress, an ambiguous step count and the
prefetch count being reset to zero. The model reported the requested stop
date of 1979-09-01.

The markers precede computation. Subtracting the time of marker 65161 from
65281 times exactly 120 completed steps. A full [validation](../docs/validation.md)
still requires all 89,280 steps, successful termination, daily NetCDF fields
and the final restart. This short window produced no daily means or final restart.

## Reproduce the window

Use a fresh [checkout and experiment](../docs/setup.md) with the compiler and
libraries above, including ecCodes, libfyaml, libxml2, BLAS and LAPACK.
With system development headers in `/usr/include`, run from the team repo root.
For a private prefix, substitute its include directory and supply its library
directory via `LDFLAGS` and the runtime library path.

```bash
scripts/bootstrap.sh
JOBS=12 scripts/build.sh --disable-gpu --disable-mpi-gpu --disable-ocean \
  --disable-nwp --disable-coupling \
  'FCFLAGS=-I/usr/include -fmodule-private -fimplicit-none -fmax-identifier-length=63 -fall-intrinsics -g1 -fbacktrace -O2'
export MPI_RANKS=8 OMP_NUM_THREADS=1 OMP_STACKSIZE=256M
export GFORTRAN_UNBUFFERED_PRECONNECTED=y
export COMPILER="$(mpif90 --version | head -1)"
model=.work/ASC26-icon/icon-model
export BUILD_FLAGS="$(grep -E '^(FCFLAGS|CFLAGS)=' "$model/icon.mk")"
scripts/run.sh prepare --openmpi
log=$model/experiments/ape_from_spinup/scripts/ape_from_spinup.run.log
```

Inspect the generated run file first. On a Linux host with a systemd user
manager, the following Bash commands isolate the job and stop it at marker
65281. The ten-minute safety timeout allows for a stalled launch on this
hardware. The model settings remain unchanged.

```bash
set -e
unit=ape-window-$$
systemd-run --user --collect --unit="$unit" --working-directory="$PWD" \
  -p LimitSTACK=infinity -p RuntimeMaxSec=600 \
  -E MPI_RANKS -E OMP_NUM_THREADS -E OMP_STACKSIZE -E COMPILER -E BUILD_FLAGS \
  -E GFORTRAN_UNBUFFERED_PRECONNECTED -E LD_LIBRARY_PATH -E PATH \
  "$PWD/scripts/benchmark.sh"
while systemctl --user is-active --quiet "$unit"; do
  if grep -qsE 'Time step: +65281 model time 1979-07-01 02:01:00' "$log"; then
    systemctl --user stop "$unit"
    break
  fi
  sleep 0.2
done
python3 scripts/ape_progress.py "$log" --steps 120
```

The generated run script redirects ICON output to the experiment log.
Use that log for partial timings. The benchmark wrapper's full wall timer
requires normal exit.
