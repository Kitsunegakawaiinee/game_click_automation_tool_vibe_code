import time
import threading
import pynput
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Listener as KeyboardListener, Key, KeyCode

class AutomationController:
    MODE_AUTO_CLICK = "AUTO_CLICK"
    MODE_BOT_QT = "BOT_QT"

    def __init__(self):
        self.active_mode = self.MODE_AUTO_CLICK
        self.is_running = False
        
        # Mouse controller
        self.mouse = MouseController()
        
        # Auto click settings
        self.click_delay = 0.05
        self.click_button = Button.left
        self.key_to_click_enabled = False
        
        # Bot QT settings
        self.current_preset_data = {"cooldown": 5, "steps": []}
        self.is_recording_pos = False

        # Threads
        self.worker_thread = None
        
        # Callbacks for GUI thread safety
        self.status_callback = None
        self.step_callback = None
        self.countdown_callback = None
        self.record_pos_callback = None
        
        # Start keyboard listener
        self.keyboard_listener = KeyboardListener(on_press=self._on_key_press)
        self.keyboard_listener.daemon = True
        self.keyboard_listener.start()

    def set_callbacks(self, status_cb=None, step_cb=None, countdown_cb=None, record_pos_cb=None):
        self.status_callback = status_cb
        self.step_callback = step_cb
        self.countdown_callback = countdown_cb
        self.record_pos_callback = record_pos_cb

    def update_status(self, text):
        if self.status_callback:
            self.status_callback(text)

    def set_mode(self, mode):
        if self.active_mode != mode:
            self.stop()
            self.active_mode = mode
            self.update_status(f"Switched to {mode} Mode")

    def toggle_start_stop(self):
        if self.is_running:
            self.stop()
        else:
            self.start()

    def start(self):
        if self.is_running:
            return
        self.is_running = True
        if self.active_mode == self.MODE_AUTO_CLICK:
            self.update_status("AUTO CLICK: RUNNING")
            self.worker_thread = threading.Thread(target=self._auto_click_worker, daemon=True)
            self.worker_thread.start()
        elif self.active_mode == self.MODE_BOT_QT:
            self.update_status("BOT QT: RUNNING")
            self.worker_thread = threading.Thread(target=self._bot_qt_worker, daemon=True)
            self.worker_thread.start()

    def stop(self):
        self.is_running = False
        self.update_status("IDLE / STOPPED")
        if self.step_callback:
            self.step_callback(-1)
        if self.countdown_callback:
            self.countdown_callback(0)

    def trigger_single_click(self):
        """ Used by key-to-click mode """
        try:
            self.mouse.click(self.click_button, 1)
        except Exception as e:
            print(f"Click error: {e}")

    def capture_current_mouse_position(self):
        pos = self.mouse.position
        x, y = int(pos[0]), int(pos[1])
        if self.record_pos_callback:
            self.record_pos_callback(x, y)
        return x, y

    def _on_key_press(self, key):
        try:
            # Hotkey: END or ESC stops execution
            if key == Key.end or key == Key.esc:
                if self.is_running:
                    self.stop()
                return

            # Hotkey: '1' toggles Start / Pause in current mode (or captures pos if recording is ON)
            if isinstance(key, KeyCode) and key.char == '1':
                if self.active_mode == self.MODE_BOT_QT and self.is_recording_pos:
                    self.capture_current_mouse_position()
                else:
                    self.toggle_start_stop()
                return

            # Hotkey: 's' for position recording in Bot QT mode
            if isinstance(key, KeyCode) and key.char and key.char.lower() == 's':
                if self.active_mode == self.MODE_BOT_QT and self.is_recording_pos:
                    self.capture_current_mouse_position()
                return

            # Key-to-click triggers (when enabled in Auto Click mode)
            if self.active_mode == self.MODE_AUTO_CLICK and self.key_to_click_enabled:
                if isinstance(key, KeyCode) and key.char in ['2', 'c', '/']:
                    self.trigger_single_click()

        except Exception as e:
            print(f"Key listener error: {e}")

    def _auto_click_worker(self):
        while self.is_running and self.active_mode == self.MODE_AUTO_CLICK:
            try:
                self.mouse.click(self.click_button, 1)
            except Exception as e:
                print(f"Auto-click worker error: {e}")
            time.sleep(self.click_delay)

    def _sleep_interruptible(self, duration):
        """ Sleep for duration seconds while checking self.is_running every 50ms """
        end_time = time.time() + duration
        while time.time() < end_time:
            if not self.is_running or self.active_mode != self.MODE_BOT_QT:
                return False
            time.sleep(min(0.05, end_time - time.time()))
        return True

    def _bot_qt_worker(self):
        while self.is_running and self.active_mode == self.MODE_BOT_QT:
            steps = self.current_preset_data.get("steps", [])
            cooldown = self.current_preset_data.get("cooldown", 5)

            if not steps:
                self.update_status("BOT QT: Preset has no steps!")
                self.is_running = False
                break

            for idx, step in enumerate(steps):
                if not self.is_running or self.active_mode != self.MODE_BOT_QT:
                    break

                if self.step_callback:
                    self.step_callback(idx)

                x = step.get("x", 0)
                y = step.get("y", 0)
                behavior = step.get("behavior", "click")
                delay = step.get("delay", 1.0)
                click_count = step.get("auto_click_count", 1)

                self.update_status(f"BOT QT: Running Step {idx + 1}/{len(steps)} ({behavior.upper()} @ {x},{y})")

                try:
                    self.mouse.position = (x, y)
                    
                    if behavior == "click":
                        self.mouse.click(Button.left, 1)
                    elif behavior == "auto_click":
                        for c in range(click_count):
                            if not self.is_running:
                                break
                            self.mouse.click(Button.left, 1)
                            time.sleep(0.08)
                    elif behavior == "move":
                        pass
                except Exception as e:
                    print(f"Bot QT step error: {e}")

                if not self._sleep_interruptible(delay):
                    break

            if not self.is_running or self.active_mode != self.MODE_BOT_QT:
                break

            # Handle Cooldown
            if cooldown > 0:
                for rem in range(int(cooldown), 0, -1):
                    if not self.is_running or self.active_mode != self.MODE_BOT_QT:
                        break
                    if self.countdown_callback:
                        self.countdown_callback(rem)
                    self.update_status(f"BOT QT: Cooldown... ({rem}s)")
                    if not self._sleep_interruptible(1.0):
                        break
                if self.countdown_callback:
                    self.countdown_callback(0)

        if self.step_callback:
            self.step_callback(-1)
