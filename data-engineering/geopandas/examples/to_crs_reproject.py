import geopandas as gpd
from shapely.geometry import Point
def main() -> None:
    gdf = gpd.GeoDataFrame(geometry=[Point(120, 30)], crs="EPSG:4326")
    out = gdf.to_crs(3857); print(out.crs); assert out.crs.to_epsg() == 3857; print("PASS")
if __name__ == "__main__": main()
