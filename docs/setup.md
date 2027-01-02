# Setup on a CPU cluster

Use Linux, Bash, Git with partial clone support, Git LFS, Python 3 and GNU Make. For the build, load a compatible Fortran/C/C++ compiler suite, MPI, NetCDF C and Fortran, HDF5 and the other libraries needed by the chosen [ICON configuration](https://docs.icon-model.org/buildrun/buildrun_building.html). The pinned package also needs Autoconf, Automake, Libtool and Ruby to generate the missing CDI configure script and Fortran bindings. Activate the Python environment for mkexp described by the packaged utils/mkexp documentation.

## Source

`scripts/bootstrap.sh` fetches the [official ASC26 package](https://github.com/ASC-Competition/ASC26-icon) at the SHA in upstream/icon.lock. It contains ICON 2025.10-2 with bundled dependencies and the test case. Git LFS retrieves the large restart data. Run from the team repository root.

```bash
scripts/bootstrap.sh
git -C .work/ASC26-icon lfs fsck
JOBS=8 scripts/build.sh
scripts/run.sh prepare
```

The default build delegates to ICON's generic GCC wrapper. Set ICON_WRAPPER to the absolute path of a CPU configuration script to use another platform. The wrapper executes from the icon-model directory. Keep private site settings outside the repository.

## Restart run

The default case lives in .work/ASC26-icon/testcase. TESTCASE_DIR can point at a complete local copy. Preserve pool/data and the restart directory. Preparation sets INPUT_ROOT in a new config, runs mkexp and copies the date and restart data. Existing experiments are protected against overwrite.

Inspect .work/ASC26-icon/icon-model/experiments/ape_from_spinup/scripts/ape_from_spinup.run. Adapt only infrastructure, MPI and thread settings. Verify the executable and scheduler paths. Use one launch method.

```bash
scripts/run.sh start          # inside a suitable CPU allocation
scripts/run.sh start sbatch   # submit the generated job on Slurm
```

For a missing restart link, inspect the active work/run_* directory. The link multifile_restart_atm.mfr must point to the copied restart directory containing attributes.nc and patch1_0.nc. Check the run log and [validate the output](validation.md).

## One node with Open MPI 4

Outside Slurm, use `prepare --openmpi` in place of `prepare` in the steps above.
Set the layout **before** preparation. The generated Bash script launches MPI
internally, binding each rank to `OMP_NUM_THREADS` physical cores.

```bash
export MPI_RANKS=8 OMP_NUM_THREADS=1
scripts/run.sh prepare --openmpi
```

Check `START`, `cpus_per_node`, the thread count and `modeltimestep = 'PT1M'` in the generated script.
The packaged reference run uses PT4M. Keep the generated settings and the same
environment for benchmarking. The default APE layout reserves two ranks for I/O.
See the [120-step baseline](../benchmarks/2-ape-cpu.md) for the exact build,
timing method and limits of a short run.

### Separate local trials

For a shorter team exercise, set a unique `APE_TRIAL` and the number of
one-minute steps before preparing. Keep `APE_TRIAL` exported through launch.
Without a trial name, the original case and its two-month interval remain
the default. The example below runs 45 simulated minutes on eight cores.

```bash
export MPI_RANKS=8 OMP_NUM_THREADS=1 OMP_STACKSIZE=256M
export GFORTRAN_UNBUFFERED_PRECONNECTED=y
export APE_TRIAL=sample-a APE_STEPS=45 APE_IO_RANKS=2
ulimit -s unlimited
scripts/run.sh prepare --openmpi
case_dir=.work/ASC26-icon/icon-model/experiments/$APE_TRIAL/ape_from_spinup
grep -E 'START=|modeltimestep|experimentstopdate|num_io_procs' "$case_dir/scripts/ape_from_spinup.run"
scripts/run.sh start
python3 scripts/ape_progress.py "$case_dir/scripts/ape_from_spinup.run.log" --expected-steps "$APE_STEPS"
```

Change the trial name on every repeat. Set `APE_IO_RANKS=0` for synchronous
output by the compute ranks. Keep daily output enabled. Use `APE_STEPS=21600`
for July 1–16 or `44640` for July 1–August 1. The generated config sets the
stop date relative to the July restart and aligns the final checkpoint to
ICON's January 1 experiment origin. For the 15-day case the checkpoint
interval is therefore P196D. Only the last 15 days are computed.

For a block size trial, set `APE_NPROMA=64` before preparing a new named
case. This sets `parallel_nml.nproma` and leaves the sub-block setting
alone. The reference uses 32 for both. Check the effective values in the
model log, as smaller main blocks can also reduce the sub-block size.
Unset `APE_NPROMA` to use the supplied default. For a hybrid run use
`MPI_RANKS=4 OMP_NUM_THREADS=2 APE_IO_RANKS=0` on the same eight cores.

The progress tool times complete 20-step blocks between step-start markers.
Use the process wall clock for end-to-end timings. Compare equal-time restart
directories with NumPy and netCDF4 installed.

```bash
python3 scripts/compare_ape_restart.py "$reference_dir" "$candidate_dir"
```

This compares the single-patch restart fields after reordering by global
grid index. Review the reported differences and compare daily fields
separately. See the [local trial log](../benchmarks/2-ape-trials.md).
