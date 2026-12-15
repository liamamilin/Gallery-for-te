from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
def main() -> None:
    p = Path("_tmp.tif"); data = np.arange(64, dtype=np.uint8).reshape(8, 8)
    profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
               "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
    with rasterio.open(p, "w", **profile) as ds: ds.write(data, 1)
    assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
