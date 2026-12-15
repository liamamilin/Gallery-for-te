import geopandas as gpd
from shapely.geometry import box
def main() -> None:
    gdf = gpd.GeoDataFrame({"region": ["E", "E", "W"]}, geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1), box(3, 0, 4, 1)])
    out = gdf.dissolve(by="region"); print(out); assert len(out) == 2; print("PASS")
if __name__ == "__main__": main()
