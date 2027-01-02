from importlib.util import find_spec
from pathlib import Path
import tempfile
import unittest

if find_spec("netCDF4"):
    from netCDF4 import Dataset
    from scripts.compare_ape_restart import compare


@unittest.skipUnless(find_spec("netCDF4"), "Install netCDF4 to test restart alignment")
class RestartTests(unittest.TestCase):
    def test_partition_order_and_differences(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = (Path(tmp) / name for name in ("reference", "candidate"))
            for path, ids in [(a, [1, 2]), (b, [2, 1])]:
                path.mkdir()
                with Dataset(path / "attributes.nc", "w") as ds:
                    ds.multifile_file_count = ds.multifile_n_dom_active = 1
                    ds.tc_startdate, ds.jstep = "1979-07-01T00:45:00", 65205
                with Dataset(path / "patch1_0.nc", "w") as ds:
                    ds.createDimension("time", 1)
                    ds.createVariable("time", "f8", ("time",))[:] = 1
                    for dim in ("cells", "verts", "edges"):
                        ds.createDimension(dim, 2)
                        field = f"global_{dim[:-1]}_indices"
                        ds.createVariable(field, "i4", ("time", dim))[0] = ids
                    ds.createVariable("wind", "f8", ("time", "edges"))[0] = [i-1 for i in ids]
            self.assertEqual(compare(a, b)["equal_fields"], 1)
            with Dataset(b / "patch1_0.nc", "a") as ds:
                ds["wind"][0] = [1.5, 1.]
            self.assertEqual(compare(a, b)["fields"]["wind"],
                             dict(max_abs=1., max_rel=0.5, zero_ref_differences=1))
            with Dataset(b / "patch1_0.nc", "a") as ds:
                ds["wind"][0, 0] = float("nan")
            with self.assertRaisesRegex(ValueError, "Nonfinite"):
                compare(a, b)
