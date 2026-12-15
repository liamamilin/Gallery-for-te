from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main() -> None:
    fig, ax = plt.subplots(); im = ax.imshow(np.arange(16).reshape(4, 4)); fig.colorbar(im)
    p = Path("_tmp_im.png"); fig.savefig(p); plt.close(fig); assert p.exists(); p.unlink(); print("PASS")
if __name__ == "__main__": main()
