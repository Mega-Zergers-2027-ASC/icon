# Setup on a CPU cluster

Use Linux, Bash, Git with partial clone support, Git LFS, Python 3 and GNU Make. For the build, load a compatible Fortran/C/C++ compiler suite, MPI, NetCDF C and Fortran, HDF5 and the other libraries needed by the chosen [ICON configuration](https://docs.icon-model.org/buildrun/buildrun_building.html). Activate the Python environment for mkexp described by the packaged utils/mkexp documentation.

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
