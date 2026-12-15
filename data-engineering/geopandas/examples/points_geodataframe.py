import geopandas as gpd
from shapely.geometry import Point
def main() -> None:
    gdf = gpd.GeoDataFrame({"id": [1, 2, 3]}, geometry=[Point(0, 0), Point(1, 1), Point(2, 0)], crs="EPSG:4326")
    print(gdf); assert len(gdf) == 3 and gdf.crs.to_epsg() == 4326; print("PASS")
if __name__ == "__main__": main()
