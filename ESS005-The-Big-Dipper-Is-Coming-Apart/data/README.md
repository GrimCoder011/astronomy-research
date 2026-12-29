# Data

**Dataset:** HYG star database, version 4.1 (`hygdata_v41.csv`, about 34 MB, not committed)

HYG merges the Hipparcos, Yale Bright Star and Gliese catalogs.

* **Source:** https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv (updates at https://codeberg.org/astronexus/hyg)
* **License:** CC BY-SA 4.0. **Accessed:** 2026-12-23
* **Checksum (SHA 256):** see `hygdata_v41.sha256`

## Columns used

* `ra` (hours), `dec` (degrees)
* `pmra` (proper motion in right ascension, milliarcseconds per year, already scaled by cos of declination), `pmdec` (milliarcseconds per year). HYG writes 9999.99 when a motion does not fit its column. The script drops those rows.
* `mag`, `proper`, `bayer`, `flam`, `con`, `gl`, `dist`

Run `python code/make_figures.py` to download the file into this folder if it is missing. Do not commit the CSV.
