# /// script
# requires-python = ">=3.9"
# dependencies = ["textual", "textual_plotext"]
# ///

from textual.app import App, ComposeResult
from textual_plotext import PlotextPlot
from textual.containers import Horizontal, Vertical

def plot_stats_bar(labels, healths, damages, numbers, values, health_max, damage_max, number_max, value_max):

    def plot_bar_fun(labels, values, maxi):
        plot = PlotextPlot()
        plot.plt.bar(labels, values, color="blue", orientation="horizontal", width=0.6)
        plot.plt.xlim(0, maxi)
        return plot.plt
    
    def subploter4(labels, hlt, dam, num, val, hm, dm, nm, vm):
        plot = PlotextPlot()
        plot.plt.subplots(2, 2)
        plot.plt.subplot(1, 1)
        plot.plt.bar(labels, hlt, color="blue", orientation="horizontal", width=0.6)
        plot.plt.xlim(0, hm)
        plot.plt.subplot(1, 2)
        plot.plt.bar(labels, dam, color="blue", orientation="horizontal", width=0.6)
        plot.plt.xlim(0, dm)
        plot.plt.subplot(2, 1)
        plot.plt.bar(labels, num, color="blue", orientation="horizontal", width=0.6)
        plot.plt.xlim(0, nm)
        plot.plt.subplot(2, 2)
        plot.plt.bar(labels, val, color="blue", orientation="horizontal", width=0.6)
        plot.plt.xlim(0, vm)
        return plot
    
    class PlotApp(App[None]):
        labels = 0
        healths = 0
        damages = 0
        numbers = 0
        values = 0
        hm = 0
        dm = 0
        nm = 0
        vm = 0

        def __init__(self, labels, healths, damages, numbers, values, hm, dm, nm, vm, driver_class = None, css_path = None, watch_css = False, ansi_color = False):
            self.labels = labels
            self.healths = healths
            self.damages = damages
            self.numbers = numbers
            self.values = values
            self.hm, self.dm, self.nm, self.vm = hm, dm, nm, vm
            super().__init__(driver_class, css_path, watch_css, ansi_color)

        def compose(self):
            yield subploter4(self.labels, self.healths, self.damages, self.numbers, self.values, self.hm, self.dm, self.nm, self.vm)

    hi = PlotApp(labels, healths, damages, numbers, values, health_max, damage_max, number_max, value_max)
    hi.run()


