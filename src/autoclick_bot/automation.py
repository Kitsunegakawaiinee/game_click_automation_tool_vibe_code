"""
Automation Controller Module
Manages worker threads, mouse control, and layout-independent pynput keyboard listeners.
"""
import time
import threading
import pynput
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Listener as KeyboardListener, Key, KeyCode

from .constants import (
    BEHAVIOR_MOVE, BEHAVIOR_CLICK, BEHAVIOR_AUTO_CLICK, BEHAVIOR_IDS,
    VK_CODES_END, VK_CODES_ESC, VK_CODES_KEY_1, VK_CODES_NUMPAD_1,
    VK_CODES_KEY_2_SLASH, VK_CODES_KEY_C, VK_CODES_KEY_S
)

def _get_key_info(key):
    vk = getattr(key, 'vk', None)
    char = getattr(key, 'char', None)
    if char:
        char = char.lower()
    return vk, char

def _is_key_end(key):
    if key == Key.end:
        return True
    vk, _ = _get_key_info(key)
    return vk in VK_CODES_END

def _is_key_esc(key):
    if key == Key.esc:
        return True
    vk, _ = _get_key_info(key)
    return vk in VK_CODES_ESC

def _is_key_1(key):
    vk, char = _get_key_info(key)

    # Reject numpad 1 first: it reports char '1' too, so it must be
    # filtered by vk before any char check runs
    if vk in VK_CODES_NUMPAD_1:
        return False

    if vk in VK_CODES_KEY_1 or char in ['1', 'ๅ']:
        return True
    return False

def _is_key_2_or_slash(key):
    if isinstance(key, KeyCode) and key.char in ['2', '/']:
        return True
    vk, char = _get_key_info(key)
    if vk in VK_CODES_KEY_2_SLASH or char in ['2', '/', 'ฃ']:
        return True
    return False

def _is_key_c(key):
    if isinstance(key, KeyCode) and key.char and key.char.lower() == 'c':
        return True
    vk, char = _get_key_info(key)
    if vk in VK_CODES_KEY_C or char in ['c', 'แ']:
        return True
    return False

def _is_key_s(key):
    if isinstance(key, KeyCode) and key.char and key.char.lower() == 's':
        return True
    vk, char = _get_key_info(key)
    if vk in VK_CODES_KEY_S or char in ['s', 'ห']:
        return True
    return False

