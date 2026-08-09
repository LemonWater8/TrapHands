from kivy.app import App
from kivy.utils import platform

from ui import TrapHandsGame


class TrapHandsApp(App):
    def build(self):
        self.title = "TrapHands"
        return TrapHandsGame()


if __name__ == "__main__":
    TrapHandsApp().run()