import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
def main() -> None:
    src = np.ones((8, 8), np.float32); dst = np.zeros((4, 4), np.float32)
    reproject(source=src, destination=dst,
              src_transform=from_origin(0, 8, 1, 1), src_crs="EPSG:4326",
              dst_transform=from_origin(0, 8, 2, 2), dst_crs="EPSG:4326",
              resampling=Resampling.nearest)
    assert dst.shape == (4, 4) and dst.sum() > 0; print("PASS")
if __name__ == "__main__": main()
