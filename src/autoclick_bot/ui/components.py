"""
Reusable Kivy UI Components
"""
from kivy.uix.button import Button
from kivy.uix.label import Label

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

class WidgetSpacer(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (1, 1)
