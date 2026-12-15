from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
def main() -> None:
    p = Path("_tmp_p.tif")
    profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
               "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
    with rasterio.open(p, "w", **profile) as ds: ds.write(np.zeros((8, 8), np.uint8), 1)
    with rasterio.open(p) as ds:
        assert ds.width == 8 and ds.count == 1
    p.unlink(); print("PASS")
if __name__ == "__main__": main()
