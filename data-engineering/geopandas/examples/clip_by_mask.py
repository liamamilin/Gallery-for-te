import geopandas as gpd
from shapely.geometry import LineString, box
def main() -> None:
    lines = gpd.GeoDataFrame(geometry=[LineString([(0, 0), (2, 2)])], crs="EPSG:4326")
    mask = gpd.GeoDataFrame(geometry=[box(0.5, 0.5, 1.5, 1.5)], crs="EPSG:4326")
    out = gpd.clip(lines, mask); print(out); assert not out.empty; print("PASS")
if __name__ == "__main__": main()
