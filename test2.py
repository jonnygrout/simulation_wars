# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt

pizza_t = ["Hawian", "Hawian", "MEGA PINEAPPLE"]
boys = [100, 100, 100]
girls = [50, 55, 51]

plt.simple_multiple_bar(pizza_t, [boys, girls], labels=["Boys", "Girls"])
plt.show()