class AutomationController:
    MODE_AUTO_CLICK = "AUTO_CLICK"
    MODE_BOT_QT = "BOT_QT"

    def __init__(self):
        self.active_mode = self.MODE_AUTO_CLICK
        self.is_running = False
        self.hotkey_listener_enabled = False  # Master Enable switch
        
        # Mouse controller
        self.mouse = MouseController()
        
        # Auto click settings
        self.click_delay = 0.05
        self.click_button = Button.left
        self.key_to_click_enabled = False
        
        # Bot QT settings
        self.current_preset_data = {"cooldown": 5, "steps": []}
        self.is_recording_pos = False

        # Map Behavior Function IDs (int) -> Callable Methods
        self.behavior_funcs = {
            BEHAVIOR_MOVE: self._exec_move,
            BEHAVIOR_CLICK: self._exec_click,
            BEHAVIOR_AUTO_CLICK: self._exec_auto_click
        }

        # Threads
        self.worker_thread = None
        
        # Callbacks for GUI thread safety
        self.status_callback = None
        self.step_callback = None
        self.countdown_callback = None
        self.record_pos_callback = None
        self.key_click_toggle_callback = None
        self.hotkey_enable_callback = None
        
        # Start global keyboard listener
        self.keyboard_listener = KeyboardListener(on_press=self._on_key_press)
        self.keyboard_listener.daemon = True
        self.keyboard_listener.start()

    def set_callbacks(self, status_cb=None, step_cb=None, countdown_cb=None, record_pos_cb=None, key_click_toggle_cb=None, hotkey_enable_cb=None):
        self.status_callback = status_cb
        self.step_callback = step_cb
        self.countdown_callback = countdown_cb
        self.record_pos_callback = record_pos_cb
        self.key_click_toggle_callback = key_click_toggle_cb
        self.hotkey_enable_callback = hotkey_enable_cb

    def update_status(self, text):
        if self.status_callback:
            self.status_callback(text)

    def set_mode(self, mode):
        if self.active_mode != mode:
            self.stop()
            self.active_mode = mode
            self.update_status(f"Switched to {mode} Mode")

    def toggle_hotkey_listener(self, enabled=None):
        """ Toggle or set master hotkey listening state """
        if enabled is None:
            self.hotkey_listener_enabled = not self.hotkey_listener_enabled
        else:
            self.hotkey_listener_enabled = bool(enabled)
        
        if self.hotkey_enable_callback:
            self.hotkey_enable_callback(self.hotkey_listener_enabled)
        
        state_str = "ENABLED" if self.hotkey_listener_enabled else "DISABLED"
        self.update_status(f"Hotkeys: {state_str}")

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
        """ Stop working without affecting master hotkey listener state """
        self.is_running = False

        self.update_status("IDLE / STOPPED")
        if self.step_callback:
            self.step_callback(-1)
        if self.countdown_callback:
            self.countdown_callback(0)

    def toggle_key_to_click(self):
        self.key_to_click_enabled = not self.key_to_click_enabled
        if self.key_click_toggle_callback:
            self.key_click_toggle_callback(self.key_to_click_enabled)
        state_str = "ENABLED" if self.key_to_click_enabled else "DISABLED"
        self.update_status(f"Key-to-Click Mode: {state_str}")

    def trigger_single_click(self):
        """ Used by key-to-click mode (press 'c') """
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
            # If hotkey listener is not enabled by user, ignore all hotkeys!
            if not self.hotkey_listener_enabled:
                return

            # 1a. END: stop AND disable the hotkey listener
            if _is_key_end(key):
                self.stop()
                self.toggle_hotkey_listener(False)
                return

            # 1b. ESC: stop only (hotkeys stay enabled)
            if _is_key_esc(key):
                self.stop()
                return

            # 2. Hotkey: '1' toggles Start / Pause in current mode (or captures pos if recording is ON)
            if _is_key_1(key):
                if self.active_mode == self.MODE_BOT_QT and self.is_recording_pos:
                    self.capture_current_mouse_position()
                else:
                    self.toggle_start_stop()
                return

            # 3. Hotkey: 's' for position recording in Bot QT mode
            if _is_key_s(key):
                if self.active_mode == self.MODE_BOT_QT and self.is_recording_pos:
                    self.capture_current_mouse_position()
                return

            # 4. Auto Click Mode Hotkeys:
            if self.active_mode == self.MODE_AUTO_CLICK:
                # Key '2' or '/' toggles key-to-click mode ON/OFF
                if _is_key_2_or_slash(key):
                    self.toggle_key_to_click()
                    return

                # Key 'c' performs single click when key-to-click is enabled
                if _is_key_c(key) and self.key_to_click_enabled:
                    self.trigger_single_click()
                    return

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

    # Step behavior execution functions (dict[int, Callable])
    def _exec_move(self, x, y, delay, count):
        self.mouse.position = (x, y)

    def _exec_click(self, x, y, delay, count):
        self.mouse.position = (x, y)
        self.mouse.click(Button.left, 1)

    def _exec_auto_click(self, x, y, delay, count):
        self.mouse.position = (x, y)
        for _ in range(count):
            if not self.is_running or self.active_mode != self.MODE_BOT_QT:
                break
            self.mouse.click(Button.left, 1)
            time.sleep(0.08)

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
                beh_val = step.get("behavior", BEHAVIOR_CLICK)
                beh_id = BEHAVIOR_IDS.get(beh_val, BEHAVIOR_CLICK) if isinstance(beh_val, (str, int)) else BEHAVIOR_CLICK
                delay = step.get("delay", 1.0)
                click_count = step.get("auto_click_count", 1)

                self.update_status(f"BOT QT: Running Step {idx + 1}/{len(steps)} (ID:{beh_id} @ {x},{y})")

                try:
                    func = self.behavior_funcs.get(beh_id, self._exec_click)
                    func(x, y, delay, click_count)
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
