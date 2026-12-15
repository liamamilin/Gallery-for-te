import geopandas as gpd
from shapely.geometry import Point
def main() -> None:
    gdf = gpd.GeoDataFrame(geometry=[Point(0, 0)], crs="EPSG:3857")
    out = gdf.copy(); out["geometry"] = gdf.buffer(10)
    assert out.geom_type.iloc[0] == "Polygon"; print("PASS")
if __name__ == "__main__": main()
