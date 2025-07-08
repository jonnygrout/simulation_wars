# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt
import time
bar_labels = list("helo")
bar_h = [40, 87]
bar_h2 = [8, 6]
ht = max(bar_h+bar_h2)
barhh = bar_h + bar_h2

plt.bar(bar_labels, barhh, label="Health", color="Blue", orientation="h", width=0.6)
plt.xlim(0, 100)
plt.show()