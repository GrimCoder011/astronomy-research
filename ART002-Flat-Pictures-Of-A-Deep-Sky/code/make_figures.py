"""
Flat Pictures of a Deep Sky: the constellations as a 3D place, the age of the light we see,
and the constellations where we actually found planets.
Data: HYG star database v4.1, Open Exoplanet Catalogue tables, constellation boundaries bundled with Astropy.
Run from the project folder:  python code/make_figures.py
"""
import json, hashlib, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import astropy
import astropy.units as u
from astropy.coordinates import SkyCoord, get_constellation

SRC = {
    "data/open_exoplanet_catalogue.csv": "https://raw.githubusercontent.com/OpenExoplanetCatalogue/oec_tables/master/comma_separated/open_exoplanet_catalogue.txt",
    "data/hygdata_v41.csv": "https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv",
}
Path("data").mkdir(exist_ok=True); Path("figures").mkdir(exist_ok=True); Path("results").mkdir(exist_ok=True)
sha = {}
for f, url in SRC.items():
    if not Path(f).exists():
        urllib.request.urlretrieve(url, f)
    sha[Path(f).name] = hashlib.sha256(Path(f).read_bytes()).hexdigest()

PC_TO_LY = 3.26156
NOW = 2026                     # year of the analysis
UNKNOWN = 99999                # HYG stores 100000 for unknown distance
GREEK = {"Alp", "Bet", "Gam", "Del", "Eps", "Zet", "Eta", "The", "Iot", "Kap", "Lam", "Mu", "Nu", "Xi", "Omi",
         "Pi", "Rho", "Sig", "Tau", "Ups", "Phi", "Chi", "Psi", "Ome"}

hyg = pd.read_csv("data/hygdata_v41.csv", low_memory=False)
hyg = hyg[(hyg["id"] != 0) & hyg["dist"].notna() & (hyg["dist"] < UNKNOWN)].copy()
hyg["dist_ly"] = hyg["dist"] * PC_TO_LY

# ---- Part A: how deep is a constellation? -----------------------------------------------
let = hyg[hyg["bayer"].notna() & hyg["con"].notna()].copy()
let["letter"] = let["bayer"].str.split("-").str[0]
let = let[let["letter"].isin(GREEK)]
rows = []
for con, g in let.groupby("con"):
    if len(g) < 4:
        continue
    near, far = g.loc[g["dist_ly"].idxmin()], g.loc[g["dist_ly"].idxmax()]
    bright = g.loc[g["mag"].idxmin()]
    rows.append(dict(con=con, n=len(g), nearest_ly=near["dist_ly"], farthest_ly=far["dist_ly"],
                     ratio=far["dist_ly"] / near["dist_ly"], brightest_is_nearest=bool(bright.name == near.name)))
depth = pd.DataFrame(rows)
depth.to_csv("results/constellation_depth.csv", index=False)
ori = let[(let["con"] == "Ori") & (let["mag"] <= 3.0)].copy()
ori["label"] = ori["proper"].fillna(ori["bayer"])
ori = ori.sort_values("dist_ly")

# ---- Part B: how old is the light? -------------------------------------------------------
ne = hyg[hyg["mag"] <= 6.0].copy()
anchors = {"after the first Moon landing (1969)": 57, "after 1900": 126, "before Columbus sailed (1492)": 534, "before the year 1": 2026}
def share_farther(ly): return round(100 * float((ne["dist_ly"] > ly).mean()), 1)

# ---- Part C: where do the planets live on the sky? --------------------------------------
oec = pd.read_csv("data/open_exoplanet_catalogue.csv")
pl = oec[oec["list"].str.contains("Confirmed planets", na=False)].copy()
pl["host"] = pl["system_rightascension"].astype(str) + pl["system_declination"].astype(str)
hosts = pl.dropna(subset=["system_rightascension", "system_declination"]).drop_duplicates("host").copy()
sc = SkyCoord(hosts["system_rightascension"].values, hosts["system_declination"].values, unit=(u.hourangle, u.deg))
hosts["con"] = get_constellation(sc, short_name=True)
hosts["con_name"] = get_constellation(sc)
by_con = hosts.groupby(["con", "con_name"]).size().sort_values(ascending=False).reset_index(name="hosts")
by_con.to_csv("results/hosts_by_constellation.csv", index=False)
top = by_con.head(10)

