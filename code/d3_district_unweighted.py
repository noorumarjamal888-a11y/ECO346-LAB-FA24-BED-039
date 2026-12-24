"""ECO346 Lab, D3 | FA24-BED-039: unweighted district shares beside weighted. Run from the repo root."""
import io, os, requests
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import mapclassify as mc
matplotlib.rcParams["svg.fonttype"] = "none"
os.makedirs("figures", exist_ok=True)
B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
dist = gpd.read_file(io.BytesIO(requests.get(B + "geo/pak_districts_pslm2019.gpkg").content))
hh = pd.read_csv(B + "pslm_hh_subset.csv")
codes = pd.read_csv(B + "geo/pslm2019_district_codes.csv")

N = 39; k = ((N - 1) % 126) + 1; focus = codes.iloc[k - 1]
print("Focus district:", k, focus.dist_code, focus.pslm_name)

hh["fi"] = np.where(hh.fies_raw.notna(), (hh.fies_raw >= 4).astype(float), np.nan)
v = hh[hh.fies_raw.notna()].copy()
w = (v.assign(wx=v.hhweight * v.fi).groupby("dist_code")[["wx", "hhweight"]].sum())
res = pd.DataFrame({"weighted": 100 * w.wx / w.hhweight,
                    "unweighted": 100 * v.groupby("dist_code").fi.mean(),
                    "n_hh": hh.groupby("dist_code").size()}).dropna().reset_index()
fw = mc.FisherJenks(res.weighted.values, k=5); fu = mc.FisherJenks(res.unweighted.values, k=5)
res["w_cls"] = fw.yb + 1; res["u_cls"] = fu.yb + 1
print("Weighted breaks:", np.round(fw.bins, 1), "min", round(res.weighted.min(), 1), "counts", fw.counts)
print("Unweighted breaks:", np.round(fu.bins, 1), "min", round(res.unweighted.min(), 1), "counts", fu.counts)
f = res[res.dist_code == focus.dist_code].iloc[0]
print("FOCUS", focus.pslm_name, f.to_dict())
d = res.unweighted - res.weighted
print("Districts changing class:", int((res.w_cls != res.u_cls).sum()), "| median abs gap", round(d.abs().median(), 1),
      "| max abs gap", round(d.abs().max(), 1), "| unweighted lower in", int((d < 0).sum()), "higher in", int((d > 0).sum()))
fh = v[v.dist_code == focus.dist_code]
print(fh.groupby("fi").hhweight.agg(["count", "mean"]))
res.to_csv("figures/d3_district_results.csv", index=False)
m = dist.merge(res, on="dist_code", how="left").to_crs("EPSG:8857")
m["share"] = m.weighted
COL = ['#ffffb2', '#fecc5c', '#fd8d3c', '#f03b20', '#bd0026']

def classmap(ax, col, bins, lowest, title):
    ns = m[m.share.isna()]
    ns.plot(ax=ax, color="lightgray", edgecolor="white", linewidth=.3)
    for _, r in ns.iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), fontsize=5, ha="center", color="#444")
    for c in range(1, 6):
        s = m[m[col] == c]
        if len(s): s.plot(ax=ax, color=COL[c - 1], edgecolor="white", linewidth=.3)
    sm = m[m.n_hh < 50]
    sm.plot(ax=ax, facecolor="none", edgecolor="black", hatch="////", linewidth=.4)
    lo = [lowest] + list(bins[:-1])
    lab = [f"{a:.1f} to {b:.1f}" for a, b in zip(lo, bins)]
    h = [Patch(facecolor=COL[i], label=lab[i]) for i in range(5)]
    h += [Patch(facecolor="lightgray", label="Not surveyed (no data)"),
          Patch(facecolor="white", edgecolor="black", hatch="////", label="Fewer than 50 households")]
    ax.legend(handles=h, title="Food-insecure households (%)", loc="upper center",
              bbox_to_anchor=(0.5, 0.02), ncol=1, fontsize=7.5, title_fontsize=8, frameon=False)
    ax.set_title(title, fontsize=9.5); ax.axis("off")

fig, axs = plt.subplots(1, 2, figsize=(15, 7.5))
T = "Share of food-insecure households (FIES >= 4), by district\n"
src = " | Source: PBS PSLM 2019-20 | Projection: Equal Earth (EPSG:8857)"
classmap(axs[0], "w_cls", fw.bins, res.weighted.min(), T + "(a) Weighted, Fisher-Jenks" + src)
classmap(axs[1], "u_cls", fu.bins, res.unweighted.min(), T + "(b) Unweighted, Fisher-Jenks" + src)
fig.savefig("figures/d3_weighted_vs_unweighted.svg", bbox_inches="tight")
fig.savefig("/tmp/d3.png", dpi=80, bbox_inches="tight")
