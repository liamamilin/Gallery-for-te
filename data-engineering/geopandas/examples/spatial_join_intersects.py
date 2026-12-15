import geopandas as gpd
from shapely.geometry import Point, box
def main() -> None:
    pts = gpd.GeoDataFrame({"id": [1]}, geometry=[Point(0.5, 0.5)], crs="EPSG:4326")
    polys = gpd.GeoDataFrame({"zone": ["A"]}, geometry=[box(0, 0, 1, 1)], crs="EPSG:4326")
    out = gpd.sjoin(pts, polys, predicate="intersects")
    assert out.iloc[0]["zone"] == "A"; print("PASS")
if __name__ == "__main__": main()
