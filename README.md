# AutoClick & Bot QT Automation

A modular Python desktop automation tool with a modern **Kivy** GUI, layout-independent global hotkey listener (**pynput**), and multi-mode automation sequence control.

---

## Project Structure

```text
all_func_in_one_ver_1/
├── src/
│   └── autoclick_bot/
│       ├── __init__.py           # Package initialization
│       ├── constants.py          # Behavior function IDs & Virtual Key (VK) definitions
│       ├── preset_manager.py     # JSON preset persistence & step editor logic
│       ├── automation.py         # Worker threads, mouse control & layout-independent hotkey listener
│       └── ui/
│           ├── __init__.py       # UI subpackage initialization
│           ├── app.py            # Kivy App & MainAppLayout manager
│           ├── components.py     # Reusable Kivy widgets (StyledButton, StyledLabel)
│           ├── auto_click_screen.py # Auto Clicker Mode Screen
│           └── bot_qt_screen.py  # Bot QT Preset Mode Screen & Edit Step Modal
├── tests/
│   └── test_app.py               # Unit test suite
├── main.py                       # Application entry launcher
├── presets.json                  # Saved user presets & step sequences
├── README.md                     # Documentation
└── .venv/                        # Python virtual environment
```

---

## Features

### 1. Top Header Controls & Mode Isolation
- **Mode Switcher**: Switch instantly between **Auto Click** and **Bot QT** modes. Switching mode automatically stops any running background task to prevent conflicts.
- **Master Enable Hotkeys Toggle**: `[ Enable Hotkeys (OFF) ]` / `[ Enable Hotkeys (ON) ]`
  - Hotkey listening is exclusively enabled and disabled by pressing this button.
  - All keyboard hotkeys are ignored when turned **OFF**.
  - Stopping tasks (via `END`, `ESC`, or the **STOP WORKING** button) stops background execution, but keeps hotkeys enabled until explicitly turned **OFF** with the button.

### 2. Auto Click Mode
- **Hotkeys**:
  - `1`: Start / Pause continuous auto-clicking loop.
  - `END` / `ESC`: Stop working immediately (does NOT exit app).
  - `2` or `/`: Toggle **Key-to-Click** mode ON/OFF.
  - `C`: Single mouse click (when Key-to-Click is Enabled).
- **Settings**:
  - Customizable click interval (e.g. `0.05`s).
  - Mouse button selection (`Left`, `Right`, `Middle`).

### 3. Bot QT Mode
- **Presets (`presets.json`)**: Select, create, or delete saved automation profiles.
- **Behavior Function IDs (`dict[int, Callable]`)**:
  - `ID: 1` (**MOVE**): Move cursor to `(X, Y)`.
  - `ID: 2` (**CLICK**): Move cursor to `(X, Y)` and click once.
  - `ID: 3` (**AUTO CLICK**): Move cursor to `(X, Y)` and rapid click `N` times.
- **Post-Save Step Editing**:
  - Click **`[Edit]`** on any step row to modify position `(X, Y)`, behavior `func ID`, `delay (s)`, and `click count` via a modal dialog.
  - Order controls: Move steps up (`^`), down (`v`), or delete (`X`).
- **Cursor Position Recording**:
  - Toggle **Record Pos** in GUI, move your mouse cursor over any screen target, and press `S` or `1` to capture coordinates directly into the active preset.
- **Loop Cooldown**: Configurable countdown timer between full sequence iterations.

### 4. Language-Independent Hotkeys (TH / JP / EN)
- Uses hardware Virtual Key Codes (`vk`) alongside character codes. Hotkeys trigger reliably regardless of active keyboard layout (Thai, Japanese, English, etc.).

---

## How to Run

### 1. Run Application
Using the created virtual environment `.venv`:

```powershell
.\.venv\Scripts\python.exe main.py
```

### 2. Run Tests
Execute the unit test suite:

```powershell
.\.venv\Scripts\python.exe tests/test_app.py
```
