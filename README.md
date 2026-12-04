# Snake-micropython

## Description

Real-time Snake for black-and-white Casio calculators (fx-9750GIII, fx-9860GIII, Graph 35+E II) running the [PythonExtra](https://git.planet-casio.com/Lephenixnoir/PythonExtra) add-in. It uses the `gint` module for live arrow-key input and fast drawing on the 128x64 screen. Each move erases only the tail block and draws only the new head.

Stock Casio Python can't read keys in real time, so run it from **PythonExtra**, not the built-in Python app.

## Controls

- Menu: LEFT/RIGHT block size (2x2, 3x3, 4x4), UP/DOWN speed (2-16 moves per second), EXE start, EXIT quit.
- Game: arrows steer, EXIT pauses. After a crash, EXE plays again and EXIT returns to the menu.

## Simulator

`simulator.html` is a browser simulation of the same screen, layout, speeds and key handling, for trying settings before loading the game on the calculator.
