# maze.py

import random

from settings import MAZE_COLS, MAZE_ROWS


class MazeGenerator:
    def __init__(self, cols=MAZE_COLS, rows=MAZE_ROWS):
        self.cols = cols
        self.rows = rows
        self.maze = [
            [1 for _ in range(cols)]
            for _ in range(rows)
        ]

    def generate_base_maze(self):
        start_x = 1
        start_y = 1
        self.maze[start_y][start_x] = 0

        stack = [(start_x, start_y)]

        directions = [
            (0, -2),
            (0, 2),
            (-2, 0),
            (2, 0),
        ]

        while stack:
            x, y = stack[-1]
            candidates = []

            for dx, dy in directions:
                nx = x + dx
                ny = y + dy

                if (
                    1 <= nx < self.cols - 1
                    and 1 <= ny < self.rows - 1
                    and self.maze[ny][nx] == 1
                ):
                    candidates.append((nx, ny, dx, dy))

            if candidates:
                nx, ny, dx, dy = random.choice(candidates)

                wall_x = x + dx // 2
                wall_y = y + dy // 2

                self.maze[wall_y][wall_x] = 0
                self.maze[ny][nx] = 0

                stack.append((nx, ny))
            else:
                stack.pop()

    def add_loops(self, attempts=18):
        for _ in range(attempts):
            x = random.randint(1, self.cols - 2)
            y = random.randint(1, self.rows - 2)

            if self.maze[y][x] != 1:
                continue

            horizontal = (
                self.maze[y][x - 1] == 0
                and self.maze[y][x + 1] == 0
            )

            vertical = (
                self.maze[y - 1][x] == 0
                and self.maze[y + 1][x] == 0
            )

            if (horizontal or vertical) and random.random() < 0.70:
                self.maze[y][x] = 0

    def add_open_areas(self, count=2):
        for _ in range(count):
            center_x = random.randrange(3, self.cols - 2, 2)
            center_y = random.randrange(3, self.rows - 2, 2)

            positions = [
                (center_x, center_y),
                (center_x - 1, center_y),
                (center_x + 1, center_y),
                (center_x, center_y - 1),
                (center_x, center_y + 1),
            ]

            for x, y in positions:
                if (
                    1 <= x < self.cols - 1
                    and 1 <= y < self.rows - 1
                ):
                    self.maze[y][x] = 0

    def generate(self):
        self.generate_base_maze()
        self.add_loops(attempts=18)
        self.add_open_areas(count=2)
        return self.maze
