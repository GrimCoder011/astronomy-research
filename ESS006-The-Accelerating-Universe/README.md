# ESS006: The Accelerating Universe in One File

**Question:** Can a free supernova file and a short fit show that the expansion of the universe is speeding up?

We fit three simple universes (matter only, empty, and flat with dark energy) to the distances of 1,580 Type Ia supernovae from the Pantheon+SH0ES release.

* **Paper (PDF):** `ESS006-The-Accelerating-Universe-In-One-File.pdf`
* **Data:** Pantheon+SH0ES, accessed 2026-12-29 (see `data/README.md`)
* **Results:** `results/summary.json` and `results/binned_residuals_vs_matter_only.csv`
* **Status:** published essay, not peer reviewed
* **License:** code MIT. Text, figures and results CC BY 4.0, subject to the data terms.

## Reproduce it

```bash
cd ESS006-The-Accelerating-Universe-In-One-File
conda env create -f environment.yml
conda activate accelerating-universe
python code/make_figures.py
```

## Limits

* The fit uses each supernova's diagonal error and ignores the covariance between them. Uncertainties are rough, and chi squared per degree of freedom is 0.43, a sign the errors are generous.
* Only flat universes and the empty universe are fitted. There is no variable dark energy and no curvature fit.
* Distances are calibrated with Cepheids by the SH0ES team, which sets the Hubble constant near 73.
* This is a teaching reproduction, not a precision measurement.
