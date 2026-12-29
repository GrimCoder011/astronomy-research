# ESS005: The Big Dipper Is Coming Apart

**Question:** How fast is the sky changing, and what happens to the Big Dipper over 100,000 years?

We use positions and proper motions from the HYG star database. We measure how far every naked eye star drifts in 100,000 years, then run the seven stars of the Big Dipper forward and backward by that much.

* **Paper (PDF):** `ESS005-The-Big-Dipper-Is-Coming-Apart.pdf`
* **Data:** HYG v4.1, accessed 2026-12-23 (see `data/README.md`)
* **Results:** `results/summary.json` and `results/big_dipper_stars.csv`
* **Status:** published essay, not peer reviewed
* **License:** code MIT. Figures and results derived from HYG are CC BY-SA 4.0.

## Reproduce it

```bash
cd ESS005-The-Big-Dipper-Is-Coming-Apart
conda env create -f environment.yml
conda activate big-dipper
python code/make_figures.py
```

## Limits

* Straight line drift only. Radial motion, changing perspective and the stars' orbits around the galaxy are ignored, so the picture gets less reliable the further you go.
* Proper motions are from Hipparcos era measurements. Newer Gaia values are more precise.
* The naked eye limit of magnitude 6.0 is a convention.
* The Dipper's stars are identified by name in the catalogue, and the two ends are Dubhe and Alkaid.
