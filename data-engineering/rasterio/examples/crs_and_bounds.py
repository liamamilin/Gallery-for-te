from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
def main() -> None:
    p = Path("_tmp_c.tif")
    profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
               "crs": "EPSG:4326", "transform": from_origin(10, 20, 1, 1)}
    with rasterio.open(p, "w", **profile) as ds: ds.write(np.zeros((8, 8), np.uint8), 1)
    with rasterio.open(p) as ds:
        assert ds.crs.to_epsg() == 4326 and ds.bounds.left == 10
    p.unlink(); print("PASS")
if __name__ == "__main__": main()
