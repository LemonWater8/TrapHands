# entities.py

import random

from settings import DIRECTIONS


class RandomEnemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.direction = random.choice(DIRECTIONS)


class TrackingEnemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.move_counter = 0
