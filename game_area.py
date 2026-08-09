# game_area.py

import math
import random
from collections import deque

from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Ellipse, Triangle, Line
from kivy.uix.label import Label
from kivy.uix.widget import Widget

from entities import RandomEnemy, TrackingEnemy
from maze import MazeGenerator
from settings import (
    MAZE_COLS,
    MAZE_ROWS,
    MAX_STAGE,
    INITIAL_LIVES,
    BASE_MOVE_INTERVAL,
    STAGE_TIME_LIMIT,
    HIT_BOMB_WINDOW,
    A_BUTTON_COOLDOWN,
    HIT_BOMB_SUCCESS_PAUSE,
    TRACKING_MOVE_DIVISOR,
    STAGE_SETTINGS,
    DIRECTIONS,
)


class GameArea(Widget):
    def __init__(
        self,
        main_game,
        status_label,
        stage_label,
        time_label,
        life_label,
        **kwargs
    ):
        super().__init__(**kwargs)

        self.main_game = main_game
        self.status_label = status_label
        self.stage_label = stage_label
        self.time_label = time_label
        self.life_label = life_label

        self.stage = 1
        self.lives = INITIAL_LIVES

        self.maze = []

        self.player_x = 1
        self.player_y = 1
        self.direction = (0, -1)

        self.manual_direction_pending = False


        self.item_x = 1
        self.item_y = 1
        self.item_collected = False

        self.exit_x = None
        self.exit_y = None

        self.random_enemies = []
        self.tracking_enemies = []

        self.game_finished = False
        self.stage_transition = False
        self.countdown_active = False

        self.hit_pending = False
        self.hit_bomb_recovery = False
        self.hit_target = None
        self.hit_event = None

        self.a_ready = True
        self.a_cooldown_event = None

        self.stage_time = STAGE_TIME_LIMIT

        # Store the remaining time of each cleared stage.
        self.cleared_stage_times = []

        self.game_event = None
        self.timer_event = None

        self.countdown_events = []


        self.exit_label = Label(
            text="N",
            font_size="20sp",
            bold=True,
            color=(0, 0, 0, 1),
            size_hint=(None, None),
            opacity=0,
        )


        self.add_widget(self.exit_label)

        self.bind(pos=self.redraw, size=self.redraw)

    # ========================================================
    # Game initialization
    # ========================================================

    def new_game(self):
        self.stage = 1
        self.lives = INITIAL_LIVES

        # A new run always starts with an empty score stock.
        self.cleared_stage_times = []

        self.update_life_label()
        self.start_stage()

    # ========================================================
    # Stage configuration
    # ========================================================

    def get_stage_config(self):
        return STAGE_SETTINGS[self.stage]

    def get_move_interval(self):
        speed = self.get_stage_config()["speed"]
        return BASE_MOVE_INTERVAL / speed

    # ========================================================
    # Floor positions
    # ========================================================

    def get_floor_positions(self):
        positions = []

        for y in range(1, MAZE_ROWS - 1):
            for x in range(1, MAZE_COLS - 1):
                if self.maze[y][x] == 0:
                    positions.append((x, y))

        return positions

    # ========================================================
    # Stage start
    # ========================================================

    def start_stage(self):
        self.stop_all_events()

        self.game_finished = False
        self.stage_transition = False
        self.countdown_active = True

        self.hit_pending = False
        self.hit_target = None
        self.hit_bomb_recovery = False

        self.a_ready = True
        self.stage_time = STAGE_TIME_LIMIT

        generator = MazeGenerator()
        self.maze = generator.generate()

        floor_positions = self.get_floor_positions()

        player_position = random.choice(floor_positions)
        self.player_x = player_position[0]
        self.player_y = player_position[1]
        self.direction = random.choice(DIRECTIONS)
        self.manual_direction_pending = False
        item_candidates = [
            position
            for position in floor_positions
            if position != player_position
        ]

        item_position = random.choice(item_candidates)
        self.item_x = item_position[0]
        self.item_y = item_position[1]
        self.item_collected = False

        self.exit_x = None
        self.exit_y = None
        self.exit_label.opacity = 0

        self.create_enemies(
            floor_positions,
            player_position,
            item_position,
        )

        self.stage_label.text = f"STAGE {self.stage} / {MAX_STAGE}"
        self.status_label.text = "GET THE HAND"

        self.update_life_label()
        self.update_time_label()

        self.redraw()
        self.start_countdown()

    # ========================================================
    # Enemy creation
    # ========================================================

    def create_enemies(
        self,
        floor_positions,
        player_position,
        item_position,
    ):
        config = self.get_stage_config()

        candidates = [
            position
            for position in floor_positions
            if (
                position != player_position
                and position != item_position
            )
        ]

        random.shuffle(candidates)

        self.random_enemies = []
        self.tracking_enemies = []

        index = 0

        for _ in range(config["random_enemies"]):
            if index >= len(candidates):
                break

            x, y = candidates[index]
            index += 1

            self.random_enemies.append(RandomEnemy(x, y))

        for _ in range(config["tracking_enemies"]):
            if index >= len(candidates):
                break

            x, y = candidates[index]
            index += 1

            self.tracking_enemies.append(TrackingEnemy(x, y))

    # ========================================================
    # Countdown
    # ========================================================

    def start_countdown(self):
        self.countdown_active = True
        self.countdown_value = 3

        self.main_game.show_countdown_overlay("3")

        self.status_label.text = (
            f"STAGE {self.stage} STARTS IN..."
        )

        event = Clock.schedule_once(
            self.countdown_step,
            1.0,
        )

        self.countdown_events.append(event)

    def countdown_step(self, dt):
        self.countdown_value -= 1

        if self.countdown_value > 0:
            self.main_game.show_countdown_overlay(
                str(self.countdown_value)
            )

            event = Clock.schedule_once(
                self.countdown_step,
                1.0,
            )

            self.countdown_events.append(event)
            return

        self.main_game.show_countdown_overlay(
            "STAERT"
        )

        event = Clock.schedule_once(
            self.finish_countdown,
            0.6,
        )

        self.countdown_events.append(event)

    def finish_countdown(self, dt):
        self.countdown_events.clear()

        self.main_game.hide_countdown_overlay()
        self.countdown_active = False

        self.status_label.text = "GET THE HAND"

        self.start_game_events()

    def start_game_events(self):
        self.game_event = Clock.schedule_interval(
            self.game_tick,
            self.get_move_interval(),
        )

        self.timer_event = Clock.schedule_interval(
            self.timer_tick,
            0.1,
        )

    def stop_all_events(self):
        if self.game_event is not None:
            self.game_event.cancel()
            self.game_event = None

        if self.timer_event is not None:
            self.timer_event.cancel()
            self.timer_event = None

        if self.hit_event is not None:
            self.hit_event.cancel()
            self.hit_event = None

        if self.a_cooldown_event is not None:
            self.a_cooldown_event.cancel()
            self.a_cooldown_event = None

        for event in self.countdown_events:
            event.cancel()

        self.countdown_events.clear()

    # ========================================================
    # Stage timer
    # ========================================================

    def timer_tick(self, dt):
        if (
            self.game_finished
            or self.stage_transition
            or self.countdown_active
            or self.hit_pending
            or self.hit_bomb_recovery
            or self.main_game.overlay_active
        ):
            return

        self.stage_time -= dt

        if self.stage_time <= 0:
            self.stage_time = 0
            self.update_time_label()
            self.lose_life("TIME OVER")
            return

        self.update_time_label()

    def update_time_label(self):
        display_time = max(
            0,
            math.ceil(self.stage_time),
        )

        self.time_label.text = (
            f"TIME {display_time:02d}"
        )

    # ========================================================
    # Life
    # ========================================================

    def update_life_label(self):
        self.life_label.text = (
            f"LIFE {self.lives}"
        )

    def lose_life(self, reason):
        if (
            self.stage_transition
            or self.game_finished
        ):
            return

        self.stage_transition = True
        self.stop_all_events()

        self.lives -= 1
        self.update_life_label()

        if self.lives <= 0:
            self.game_finished = True
            self.main_game.show_game_over()
            return

        self.status_label.text = reason

        Clock.schedule_once(
            self.restart_current_stage,
            1.0,
        )

    def restart_current_stage(self, dt):
        self.main_game.hide_enemy_contact()
        self.start_stage()

    # ========================================================
    # D-pad
    # ========================================================

    def set_direction(self, direction):
        # Always accept D-pad input while the game object exists.
        # Do not test walls here; wall handling belongs to move_player().
        self.direction = direction
        self.manual_direction_pending = True

        if self.maze:
            self.redraw()

    # ========================================================
    # A button
    # ========================================================

    def press_a(self):
        # A is meaningful only during the emergency hit-bomb window.
        # A valid hit-bomb press must never be rejected by a stale
        # cooldown state from an earlier, unrelated press.
        if (
            self.game_finished
            or self.stage_transition
            or self.countdown_active
            or self.hit_bomb_recovery
        ):
            return

        if (
            self.hit_pending
            and self.hit_target is not None
        ):
            self.destroy_hit_enemy()
            return

        # Outside the hit-bomb window, keep the short anti-spam cooldown.
        if not self.a_ready:
            return

        self.a_ready = False

        self.a_cooldown_event = Clock.schedule_once(
            self.reset_a_button,
            A_BUTTON_COOLDOWN,
        )

    def reset_a_button(self, dt):
        self.a_ready = True
        self.a_cooldown_event = None

    # ========================================================
    # Emergency hit bomb
    # ========================================================

    def begin_hit(self, enemy):
        if self.hit_pending:
            return

        # The player and enemy are already on the same tile here.
        # Do not show the enemy artwork yet.
        # First open the emergency hit-bomb input window.
        self.hit_pending = True
        self.hit_target = enemy

        self.status_label.text = "PRESS A!"

        self.hit_event = Clock.schedule_once(
            self.hit_bomb_failed,
            HIT_BOMB_WINDOW,
        )

    def destroy_hit_enemy(self):
        if not self.hit_pending:
            return

        if self.hit_event is not None:
            self.hit_event.cancel()
            self.hit_event = None

        target = self.hit_target

        # The hit-bomb succeeded.
        # Clear the pending collision state before starting the effect.
        self.hit_target = None
        self.hit_pending = False
        self.hit_bomb_recovery = True

        # Permanently remove only the enemy involved in this collision.
        if target in self.random_enemies:
            self.random_enemies.remove(target)

        elif target in self.tracking_enemies:
            self.tracking_enemies.remove(target)

        self.status_label.text = "ESCAPED!"

        # Success sequence:
        # useitem.png -> soft flash -> 0.5 second recovery pause.
        self.main_game.show_hit_bomb_success()

        self.redraw()

        Clock.schedule_once(
            self.finish_hit_bomb_recovery,
            HIT_BOMB_SUCCESS_PAUSE,
        )

    def finish_hit_bomb_recovery(self, dt):
        self.main_game.hide_hit_bomb_success()
        self.hit_bomb_recovery = False

        if not self.game_finished and not self.stage_transition:
            if self.item_collected:
                self.status_label.text = "FIND THE ELEVATOR"
            else:
                self.status_label.text = "GET THE HAND"

    def hit_bomb_failed(self, dt):
        self.hit_event = None

        # Keep a reference long enough to determine which artwork to show.
        failed_enemy = self.hit_target

        # The emergency hit-bomb has now definitively failed.
        self.hit_pending = False
        self.hit_target = None

        if failed_enemy is not None:
            enemy_type = (
                1
                if failed_enemy in self.random_enemies
                else 2
            )

            # Failure sequence:
            # enemy artwork -> lose one life -> restart current stage.
            self.main_game.show_enemy_contact(
                enemy_type
            )

        self.lose_life("MISS")

    # ========================================================
    # Walkability
    # ========================================================

    def is_walkable(self, x, y):
        if not (
            0 <= x < MAZE_COLS
            and 0 <= y < MAZE_ROWS
        ):
            return False

        return self.maze[y][x] == 0

    # ========================================================
    # Main game tick
    # ========================================================

    def game_tick(self, dt):
        if (
            self.game_finished
            or self.stage_transition
            or self.countdown_active
            or self.hit_pending
            or self.hit_bomb_recovery
            or self.main_game.overlay_active
        ):
            return

        old_player = (
            self.player_x,
            self.player_y,
        )

        old_random_positions = {
            id(enemy): (enemy.x, enemy.y)
            for enemy in self.random_enemies
        }

        old_tracking_positions = {
            id(enemy): (enemy.x, enemy.y)
            for enemy in self.tracking_enemies
        }

        self.move_player()

        enemy = self.find_colliding_enemy()

        if enemy is not None:
            self.begin_hit(enemy)
            self.redraw()
            return

        self.move_random_enemies()

        enemy = self.find_colliding_enemy()

        if enemy is not None:
            self.begin_hit(enemy)
            self.redraw()
            return

        self.move_tracking_enemies()

        enemy = self.find_colliding_enemy()

        if enemy is not None:
            self.begin_hit(enemy)
            self.redraw()
            return

        new_player = (
            self.player_x,
            self.player_y,
        )

        for enemy in self.random_enemies:
            old_enemy = old_random_positions.get(
                id(enemy)
            )

            if old_enemy is None:
                continue

            new_enemy = (
                enemy.x,
                enemy.y,
            )

            if (
                old_player == new_enemy
                and old_enemy == new_player
            ):
                self.begin_hit(enemy)
                self.redraw()
                return

        for enemy in self.tracking_enemies:
            old_enemy = old_tracking_positions.get(
                id(enemy)
            )

            if old_enemy is None:
                continue

            new_enemy = (
                enemy.x,
                enemy.y,
            )

            if (
                old_player == new_enemy
                and old_enemy == new_player
            ):
                self.begin_hit(enemy)
                self.redraw()
                return

        self.redraw()

    # ========================================================
    # Player movement
    # ========================================================

    def move_player(self):
        dx, dy = self.direction

        next_x = (
            self.player_x + dx
        )

        next_y = (
            self.player_y + dy
        )

        # ----------------------------------------------------
        # The selected direction is open.
        # ----------------------------------------------------

        if self.is_walkable(
            next_x,
            next_y,
        ):
            self.player_x = next_x
            self.player_y = next_y
            self.manual_direction_pending = False

        # ----------------------------------------------------
        # A fresh manual direction points into a wall.
        # ----------------------------------------------------

        elif self.manual_direction_pending:
            # Keep the requested facing direction for this tick.
            # This prevents the automatic movement clock from reversing
            # the triangle immediately after LEFT/RIGHT is pressed.
            self.manual_direction_pending = False

        # ----------------------------------------------------
        # Normal automatic wall collision.
        # ----------------------------------------------------

        else:
            self.direction = (
                -dx,
                -dy,
            )

            reverse_x = (
                self.player_x
                + self.direction[0]
            )

            reverse_y = (
                self.player_y
                + self.direction[1]
            )

            if self.is_walkable(
                reverse_x,
                reverse_y,
            ):
                self.player_x = reverse_x
                self.player_y = reverse_y

        self.check_object_collision()

    # ========================================================
    # Random enemy movement
    # ========================================================

    def move_random_enemies(self):
        for enemy in self.random_enemies:
            possible = []

            for direction in DIRECTIONS:
                dx, dy = direction

                nx = enemy.x + dx
                ny = enemy.y + dy

                if self.is_walkable(nx, ny):
                    possible.append(direction)

            if not possible:
                continue

            enemy.direction = random.choice(possible)

            dx, dy = enemy.direction

            enemy.x += dx
            enemy.y += dy

    # ========================================================
    # Tracking enemy movement
    # ========================================================

    def move_tracking_enemies(self):
        for enemy in self.tracking_enemies:
            enemy.move_counter += 1

            if (
                enemy.move_counter
                < TRACKING_MOVE_DIVISOR
            ):
                continue

            enemy.move_counter = 0

            next_position = (
                self.get_next_shortest_step(
                    enemy.x,
                    enemy.y,
                    self.player_x,
                    self.player_y,
                )
            )

            if next_position is None:
                continue

            enemy.x = next_position[0]
            enemy.y = next_position[1]

    # ========================================================
    # BFS shortest path
    # ========================================================

    def get_next_shortest_step(
        self,
        start_x,
        start_y,
        target_x,
        target_y,
    ):
        start = (
            start_x,
            start_y,
        )

        target = (
            target_x,
            target_y,
        )

        if start == target:
            return start

        queue = deque()
        visited = {start}

        for dx, dy in DIRECTIONS:
            nx = start_x + dx
            ny = start_y + dy

            if not self.is_walkable(nx, ny):
                continue

            next_position = (
                nx,
                ny,
            )

            if next_position == target:
                return next_position

            visited.add(next_position)

            queue.append(
                (
                    next_position,
                    next_position,
                )
            )

        while queue:
            current, first_step = (
                queue.popleft()
            )

            cx, cy = current

            for dx, dy in DIRECTIONS:
                nx = cx + dx
                ny = cy + dy

                next_position = (
                    nx,
                    ny,
                )

                if next_position in visited:
                    continue

                if not self.is_walkable(nx, ny):
                    continue

                if next_position == target:
                    return first_step

                visited.add(next_position)

                queue.append(
                    (
                        next_position,
                        first_step,
                    )
                )

        return None

    # ========================================================
    # Enemy collision
    # ========================================================

    def find_colliding_enemy(self):
        player_position = (
            self.player_x,
            self.player_y,
        )

        for enemy in self.random_enemies:
            if player_position == (
                enemy.x,
                enemy.y,
            ):
                return enemy

        for enemy in self.tracking_enemies:
            if player_position == (
                enemy.x,
                enemy.y,
            ):
                return enemy

        return None

    # ========================================================
    # Item and exit
    # ========================================================

    def check_object_collision(self):
        if (
            not self.item_collected
            and self.player_x == self.item_x
            and self.player_y == self.item_y
        ):
            self.item_collected = True
            self.spawn_exit()
            self.main_game.show_get_item()
            return

        if (
            self.item_collected
            and self.exit_x is not None
            and self.player_x == self.exit_x
            and self.player_y == self.exit_y
        ):
            self.clear_stage()

    def spawn_exit(self):
        floor_positions = (
            self.get_floor_positions()
        )

        forbidden = {
            (
                self.player_x,
                self.player_y,
            )
        }

        for enemy in self.random_enemies:
            forbidden.add(
                (
                    enemy.x,
                    enemy.y,
                )
            )

        for enemy in self.tracking_enemies:
            forbidden.add(
                (
                    enemy.x,
                    enemy.y,
                )
            )

        candidates = [
            position
            for position in floor_positions
            if position not in forbidden
        ]

        if not candidates:
            return

        self.exit_x, self.exit_y = random.choice(
            candidates
        )

    # ========================================================
    # Stage clear
    # ========================================================

    def clear_stage(self):
        self.stage_transition = True
        self.stop_all_events()

        # Stock the exact remaining time only for a cleared stage.
        self.cleared_stage_times.append(
            max(0.0, self.stage_time)
        )

        if self.stage >= MAX_STAGE:
            self.game_finished = True

            self.main_game.complete_game(
                self.cleared_stage_times
            )
            return

        self.main_game.show_exit_screen()

    def continue_to_next_stage(self):
        self.stage += 1
        self.start_stage()

    # ========================================================
    # Player drawing
    # ========================================================

    def draw_player(self, cell_w, cell_h):
        screen_x = (
            self.x
            + self.player_x * cell_w
        )

        screen_y = (
            self.y
            + self.height
            - (self.player_y + 1) * cell_h
        )

        center_x = screen_x + cell_w / 2
        center_y = screen_y + cell_h / 2

        half_width = cell_w * 0.27
        half_height = cell_h * 0.39

        dx, dy = self.direction

        if dx == 0 and dy == -1:
            points = [
                center_x,
                center_y + half_height,
                center_x - half_width,
                center_y - half_height,
                center_x + half_width,
                center_y - half_height,
            ]

        elif dx == 0 and dy == 1:
            points = [
                center_x,
                center_y - half_height,
                center_x - half_width,
                center_y + half_height,
                center_x + half_width,
                center_y + half_height,
            ]

        elif dx == -1 and dy == 0:
            points = [
                center_x - half_height,
                center_y,
                center_x + half_height,
                center_y + half_width,
                center_x + half_height,
                center_y - half_width,
            ]

        else:
            points = [
                center_x + half_height,
                center_y,
                center_x - half_height,
                center_y + half_width,
                center_x - half_height,
                center_y - half_width,
            ]

        Color(
            1.0,
            0.82,
            0.08,
            1,
        )

        Triangle(points=points)

    # ========================================================
    # Item drawing
    # ========================================================

    def draw_item(
        self,
        cell_w,
        cell_h,
    ):
        screen_x = (
            self.x
            + self.item_x * cell_w
        )

        screen_y = (
            self.y
            + self.height
            - (self.item_y + 1) * cell_h
        )

        # Original blue item marker.
        Color(
            0.05,
            0.55,
            1.0,
            1,
        )

        Ellipse(
            pos=(
                screen_x + cell_w * 0.20,
                screen_y + cell_h * 0.20,
            ),
            size=(
                cell_w * 0.60,
                cell_h * 0.60,
            ),
        )

    # ========================================================
    # Star drawing helper
    # ========================================================

    def draw_star(
        self,
        grid_x,
        grid_y,
        cell_w,
        cell_h,
        red,
        green,
        blue,
    ):
        screen_x = (
            self.x
            + grid_x * cell_w
        )

        screen_y = (
            self.y
            + self.height
            - (grid_y + 1) * cell_h
        )

        center_x = (
            screen_x
            + cell_w / 2
        )

        center_y = (
            screen_y
            + cell_h / 2
        )

        outer = (
            min(
                cell_w,
                cell_h,
            )
            * 0.39
        )

        star_points = [
            (0.000, 1.000),
            (0.224, 0.309),
            (0.951, 0.309),
            (0.363, -0.118),
            (0.588, -0.809),
            (0.000, -0.382),
            (-0.588, -0.809),
            (-0.363, -0.118),
            (-0.951, 0.309),
            (-0.224, 0.309),
        ]

        points = []

        for px, py in star_points:
            points.extend(
                [
                    center_x + px * outer,
                    center_y + py * outer,
                ]
            )

        Color(
            red,
            green,
            blue,
            1,
        )

        Line(
            points=points + points[:2],
            width=2.4,
        )

        Ellipse(
            pos=(
                center_x - outer * 0.11,
                center_y - outer * 0.11,
            ),
            size=(
                outer * 0.22,
                outer * 0.22,
            ),
        )

    # ========================================================
    # Enemy 1 drawing
    # ========================================================

    def draw_enemy1(
        self,
        enemy,
        cell_w,
        cell_h,
    ):
        # Original random enemy marker: red star.
        self.draw_star(
            enemy.x,
            enemy.y,
            cell_w,
            cell_h,
            1.0,
            0.08,
            0.08,
        )

    # ========================================================
    # Enemy 2 drawing
    # ========================================================

    def draw_enemy2(
        self,
        enemy,
        cell_w,
        cell_h,
    ):
        # Original tracking enemy marker: purple star.
        self.draw_star(
            enemy.x,
            enemy.y,
            cell_w,
            cell_h,
            0.72,
            0.15,
            0.90,
        )

    # ========================================================
    # Main drawing
    # ========================================================

    def redraw(self, *args):
        self.canvas.clear()

        if (
            self.width <= 0
            or self.height <= 0
            or not self.maze
        ):
            return

        cell_w = self.width / MAZE_COLS
        cell_h = self.height / MAZE_ROWS

        with self.canvas:
            Color(
                0.03,
                0.03,
                0.04,
                1,
            )

            Rectangle(
                pos=self.pos,
                size=self.size,
            )

            for row in range(MAZE_ROWS):
                for col in range(MAZE_COLS):
                    if self.maze[row][col] != 1:
                        continue

                    screen_x = (
                        self.x
                        + col * cell_w
                    )

                    screen_y = (
                        self.y
                        + self.height
                        - (row + 1) * cell_h
                    )

                    Color(
                        0.28,
                        0.29,
                        0.34,
                        1,
                    )

                    Rectangle(
                        pos=(
                            screen_x,
                            screen_y,
                        ),
                        size=(
                            cell_w + 0.5,
                            cell_h + 0.5,
                        ),
                    )

            if not self.item_collected:
                self.draw_item(
                    cell_w,
                    cell_h,
                )

            if (
                self.item_collected
                and self.exit_x is not None
            ):
                screen_x = (
                    self.x
                    + self.exit_x * cell_w
                )

                screen_y = (
                    self.y
                    + self.height
                    - (self.exit_y + 1) * cell_h
                )

                Color(
                    0,
                    0.85,
                    0.25,
                    1,
                )

                Rectangle(
                    pos=(
                        screen_x + cell_w * 0.12,
                        screen_y + cell_h * 0.12,
                    ),
                    size=(
                        cell_w * 0.76,
                        cell_h * 0.76,
                    ),
                )

            for enemy in self.random_enemies:
                self.draw_enemy1(
                    enemy,
                    cell_w,
                    cell_h,
                )

            for enemy in self.tracking_enemies:
                self.draw_enemy2(
                    enemy,
                    cell_w,
                    cell_h,
                )

            self.draw_player(
                cell_w,
                cell_h,
            )


        self.update_overlay_labels()

    # ========================================================
    # Overlay labels
    # ========================================================

    def update_overlay_labels(self):
        if self.width <= 0:
            return

        cell_w = self.width / MAZE_COLS
        cell_h = self.height / MAZE_ROWS

        if (
            self.item_collected
            and self.exit_x is not None
        ):
            self.exit_label.opacity = 1

            screen_x = (
                self.x
                + self.exit_x * cell_w
            )

            screen_y = (
                self.y
                + self.height
                - (self.exit_y + 1) * cell_h
            )

            self.exit_label.pos = (
                screen_x,
                screen_y,
            )

            self.exit_label.size = (
                cell_w,
                cell_h,
            )

        else:
            self.exit_label.opacity = 0

