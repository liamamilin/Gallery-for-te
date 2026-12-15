import numpy as np
import plotly.express as px
def main() -> None:
    fig = px.imshow(np.arange(9).reshape(3, 3)); assert len(fig.data) == 1; print("PASS")
if __name__ == "__main__": main()
