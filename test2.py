# /// script
# requires-python = ">=3.9"
# dependencies = ["plotext"]
# ///

import plotext as plt


pizzas = ["Sausage", "Pepperoni", "Mushrooms", "Cheese", "Chicken", "Beef"]
percentages1 = [14, 36, 11]
p2 = [8, 7, 4]

plt.bar(pizzas, percentages1+p2, orientation = "horizontal", width = 2 / 5) # or in short orientation = 'h'
plt.title("Most Favoured Pizzas in the World")
plt.show()