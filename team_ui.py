# /// script
# requires-python = ">=3.9"
# dependencies = ["textual"]
# ///

from textual.app import App
from textual.widgets import Button, Footer, Header

class HelloApp(App):
    BINDINGS = [("q", "quit", "quit")]

    def compose(self):
        yield Header()
        yield Footer()
        yield Button("Hello", variant="warning")

    def on_button_pressed(self, event: Button.Pressed):
        pass

hi = HelloApp()
hi.run()