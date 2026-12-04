# Snake-micropython

## Description

Real-time Snake for black-and-white Casio calculators (fx-9750GIII, fx-9860GIII, Graph 35+E II) running the [PythonExtra](https://git.planet-casio.com/Lephenixnoir/PythonExtra) add-in. It uses the `gint` module for live arrow-key input and fast drawing on the 128x64 screen. Each move erases only the tail block and draws only the new head.

Stock Casio Python can't read keys in real time, so run it from **PythonExtra**, not the built-in Python app.

## Controls

- Menu: LEFT/RIGHT block size (2x2, 3x3, 4x4), UP/DOWN speed (1-16 moves per second), EXE start, EXIT quit.
- Game: arrows or 8/4/6/2 steer, EXIT pauses. After a crash, EXE plays again and EXIT returns to the menu.

## Snake Duel (`duel.py`)

You against a CPU snake, racing for fruit until a countdown runs out. The higher score at 0:00 wins.

- Hitting a wall, yourself, or the other snake's body or head kills you. Two heads meeting kills both.
- Dying resets that snake's score to 0 and respawns it at starting length on its own side; the game carries on.
- The CPU avoids squares holding a wall or snake, then steps one square closer to the nearest fruit. It never plans further ahead. Its level (1-5) is the chance of a smart move each step (60-100%); otherwise it moves at random.
- Menu: UP/DOWN choose a setting, LEFT/RIGHT change it, EXE start, EXIT quit. Settings: block size, speed, number of fruits shown, AI level, time (30-180 s).
- Game: arrows or 8/4/6/2 steer, EXIT pauses. After time up, EXE plays again and EXIT returns to the menu.

## Installing

1. Connect the calculator with the USB cable and choose **USB Flash** (F1) on the calculator.
2. Copy `snake.py` and/or `duel.py` to the top level of the drive.
3. Eject the drive on the computer, then wait for the calculator to finish updating.
4. Open **PythonExtra** from the menu, pick the file and run it.

## Simulators

`simulator.html` (single player) and `duel_simulator.html` (Snake Duel) are browser simulations of the same 128x64 screen, layout, speeds and key handling. Download one and open it in a browser to try settings before loading the game on the calculator.
