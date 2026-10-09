"""
App Entry & Layout Module
"""
import kivy
kivy.require('2.0.0')

from kivy.config import Config
Config.set('kivy', 'exit_on_escape', '0')

from kivy.app import App
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.screenmanager import ScreenManager
from kivy.graphics import Color, Rectangle

from .components import StyledButton
from .auto_click_screen import AutoClickScreen
from .bot_qt_screen import BotQTScreen
from ..preset_manager import PresetManager
from ..automation import AutomationController

# Default window dimensions
Window.size = (950, 700)

class MainAppLayout(BoxLayout):
    def __init__(self, controller: AutomationController, preset_mgr: PresetManager, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.controller = controller
        self.preset_mgr = preset_mgr

        # Top Menu Bar / Header Navigation
        menu_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=45, spacing=5, padding=5)
        with menu_bar.canvas.before:
            Color(0.1, 0.12, 0.15, 1)
            self.menu_bg = Rectangle(pos=menu_bar.pos, size=menu_bar.size)
        menu_bar.bind(pos=lambda inst, val: setattr(self.menu_bg, 'pos', val),
                      size=lambda inst, val: setattr(self.menu_bg, 'size', val))

        self.btn_mode_autoclick = StyledButton(
            text="Mode: Auto Click",
            bg_color=(0.2, 0.6, 0.86, 1),
            bold=True,
            size_hint_x=0.35
        )
        self.btn_mode_autoclick.bind(on_press=lambda inst: self.switch_mode(AutomationController.MODE_AUTO_CLICK))
        menu_bar.add_widget(self.btn_mode_autoclick)

        self.btn_mode_botqt = StyledButton(
            text="Mode: Bot QT",
            bg_color=(0.25, 0.3, 0.35, 1),
            bold=True,
            size_hint_x=0.35
        )
        self.btn_mode_botqt.bind(on_press=lambda inst: self.switch_mode(AutomationController.MODE_BOT_QT))
        menu_bar.add_widget(self.btn_mode_botqt)

        # Global Master Enable Hotkeys Button
        self.btn_enable_hotkeys = ToggleButton(
            text="Enable Hotkeys (OFF)",
            state='normal',
            bold=True,
            size_hint_x=0.3,
            background_normal='',
            background_color=(0.3, 0.35, 0.4, 1)
        )
        self.btn_enable_hotkeys.bind(on_press=self._on_enable_hotkeys_pressed)
        menu_bar.add_widget(self.btn_enable_hotkeys)

        self.add_widget(menu_bar)

        # Screen Manager
        self.sm = ScreenManager()
        
        self.auto_screen = AutoClickScreen(self.controller, name='auto_click')
        self.bot_screen = BotQTScreen(self.controller, self.preset_mgr, name='bot_qt')
        
        self.sm.add_widget(self.auto_screen)
        self.sm.add_widget(self.bot_screen)

        self.add_widget(self.sm)

        # Attach callbacks for thread safety via Clock.schedule_once
        self.controller.set_callbacks(
            status_cb=self._on_status_update,
            step_cb=self._on_step_update,
            countdown_cb=self._on_countdown_update,
            record_pos_cb=self._on_pos_recorded,
            key_click_toggle_cb=self._on_key_click_toggled,
            hotkey_enable_cb=self._on_hotkey_enable_toggled
        )

    def switch_mode(self, mode):
        self.controller.set_mode(mode)
        if mode == AutomationController.MODE_AUTO_CLICK:
            self.sm.current = 'auto_click'
            self.btn_mode_autoclick.background_color = (0.2, 0.6, 0.86, 1)
            self.btn_mode_botqt.background_color = (0.25, 0.3, 0.35, 1)
        else:
            self.sm.current = 'bot_qt'
            self.btn_mode_autoclick.background_color = (0.25, 0.3, 0.35, 1)
            self.btn_mode_botqt.background_color = (0.2, 0.6, 0.86, 1)

    def _on_enable_hotkeys_pressed(self, instance):
        is_on = (instance.state == 'down')
        self.controller.toggle_hotkey_listener(is_on)

    def _on_hotkey_enable_toggled(self, enabled):
        Clock.schedule_once(lambda dt: self._update_enable_hotkeys_ui(enabled))

    def _update_enable_hotkeys_ui(self, enabled):
        if enabled:
            self.btn_enable_hotkeys.state = 'down'
            self.btn_enable_hotkeys.text = "Enable Hotkeys (ON)"
            self.btn_enable_hotkeys.background_color = (0.18, 0.7, 0.35, 1)
        else:
            self.btn_enable_hotkeys.state = 'normal'
            self.btn_enable_hotkeys.text = "Enable Hotkeys (OFF)"
            self.btn_enable_hotkeys.background_color = (0.3, 0.35, 0.4, 1)

    def _on_status_update(self, text):
        Clock.schedule_once(lambda dt: self._safe_status_update(text))

    def _safe_status_update(self, text):
        self.auto_screen.update_status(text)
        self.bot_screen.update_status(text)

    def _on_step_update(self, index):
        Clock.schedule_once(lambda dt: self.bot_screen.set_active_step(index))

    def _on_countdown_update(self, seconds):
        pass

    def _on_pos_recorded(self, x, y):
        Clock.schedule_once(lambda dt: self.bot_screen.on_mouse_captured(x, y))

    def _on_key_click_toggled(self, enabled):
        Clock.schedule_once(lambda dt: self.auto_screen.update_key_click_ui(enabled))


class AutoClickBotApp(App):
    def build(self):
        self.title = "AutoClick & Bot QT Automation"
        self.preset_mgr = PresetManager()
        self.controller = AutomationController()
        return MainAppLayout(self.controller, self.preset_mgr)

    def on_stop(self):
        if hasattr(self, 'controller'):
            self.controller.stop()
