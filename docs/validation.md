# Scientific validation

- Start both runs from the supplied 1979-07-01 restart. Confirm advancement to 1979-09-01 with the supplied one-minute atmospheric time step and unchanged scientific configuration.
- Check successful completion, records, dimensions, time coordinates and all required fields for each workload. Reject missing outputs, unexpected NaNs or infinities and incomplete intervals.
- For each corresponding output pair run `scripts/validate.sh BASELINE_FILE CANDIDATE_FILE`. This is a strict byte comparison. Missing, empty or identical-path inputs are rejected.
- If bytes differ, inspect NetCDF metadata and compare scientific variables, masks and coordinates with an appropriate field-aware tool. Record per-field maximum absolute and relative errors, treatment of zeros and the reference used. Explain any differences and use organizer criteria when available. Do not invent tolerances.
- Submit the [benchmark summary](../benchmarks/README.md) for human review. CI exercises tooling with small fixtures and cannot certify simulation results.
