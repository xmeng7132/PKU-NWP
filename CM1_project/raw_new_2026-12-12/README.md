# Original CM1 NetCDF outputs

41 completed cases are being published as release assets. Check manifest.json: only cases marked verified are uploaded. No incomplete run is presented as complete.

Release: https://github.com/xmeng7132/PKU-NWP/releases/tag/cm1-new-raw-2026-12-12

Download all parts for a case, then concatenate in filename order and extract:

```bash
cat CASE.tar.gz.part* | tar -xz
```

Each case includes original .nc files (all retained times including 0–6 h and statistics), namelist and available logs/checks. Variables and times are retained unchanged. Files 000025–000037 correspond to the 4–6 h history window; consult time inside NetCDF. SHA256 is recorded per part.
