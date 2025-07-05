# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import time
x = []
y = []
for w in range(10):
    x.append(w)
    y.append(w^2)

    plt.clear_data()
    plt.plot(x, y, color="Green", marker="xhd")
    plt.plot(y, x, color="Red")
    plt.clear_terminal()
    plt.show()
    time.sleep(0.2)