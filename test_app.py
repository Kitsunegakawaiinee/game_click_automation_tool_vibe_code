import unittest
import os
import json
from preset_manager import PresetManager, DEFAULT_PRESETS
from automation import AutomationController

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

    def test_add_and_delete_preset(self):
        self.assertTrue(self.pm.add_preset("Test Preset"))
        self.assertIn("Test Preset", self.pm.get_preset_names())
        
        # Duplicate should fail
        self.assertFalse(self.pm.add_preset("Test Preset"))

        self.assertTrue(self.pm.delete_preset("Test Preset"))
        self.assertNotIn("Test Preset", self.pm.get_preset_names())

    def test_add_and_move_step(self):
        preset_name = "Step Test"
        self.pm.add_preset(preset_name)
        
        self.pm.add_step(preset_name, 100, 200, "move", 1.0, 1)
        self.pm.add_step(preset_name, 300, 400, "click", 0.5, 1)
        self.pm.add_step(preset_name, 500, 600, "auto_click", 2.0, 5)

        preset = self.pm.get_preset(preset_name)
        self.assertEqual(len(preset["steps"]), 3)
        self.assertEqual(preset["steps"][0]["behavior"], "move")
        self.assertEqual(preset["steps"][1]["behavior"], "click")
        self.assertEqual(preset["steps"][2]["auto_click_count"], 5)

        # Move step 1 down to step 2
        self.pm.move_step(preset_name, 0, 1)
        preset = self.pm.get_preset(preset_name)
        self.assertEqual(preset["steps"][0]["behavior"], "click")
        self.assertEqual(preset["steps"][1]["behavior"], "move")

    def test_automation_controller_mode_switch(self):
        ac = AutomationController()
        self.assertEqual(ac.active_mode, AutomationController.MODE_AUTO_CLICK)
        ac.set_mode(AutomationController.MODE_BOT_QT)
        self.assertEqual(ac.active_mode, AutomationController.MODE_BOT_QT)
        ac.stop()

if __name__ == "__main__":
    unittest.main()
