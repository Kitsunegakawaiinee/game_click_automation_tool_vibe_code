# AutoClick & Bot QT (Kivy GUI)

An all-in-one automation tool built with **Python**, **Kivy**, and **pynput**.

## Features

### 1. Auto Click Mode
- **Keyboard Listener**:
  - Press `1` to **Start / Pause** continuous auto-clicking anywhere.
  - Press `END` or `ESC` to **Stop** auto-clicking immediately.
  - Optional **Key-to-Click Mode**: Enable in GUI, then press `2`, `C`, or `/` to trigger a single mouse click.
- **Configurable Settings**:
  - Click interval delay (e.g. 0.05 seconds).
  - Mouse button selection (`Left`, `Right`, `Middle`).

### 2. Bot QT Mode
- **Presets**:
  - Create, select, duplicate, or delete presets saved in `presets.json`.
  - Built-in default presets for quick usage.
- **Position Pairs & Behaviors**:
  - Each step has target screen coordinates `(X, Y)` and one of 3 behaviors:
    1. **`MOVE`**: Moves mouse pointer to `(X, Y)`.
    2. **`CLICK`**: Moves mouse pointer to `(X, Y)` and clicks once.
    3. **`AUTO CLICK`**: Moves mouse pointer to `(X, Y)` and rapid clicks a set number of times.
  - Configurable delay per step.
  - Loop Cooldown timer between full sequence runs.
- **Position Recording & Editing**:
  - **Record Cursor Position Mode**: Toggle "Record Pos" in GUI, move your mouse anywhere on screen, and press hotkey `S` or `1` to automatically record the current cursor position into the active preset!
  - **Manual Add**: Enter X, Y, behavior, delay, and click count directly.
  - **Reorder & Edit Steps**: Move steps up (`^`), down (`v`), or delete (`X`) in real-time.
- **Bot Controls**:
  - Press `1` to **Start / Pause** running the bot sequence.
  - Press `END` or `ESC` to **Stop** immediately.

### 3. Mode Isolation
- Switch between **Auto Click** and **Bot QT** using the top menu bar.
- Switching modes automatically stops any active clicker or bot sequence to prevent conflicts.

## How to Run

Activate the `.venv` virtual environment and launch `main.py`:

```powershell
# Using the created .venv
.\.venv\Scripts\python.exe main.py
```
