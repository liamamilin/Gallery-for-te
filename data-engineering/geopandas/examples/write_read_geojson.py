from pathlib import Path
import geopandas as gpd
from shapely.geometry import Point
def main() -> None:
    p = Path("_tmp.geojson")
    gdf = gpd.GeoDataFrame({"n": ["a", "b"]}, geometry=[Point(0, 0), Point(1, 1)], crs="EPSG:4326")
    gdf.to_file(p, driver="GeoJSON"); back = gpd.read_file(p); p.unlink(missing_ok=True)
    assert len(back) == 2; print("PASS")
if __name__ == "__main__": main()
