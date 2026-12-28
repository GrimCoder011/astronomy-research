# Data

Three public sources. The script fetches the two CSV files if they are missing.

## 1. HYG star database v4.1 (not committed, 34 MB)

* **File:** `hygdata_v41.csv`
* **Source:** https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv (updates at https://codeberg.org/astronexus/hyg)
* **License:** CC BY-SA 4.0. **Accessed:** 2026-12-23
* **Columns used:** `dist` (parsecs, 100000 means unknown), `mag`, `bayer`, `con`, `proper`, `ra`, `dec`

## 2. Open Exoplanet Catalogue (committed snapshot, 0.8 MB)

* **File:** `open_exoplanet_catalogue.csv`
* **Source:** https://github.com/OpenExoplanetCatalogue/oec_tables
* **License:** MIT. **Accessed:** 2026-12-24
* **Columns used:** `list`, `system_rightascension`, `system_declination`. The newest planet in this snapshot was discovered in 2023.

## 3. Constellation boundaries (bundled with Astropy)

* **Source:** `astropy.coordinates.get_constellation`, which uses the standard constellation boundary data shipped with Astropy.
* **License:** Astropy is BSD 3 Clause. Version used is recorded in `results/summary.json`.

Checksums for the two CSV files are in the `.sha256` files next to this one.
