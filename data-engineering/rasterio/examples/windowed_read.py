from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.transform import from_origin
def main() -> None:
    p = Path("_tmp_w.tif"); arr = np.arange(64, dtype=np.uint8).reshape(8, 8)
    profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
               "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
    with rasterio.open(p, "w", **profile) as ds: ds.write(arr, 1)
    with rasterio.open(p) as ds: block = ds.read(1, window=Window(0, 0, 2, 2))
    p.unlink(); assert block.shape == (2, 2); print("PASS")
if __name__ == "__main__": main()
