import rasterio
from rasterio.transform import from_origin
def main() -> None:
    transform = from_origin(100, 200, 10, 10)
    x, y = rasterio.transform.xy(transform, 0, 0, offset="ul")
    r, c = rasterio.transform.rowcol(transform, x, y)
    assert (r, c) == (0, 0); print("PASS")
if __name__ == "__main__": main()
