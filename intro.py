# intro.py

from kivy.clock import Clock
from kivy.graphics import (
    Color,
    Line,
    Rectangle,
)
from kivy.uix.widget import Widget


INTRO_DURATION = 5.0
INTRO_TEXT = "Department"


# Vector stroke definitions.
# Each character is drawn with normalized line segments.
# Coordinates use a 0..1 character box.
VECTOR_FONT = {
    "D": [
        [(0.05, 0.05), (0.05, 0.95)],
        [(0.05, 0.95), (0.55, 0.95), (0.85, 0.78), (0.85, 0.22), (0.55, 0.05), (0.05, 0.05)],
    ],
    "e": [
        [(0.80, 0.50), (0.15, 0.50), (0.20, 0.78), (0.55, 0.90), (0.82, 0.72)],
        [(0.15, 0.50), (0.20, 0.20), (0.52, 0.08), (0.80, 0.25)],
    ],
    "p": [
        [(0.10, 0.00), (0.10, 0.90)],
        [(0.10, 0.78), (0.48, 0.90), (0.78, 0.72), (0.78, 0.45), (0.48, 0.30), (0.10, 0.38)],
    ],
    "a": [
        [(0.72, 0.12), (0.72, 0.88)],
        [(0.72, 0.55), (0.48, 0.88), (0.18, 0.75), (0.12, 0.45), (0.25, 0.15), (0.55, 0.08), (0.72, 0.30)],
    ],
    "r": [
        [(0.10, 0.10), (0.10, 0.88)],
        [(0.10, 0.62), (0.35, 0.88), (0.70, 0.78)],
    ],
    "t": [
        [(0.45, 0.05), (0.45, 0.95)],
        [(0.12, 0.68), (0.78, 0.68)],
    ],
    "m": [
        [(0.08, 0.08), (0.08, 0.82)],
        [(0.08, 0.65), (0.28, 0.85), (0.47, 0.60), (0.66, 0.85), (0.84, 0.65), (0.84, 0.08)],
    ],
    "n": [
        [(0.10, 0.08), (0.10, 0.82)],
        [(0.10, 0.62), (0.34, 0.85), (0.65, 0.75), (0.78, 0.48), (0.78, 0.08)],
    ],
}


class DepartmentIntro(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.elapsed = 0.0
        self.running = False
        self.event = None

        self.bind(
            pos=self.redraw,
            size=self.redraw,
        )

    def start(self):
        self.elapsed = 0.0
        self.running = True
        self.opacity = 1

        if self.event is not None:
            self.event.cancel()

        self.event = Clock.schedule_interval(
            self.update_intro,
            1.0 / 60.0,
        )

        self.redraw()

    def stop(self):
        self.running = False

        if self.event is not None:
            self.event.cancel()
            self.event = None

    def update_intro(self, dt):
        if not self.running:
            return

        self.elapsed += dt

        if self.elapsed >= INTRO_DURATION:
            self.elapsed = INTRO_DURATION
            self.redraw()
            self.stop()
            return

        self.redraw()

    def get_all_segments(self):
        segments = []

        for character in INTRO_TEXT:
            strokes = VECTOR_FONT.get(character, [])

            for stroke in strokes:
                for index in range(len(stroke) - 1):
                    segments.append(
                        (
                            stroke[index],
                            stroke[index + 1],
                        )
                    )

        return segments

    def redraw(self, *args):
        self.canvas.clear()

        if self.width <= 0 or self.height <= 0:
            return

        progress = min(
            1.0,
            self.elapsed / INTRO_DURATION,
        )

        total_text_width = self.width * 0.84
        char_gap = total_text_width * 0.012
        char_count = len(INTRO_TEXT)

        char_width = (
            total_text_width
            - char_gap * (char_count - 1)
        ) / char_count

        char_height = min(
            self.height * 0.18,
            char_width * 1.55,
        )

        start_x = (
            self.center_x
            - total_text_width / 2
        )

        start_y = (
            self.center_y
            - char_height / 2
        )

        segments = self.get_all_segments()

        total_segments = max(
            1,
            len(segments),
        )

        segment_position = (
            progress * total_segments
        )

        completed_segments = int(
            segment_position
        )

        partial = (
            segment_position
            - completed_segments
        )

        with self.canvas:
            Color(
                0.004,
                0.006,
                0.008,
                1,
            )

            Rectangle(
                pos=self.pos,
                size=self.size,
            )

            # Relic-like engraved lettering: warm stone-metal tone.
            Color(
                0.72,
                0.66,
                0.50,
                1,
            )

            current_segment_index = 0

            for char_index, character in enumerate(
                INTRO_TEXT
            ):
                strokes = VECTOR_FONT.get(
                    character,
                    []
                )

                char_x = (
                    start_x
                    + char_index
                    * (
                        char_width
                        + char_gap
                    )
                )

                for stroke in strokes:
                    for point_index in range(
                        len(stroke) - 1
                    ):
                        if (
                            current_segment_index
                            > completed_segments
                        ):
                            current_segment_index += 1
                            continue

                        p1 = stroke[point_index]
                        p2 = stroke[point_index + 1]

                        x1 = (
                            char_x
                            + p1[0] * char_width
                        )

                        y1 = (
                            start_y
                            + p1[1] * char_height
                        )

                        x2 = (
                            char_x
                            + p2[0] * char_width
                        )

                        y2 = (
                            start_y
                            + p2[1] * char_height
                        )

                        if (
                            current_segment_index
                            < completed_segments
                        ):
                            draw_x2 = x2
                            draw_y2 = y2

                        elif (
                            current_segment_index
                            == completed_segments
                        ):
                            draw_x2 = (
                                x1
                                + (x2 - x1)
                                * partial
                            )

                            draw_y2 = (
                                y1
                                + (y2 - y1)
                                * partial
                            )

                        else:
                            break

                        # Main angular engraved stroke.
                        Line(
                            points=[
                                x1,
                                y1,
                                draw_x2,
                                draw_y2,
                            ],
                            width=max(
                                1.4,
                                self.width * 0.0035,
                            ),
                            cap="square",
                            joint="miter",
                        )

                        # Thin inner cut gives the letters an old relic feel.
                        Color(
                            0.38,
                            0.32,
                            0.22,
                            0.75,
                        )
                        Line(
                            points=[
                                x1,
                                y1,
                                draw_x2,
                                draw_y2,
                            ],
                            width=max(
                                0.6,
                                self.width * 0.0012,
                            ),
                            cap="square",
                            joint="miter",
                        )
                        Color(
                            0.72,
                            0.66,
                            0.50,
                            1,
                        )

                        current_segment_index += 1


# Backward-compatible class name used by the current UI.
MannequinIntro = DepartmentIntro
