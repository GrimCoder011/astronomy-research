# ART002: Flat Pictures of a Deep Sky

**Question:** What does the flat picture of a constellation hide about depth, age and attention?

Three parts: (1) how far apart in distance the stars of one constellation really are, (2) how old the light of naked eye stars is, and (3) which constellations contain the most known planet hosts.

* **Article (PDF):** `ART002-Flat-Pictures-Of-A-Deep-Sky.pdf`
* **Data:** see `data/README.md` (three sources)
* **Results:** `results/summary.json`, `results/constellation_depth.csv`, `results/hosts_by_constellation.csv`
* **Status:** published article, not peer reviewed
* **License:** code MIT. Figures and results derived from HYG are CC BY-SA 4.0.

## Reproduce it

```bash
cd ART002-Flat-Pictures-Of-A-Deep-Sky
conda env create -f environment.yml
conda activate flat-pictures
python code/make_figures.py
```

## Limits

* HYG distances are from older catalogs. Stars beyond about 1,000 light years have crude distances, and Betelgeuse here (498 light years) is nearer than newer estimates. The depth result survives this, the exact numbers do not.
* The depth ratio uses only bright Bayer lettered stars and says how spread out they are, not how large a constellation is.
* Light age uses the naked eye limit of magnitude 6.0 and the year 2026.
* Planet hosts are grouped by sky position, so close binaries can merge. Counts show where telescopes looked, not where planets are.
* The planet catalogue is a snapshot (newest planet from 2023).
