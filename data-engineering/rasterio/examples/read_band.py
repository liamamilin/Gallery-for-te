from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
def main() -> None:
    p = Path("_tmp_b.tif"); arr = np.ones((8, 8), np.uint8)
    profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
               "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
    with rasterio.open(p, "w", **profile) as ds: ds.write(arr, 1)
    with rasterio.open(p) as ds: data = ds.read(1)
    p.unlink(); assert data.shape == (8, 8); print("PASS")
if __name__ == "__main__": main()
