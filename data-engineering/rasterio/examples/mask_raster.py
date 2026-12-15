from pathlib import Path
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.transform import from_origin
from shapely.geometry import mapping, box
def main() -> None:
    p = Path("_tmp_m.tif")
    profile = {"driver": "GTiff", "height": 8, "width": 8, "count": 1, "dtype": "uint8",
               "crs": "EPSG:4326", "transform": from_origin(0, 8, 1, 1)}
    with rasterio.open(p, "w", **profile) as ds: ds.write(np.full((8, 8), 5, np.uint8), 1)
    with rasterio.open(p) as ds:
        out, _ = mask(ds, [mapping(box(1, 1, 3, 3))], crop=True)
    p.unlink(); assert out.size > 0; print("PASS")
if __name__ == "__main__": main()
