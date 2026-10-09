"""
Unit Tests for AutoClick & Bot QT Automation
"""
import unittest
import os
import sys

# Add src to sys.path
src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from autoclick_bot.constants import (
    BEHAVIOR_MOVE, BEHAVIOR_CLICK, BEHAVIOR_AUTO_CLICK
)
from autoclick_bot.preset_manager import PresetManager
from autoclick_bot.automation import AutomationController

class TestPresetManager(unittest.TestCase):
    def setUp(self):
        self.test_filename = "test_presets.json"
        if os.path.exists(self.test_filename):
            os.remove(self.test_filename)
        self.pm = PresetManager(filename=self.test_filename)

    def tearDown(self):
        if os.path.exists(self.test_filename):
            os.remove(self.test_filename)

    def test_default_presets_loaded(self):
        names = self.pm.get_preset_names()
        self.assertIn("Default (Receive Event)", names)

    def test_add_edit_and_delete_preset(self):
        self.assertTrue(self.pm.add_preset("Test Preset"))
        self.assertIn("Test Preset", self.pm.get_preset_names())
        
        # Add step
        self.pm.add_step("Test Preset", 100, 200, BEHAVIOR_CLICK, 1.0, 1)
        step = self.pm.get_preset("Test Preset")["steps"][0]
        self.assertEqual(step["x"], 100)
        self.assertEqual(step["y"], 200)

        # Edit step (update position, func, and delay after saved)
        self.pm.update_step("Test Preset", 0, 777, 888, BEHAVIOR_AUTO_CLICK, 2.5, 10)
        updated_step = self.pm.get_preset("Test Preset")["steps"][0]
        self.assertEqual(updated_step["x"], 777)
        self.assertEqual(updated_step["y"], 888)
        self.assertEqual(updated_step["behavior"], BEHAVIOR_AUTO_CLICK)
        self.assertEqual(updated_step["delay"], 2.5)
        self.assertEqual(updated_step["auto_click_count"], 10)

        self.assertTrue(self.pm.delete_preset("Test Preset"))
        self.assertNotIn("Test Preset", self.pm.get_preset_names())

    def test_automation_controller_master_enable(self):
        ac = AutomationController()
        self.assertFalse(ac.hotkey_listener_enabled)

        # Enable button turns listener ON
        ac.toggle_hotkey_listener(True)
        self.assertTrue(ac.hotkey_listener_enabled)

        # STOP command turns listener OFF (disables all working)
        ac.stop()
        self.assertFalse(ac.hotkey_listener_enabled)

if __name__ == "__main__":
    unittest.main()
