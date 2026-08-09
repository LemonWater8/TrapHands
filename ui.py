# ui.py

from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.widget import Widget

from game_area import GameArea
from intro import MannequinIntro
from settings import (
    TITLE_IMAGE,
    MENU_IMAGE,
    GETITEM_IMAGE,
    EXIT_IMAGE,
    GAMEOVER_IMAGE,
    END_IMAGE,
    ENEMY1_IMAGE,
    ENEMY2_IMAGE,
    SCORE_MULTIPLIER,
    HIGH_SCORE_FILE,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    USEITEM_IMAGE,
    HIT_BOMB_FLASH_DURATION,
)


class CountdownOverlay(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.opacity = 0

        with self.canvas:
            self.overlay_color = Color(
                0,
                0,
                0,
                0.14,
            )
            self.overlay_rect = Rectangle(
                pos=self.pos,
                size=self.size,
            )

        self.label = Label(
            text="",
            font_size="150sp",
            bold=True,
            color=(1, 0.04, 0.04, 1),
            halign="center",
            valign="middle",
            size_hint=(None, None),
        )
        self.add_widget(self.label)

        self.bind(
            pos=self.update_overlay_layout,
            size=self.update_overlay_layout,
        )

    def update_overlay_layout(self, *args):
        self.overlay_rect.pos = self.pos
        self.overlay_rect.size = self.size
        self.label.pos = self.pos
        self.label.size = self.size
        self.label.text_size = self.size

    def show(self, text):
        self.label.text = text
        self.opacity = 1

    def hide(self):
        self.opacity = 0


class HitBombSuccessOverlay(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.opacity = 0
        self.flash_event = None

        with self.canvas:
            self.flash_color = Color(
                1,
                1,
                1,
                0.0,
            )
            self.flash_rect = Rectangle(
                pos=self.pos,
                size=self.size,
            )

        self.image = Image(
            source=USEITEM_IMAGE,
            fit_mode="contain",
            size_hint=(None, None),
        )
        self.add_widget(self.image)

        self.bind(
            pos=self.update_overlay_layout,
            size=self.update_overlay_layout,
        )

    def update_overlay_layout(self, *args):
        self.flash_rect.pos = self.pos
        self.flash_rect.size = self.size

        self.image.pos = (
            self.x + self.width * 0.08,
            self.y + self.height * 0.08,
        )
        self.image.size = (
            self.width * 0.84,
            self.height * 0.84,
        )

    def show_success(self):
        self.opacity = 1
        self.flash_color.a = 0.24

        if self.flash_event is not None:
            self.flash_event.cancel()

        self.flash_event = Clock.schedule_once(
            self.end_flash,
            HIT_BOMB_FLASH_DURATION,
        )

    def end_flash(self, dt):
        self.flash_color.a = 0.0
        self.flash_event = None

    def hide_success(self):
        self.opacity = 0
        self.flash_color.a = 0.0

        if self.flash_event is not None:
            self.flash_event.cancel()
            self.flash_event = None


class TrapHandsGame(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # INTRO -> TITLE -> MENU -> GAME -> RESULT -> END
        self.mode = "INTRO"
        self.overlay_active = True

        self.high_score = self.load_high_score()
        self.last_score = 0

        # ----------------------------------------------------
        # Game information labels
        # ----------------------------------------------------

        self.title_label = Label(
            text="Department",
            font_size="25sp",
            bold=True,
            size_hint=(None, None),
        )

        self.stage_label = Label(
            text="STAGE 1 / 6",
            font_size="13sp",
            size_hint=(None, None),
        )

        self.status_label = Label(
            text="",
            font_size="14sp",
            size_hint=(None, None),
        )

        self.time_label = Label(
            text="TIME 30",
            font_size="21sp",
            size_hint=(None, None),
        )

        self.life_label = Label(
            text="LIFE 3",
            font_size="14sp",
            size_hint=(None, None),
        )

        self.add_widget(self.title_label)
        self.add_widget(self.stage_label)
        self.add_widget(self.status_label)
        self.add_widget(self.time_label)
        self.add_widget(self.life_label)

        # ----------------------------------------------------
        # Game area
        # ----------------------------------------------------

        self.game_area = GameArea(
            self,
            self.status_label,
            self.stage_label,
            self.time_label,
            self.life_label,
        )
        self.add_widget(self.game_area)

        # ----------------------------------------------------
        # D-pad
        # ----------------------------------------------------

        self.btn_up = self.create_button("^")
        self.btn_down = self.create_button("v")
        self.btn_left = self.create_button("<")
        self.btn_right = self.create_button(">")

        # D-pad input is handled centrally in on_touch_down().
        # This avoids duplicate or lost events caused by child-widget
        # dispatch order and full-screen overlay widgets.

        self.add_widget(self.btn_up)
        self.add_widget(self.btn_down)
        self.add_widget(self.btn_left)
        self.add_widget(self.btn_right)

        # ----------------------------------------------------
        # A button
        # ----------------------------------------------------

        self.btn_a = Button(
            text="A",
            font_size="30sp",
            bold=True,
            size_hint=(None, None),
        )
        self.btn_a.bind(on_press=self.a_button_pressed)
        self.add_widget(self.btn_a)

        # Track temporary button flash events.
        self.button_flash_events = {}

        # Standard idle color for all controls.
        self.control_idle_color = (0.38, 0.38, 0.38, 1)
        self.control_flash_color = (1, 1, 1, 1)
        self.control_flash_duration = 0.10

        for button in (
            self.btn_up,
            self.btn_down,
            self.btn_left,
            self.btn_right,
            self.btn_a,
        ):
            button.background_normal = ""
            button.background_down = ""
            button.background_color = self.control_idle_color

        # ----------------------------------------------------
        # Full-screen image overlay
        # ----------------------------------------------------

        self.mode_image = Image(
            source=TITLE_IMAGE,
            fit_mode="fill",
            size_hint=(None, None),
            opacity=0,
        )
        self.add_widget(self.mode_image)

        # Central overlay text for title/menu/result/end.
        self.mode_label = Label(
            text="",
            font_size="27sp",
            bold=True,
            color=(1, 1, 1, 1),
            halign="center",
            valign="middle",
            size_hint=(None, None),
            opacity=0,
        )
        self.add_widget(self.mode_label)

        # Enemy artwork is shown only at the instant of contact.
        # This visual does not pause the emergency A-button input.
        self.enemy_contact_image = Image(
            source=ENEMY1_IMAGE,
            fit_mode="contain",
            size_hint=(None, None),
            opacity=0,
        )
        self.add_widget(self.enemy_contact_image)

        self.gameover_finish_button = Button(
            text="Finish",
            font_size="20sp",
            bold=True,
            size_hint=(None, None),
            opacity=0,
            disabled=True,
        )
        self.gameover_finish_button.bind(
            on_press=self.finish_game
        )
        self.add_widget(
            self.gameover_finish_button
        )

        self.gameover_retry_button = Button(
            text="Retry",
            font_size="20sp",
            bold=True,
            size_hint=(None, None),
            opacity=0,
            disabled=True,
        )
        self.gameover_retry_button.bind(
            on_press=self.retry_game
        )
        self.add_widget(
            self.gameover_retry_button
        )

        # Finish and Retry are used only on the END screen.
        self.finish_label = Label(
            text="Finish",
            font_size="23sp",
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            opacity=0,
        )
        self.add_widget(self.finish_label)

        self.retry_label = Label(
            text="Retry",
            font_size="23sp",
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            opacity=0,
        )
        self.add_widget(self.retry_label)

        # Realtime Kivy-drawn mannequin intro.
        self.intro = MannequinIntro(
            size_hint=(None, None),
            opacity=1,
        )
        self.add_widget(self.intro)

        self.hit_bomb_success_overlay = HitBombSuccessOverlay(
            size_hint=(None, None),
        )
        self.add_widget(
            self.hit_bomb_success_overlay
        )

        self.countdown_overlay = CountdownOverlay(
            size_hint=(None, None),
        )
        self.add_widget(
            self.countdown_overlay
        )

        self.bind(
            size=self.update_layout,
            pos=self.update_layout,
        )

        self.show_intro()

    # ========================================================
    # Score storage
    # ========================================================

    @property
    def high_score_path(self):
        return (
            Path(__file__).resolve().parent
            / HIGH_SCORE_FILE
        )

    def load_high_score(self):
        path = (
            Path(__file__).resolve().parent
            / HIGH_SCORE_FILE
        )

        try:
            return max(
                0,
                int(
                    path.read_text(
                        encoding="utf-8"
                    ).strip()
                ),
            )
        except (OSError, ValueError):
            return 0

    def save_high_score(self):
        try:
            self.high_score_path.write_text(
                str(self.high_score),
                encoding="utf-8",
            )
        except OSError:
            # Score saving failure must not stop gameplay.
            pass

    def calculate_score(self, remaining_times):
        total_remaining = sum(remaining_times)

        return max(
            0,
            int(
                total_remaining
                * SCORE_MULTIPLIER
            ),
        )

    # ========================================================
    # Root-level countdown overlay
    # ========================================================

    def show_countdown_overlay(self, text):
        self.countdown_overlay.show(text)

    def hide_countdown_overlay(self):
        self.countdown_overlay.hide()

    # ========================================================
    # Successful hit-bomb effect
    # ========================================================

    def show_hit_bomb_success(self):
        self.hit_bomb_success_overlay.show_success()

    def hide_hit_bomb_success(self):
        self.hit_bomb_success_overlay.hide_success()

    # ========================================================
    # GAME OVER buttons
    # ========================================================

    def show_gameover_choices(self):
        self.gameover_finish_button.opacity = 1
        self.gameover_finish_button.disabled = False

        self.gameover_retry_button.opacity = 1
        self.gameover_retry_button.disabled = False

    def hide_gameover_choices(self):
        self.gameover_finish_button.opacity = 0
        self.gameover_finish_button.disabled = True

        self.gameover_retry_button.opacity = 0
        self.gameover_retry_button.disabled = True

    # ========================================================
    # Intro
    # ========================================================

    def show_intro(self):
        self.mode = "INTRO"
        self.overlay_active = True

        self.hide_end_choices()

        self.mode_image.opacity = 0
        self.mode_label.opacity = 0

        self.intro.opacity = 1
        self.intro.start()

        Clock.schedule_once(
            self.finish_intro,
            6.05,
        )

    def finish_intro(self, dt):
        self.intro.stop()
        self.show_title()

    # ========================================================
    # Generic buttons
    # ========================================================

    def flash_control_button(self, button):
        # Give immediate visual feedback for every control press.
        old_event = self.button_flash_events.get(button)

        if old_event is not None:
            old_event.cancel()

        button.background_color = self.control_flash_color

        event = Clock.schedule_once(
            lambda dt: self.restore_control_button(button),
            self.control_flash_duration,
        )
        self.button_flash_events[button] = event

    def restore_control_button(self, button):
        button.background_color = self.control_idle_color
        self.button_flash_events.pop(button, None)

    def handle_direction_press(self, button, direction):
        self.flash_control_button(button)
        self.game_area.set_direction(direction)

    def handle_a_press(self):
        self.flash_control_button(self.btn_a)

        # A is a gameplay action only while the game is active.
        if self.mode == "GAME":
            self.game_area.press_a()

    def create_button(self, text):
        return Button(
            text=text,
            font_size="26sp",
            size_hint=(None, None),
        )

    def a_button_pressed(self, instance):
        self.handle_a_press()


    # ========================================================
    # Touch transitions
    # ========================================================

    def on_touch_down(self, touch):
        # ----------------------------------------------------
        # Game controls: deterministic root-level hit testing
        # ----------------------------------------------------
        # Handle all controls before child widgets or overlays receive
        # the touch. This keeps LEFT/RIGHT and A on the same stable path.
        if self.mode == "GAME":
            if self.btn_up.collide_point(*touch.pos):
                self.handle_direction_press(
                    self.btn_up,
                    UP,
                )
                return True

            if self.btn_down.collide_point(*touch.pos):
                self.handle_direction_press(
                    self.btn_down,
                    DOWN,
                )
                return True

            if self.btn_left.collide_point(*touch.pos):
                self.handle_direction_press(
                    self.btn_left,
                    LEFT,
                )
                return True

            if self.btn_right.collide_point(*touch.pos):
                self.handle_direction_press(
                    self.btn_right,
                    RIGHT,
                )
                return True

            if self.btn_a.collide_point(*touch.pos):
                self.handle_a_press()
                return True

        # ----------------------------------------------------
        # Screen transitions
        # ----------------------------------------------------
        if self.mode == "TITLE":
            self.show_menu()
            return True

        if self.mode == "MENU":
            self.start_game()
            return True

        if self.mode == "RESULT":
            self.show_end()
            return True

        if self.mode == "END":
            midpoint = self.center_x

            if touch.x < midpoint:
                self.finish_game()
            else:
                self.retry_game()

            return True

        return super().on_touch_down(touch)


    # ========================================================
    # Image overlay helpers
    # ========================================================

    def show_image_mode(
        self,
        image_path,
        text="",
    ):
        self.overlay_active = True

        self.intro.opacity = 0
        self.hide_end_choices()
        self.hide_gameover_choices()
        self.hide_enemy_contact()
        self.hide_hit_bomb_success()

        self.mode_image.source = image_path
        self.mode_image.reload()

        self.mode_image.opacity = 1
        self.mode_label.opacity = 1
        self.mode_label.text = text

    def hide_image_mode(self):
        self.overlay_active = False

        self.mode_image.opacity = 0
        self.mode_label.opacity = 0

        self.hide_end_choices()

    # ========================================================
    # Title
    # ========================================================

    def show_title(self):
        self.mode = "TITLE"

        self.show_image_mode(
            TITLE_IMAGE,
            "Department\n\nTAP TO CONTINUE",
        )

    # ========================================================
    # Menu
    # ========================================================

    def show_menu(self):
        self.mode = "MENU"

        self.show_image_mode(
            MENU_IMAGE,
            (
                f"HIGH SCORE  {self.high_score}\n\n"
                "TAP TO START"
            ),
        )

    def start_game(self):
        self.mode = "GAME"

        self.hide_image_mode()
        self.game_area.new_game()

    # ========================================================
    # Enemy contact image
    # ========================================================

    def show_enemy_contact(self, enemy_type):
        if enemy_type == 2:
            self.enemy_contact_image.source = ENEMY2_IMAGE
        else:
            self.enemy_contact_image.source = ENEMY1_IMAGE

        self.enemy_contact_image.reload()
        self.enemy_contact_image.opacity = 1

    def hide_enemy_contact(self):
        self.enemy_contact_image.opacity = 0

    # ========================================================
    # Item screen
    # ========================================================

    def show_get_item(self):
        self.mode = "GETITEM"

        self.show_image_mode(
            GETITEM_IMAGE,
            "GOT THE HAND",
        )

        Clock.schedule_once(
            self.finish_get_item,
            1.0,
        )

    def finish_get_item(self, dt):
        self.mode = "GAME"

        self.hide_image_mode()
        self.status_label.text = (
            "FIND THE ELEVATOR"
        )

    # ========================================================
    # Elevator screen
    # ========================================================

    def show_exit_screen(self):
        self.mode = "EXIT"

        self.show_image_mode(
            EXIT_IMAGE,
            "GOING DOWN...",
        )

        Clock.schedule_once(
            self.finish_exit_screen,
            1.5,
        )

    def finish_exit_screen(self, dt):
        self.mode = "GAME"

        self.hide_image_mode()
        self.game_area.continue_to_next_stage()

    # ========================================================
    # Game over
    # ========================================================

    def show_game_over(self):
        self.mode = "GAMEOVER"

        self.show_image_mode(
            GAMEOVER_IMAGE,
            (
                "GAME OVER\n\n"
                f"HIGH SCORE  {self.high_score}"
            ),
        )

        self.show_gameover_choices()

    # ========================================================
    # Complete clear and result
    # ========================================================

    def complete_game(self, remaining_times):
        self.last_score = self.calculate_score(
            remaining_times
        )

        if self.last_score > self.high_score:
            self.high_score = self.last_score
            self.save_high_score()

        self.show_result()

    def show_result(self):
        self.mode = "RESULT"

        # The result screen displays the score for this clear.
        self.show_image_mode(
            EXIT_IMAGE,
            (
                "CLEAR!\n\n"
                f"SCORE  {self.last_score}\n"
                f"HIGH SCORE  {self.high_score}\n\n"
                "TAP TO CONTINUE"
            ),
        )

    # ========================================================
    # End screen
    # ========================================================

    def show_end(self):
        self.mode = "END"

        self.show_image_mode(
            END_IMAGE,
            (
                f"SCORE  {self.last_score}\n"
                f"HIGH SCORE  {self.high_score}"
            ),
        )

        self.finish_label.opacity = 1
        self.retry_label.opacity = 1

    def hide_end_choices(self):
        self.finish_label.opacity = 0
        self.retry_label.opacity = 0

    def finish_game(self, *args):
        App.get_running_app().stop()


    def retry_game(self, *args):
        self.hide_enemy_contact()
        self.hide_hit_bomb_success()
        self.hide_gameover_choices()
        self.hide_end_choices()
        self.show_title()

    # ========================================================
    # Layout
    # ========================================================

    def update_layout(self, *args):
        w = self.width
        h = self.height

        if w <= 0 or h <= 0:
            return

        self.title_label.size = (
            w,
            32,
        )
        self.title_label.pos = (
            self.x,
            self.y + h - 36,
        )

        self.stage_label.size = (
            w * 0.35,
            22,
        )
        self.stage_label.pos = (
            self.x,
            self.y + h - 60,
        )

        self.life_label.size = (
            w * 0.30,
            22,
        )
        self.life_label.pos = (
            self.x,
            self.y + h - 82,
        )

        self.time_label.size = (
            w * 0.30,
            22,
        )
        self.time_label.pos = (
            self.x + w * 0.70,
            self.y + h - 82,
        )

        self.status_label.size = (
            w,
            24,
        )
        self.status_label.pos = (
            self.x,
            self.y + h - 105,
        )

        control_height = h * 0.17
        game_bottom = (
            self.y + control_height
        )
        game_top = (
            self.y + h - 110
        )

        self.game_area.pos = (
            self.x + 12,
            game_bottom,
        )
        self.game_area.size = (
            w - 24,
            game_top - game_bottom,
        )

        button_size = w * 0.105

        center_x = (
            self.x + w * 0.22
        )
        center_y = (
            self.y
            + control_height * 0.48
        )

        self.btn_up.size = (
            button_size,
            button_size,
        )
        self.btn_up.pos = (
            center_x - button_size / 2,
            center_y + button_size / 2,
        )

        self.btn_down.size = (
            button_size,
            button_size,
        )
        self.btn_down.pos = (
            center_x - button_size / 2,
            center_y - button_size * 1.5,
        )

        self.btn_left.size = (
            button_size,
            button_size,
        )
        self.btn_left.pos = (
            center_x - button_size * 1.5,
            center_y - button_size / 2,
        )

        self.btn_right.size = (
            button_size,
            button_size,
        )
        self.btn_right.pos = (
            center_x + button_size * 0.5,
            center_y - button_size / 2,
        )

        a_size = w * 0.15
        self.btn_a.size = (
            a_size,
            a_size,
        )
        self.btn_a.pos = (
            self.x
            + w
            - a_size
            - w * 0.09,

            self.y
            + control_height * 0.38
            - a_size / 2,
        )

        self.mode_image.pos = (
            self.x,
            self.y,
        )
        self.mode_image.size = (
            w,
            h,
        )

        self.enemy_contact_image.pos = (
            self.x + w * 0.08,
            self.y + h * 0.12,
        )
        self.enemy_contact_image.size = (
            w * 0.84,
            h * 0.76,
        )

        # Menu/high-score and tap text are centered on screen.
        self.mode_label.pos = (
            self.x + w * 0.08,
            self.y + h * 0.27,
        )
        self.mode_label.size = (
            w * 0.84,
            h * 0.46,
        )
        self.mode_label.text_size = (
            self.mode_label.size
        )

        self.finish_label.pos = (
            self.x,
            self.y + h * 0.03,
        )
        self.finish_label.size = (
            w * 0.45,
            h * 0.11,
        )

        self.retry_label.pos = (
            self.x + w * 0.55,
            self.y + h * 0.03,
        )
        self.retry_label.size = (
            w * 0.45,
            h * 0.11,
        )

        self.gameover_finish_button.pos = (
            self.x + w * 0.04,
            self.y + h * 0.035,
        )
        self.gameover_finish_button.size = (
            w * 0.36,
            h * 0.09,
        )

        self.gameover_retry_button.pos = (
            self.x + w * 0.60,
            self.y + h * 0.035,
        )
        self.gameover_retry_button.size = (
            w * 0.36,
            h * 0.09,
        )

        self.intro.pos = (
            self.x,
            self.y,
        )
        self.intro.size = (
            w,
            h,
        )

        self.hit_bomb_success_overlay.pos = (
            self.x,
            self.y,
        )
        self.hit_bomb_success_overlay.size = (
            w,
            h,
        )

        self.countdown_overlay.pos = (
            self.x,
            self.y,
        )
        self.countdown_overlay.size = (
            w,
            h,
        )

        self.game_area.redraw()