stats = {
    "data_sha256": sha, "astropy_version": astropy.__version__,
    "stars_with_distance": int(len(hyg)),
    "depth_constellations_analysed": int(len(depth)),
    "depth_median_ratio": round(float(depth["ratio"].median()), 1),
    "depth_share_ratio_ge_3_pct": round(100 * float((depth["ratio"] >= 3).mean()), 1),
    "depth_share_ratio_ge_10_pct": round(100 * float((depth["ratio"] >= 10).mean()), 1),
    "depth_widest": [dict(con=r.con, n=int(r.n), nearest_ly=round(r.nearest_ly), farthest_ly=round(r.farthest_ly), ratio=round(r.ratio))
                     for r in depth.sort_values("ratio", ascending=False).head(3).itertuples()],
    "brightest_is_nearest_pct": round(100 * float(depth["brightest_is_nearest"].mean()), 1),
    "orion_lettered_bright_stars": [dict(star=r.label, dist_ly=round(r.dist_ly), mag=round(r.mag, 2)) for r in ori.itertuples()],
    "naked_eye_with_distance": int(len(ne)),
    "naked_eye_median_ly": round(float(ne["dist_ly"].median())),
    "naked_eye_within_57ly_pct": round(100 * float((ne["dist_ly"] <= 57).mean()), 1),
    "naked_eye_farther_than": {k: share_farther(v) for k, v in anchors.items() if "Moon" not in k},
    "naked_eye_oldest_light_ly": round(float(ne["dist_ly"].max())),
    "hosts_total": int(len(hosts)),
    "constellations_with_hosts": int(len(by_con)),
    "top_constellations_by_hosts": [dict(con=r.con, name=r.con_name, hosts=int(r.hosts)) for r in top.itertuples()],
    "top3_share_pct": round(100 * float(top.head(3)["hosts"].sum() / len(hosts)), 1),
    "top1_share_pct": round(100 * float(top.head(1)["hosts"].sum() / len(hosts)), 1),
}
Path("results/summary.json").write_text(json.dumps(stats, indent=2))
print(json.dumps({k: v for k, v in stats.items() if k != "data_sha256"}, indent=1))

THEMES = {
    "dark":  dict(bg="#0b1026", fg="#e8ecf8", c1="#f4a259", c2="#8ecae6", grey="#7a84a8", suffix=""),
    "light": dict(bg="white",   fg="#111111", c1="#e8890c", c2="#1f6fb4", grey="#9aa1b5", suffix="_light"),
}
for th in THEMES.values():
    plt.rcParams.update({"figure.facecolor": th["bg"], "axes.facecolor": th["bg"], "savefig.facecolor": th["bg"],
        "text.color": th["fg"], "axes.labelcolor": th["fg"], "xtick.color": th["fg"], "ytick.color": th["fg"],
        "axes.edgecolor": th["grey"], "font.size": 10})
    sfx = th["suffix"]
    # Figure 1: Orion from the front and from the side
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 4.0))
    s = (4.2 - ori["mag"]).clip(lower=0.3) * 22
    a1.scatter(ori["ra"], ori["dec"], s=s, c=th["c1"])
    a2.scatter(ori["ra"], ori["dist_ly"], s=s, c=th["c2"])
    for r in ori.itertuples():
        a1.annotate(r.label, (r.ra, r.dec), fontsize=7, xytext=(4, 3), textcoords="offset points")
        a2.annotate(r.label, (r.ra, r.dist_ly), fontsize=7, xytext=(4, 3), textcoords="offset points")
    a1.invert_xaxis(); a2.invert_xaxis()
    a1.set_title("What you see (the sky)", fontsize=10); a2.set_title("From the side (the depth)", fontsize=10)
    a1.set_xlabel("Right ascension (hours)"); a1.set_ylabel("Declination (degrees)")
    a2.set_xlabel("Right ascension (hours)"); a2.set_ylabel("Distance (light years)")
    fig.suptitle("The same stars of Orion, seen two ways", fontsize=11)
    fig.tight_layout(); fig.savefig(f"figures/fig1_orion_depth{sfx}.png", dpi=200); plt.close(fig)
    # Figure 2: how old is the light of the naked eye stars
    fig, ax = plt.subplots(figsize=(9, 4.2))
    grid = np.logspace(1, np.log10(ne["dist_ly"].max() * 1.05), 200)
    ax.plot(grid, [100 * (ne["dist_ly"] > g).mean() for g in grid], color=th["c1"], lw=2)
    for ly_, lab in [(57, "Moon landing"), (126, "1900"), (534, "Columbus"), (2026, "Year 1")]:
        ax.axvline(ly_, color=th["grey"], ls=":", lw=1)
        ax.text(ly_ * 1.05, 96, lab, fontsize=8, rotation=90, va="top", color=th["fg"])
    ax.set_xscale("log"); ax.set_ylim(0, 100)
    ax.set_xlabel("Light travel time (years, log scale)"); ax.set_ylabel("Stars whose light is older (%)")
    ax.set_title("How old is the light of the stars you can see?", pad=10)
    fig.tight_layout(); fig.savefig(f"figures/fig2_light_age{sfx}.png", dpi=200); plt.close(fig)
    # Figure 3: planet hosts by constellation
    fig, ax = plt.subplots(figsize=(9, 3.9))
    ax.barh(top["con_name"], top["hosts"], color=[th["c1"] if i < 3 else th["grey"] for i in range(len(top))])
    for i, v in enumerate(top["hosts"]): ax.text(v + 8, i, str(int(v)), va="center", fontsize=9)
    ax.invert_yaxis(); ax.set_xlabel("Known planet host stars")
    ax.set_title("Where in the sky we found planets", pad=10)
    fig.tight_layout(); fig.savefig(f"figures/fig3_hosts_by_constellation{sfx}.png", dpi=200); plt.close(fig)
print("Done.")
