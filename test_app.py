import unittest
import os
import json
from preset_manager import (
    PresetManager, BEHAVIOR_MOVE, BEHAVIOR_CLICK, BEHAVIOR_AUTO_CLICK
)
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

    def test_add_and_move_step_with_func_ids(self):
        preset_name = "Step Test"
        self.pm.add_preset(preset_name)
        
        self.pm.add_step(preset_name, 100, 200, BEHAVIOR_MOVE, 1.0, 1)
        self.pm.add_step(preset_name, 300, 400, BEHAVIOR_CLICK, 0.5, 1)
        self.pm.add_step(preset_name, 500, 600, BEHAVIOR_AUTO_CLICK, 2.0, 5)

        preset = self.pm.get_preset(preset_name)
        self.assertEqual(len(preset["steps"]), 3)
        self.assertEqual(preset["steps"][0]["behavior"], BEHAVIOR_MOVE)
        self.assertEqual(preset["steps"][1]["behavior"], BEHAVIOR_CLICK)
        self.assertEqual(preset["steps"][2]["behavior"], BEHAVIOR_AUTO_CLICK)

        # Move step 0 down to step 1
        self.pm.move_step(preset_name, 0, 1)
        preset = self.pm.get_preset(preset_name)
        self.assertEqual(preset["steps"][0]["behavior"], BEHAVIOR_CLICK)
        self.assertEqual(preset["steps"][1]["behavior"], BEHAVIOR_MOVE)

    def test_automation_controller_behavior_funcs_dict(self):
        ac = AutomationController()
        self.assertIn(BEHAVIOR_MOVE, ac.behavior_funcs)
        self.assertIn(BEHAVIOR_CLICK, ac.behavior_funcs)
        self.assertIn(BEHAVIOR_AUTO_CLICK, ac.behavior_funcs)

        # Test key toggle
        self.assertFalse(ac.key_to_click_enabled)
        ac.toggle_key_to_click()
        self.assertTrue(ac.key_to_click_enabled)

        ac.stop()

if __name__ == "__main__":
    unittest.main()