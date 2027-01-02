"""Report APE restart differences after aligning global IDs. No tolerance is assumed."""
import argparse
import json
from pathlib import Path

import numpy as np
from netCDF4 import Dataset


def metadata(folder):
    with Dataset(folder / "attributes.nc") as attrs:
        if attrs.multifile_file_count != 1 or attrs.multifile_n_dom_active != 1:
            raise ValueError("Expected a single-domain, single-patch restart")
        return dict(tc_startdate=attrs.tc_startdate, jstep=int(attrs.jstep))


def ordering(ds):
    order = {}
    for dim in ("cells", "edges", "verts"):
        ids = ds[f"global_{dim[:-1]}_indices"][0]
        idx = np.argsort(ids)
        if np.ma.is_masked(ids) or not np.array_equal(ids[idx], np.arange(1, len(ids) + 1)):
            raise ValueError(f"Invalid global indices for {dim}")
        order[dim] = idx
    return order


def aligned(var, order):
    values = var[:]
    dim = var.dimensions[-1]
    return values[..., order[dim]] if dim in order else values


def compare(reference, candidate):
    info = metadata(reference)
    if info != metadata(candidate):
        raise ValueError("Restart time or step differs")
    paths = [folder / "patch1_0.nc" for folder in (reference, candidate)]
    if paths[0].samefile(paths[1]):
        raise ValueError("Expected distinct restart files")
    fields = {}
    with Dataset(paths[0]) as a, Dataset(paths[1]) as b:
        dims = [{k: len(v) for k, v in ds.dimensions.items()} for ds in (a, b)]
        if dims[0] != dims[1] or dims[0]["time"] != 1 or a.variables.keys() != b.variables.keys():
            raise ValueError("Incompatible dimensions or variable names")
        left, right = ordering(a), ordering(b)
        for name, var in a.variables.items():
            other = b[name]
            if (var.dimensions != other.dimensions or var.dtype != other.dtype or
                    getattr(var, "units", None) != getattr(other, "units", None)):
                raise ValueError(f"Incompatible metadata for {name}")
            x, y = aligned(var, left), aligned(other, right)
            if not np.array_equal(np.ma.getmaskarray(x), np.ma.getmaskarray(y)):
                raise ValueError(f"Mask mismatch for {name}")
            x, y = x.compressed(), y.compressed()
            if not np.isfinite(x).all() or not np.isfinite(y).all():
                raise ValueError(f"Nonfinite values in {name}")
            if name in a.dimensions or name.startswith("global_"):
                if not np.array_equal(x, y) or (name == "time" and not x.size):
                    raise ValueError(f"Coordinate mismatch for {name}")
                continue
            if not x.size:
                raise ValueError(f"No valid data for {name}")
            diff = np.abs(y - x)
            nz = x != 0
            fields[name] = dict(max_abs=float(diff.max()),
                                max_rel=float((diff[nz] / np.abs(x[nz])).max()) if nz.any() else None,
                                zero_ref_differences=int(np.count_nonzero(diff[~nz])))
    equal = sum(v["max_abs"] == 0 for v in fields.values())
    return dict(**info, field_count=len(fields), equal_fields=equal, fields=fields)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.reference, args.candidate), indent=2, allow_nan=False))
    except (OSError, KeyError, ValueError, AttributeError) as error:
        parser.error(str(error))
