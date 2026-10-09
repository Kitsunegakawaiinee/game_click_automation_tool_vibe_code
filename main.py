import os
import sys
import json

import kivy
kivy.require('2.0.0')

# Disable Kivy exit on ESC press
from kivy.config import Config
Config.set('kivy', 'exit_on_escape', '0')

from kivy.app import App
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.graphics import Color, Rectangle

from preset_manager import (
    PresetManager, BEHAVIOR_MOVE, BEHAVIOR_CLICK, BEHAVIOR_AUTO_CLICK, BEHAVIOR_NAMES, BEHAVIOR_IDS
)
from automation import AutomationController

# Set Window size
Window.size = (950, 700)

class StyledButton(Button):
    def __init__(self, bg_color=(0.2, 0.6, 0.86, 1), **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = bg_color
        self.color = (1, 1, 1, 1)
        self.font_size = '14sp'

class StyledLabel(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.color = (0.9, 0.9, 0.9, 1)
        self.font_size = '14sp'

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


class BotQTScreen(Screen):
    def __init__(self, controller: AutomationController, preset_mgr: PresetManager, **kwargs):
        super().__init__(**kwargs)
        self.controller = controller
        self.preset_mgr = preset_mgr
        self.active_preset_name = ""
        self.active_step_index = -1

        main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Header Box
        header = Label(
            text="[b]Bot QT Preset Mode[/b]",
            markup=True,
            font_size='22sp',
            size_hint_y=None,
            height=35
        )
        main_layout.add_widget(header)

        # Preset Selection & Cooldown Bar
        preset_bar = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=35)
        preset_bar.add_widget(StyledLabel(text="Preset:", size_hint_x=None, width=60))
        
        self.spn_presets = Spinner(
            text='Select Preset',
            values=self.preset_mgr.get_preset_names(),
            size_hint_x=0.35
        )
        self.spn_presets.bind(text=self._on_preset_selected)
        preset_bar.add_widget(self.spn_presets)

        btn_new_preset = StyledButton(text="+ New", bg_color=(0.2, 0.7, 0.4, 1), size_hint_x=None, width=70)
        btn_new_preset.bind(on_press=self._prompt_new_preset)
        preset_bar.add_widget(btn_new_preset)

        btn_del_preset = StyledButton(text="Delete", bg_color=(0.8, 0.25, 0.2, 1), size_hint_x=None, width=70)
        btn_del_preset.bind(on_press=self._delete_preset)
        preset_bar.add_widget(btn_del_preset)

        preset_bar.add_widget(StyledLabel(text="Loop CD (s):", size_hint_x=None, width=80))
        self.txt_cooldown = TextInput(text="5", multiline=False, size_hint_x=None, width=60)
        self.txt_cooldown.bind(text=self._on_cooldown_change)
        preset_bar.add_widget(self.txt_cooldown)

        main_layout.add_widget(preset_bar)

        # Capture & Quick Add Bar
        add_bar = BoxLayout(orientation='horizontal', spacing=5, size_hint_y=None, height=35)
        
        self.btn_record = ToggleButton(
            text="Record Pos (Hotkey: S or 1)",
            size_hint_x=0.3
        )
        self.btn_record.bind(on_press=self._toggle_recording)
        add_bar.add_widget(self.btn_record)

        self.txt_x = TextInput(hint_text="X", multiline=False, size_hint_x=0.1)
        add_bar.add_widget(self.txt_x)
        self.txt_y = TextInput(hint_text="Y", multiline=False, size_hint_x=0.1)
        add_bar.add_widget(self.txt_y)

        self.spn_behavior = Spinner(
            text='click',
            values=('move', 'click', 'auto_click'),
            size_hint_x=0.18
        )
        add_bar.add_widget(self.spn_behavior)

        self.txt_delay = TextInput(text="1.0", hint_text="Delay(s)", multiline=False, size_hint_x=0.12)
        add_bar.add_widget(self.txt_delay)

        self.txt_count = TextInput(text="1", hint_text="Clicks", multiline=False, size_hint_x=0.1)
        add_bar.add_widget(self.txt_count)

        btn_add = StyledButton(text="+ Add Step", bg_color=(0.18, 0.6, 0.85, 1), size_hint_x=0.15)
        btn_add.bind(on_press=self._add_manual_step)
        add_bar.add_widget(btn_add)

        main_layout.add_widget(add_bar)

        # Position Steps Table (ScrollView)
        self.scroll_view = ScrollView(size_hint=(1, 1))
        self.steps_container = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.steps_container.bind(minimum_height=self.steps_container.setter('height'))
        self.scroll_view.add_widget(self.steps_container)
        main_layout.add_widget(self.scroll_view)

        # Bottom Status & Run Bar
        status_bar = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=50)
        
        self.lbl_bot_status = Label(
            text="STATUS: IDLE",
            font_size='16sp',
            bold=True,
            color=(0.9, 0.9, 0.9, 1),
            size_hint_x=0.5
        )
        status_bar.add_widget(self.lbl_bot_status)

        self.btn_bot_start = StyledButton(
            text="START BOT (Hotkey: 1)",
            bg_color=(0.18, 0.7, 0.35, 1),
            bold=True,
            size_hint_x=0.3
        )
        self.btn_bot_start.bind(on_press=lambda inst: self.controller.toggle_start_stop())
        status_bar.add_widget(self.btn_bot_start)

        self.btn_bot_stop = StyledButton(
            text="STOP WORKING (Hotkey: END)",
            bg_color=(0.85, 0.25, 0.2, 1),
            bold=True,
            size_hint_x=0.2
        )
        self.btn_bot_stop.bind(on_press=lambda inst: self.controller.stop())
        status_bar.add_widget(self.btn_bot_stop)

        main_layout.add_widget(status_bar)

        self.add_widget(main_layout)

        # Load initial preset if available
        names = self.preset_mgr.get_preset_names()
        if names:
            self.spn_presets.text = names[0]

    def _on_preset_selected(self, spinner, text):
        if text and text in self.preset_mgr.get_preset_names():
            self.active_preset_name = text
            preset_data = self.preset_mgr.get_preset(text)
            self.txt_cooldown.text = str(preset_data.get("cooldown", 5))
            self.controller.current_preset_data = preset_data
            self.refresh_steps_ui()

    def _on_cooldown_change(self, instance, value):
        if self.active_preset_name:
            try:
                cd = float(value)
                self.preset_mgr.update_cooldown(self.active_preset_name, cd)
                self.controller.current_preset_data["cooldown"] = cd
            except ValueError:
                pass

    def _toggle_recording(self, instance):
        is_on = (instance.state == 'down')
        self.controller.is_recording_pos = is_on
        if is_on:
            instance.text = "Recording... (Press S or 1)"
            instance.background_color = (0.2, 0.8, 0.4, 1)
        else:
            instance.text = "Record Pos (Hotkey: S or 1)"
            instance.background_color = (1, 1, 1, 1)

    def on_mouse_captured(self, x, y):
        """ Called when hotkey S or 1 captures cursor pos """
        if self.active_preset_name:
            beh_str = self.spn_behavior.text
            beh_id = BEHAVIOR_IDS.get(beh_str, BEHAVIOR_CLICK)
            self.preset_mgr.add_step(
                self.active_preset_name,
                x=x, y=y,
                behavior=beh_id,
                delay=self.txt_delay.text or "1.0",
                auto_click_count=self.txt_count.text or "1"
            )
            self.controller.current_preset_data = self.preset_mgr.get_preset(self.active_preset_name)
            self.refresh_steps_ui()

    def _add_manual_step(self, instance):
        if not self.active_preset_name:
            return
        try:
            x = int(self.txt_x.text)
            y = int(self.txt_y.text)
            beh_str = self.spn_behavior.text
            beh_id = BEHAVIOR_IDS.get(beh_str, BEHAVIOR_CLICK)
            delay = float(self.txt_delay.text or "1.0")
            count = int(self.txt_count.text or "1")
            
            self.preset_mgr.add_step(
                self.active_preset_name, x, y, beh_id, delay, count
            )
            self.controller.current_preset_data = self.preset_mgr.get_preset(self.active_preset_name)
            self.refresh_steps_ui()
        except ValueError:
            popup = Popup(
                title='Invalid Input',
                content=Label(text='X and Y must be integers.\nDelay and Click Count must be numbers.'),
                size_hint=(None, None), size=(350, 180)
            )
            popup.open()

    def _prompt_new_preset(self, instance):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        txt = TextInput(hint_text="Preset Name", multiline=False)
        content.add_widget(txt)
        
        btn_confirm = StyledButton(text="Create", bg_color=(0.2, 0.7, 0.4, 1))
        content.add_widget(btn_confirm)
        
        popup = Popup(title='Create New Preset', content=content, size_hint=(None, None), size=(350, 180))

        def _create(inst):
            name = txt.text.strip()
            if name and self.preset_mgr.add_preset(name):
                self.spn_presets.values = self.preset_mgr.get_preset_names()
                self.spn_presets.text = name
                popup.dismiss()

        btn_confirm.bind(on_press=_create)
        popup.open()

    def _delete_preset(self, instance):
        if self.active_preset_name:
            self.preset_mgr.delete_preset(self.active_preset_name)
            names = self.preset_mgr.get_preset_names()
            self.spn_presets.values = names
            if names:
                self.spn_presets.text = names[0]
            else:
                self.spn_presets.text = "Select Preset"
                self.active_preset_name = ""
                self.refresh_steps_ui()

    def _prompt_edit_step(self, index, step):
        """ Modal popup to edit position (X, Y), func (behavior ID), delay, and click count """
        content = BoxLayout(orientation='vertical', padding=15, spacing=10)
        
        grid = GridLayout(cols=2, spacing=10)

        grid.add_widget(StyledLabel(text="Position X:", halign='right'))
        txt_x = TextInput(text=str(step.get("x", 0)), multiline=False)
        grid.add_widget(txt_x)

        grid.add_widget(StyledLabel(text="Position Y:", halign='right'))
        txt_y = TextInput(text=str(step.get("y", 0)), multiline=False)
        grid.add_widget(txt_y)

        grid.add_widget(StyledLabel(text="Func / Behavior:", halign='right'))
        current_beh_name = BEHAVIOR_NAMES.get(step.get("behavior", BEHAVIOR_CLICK), "click")
        spn_beh = Spinner(text=current_beh_name, values=('move', 'click', 'auto_click'))
        grid.add_widget(spn_beh)

        grid.add_widget(StyledLabel(text="Delay (sec):", halign='right'))
        txt_delay = TextInput(text=str(step.get("delay", 1.0)), multiline=False)
        grid.add_widget(txt_delay)

        grid.add_widget(StyledLabel(text="Auto-Click Count:", halign='right'))
        txt_count = TextInput(text=str(step.get("auto_click_count", 1)), multiline=False)
        grid.add_widget(txt_count)

        content.add_widget(grid)

        btn_box = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=40)
        btn_save = StyledButton(text="Save Changes", bg_color=(0.18, 0.7, 0.35, 1))
        btn_cancel = StyledButton(text="Cancel", bg_color=(0.6, 0.6, 0.6, 1))
        btn_box.add_widget(btn_save)
        btn_box.add_widget(btn_cancel)
        content.add_widget(btn_box)

        popup = Popup(title=f'Edit Step #{index + 1}', content=content, size_hint=(None, None), size=(450, 320))

        def _save_step(inst):
            try:
                x = int(txt_x.text)
                y = int(txt_y.text)
                beh_id = BEHAVIOR_IDS.get(spn_beh.text, BEHAVIOR_CLICK)
                delay = float(txt_delay.text)
                count = int(txt_count.text)

                self.preset_mgr.update_step(self.active_preset_name, index, x, y, beh_id, delay, count)
                self.controller.current_preset_data = self.preset_mgr.get_preset(self.active_preset_name)
                self.refresh_steps_ui()
                popup.dismiss()
            except ValueError:
                err_popup = Popup(title='Invalid Input', content=Label(text='Please enter valid numbers.'), size_hint=(None, None), size=(300, 150))
                err_popup.open()

        btn_save.bind(on_press=_save_step)
        btn_cancel.bind(on_press=popup.dismiss)
        popup.open()

    def refresh_steps_ui(self):
        self.steps_container.clear_widgets()
        if not self.active_preset_name:
            return

        preset = self.preset_mgr.get_preset(self.active_preset_name)
        steps = preset.get("steps", [])

        for idx, step in enumerate(steps):
            row = BoxLayout(orientation='horizontal', spacing=5, size_hint_y=None, height=35)
            
            # Highlight running step
            is_active = (idx == self.active_step_index)
            bg_col = (0.2, 0.6, 0.3, 1) if is_active else (0.2, 0.22, 0.26, 1)

            with row.canvas.before:
                Color(*bg_col)
                rect = Rectangle(pos=row.pos, size=row.size)
            row.bind(pos=lambda inst, val, r=rect: setattr(r, 'pos', val),
                     size=lambda inst, val, r=rect: setattr(r, 'size', val))

            lbl_num = StyledLabel(text=f"#{idx+1}", size_hint_x=0.07, bold=True)
            row.add_widget(lbl_num)

            lbl_pos = StyledLabel(text=f"({step['x']}, {step['y']})", size_hint_x=0.22)
            row.add_widget(lbl_pos)

            beh_id = step.get('behavior', BEHAVIOR_CLICK)
            beh_name = BEHAVIOR_NAMES.get(beh_id, "click").upper()
            lbl_beh = StyledLabel(text=f"[ID:{beh_id}] {beh_name}", size_hint_x=0.22, bold=True)
            row.add_widget(lbl_beh)

            lbl_det = StyledLabel(text=f"{step['delay']}s | x{step.get('auto_click_count', 1)}", size_hint_x=0.17)
            row.add_widget(lbl_det)

            # Edit button
            btn_edit = StyledButton(text="Edit", size_hint_x=0.1, bg_color=(0.2, 0.6, 0.85, 1))
            btn_edit.bind(on_press=lambda inst, i=idx, s=step: self._prompt_edit_step(i, s))
            row.add_widget(btn_edit)

            # Move up button
            btn_up = StyledButton(text="^", size_hint_x=0.07, bg_color=(0.3, 0.4, 0.5, 1))
            btn_up.bind(on_press=lambda inst, i=idx: self._move_step(i, -1))
            row.add_widget(btn_up)

            # Move down button
            btn_dn = StyledButton(text="v", size_hint_x=0.07, bg_color=(0.3, 0.4, 0.5, 1))
            btn_dn.bind(on_press=lambda inst, i=idx: self._move_step(i, 1))
            row.add_widget(btn_dn)

            # Delete step button
            btn_del = StyledButton(text="X", size_hint_x=0.07, bg_color=(0.8, 0.25, 0.2, 1))
            btn_del.bind(on_press=lambda inst, i=idx: self._delete_step(i))
            row.add_widget(btn_del)

            self.steps_container.add_widget(row)

    def _move_step(self, index, direction):
        if self.active_preset_name:
            self.preset_mgr.move_step(self.active_preset_name, index, direction)
            self.controller.current_preset_data = self.preset_mgr.get_preset(self.active_preset_name)
            self.refresh_steps_ui()

    def _delete_step(self, index):
        if self.active_preset_name:
            self.preset_mgr.remove_step(self.active_preset_name, index)
            self.controller.current_preset_data = self.preset_mgr.get_preset(self.active_preset_name)
            self.refresh_steps_ui()

    def update_status(self, text):
        self.lbl_bot_status.text = text
        if "RUNNING" in text:
            self.lbl_bot_status.color = (0.2, 0.9, 0.3, 1)
            self.btn_bot_start.text = "PAUSE (Hotkey: 1)"
            self.btn_bot_start.background_color = (0.9, 0.6, 0.1, 1)
        elif "Cooldown" in text:
            self.lbl_bot_status.color = (0.9, 0.7, 0.2, 1)
        else:
            self.lbl_bot_status.color = (0.9, 0.9, 0.9, 1)
            self.btn_bot_start.text = "START BOT (Hotkey: 1)"
            self.btn_bot_start.background_color = (0.18, 0.7, 0.35, 1)

    def set_active_step(self, index):
        if self.active_step_index != index:
            self.active_step_index = index
            self.refresh_steps_ui()


class WidgetSpacer(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (1, 1)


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

if __name__ == '__main__':
    AutoClickBotApp().run()
