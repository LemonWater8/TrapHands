TrapHands v3.0 

Target:
- Python 3.10
- Kivy
- Android 10
- Portrait orientation

Structure:
- main.py       Application entry point
- settings.py   Game constants and stage difficulty
- maze.py       Random maze generation
- entities.py   Enemy data classes
- game_area.py  Main game logic and drawing
- ui.py         UI, mode screens and controls
- assets/       Enemy image assets
- modes/        Title/menu/event/game-over/ending images
- enemys/       enemy 1/enemy 2 images

Current rules:
- Six stages.
- Each stage begins with a 3, 2, 1, START countdown.
- Each stage has a 90-second time limit.
- Player starts with three lives.
- A failed hit-bomb or time over removes one life.
- Restart begins from the start of the current stage.
- A successful emergency hit-bomb removes the colliding enemy.
- Hit-bomb input window is 1 seconds.
- A button has a 1.0-second cooldown.
- Enemy 1 moves randomly.
- Enemy 2 tracks the player using BFS shortest-path movement.
- Enemy 2 moves at half of the normal character movement frequency.
- Stage speed and enemy counts are defined in settings.py.

Stage difficulty:
1: speed x1.0, Enemy 1 x2, Enemy 2 x1
2: speed x1.5, Enemy 1 x2, Enemy 2 x1
3: speed x2.0, Enemy 1 x3, Enemy 2 x2
4: speed x2.0, Enemy 1 x4, Enemy 2 x2
5: speed x2.0, Enemy 1 x4, Enemy 2 x3
6: speed x2.0, Enemy 1 x5, Enemy 2 x3

## Assets

Some image assets used in TrapHands were generated using Google Gemini.
See the LICENSE file for details.