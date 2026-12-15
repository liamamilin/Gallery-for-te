from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import geopandas as gpd
from shapely.geometry import Point
def main() -> None:
    gdf = gpd.GeoDataFrame({"id": [1, 2]}, geometry=[Point(0, 0), Point(1, 1)], crs="EPSG:4326")
    ax = gdf.plot(); p = Path("_tmp_gpd.png"); ax.figure.savefig(p); p.unlink(missing_ok=True)
    assert ax is not None; print("PASS")
if __name__ == "__main__": main()
