"""
The Big Dipper Is Coming Apart: how far do the naked eye stars drift, and what happens to the Dipper?
Data: HYG star database v4.1 (positions and proper motions).
Run from the project folder:  python code/make_figures.py
"""
import json, hashlib, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

URL = ("https://raw.githubusercontent.com/astronexus/HYG-Database/"
       "main/hyg/CURRENT/hygdata_v41.csv")
DATA = Path("data/hygdata_v41.csv")
Path("figures").mkdir(exist_ok=True); Path("results").mkdir(exist_ok=True)
if not DATA.exists():
    DATA.parent.mkdir(exist_ok=True); urllib.request.urlretrieve(URL, DATA)
sha = hashlib.sha256(DATA.read_bytes()).hexdigest()

SENTINEL = 9999          # HYG writes 9999.99 when a proper motion does not fit its column
MOON_DEG = 0.52          # apparent width of the Moon
YEARS = 100_000
hyg = pd.read_csv(DATA, low_memory=False)
hyg = hyg[(hyg["id"] != 0) & hyg["pmra"].notna() & hyg["pmdec"].notna()].copy()
n_before = int(((hyg["mag"] <= 6.0)).sum())
hyg = hyg[(hyg["pmra"].abs() < SENTINEL) & (hyg["pmdec"].abs() < SENTINEL)]
ne = hyg[hyg["mag"] <= 6.0].copy()
ne["pm_mas"] = np.hypot(ne["pmra"], ne["pmdec"])             # milliarcseconds per year
ne["shift_deg"] = ne["pm_mas"] * YEARS / 3.6e6               # degrees moved in 100,000 years
ne["years_per_moon"] = (MOON_DEG * 3600) / (ne["pm_mas"] / 1000)
def _label(r):
    if pd.notna(r["proper"]):
        return str(r["proper"])
    name = r["bayer"].split("-")[0] if pd.notna(r["bayer"]) else (str(int(r["flam"])) if pd.notna(r["flam"]) else None)
    if name and pd.notna(r["con"]):
        return f"{name} {r['con']}"
    return str(r["gl"]) if pd.notna(r["gl"]) else "unnamed"
ne["label"] = ne.apply(_label, axis=1)

# ---- The Big Dipper ---------------------------------------------------------------------
DIPPER = ["Dubhe", "Merak", "Phecda", "Megrez", "Alioth", "Mizar", "Alkaid"]
dip = pd.concat([hyg[hyg["proper"] == n].iloc[[0]] for n in DIPPER]).reset_index(drop=True)

def positions(t):
    """Straight line drift of each star after t years (ignores radial motion and perspective)."""
    dec = dip["dec"] + dip["pmdec"] * t / 3.6e6
    ra_deg = dip["ra"] * 15 + dip["pmra"] / np.cos(np.radians(dip["dec"])) * t / 3.6e6
    return ra_deg.values, dec.values

def sep(i, j, t):
    ra, dec = positions(t)
    a1, d1, a2, d2 = map(np.radians, (ra[i], dec[i], ra[j], dec[j]))
    c = np.sin(d1) * np.sin(d2) + np.cos(d1) * np.cos(d2) * np.cos(a1 - a2)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))))

T = {"minus": -YEARS, "now": 0, "plus": YEARS}
d_a = {k: round(sep(0, 6, t), 1) for k, t in T.items()}        # Dubhe to Alkaid
d_pointers = {k: round(sep(0, 1, t), 1) for k, t in T.items()}  # Dubhe to Merak, the pointer stars
def pointer_bearing(t):
    """Direction of the line from Merak to Dubhe, in degrees east of north."""
    ra, dec = positions(t)
    x = (ra[0] - ra[1]) * np.cos(np.radians((dec[0] + dec[1]) / 2)); y = dec[0] - dec[1]
    return float(np.degrees(np.arctan2(x, y)))
bearing = {k: round(pointer_bearing(t), 1) for k, t in T.items()}
comoving = ["Merak", "Phecda", "Megrez", "Alioth", "Mizar"]
cm = dip[dip["proper"].isin(comoving)]
fastest = ne.sort_values("pm_mas", ascending=False).head(5)

