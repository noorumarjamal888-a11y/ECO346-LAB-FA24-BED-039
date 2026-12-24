"""ECO346 Lab, W1 | FA24-BED-039: solar share 2018 beside 2023. Run from the repo root."""
import io, os, requests
import pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
matplotlib.rcParams["svg.fonttype"] = "none"
os.makedirs("figures", exist_ok=True)
B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
world = gpd.read_file(io.BytesIO(requests.get(B + "geo/world_ne110.gpkg").content))
solar = pd.read_csv(B + "external/owid_energy_solar.csv")
cty = pd.read_csv(B + "countries.csv")
N = 39; focus = cty.iloc[(N - 1) % 217]; BEST = "ISO_A3_EH"

def joined(year):
    d = solar[(solar.year == year) & solar.solar_share_elec.notna() & solar.iso_code.notna()]
    d = d[~d.iso_code.astype(str).str.startswith("OWID_")]
    m = world.merge(d[["iso_code", "solar_share_elec"]], left_on=BEST, right_on="iso_code", how="left")
    val = d.loc[d.iso_code == focus.iso3, "solar_share_elec"].tolist()
    print(year, "map units with value:", m.solar_share_elec.notna().sum(), "of", len(world),
          "|", focus.country, val)
    return m

maps = {y: joined(y) for y in (2018, 2023)}
vmax = max(m.solar_share_elec.max() for m in maps.values())
print("Shared colour limits: 0 to", round(vmax, 3))
fig, axs = plt.subplots(1, 2, figsize=(18, 6))
for ax, (year, m) in zip(axs, maps.items()):
    g = m[m.CONTINENT != "Antarctica"].to_crs("EPSG:8857")
    g[g.solar_share_elec.isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=.3)
    g[g.solar_share_elec.notna()].plot(ax=ax, column="solar_share_elec", cmap="YlOrRd", vmin=0, vmax=vmax,
        edgecolor="white", linewidth=.3, legend=True,
        legend_kwds={"label": "Solar share of electricity (%)", "orientation": "horizontal", "shrink": .6, "pad": .02})
    ax.legend(handles=[Patch(facecolor="lightgray", label="No data")], loc="lower left", frameon=False)
    ax.set_title(f"Solar share of electricity generation, {year}\nSource: Our World in Data (Ember) | "
                 "Projection: Equal Earth (EPSG:8857)", fontsize=11)
    ax.axis("off")
fig.savefig("figures/w1_solar_2018_vs_2023.svg", bbox_inches="tight")
fig.savefig("/tmp/w1.png", dpi=70, bbox_inches="tight")
