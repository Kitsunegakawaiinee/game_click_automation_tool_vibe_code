"""
Auto Click Screen Module
"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.togglebutton import ToggleButton
from kivy.graphics import Color, Rectangle

from .components import StyledButton, StyledLabel, WidgetSpacer
from ..automation import AutomationController

class AutoClickScreen(Screen):
    def __init__(self, controller: AutomationController, **kwargs):
        super().__init__(**kwargs)
        self.controller = controller
        
        main_layout = BoxLayout(orientation='vertical', padding=15, spacing=15)
        
        # Header Box
        header = Label(
            text="[b]Auto Clicker Mode[/b]",
            markup=True,
            font_size='22sp',
            size_hint_y=None,
            height=35
        )
        main_layout.add_widget(header)

        # Instructions Banner
        instructions = Label(
            text="• Click [b]Enable Hotkeys (ON)[/b] in header bar to activate key listening\n"
                 "• Press [b]1[/b] to Start / Pause auto-clicking\n"
                 "• Press [b]END[/b] or [b]ESC[/b] to Stop working and disable hotkeys\n"
                 "• Press [b]2[/b] or [b]/[/b] to toggle Key-to-Click | Press [b]C[/b] to click once",
            markup=True,
            font_size='13sp',
            color=(0.8, 0.8, 0.8, 1),
            size_hint_y=None,
            height=65
        )
        main_layout.add_widget(instructions)

        # Status Display Box
        status_box = BoxLayout(orientation='vertical', padding=10, spacing=10, size_hint_y=None, height=120)
        with status_box.canvas.before:
            Color(0.15, 0.18, 0.22, 1)
            self.rect1 = Rectangle(pos=status_box.pos, size=status_box.size)
        status_box.bind(pos=self._update_rect1, size=self._update_rect1)

        self.lbl_status = Label(
            text="STATUS: IDLE / STOPPED",
            font_size='18sp',
            bold=True,
            color=(0.2, 0.8, 0.4, 1)
        )
        status_box.add_widget(self.lbl_status)
        main_layout.add_widget(status_box)

        # Controls & Settings Grid
        settings_grid = GridLayout(cols=2, spacing=10, padding=10, size_hint_y=None, height=150)
        
        settings_grid.add_widget(StyledLabel(text="Click Interval (seconds):", halign='right'))
        self.txt_interval = TextInput(text="0.05", multiline=False, size_hint_y=None, height=35)
        self.txt_interval.bind(text=self._on_interval_change)
        settings_grid.add_widget(self.txt_interval)

        settings_grid.add_widget(StyledLabel(text="Mouse Button:", halign='right'))
        self.spn_button = Spinner(
            text='Left',
            values=('Left', 'Right', 'Middle'),
            size_hint_y=None,
            height=35
        )
        self.spn_button.bind(text=self._on_button_change)
        settings_grid.add_widget(self.spn_button)

        settings_grid.add_widget(StyledLabel(text="Key-to-Click Mode (Hotkey: 2 or /):", halign='right'))
        self.btn_key_click = ToggleButton(
            text='Disabled',
            size_hint_y=None,
            height=35
        )
        self.btn_key_click.bind(on_press=self._on_key_click_toggle_btn)
        settings_grid.add_widget(self.btn_key_click)

        main_layout.add_widget(settings_grid)

        # Action Buttons
        btn_box = BoxLayout(orientation='horizontal', spacing=15, size_hint_y=None, height=50)
        self.btn_start = StyledButton(
            text="START AUTO CLICK (Hotkey: 1)",
            bg_color=(0.18, 0.7, 0.35, 1),
            bold=True
        )
        self.btn_start.bind(on_press=lambda instance: self.controller.toggle_start_stop())
        btn_box.add_widget(self.btn_start)

        self.btn_stop = StyledButton(
            text="STOP WORKING (Hotkey: END)",
            bg_color=(0.85, 0.25, 0.2, 1),
            bold=True
        )
        self.btn_stop.bind(on_press=lambda instance: self.controller.stop())
        btn_box.add_widget(self.btn_stop)

        main_layout.add_widget(btn_box)

        # Flexible spacer
        main_layout.add_widget(WidgetSpacer())

        self.add_widget(main_layout)

    def _update_rect1(self, instance, value):
        self.rect1.pos = instance.pos
        self.rect1.size = instance.size

    def _on_interval_change(self, instance, value):
        try:
            val = float(value)
            self.controller.click_delay = max(0.001, val)
        except ValueError:
            pass

    def _on_button_change(self, instance, value):
        from pynput.mouse import Button
        if value == 'Right':
            self.controller.click_button = Button.right
        elif value == 'Middle':
            self.controller.click_button = Button.middle
        else:
            self.controller.click_button = Button.left

    def _on_key_click_toggle_btn(self, instance):
        if instance.state == 'down':
            instance.text = 'Enabled'
            self.controller.key_to_click_enabled = True
        else:
            instance.text = 'Disabled'
            self.controller.key_to_click_enabled = False

    def update_key_click_ui(self, enabled):
        if enabled:
            self.btn_key_click.state = 'down'
            self.btn_key_click.text = 'Enabled'
        else:
            self.btn_key_click.state = 'normal'
            self.btn_key_click.text = 'Disabled'

    def update_status(self, text):
        self.lbl_status.text = text
        if "RUNNING" in text:
            self.lbl_status.color = (0.2, 0.9, 0.3, 1)
            self.btn_start.text = "PAUSE / STOP (Hotkey: 1)"
            self.btn_start.background_color = (0.9, 0.6, 0.1, 1)
        else:
            self.lbl_status.color = (0.9, 0.3, 0.3, 1) if "STOPPED" in text or "IDLE" in text else (0.9, 0.9, 0.9, 1)
            self.btn_start.text = "START AUTO CLICK (Hotkey: 1)"
            self.btn_start.background_color = (0.18, 0.7, 0.35, 1)