stats = {
    "data_sha256": sha,
    "naked_eye_stars_with_motion": int(len(ne)),
    "dropped_sentinel_values": int(n_before - len(ne)),
    "median_pm_mas_per_yr": round(float(ne["pm_mas"].median()), 1),
    "median_shift_deg_in_100k_years": round(float(ne["shift_deg"].median()), 2),
    "share_shift_over_moon_width_pct": round(100 * float((ne["shift_deg"] > MOON_DEG).mean()), 1),
    "share_shift_over_1deg_pct": round(100 * float((ne["shift_deg"] > 1).mean()), 1),
    "share_shift_over_5deg_pct": round(100 * float((ne["shift_deg"] > 5).mean()), 1),
    "fastest_five": [dict(star=r.label, pm_arcsec_per_yr=round(r.pm_mas / 1000, 2), years_to_move_one_moon_width=int(round(r.years_per_moon, -1)))
                     for r in fastest.itertuples()],
    "dipper_comoving_stars": comoving,
    "dipper_comoving_mean_pmra_mas": round(float(cm["pmra"].mean()), 1),
    "dipper_dubhe_pmra_mas": round(float(dip.loc[0, "pmra"]), 1),
    "dipper_alkaid_pmra_mas": round(float(dip.loc[6, "pmra"]), 1),
    "dubhe_to_alkaid_deg": d_a,
    "dubhe_to_merak_deg": d_pointers,
    "pointer_line_bearing_deg_east_of_north": bearing,
    "dipper_note": "straight line drift, radial motion and perspective ignored",
}
Path("results/summary.json").write_text(json.dumps(stats, indent=2))
pd.DataFrame({"star": dip["proper"], "ra_h": dip["ra"], "dec_deg": dip["dec"], "pmra_mas": dip["pmra"], "pmdec_mas": dip["pmdec"],
              "distance_ly": (dip["dist"] * 3.26156).round(1), "mag": dip["mag"]}).to_csv("results/big_dipper_stars.csv", index=False)
print(json.dumps({k: v for k, v in stats.items() if k != "data_sha256"}, indent=1))

THEMES = {
    "dark":  dict(bg="#0b1026", fg="#e8ecf8", c1="#f4a259", c2="#8ecae6", grey="#7a84a8", suffix=""),
    "light": dict(bg="white",   fg="#111111", c1="#e8890c", c2="#1f6fb4", grey="#9aa1b5", suffix="_light"),
}
ra0, dec0 = (dip["ra"] * 15).mean(), dip["dec"].mean()
LINKS = [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (4, 5), (5, 6)]
for th in THEMES.values():
    plt.rcParams.update({"figure.facecolor": th["bg"], "axes.facecolor": th["bg"], "savefig.facecolor": th["bg"],
        "text.color": th["fg"], "axes.labelcolor": th["fg"], "xtick.color": th["fg"], "ytick.color": th["fg"],
        "axes.edgecolor": th["grey"], "font.size": 10})
    sfx = th["suffix"]
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.6), sharex=True, sharey=True)
    for ax, (key, title) in zip(axes, [("minus", "100,000 years ago"), ("now", "Today"), ("plus", "In 100,000 years")]):
        ra, dec = positions(T[key])
        x = (ra - ra0) * np.cos(np.radians(dec0)); y = dec - dec0
        for i, j in LINKS:
            ax.plot([x[i], x[j]], [y[i], y[j]], color=th["grey"], lw=1)
        ax.scatter(x, y, s=34, c=th["c1"] if key == "now" else th["c2"], zorder=3)
        if key == "now":
            for n, xi, yi in zip(DIPPER, x, y):
                ax.annotate(n, (xi, yi), fontsize=7, xytext=(3, 4), textcoords="offset points")
        ax.set_title(title, fontsize=10); ax.set_aspect("equal"); ax.invert_xaxis()
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("The Big Dipper, drifting", fontsize=11)
    fig.tight_layout(); fig.savefig(f"figures/fig1_big_dipper{sfx}.png", dpi=200, bbox_inches="tight"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3.8))
    vals = ne["shift_deg"].clip(lower=0.01)
    ax.hist(vals, bins=np.logspace(-2, np.log10(vals.max() * 1.1), 40), color=th["c1"])
    ax.set_xscale("log")
    for xv, lab in [(MOON_DEG, "Moon width"), (d_a["now"], "Dubhe to Alkaid today")]:
        ax.axvline(xv, color=th["c2"], ls=":", lw=1.2)
        ax.text(xv * 1.06, ax.get_ylim()[1] * 0.92, lab, rotation=90, va="top", fontsize=8, color=th["fg"])
    ax.set_xlabel("Distance a star drifts in 100,000 years (degrees, log scale)")
    ax.set_ylabel("Naked eye stars")
    ax.set_title("How far the stars you can see will drift", pad=10)
    fig.tight_layout(); fig.savefig(f"figures/fig2_drift_distribution{sfx}.png", dpi=200); plt.close(fig)
print("Done.")
